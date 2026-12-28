// Local stream server for two close-ups. The simulation clock is in seconds,
// so arbitrary restart frames, preview strides and final runs coincide.
import {readFileSync,existsSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {createInterface} from 'node:readline';
import {AirField,WINDS,drops} from '../client/airfield.mjs';
import {PaneField,paneBudget} from '../client/pane_field.mjs';
import {Exposure,CX,CY} from '../client/pane_storm.mjs';
import {TapFlow,slices} from '../client/tapflow.js';
import {WetBed} from '../client/tapwater.js';

const {cos,sin,min,max,sqrt,cbrt,exp,abs,hypot,PI}=Math;
const timing=[[.388,2.307],[.089,1.234],[.609,1.593]];
function laboratory(req){
    const S=JSON.parse(gunzipSync(readFileSync(req.root+'/scene.gz')));
    const view=S.views.find(v=>v.id==='lab_taps');
    const taps=S.actions.filter(a=>a.kind==='tap');
    const d=t=>hypot(...t.p.map((v,i)=>v-view.target[i]));
    const a=taps.reduce((b,t)=>d(t)<d(b)?t:b);
    if(!a.ports||d(a)>1.)throw Error('The laboratory water station was not found');
    const index=taps.indexOf(a);
    const bed=new WetBed(true),width=Math.sqrt(bed.height.length);
    function read(time){
        // Replaying a deterministic 36-cell stream solver for only 3 s is
        // inexpensive. It gives identical trajectories for separate chunks.
        const flows=a.ports.map((port,i)=>{
            const f=new TapFlow({...a,spout:port.tip},47+971*index+1079*i);
            const [on,off]=timing[i];
            if(time>on){
                f.set(true);f.update(min(time,off)-on);
                if(time>=off){f.set(false);f.update(time-off);}
            }
            return f;
        });
        bed.step(flows[0],flows.filter(f=>f.active));
        const cells=[];
        if(!req.stats&&flows.some(f=>f.film>0)){
            for(let i=0;i<bed.height.length;i++){
                const x=bed.x0+(i%width)*bed.dx,y=bed.y0+Math.floor(i/width)*bed.dx;
                cells.push([bed.height[i],min(.0177,flows[0].sheet.floor(x,y)),bed.coverage[i],bed.gas[i],bed.light[i]]);
            }
        }
        const jets=flows.map(f=>{
            const surf=[],beads=[],foam=[];
            for(let i=0;i<=slices;i++){
                const p=f.stream[i],q=f.water[i]+(i?f.water[i-1]-f.water[i]:0)*f.remainder/f.tick;
                const t=f.elapsed+f.remainder-i*f.tick,k=i/slices;
                const x=p.x+k*(.00024*sin(55*t)+.00015*cos(124*t));
                const y=p.y+k*(.00029*sin(72*t)+.00012*cos(98*t));
                const r=p.radius*sqrt(max(0,q))*(1+(.001+k*.00196)*(sin(139*t)*9+cos(194*t)*4));
                surf.push([x,y,p.z,r,t]);
            }
            for(const p of f.drops){
                const t=f.remainder;
                const stretch=1+.23*exp(-11*p.age)*sin(116*p.age)+min(.27,.073*abs(p.vz));
                beads.push([p.x+t*p.vx,p.y+t*p.vy,p.z+t*p.vz-4.903325*t*t,p.r,stretch,p.last]);
            }
            for(const p of f.sheet.particles){
                if(p.age>.076||p.gas<.32||p.vol<.009)continue;
                const u=p.vol*37+p.vx*2.1+p.vy*.54;
                const r=(.00036+.00087*(u-Math.floor(u)))*sqrt(1-p.age/.076);
                if(r>.00020)foam.push([p.x,p.y,bed.sample(p.x,p.y)+r*.06,r,.75]);
            }
            const error=abs(f.emitted-f.drained-f.inFlight-f.film);
            if(error>1e-7)throw new Error('Water imbalance in basin '+error);
            const cap=f.pendant>.00001?[f.x,f.y,f.z,cbrt(f.pendant*.75e-6/PI)]:null;
            const summary={emitted:f.emitted,arrived:f.received,held:f.pendant,travel:f.flight,
                bottom:surf.at(-1)[3],top:surf[0][3],split:f.fragments,spray:beads.length,foamCount:foam.length,
                final:beads.filter(b=>b.at(-1)).length,angle:f.lever*PI*.5,volume:f.film,error};
            return req.stats?summary:{surf,beads,foam,cap,...summary};
        });
        return {jets,bed:cells.length?{x:bed.x0,y:bed.y0,dx:bed.dx,width,cells}:null};
    }
    return {meta:{a,index},read};
}
function xyz(a){return {x:a[0],y:a[1],z:a[2]};}
function glazing(req){
    const {rain,bearing,grade,panels}=req;
    const file='web/assets/air.gz';
    const wind=new AirField(existsSync(file)?gunzipSync(readFileSync(file)):null);
    wind.set(bearing);
    const weather={rain,angle:bearing,level:grade,dropLaw:drops(rain)};
    const surfaces=panels.map(p=>{
        const o=xyz(p.center),n=xyz(p.n),d=xyz(p.down);
        const plate={n,u:xyz(p.u),center:o,sky:p.sky};
        const exposure=new Exposure();
        exposure.trace=function(){
            if(p.shield.length!==CX*CY)throw Error('Invalid canopy grid');
            this.slopes.set(p.shield);
            this.shield=p.shield.filter(e=>e>0).length/(CX*CY);
        };
        const width=p.width*1000,height=p.height*1000;
        const field=new PaneField(width,height,p.seed,min(paneBudget(3),max(300,Math.ceil(2505*p.width*p.height))));
        field.setClimate(exposure);
        let tick=-1;
        const air={set(x,y,z){this.x=x;this.y=y;this.z=z;return this;}};
        function series(time){
            const finish=time+req.spinup;
            if(finish+.000001<tick/60)throw Error('Supply non-decreasing sample times');
            while(tick<Math.floor(finish*60+1e-7)){
                tick++;
                wind.sample(air,o.x+n.x*1.48,o.y+n.y*1.48,o.z+.32,tick/60,WINDS[grade],.29);
                exposure.update(plate,air,{time:tick/60,u:{},weather});
                const flux=exposure.fraction*rain;
                if(!tick)field.prime(flux,8.6);
                else field.advance(1/60,flux,exposure.side,1,-d.z);
            }
            const elapsed=max(0,finish-tick/60);
            const stats=field.stats();
            if(abs(stats.error)>1e-6)throw Error('Window water imbalance '+stats.error);
            const caps=[],films=[];
            for(const q of field.drops){
                const v=hypot(q.ux,q.vy),stretch=1+min(.75,(.00096+.00079*q.shape)*v);
                const r=q.r/sqrt(stretch),X=q.x+q.ux*elapsed,Y=q.y+q.vy*elapsed;
                if(min(X,width-X,Y,height-Y)<r*stretch)continue;
                const dx=v>1.4?q.ux/v:0,dy=v>1.4?q.vy/v:1;
                caps.push([X,Y,r,r*stretch,.50952545*q.r,dx,dy]);
            }
            for(const f of field.films){
                const dx=f.x1-f.x0,dy=f.y1-f.y0,L=hypot(dx,dy);
                const fill=min(1,f.v/(.0064*f.area));
                if(fill<.11||L<.10)continue;
                const rx=f.w*(.73+.27*fill),ry=.5*L+rx*.24;
                const z=f.v/(PI*rx*ry*.54327);
                films.push([.5*(f.x0+f.x1),.5*(f.y0+f.y1),rx,ry,z,dx/L,dy/L]);
            }
            return {stats,caps,films,flux:exposure.fraction*rain,aspect:exposure.aspect,shade:exposure.eave};
        }
        return series;
    });
    return {meta:{panels:surfaces.length},read:t=>surfaces.map(f=>f(t))};
}
if(process.argv[1]&&process.argv[1].endsWith('wetcut.mjs')){
    const input=createInterface({input:process.stdin,crlfDelay:Infinity});let movie;
    for await (const line of input){
        const q=JSON.parse(line);
        if(!movie)movie=q.shot==='lab_taps'?laboratory(q):glazing(q);
        process.stdout.write(JSON.stringify(q.shot?movie.meta:movie.read(q.time))+'\n');
    }
}
export {laboratory,glazing};

