// The browser and the still render use exactly the same outlets, motion,
// pulse seeds, bead volumes and water-film reconstruction. No GL or network.
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {TapFlow,slices} from '../client/tapflow.js';
import {WetBed} from '../client/tapwater.js';
const request=JSON.parse(readFileSync(0,'utf8'));
const {root,camera='lab_taps',mask='111',time=1.72,after=-1}=request;
const S=JSON.parse(gunzipSync(readFileSync(root+'/scene.gz')));
const view=S.views.find(v=>v.id===camera);
if(!view)throw new Error('Unknown camera '+camera);
const taps=S.actions.filter(a=>a.kind==='tap');
const d=(o,p)=>Math.hypot(...o.map((v,i)=>v-p[i]));
const a=taps.reduce((best,t)=>d(t.p,view.target)<d(best.p,view.target)?t:best);
if(!a.ports||d(a.p,view.target)>2)throw new Error('Expected three valves next to '+camera);
const index=taps.indexOf(a);
const flows=a.ports.map((port,i)=>{
    const f=new TapFlow({...a,spout:port.tip},47+971*index+1079*i);
    if(mask[i]==='1'){
        f.set(true);f.update(Math.max(0,time));
        if(after>=0){f.set(false);f.update(after);}
    }
    return f;
});
const bed=new WetBed(true);
bed.step(flows[0],flows.filter(f=>f.active));
const {cos,sin,min,max,sqrt,cbrt,exp,abs}=Math;
const width=Math.sqrt(bed.height.length);
const cells=[];
for(let i=0;i<bed.height.length;i++){
    const x=bed.x0+(i%width)*bed.dx,y=bed.y0+Math.floor(i/width)*bed.dx;
    const plane=flows[0].sheet.floor(x,y);
    cells.push([bed.height[i],min(.0177,plane),bed.coverage[i],bed.gas[i],bed.light[i]]);
}
const jets=flows.map(f=>{
    const surf=[],beads=[],foam=[];
    for(let i=0;i<=slices;i++){
        const p=f.stream[i],q=f.water[i]+(i?f.water[i-1]-f.water[i]:0)*f.remainder/f.tick;
        const t=f.elapsed-i*f.tick,k=i/slices;
        const x=p.x+k*(.00024*sin(55*t)+.00015*cos(124*t));
        const y=p.y+k*(.00029*sin(72*t)+.00012*cos(98*t));
        const r=p.radius*sqrt(max(0,q))*(1+(.001+k*.00196)*(sin(139*t)*9+cos(194*t)*4));
        surf.push([x,y,p.z,r,t]);
    }
    if(f.pendant>.00001){
        const r=cbrt(f.pendant*.75e-6/Math.PI);
        beads.push([f.x,f.y,f.z-r*.81,r,1.28]);
    }
    for(const p of f.drops){
        const stretch=1+.23*exp(-11*p.age)*sin(116*p.age)+min(.27,.073*abs(p.vz));
        beads.push([p.x,p.y,p.z,p.r,stretch]);
    }
    for(const p of f.sheet.particles){
        if(p.age>.076||p.gas<.32||p.vol<.009)continue;
        const u=p.vol*37+p.vx*2.1+p.vy*.54;
        const r=(.00036+.00087*(u-Math.floor(u)))*sqrt(1-p.age/.076);
        if(r>.00020)foam.push([p.x,p.y,bed.sample(p.x,p.y)+r*.06,r,.75]);
    }
    const error=abs(f.emitted-f.drained-f.inFlight-f.film);
    if(error>1e-7)throw new Error('Unbalanced snapshot '+error);
    return {surf,beads,foam,angle:f.lever*Math.PI*.5,volume:f.film,error};
});
process.stdout.write(JSON.stringify({a,view,jets,bed:{x:bed.x0,y:bed.y0,dx:bed.dx,width,cells}}));
