// Real Rapier + gameplay code, no CampusRenderer or scene file needed.
// node_modules/.bin/esbuild src/tests/ballspin.mjs --bundle --platform=node --format=cjs --outfile=tests/ballspin.cjs
// node tests/ballspin.cjs
import assert from 'node:assert/strict';
import * as T from 'three';
import R from '@dimforge/rapier3d-compat';
import {bootPhysics,Simulation} from '../client/physics.js';
const {PI,cos,sin,abs,min,max}=Math,V=T.Vector3,dt=1/90;
const close=(a,b,e=1e-4)=>assert(abs(a-b)<e,a+' vs '+b+' tolerance '+e);
const short=q=>Math.round(q*10000)/10000;

function setup(kind,yaw=0,pitch=22*PI/180,origin=new V(0,0,1.50)){
    const world=new R.World({x:0,y:0,z:-9.80665});
    world.timestep=dt;world.numSolverIterations=6;world.maxCcdSubsteps=3;
    const right=new V(cos(yaw),sin(yaw),0),ahead=new V(-sin(yaw),cos(yaw),0);
    const forward=ahead.clone().multiplyScalar(cos(pitch));forward.z=sin(pitch);
    const a={kind,origin,p:origin.toArray(),center:origin.clone(),rz:0};
    const sim=Object.assign(Object.create(Simulation.prototype),{
        world,things:[],objects:new Map(),nets:{},time:0,yaw,pitch,forward,velocity:new V(),
        position:new V(0,-.65,.864),eye:new V(0,0,1.615),speed:0,notify(){},
        byType:{[kind]:[a]},power:0,holding:a,charging:false
    });
    sim.prop(a);
    function step(){
        sim.time+=dt;
        sim.beforeStep();world.step();a.center.copy(a.body.translation());
    }
    return {a,sim,world,right,ahead,step};
}

function trial(kind,yaw,input){
    const {a,sim,world,right,ahead,step}=setup(kind,yaw);
    sim.charge(true);sim.power=.78;
    if(input===undefined)sim.charge(false);else sim.charge(false,input);
    assert.equal(sim.holding,null);
    const spin=a.body.angvel(),v=a.body.linvel();
    close(right.dot(v),0);
    close(right.dot(spin),8.94);
    const cap=kind==='football'?31:17;
    close(spin.z,-min(1,max(-1,input||0))*cap);
    const start=a.center.clone();
    for(let i=0;i<220;i++){
        step();
        if(a.center.z>a.radius)continue;
        // Interpolate the crossing of the z = radius plane. There is no floor
        // collider here, so rebound, rolling and friction cannot affect landing.
        const t=(a.before.z-a.radius)/(a.before.z-a.center.z);
        const pos=a.before.clone().lerp(a.center,t).sub(start);
        const data={side:input??0,spin:short(spin.z),time:short((i+t)*dt),
            right:short(right.dot(pos)),forward:short(ahead.dot(pos)),speed:short(Math.hypot(v.x,v.y,v.z))};
        world.free();return data;
    }
    world.free();throw Error('No landing crossing');
}

function assists(){
    const h=setup('basketball',0,.1,new V(.171,.77,1.47));
    h.sim.byType.hoop=[{center:new V(0,6.56,3.05)}];
    h.sim.charge(true);h.sim.power=.87;
    assert(h.sim.bank());close(h.a.body.angvel().z,0);close(h.a.body.angvel().x,8.94);
    let scored=0;
    for(let j=0;j<160;j++){h.step();if(h.sim.scored(h.a))scored++;}
    assert.equal(scored,1);h.world.free();
    const f=setup('football',0,0,new V(0,.825,.11));
    f.sim.holding=null;f.sim.position.set(0,0,.864);
    assert(f.sim.kick());const v=f.a.body.linvel(),w=f.a.body.angvel();
    close(v.x,0);close(v.y,16.31);close(v.z,4.61);close(w.z,0);close(w.x,-18);
    f.world.free();
    return {basketScores:scored,footballForward:short(v.y),footballSpin:short(w.x)};
}

async function main(){
    await bootPhysics();
    const output={};
    for(const kind of ['basketball','football']){
        const reference=trial(kind,0,undefined),rows=[];
        for(const yaw of [0,PI/2,-1.17,PI]){
            const L=trial(kind,yaw,-1),M=trial(kind,yaw,0),R=trial(kind,yaw,1);
            close(M.right,0,.0003);close(M.forward,reference.forward,.0005);
            close(L.right,-R.right,.0005);close(L.forward,R.forward,.0005);
            close(L.time,R.time,.0002);close(L.speed,M.speed);close(R.speed,M.speed);
            assert(L.right<-.075&&R.right>.075,JSON.stringify({kind,yaw,L,R}));
            if(!yaw)rows.push(L,M,R);
        }
        for(const [v,sign] of [[.5,1],[-.5,-1],[1.71,1],[-1.71,-1]]){
            const q=trial(kind,.82,v);
            // Quadratic drag changes speed and time of flight with spin. Check
            // proportionality to 0.4% and keep the exact symmetry tests above.
            const target=rows[2].right*min(1,abs(v))*sign;
            close(q.right,target,max(.002,.004*abs(target)));
        }
        output[kind]=rows;
    }
    output.assists=assists();
    console.log('Manual spin and assisted shots OK',JSON.stringify(output));
}
main().catch(e=>{console.error(e.stack);process.exitCode=1;});
