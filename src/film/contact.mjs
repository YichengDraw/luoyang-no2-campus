// The blade angle, damped instrument and lamp output use the same interaction
// model as walking mode. Sample shutter margins and note the actual click time.
import fs from 'node:fs';
import zlib from 'node:zlib';
import {SeriesCircuit} from '../client/circuit.js';
const scene=JSON.parse(zlib.gunzipSync(fs.readFileSync((process.env.PROD||'dist')+'/scene.gz')));
const rig=scene.actions.find(a=>a.kind==='circuit');
const s=new SeriesCircuit(rig),frames=[];
let hit,now=-1/24,start=1.322;
for(let frame=0;frame<=109;frame++){
 const t=(frame-1)/24;
 if(now<start&&t>=start){
  now=start;s.toggle();hit=start+s.contact*s.timeToClose;
 }
 s.step(t-now);now=t;
 frames.push([rig.tiltOpen-s.angle,rig.sweep*(2*s.indication/rig.fullScale),s.brightness]);
}
fs.writeFileSync('src/film/contact.json',JSON.stringify({rig,hit,frames}));
console.log('CONTACT',hit,'s, peak',Math.max(...frames.map(x=>x[1]*.3/rig.sweep)),'A, total',frames.length);
