// Blender stills use the same SI weather, liquid budget and 60 Hz solver as
// the walk. Input and output are local JSON over stdin/stdout, with no WebGL.
import {readFileSync,existsSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {AirField,WINDS} from '../client/airfield.mjs';
import {PaneField,catchRatio,paneBudget} from '../client/pane_field.mjs';
const {panels,rain,air:override,frames,grade,bearing}=JSON.parse(readFileSync(0,'utf8'));
const weather='web/assets/air.gz';
const wind=new AirField(!override&&existsSync(weather)?gunzipSync(readFileSync(weather)):null);
wind.set(bearing);
const out={set(...v){return v;}};
function simulate({width,height,seed,n,u,down,sky,center:o,slopes}){
    const air=override||wind.sample(out,o[0]+n[0]*1.48,o[1]+n[1]*1.48,o[2]+.32,frames/60,
        WINDS[Math.min(17,Math.max(0,grade))],.29);
    const w=width*1e3,h=height*1e3,side=u[0]*air[0]+u[1]*air[1];
    const inward=-n[0]*air[0]-n[1]*air[1];
    const drift=.80*Math.max(0,inward)/Math.max(1.2,5.1-.45*(air[2]||0));
    const spread=(.105+.012*Math.min(7,Math.abs(side)))/(1+.60*Math.max(0,-inward));
    const open=slopes.reduce((v,k)=>v+Math.exp(-.5*(Math.max(0,k-drift)/spread)**2),0)/3;
    const flux=rain*sky*open*catchRatio(inward,side,air[2]||0,n[2]);
    if(flux<.0001)return {caps:[],films:[],flux};
    const field=new PaneField(w,h,seed,Math.min(paneBudget(3),Math.max(300,Math.ceil(2505*width*height))));
    field.prime(flux,8.6);
    for(let frame=0;frame<frames;frame++)field.advance(1/60,flux,side,1,-down[2]);
    const caps=[],films=[];
    for(const q of field.drops){
        const v=Math.hypot(q.ux,q.vy),elongation=1+Math.min(.78,v*.00154),r=q.r/Math.sqrt(elongation);
        const dx=v>1.4?q.ux/v:0,dy=v>1.4?q.vy/v:1;
        if(Math.min(q.x,w-q.x,q.y,h-q.y)<r*elongation)continue;
        // Elliptic squeezing preserves base area. Keep the contact-angle cap height.
        caps.push([q.x,q.y,r,r*elongation,.50952545*q.r,dx,dy]);
    }
    for(const f of field.films){
        const dx=f.x1-f.x0,dy=f.y1-f.y0,L=Math.hypot(dx,dy);
        const f0=Math.min(1,f.v/(.0064*f.area));
        if(f0<.16||L<.12)continue;
        const rx=f.w*(.73+.27*f0),ry=.5*L+rx*.23;
        // For theta=54°, V/pi*a*b*h=(3+tan(theta/2)^2)/6.
        const z=f.v/(Math.PI*rx*ry*.54327);
        films.push([.5*(f.x0+f.x1),.5*(f.y0+f.y1),rx,ry,z,dx/L,dy/L]);
    }
    return {caps,films,flux,stats:field.stats()};
}
process.stdout.write(JSON.stringify(panels.map(simulate)));

