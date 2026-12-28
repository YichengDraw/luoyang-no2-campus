import * as T from 'three';
import fs from 'node:fs';
import zlib from 'node:zlib';
import {makeCampus,makeMaterialTable} from '../client/geometry.js';
import {bootPhysics,Simulation} from '../client/physics.js';
const env=process.env,root=env.PROD||'run13';
const V=T.Vector3,r3=v=>v.toArray().map(q=>Math.round(q*1000)/1000);
const out={};
async function test(){
 await bootPhysics();
 const S=JSON.parse(zlib.gunzipSync(fs.readFileSync(root+'/scene.gz')).toString('utf8'));
 const table=makeMaterialTable(S,[]);
 const dummy=new T.MeshBasicMaterial();
 const r={effects:new T.Group(),camera:new T.PerspectiveCamera(),setFov(){},shaded(g){return new T.Mesh(g,dummy)},addCampus(){},u:{localLamp:{value:Array.from({length:6},()=>new T.Vector4(0,0,0,0))}}};
 r.campus=makeCampus(S,table,{},r);
 const writes=[],sim=new Simulation(r,S,t=>{if(writes.at(-1)!==t)writes.push(t)});
 const advance=(sec,keys={})=>{sim.keys=keys;for(let i=0;i<Math.round(sec*60);i++)sim.frame(1/60);sim.keys={}};
 const turnTo=p=>{
    let dir=p.clone().sub(sim.eye);
    sim.yaw=Math.atan2(-dir.x,dir.y);sim.pitch=Math.atan2(dir.z,Math.hypot(dir.x,dir.y));sim.frame(1/60)
 };
 const stat=()=>({eye:r3(sim.eye),fly:sim.flying,ground:sim.ground,select:sim.selection?.kind,prompt:sim.prompt()});
 sim.warp('arrival');let begin=performance.now();
 advance(1.2);
 console.log('physics ms/sec',Math.round((performance.now()-begin)/1.2),'spawn',r3(sim.eye));
 if(env.ACTIONS)require('./activities.cjs')({sim,turnTo,advance,stat,S,out});
 if(!env.FAST){out.starts=[];
 for(let v of S.views){
    sim.warp(v);advance(.226);
    let q={id:v.id,...stat(),mode:v.mode,delta:sim.eye.distanceTo(new V().fromArray(v.eye))};
    out.starts.push(q);
    if(v.mode!== (q.fly?'fly':'walk')||q.delta>.3||(v.mode==='walk'&&!q.ground))console.log('START',v.id,q.fly,q.ground,q.eye,q.delta.toFixed(2));
 }
 for(let key of ['arrival','bridge','class_front','class_desk','class_notes','class_teacher','teach_steps','globe','cradle','bike','hoops','dorm_wash','track']){
    sim.warp(key);advance(.3);console.log(key, JSON.stringify(stat()));
 }
 sim.warp('arrival');sim.yaw=0;advance(6,{KeyW:true});advance(.45);
 out.entry={...stat(),gates:sim.gates.map(a=>a.t)};console.log('entry',out.entry.eye,out.entry.gates);
 sim.warp('bridge');sim.yaw=-Math.PI*.5;advance(10.81,{KeyW:true});advance(.31);
 out.bridge=stat();console.log('bridge',out.bridge.eye);
 sim.warp('hoops');advance(.26);let ball=sim.actionAt('basketball');
 turnTo(ball.center);sim.use();advance(.48);
 let held=sim.holding?.kind;sim.pitch=.74;advance(.45);let launch=r3(ball.center);
 sim.charge(true);advance(.42);sim.charge(false);
 let apex=-1;for(let i=0;i<120;i++){sim.frame(1/60);apex=Math.max(ball.center.z,apex);}
 out.ball={held,launch,apex,land:r3(ball.center)};console.log('throw',out.ball);
 sim.warp('cradle');advance(.22);let row=sim.byType.pendulum;turnTo(row[0].center);sim.use();let lift=row[0].phi,max=0;
 for(let i=0;i<124;i++){sim.frame(1/60);max=Math.max(-row.at(-1).phi,max);}
 out.cradle={lift,max};console.log('cradle',out.cradle);
 sim.warp('globe');advance(.21);sim.use();advance(.5);out.globe=sim.byType.globe[0].phi;
 sim.warp('bike');advance(.16);sim.use();advance(2.5,{KeyW:true});let was=!!sim.riding;let at=stat();sim.use();advance(.22);out.bike={was,at,end:stat(),still:!!sim.riding};
 console.log('bike',out.bike);
 sim.warp('class_notes');advance(.19);let book=sim.actionAt('book');turnTo(book.center);sim.use();advance(.4);out.book={...stat(),holding:sim.holding?.kind,target:r3(book.center)};
 console.log('book',out.book);
 const stale=sim.things.filter(a=>a.center.distanceTo(a.origin)>.15&&a!==ball&&a!==book);
 out.displaced=stale.map(a=>[a.kind,a.p,r3(a.center)]);
 console.log('displaced',out.displaced.length,out.displaced.slice(0,2));
 out.writes=writes;
 console.log('notices',writes.slice(-12));
 }if(env.STEPS)require('./steps.cjs')({sim,advance,out});
 if(env.WALK)await require('./walk.cjs')({sim,turnTo,advance,stat,S,out});
 if(env.EXTRA)await require('./routes.cjs')({sim,turnTo,advance,stat,S,out});
 fs.writeFileSync(env.RESULT||'tests/physics.json',JSON.stringify(out,null,1));
}
test().catch(e=>{console.error(e.stack);process.exitCode=1});
