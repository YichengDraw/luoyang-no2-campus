// esbuild src/tests/netphysics.mjs --bundle --platform=node --format=cjs --outfile=tests/netphysics.cjs
// PROD=... node tests/netphysics.cjs
import fs from 'node:fs';
import zlib from 'node:zlib';
import * as T from 'three';
import {makeCampus,makeMaterialTable} from '../client/geometry.js';
import {bootPhysics,Simulation} from '../client/physics.js';
import exercise from './netscenario.cjs';
async function run(){
    await bootPhysics();
    const root=process.env.PROD||'run13';
    const S=JSON.parse(zlib.gunzipSync(fs.readFileSync(root+'/scene.gz')).toString('utf8'));
    const table=makeMaterialTable(S,[]),material=new T.MeshBasicMaterial();
    const R={effects:new T.Group(),camera:new T.PerspectiveCamera(),setFov(){},
        shaded(g){return new T.Mesh(g,material);},addCampus(){},
        u:{localLamp:{value:Array.from({length:6},()=>new T.Vector4(0,0,0,0))}}};
    R.campus=makeCampus(S,table,{},R);
    const sim=new Simulation(R,S,()=>{});
    const result=exercise({sim,R});
    console.log('Net simulation',JSON.stringify(result));
    if(process.env.RESULT)fs.writeFileSync(process.env.RESULT,JSON.stringify(result,null,2));
}
run().catch(e=>{console.error(e.stack);process.exitCode=1;});
