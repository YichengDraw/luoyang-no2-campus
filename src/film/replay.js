/** Capture one interactive assisted shot using the actual 90 Hz physics world. */
import * as T from 'three';
import fs from 'node:fs';
import zlib from 'node:zlib';
import {makeCampus,makeMaterialTable} from '../client/geometry.js';
import {bootPhysics,Simulation} from '../client/physics.js';
(async()=>{
 await bootPhysics();
 const S=JSON.parse(zlib.gunzipSync(fs.readFileSync(process.env.PROD+'/scene.gz')));
 const table=makeMaterialTable(S,[]),dummy=new T.MeshBasicMaterial();
 const r={camera:new T.PerspectiveCamera(),setFov(){},shaded(g){return new T.Mesh(g,dummy)},addCampus(){},u:{localLamp:{value:Array.from({length:6},()=>new T.Vector4(0,0,0,0))}}};
 r.campus=makeCampus(S,table,{},r);
 const sim=new Simulation(r,S,()=>{}),fps=90;
 function wait(t){for(let i=0;i<Math.round(t*fps);i++)sim.frame(1/fps)}
 sim.warp('hoops'); wait(.45);
 const a=sim.selection;
 if(!a||a.kind!=='basketball')throw new Error('Could not find the ball.');
 sim.use();wait(.7);
 const hoop=sim.actionAt('hoop').center.clone();
 if(!sim.sport())throw new Error('Could not launch the ball.');
 let wave=null,peak=0,hits=[],frames=[],lastv=0;
 for(let i=0;i<4.2*fps;i++){
    let p=a.body.translation(),q=a.body.rotation(),v=a.body.linvel();
    frames.push([p.x,p.y,p.z,q.w,q.x,q.y,q.z].map(x=>Number(x.toFixed(7))));
    peak=Math.max(peak,p.z);
    if(!wave&&sim.netWave?.type===2)wave=i/fps;
    if(v.z>0&&lastv<-1.3)hits.push([i/fps,Math.round(-lastv*100)/100]);
    lastv=v.z;sim.frame(1/fps);
 }
 if(!wave||sim.score.basketball!==1)throw new Error('Missed rim.');
 fs.writeFileSync(process.env.REPLAY||'src/film/basket.json',JSON.stringify({fps,hoop:hoop.toArray(),wave,peak,hits,frames}));
 console.log({fps,wave,peak,hits,start:frames[0].slice(0,3),end:frames.at(-1).slice(0,3)});
})();
