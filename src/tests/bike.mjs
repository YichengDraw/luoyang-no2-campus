// node src/tests/bike.mjs — pure numerical tests, no DOM or WebGL.
import assert from 'node:assert/strict';
import {stepBike,tire,bikeSpec,bikeContacts,rideBike} from '../client/bike.mjs';
const {abs,min,max,hypot,atan}=Math;
const {mass,gravity:g,frontShare:f,fast,cruise,reverse}=bikeSpec;
const dt=1/90,eps=1e-8;
const near=(a,b,tol=eps)=>assert.ok(abs(a-b)<=tol,a+' != '+b);
const initial=(speed=0)=>({speed,steer:0,lean:0});
const paved=tire(),rain=tire('stone',1),grass=tire('grass'),soggy=tire('grass',1);
let steps=0;

function advance(s,tx,ty,shift,brake,h=dt,front=paved,rear=front,onGround=true){
    const q=stepBike(s,tx,ty,shift,brake,h,front,rear,onGround);
    steps++;
    assert.ok(q.speed>=-reverse-eps&&q.speed<=fast+eps);
    assert.ok(abs(q.steer)<=.54+eps&&abs(q.lean)<.68);
    assert.ok(q.k>0&&q.k<=1&&q.frontLoad>0&&q.rearLoad>0);
    near(q.frontLoad+q.rearLoad,g);
    near(q.frontAx+q.rearAx,q.actual);
    near(q.speed,s.speed+(q.actual-q.drag)*h);
    near(q.side,q.speed*q.yawRate);
    near(q.bank,atan(q.side/g));
    assert.ok(hypot(q.frontAx/front.x,f*q.side/front.y)<=q.frontLoad+eps);
    assert.ok(hypot(q.rearAx/rear.x,(1-f)*q.side/rear.y)<=q.rearLoad+eps);
    assert.ok(q.rolling*s.speed>=0&&q.drag*s.speed>=0);
    const power=ty<0?bikeSpec.reversePower:shift?bikeSpec.sprintPower:bikeSpec.normalPower;
    assert.ok(q.power<=power*abs(ty)+eps);
    if(brake)assert.ok(s.speed*q.speed>=0&&abs(q.speed)<=abs(s.speed)+eps);
    if(!onGround){near(q.actual,0);near(q.yawRate,0);}
    return q;
}

// All distances use identical 8.53 m/s initial speed. The controller moves
// by the end speed. Also integrate trapezoids for the tick-rate comparison.
function stop(t,tx=0,hz=90){
    const h=1/hz;
    let q=initial(fast),run=0,dist=0,ticks=0;
    // Pre-set the steering input to the high-speed command for a full turn.
    q.steer=-tx*.245;
    while(q.speed>0){
        const old=q.speed;
        q=advance(q,tx,0,false,true,h,t);
        run+=q.speed*h;
        dist+=(old+q.speed)*.5*h;
        assert.ok(++ticks<8*hz);
    }
    return {run,dist,time:ticks*h};
}
const rows=[paved,rain,grass,soggy,tire('rubber',1)].map(t=>{
    const straight=stop(t),turn=stop(t,1);
    assert.ok(turn.run>straight.run);
    for(const hz of [15,30,60,120,144]){
        near(stop(t,0,hz).dist,straight.dist,.02);
        near(stop(t,1,hz).dist,turn.dist,.089);
    }
    let q=initial();
    for(let i=0;i<112;i++)q=advance(q,0,1,true,false,dt,t);
    const launch=q.speed;
    assert.ok(launch>2.3); // src/tests/splash.cjs needs this within 1.25 s
    q=initial(fast);
    for(let i=0;i<180;i++)q=advance(q,1,1,true,false,dt,t);
    assert.ok(q.lean<0&&q.yawRate<0&&abs(q.steer)<.245);
    near(q.lean,q.bank,.002);
    return {surface:t.surface,wet:t.wet,launch,stop:straight.run,seconds:straight.time,
        turn:turn.run,radius:abs(q.speed/q.yawRate),bank:abs(q.lean*180/Math.PI)};
});
const [dry,wet,lawn,mud]=rows;
assert.ok(dry.stop<wet.stop&&dry.stop<lawn.stop&&mud.stop>max(wet.stop,lawn.stop));
assert.ok(wet.radius>dry.radius&&lawn.radius>dry.radius&&mud.radius>max(lawn.radius,wet.radius));
assert.ok(wet.bank<dry.bank&&mud.bank<wet.bank);

let q=initial();
for(let i=0;i<900;i++)q=advance(q,0,1,false,false);
near(q.speed,cruise);
for(let i=0;i<900;i++)q=advance(q,0,1,true,false);
near(q.speed,fast);
q=advance(q,0,1,false,false);
assert.ok(q.speed<fast&&q.speed>fast-.04);
for(let i=0;i<180;i++)q=advance(q,0,1,false,false);
near(q.speed,cruise);
for(let i=0;i<450;i++)q=advance(q,0,-1,false,false);
near(q.speed,-reverse);
q=advance(q,1,-1,false,false);
assert.ok(q.yawRate>0&&q.bank<0);
for(let i=0;i<180;i++)q=advance(q,0,-1,true,true);
near(q.speed,0);
const moving=initial(5),coast=t=>advance(moving,0,0,false,false,dt,t);
assert.ok(coast(grass).speed<coast(paved).speed);
assert.ok(advance(moving,0,1,true,false).power>720);
assert.ok(advance(moving,0,1,true,false).actual*mass*5<bikeSpec.sprintPower);
const reverseRamp=advance(initial(-.01),0,1,true,false);
near(reverseRamp.speed,0);

// Split surface across the wheelbase, weather change with no displacement,
// indoor dry areas and the heading convention used by Simulation.ride.
let calls=0,samples=0,covered=false;
const sim={position:{x:4,y:6,z:.864},riding:{rideSpeed:0,steer:0,angle:0},
    renderer:{mode:'day'},surface:'stone',keys:{},ground:true,lean:0,yaw:.237,
    splash:{ground:{at(x,y){samples++;return {grass:y>6.2,z:0,wet:y<5.8?'ath_track':null};}},
        waterAt(x,y,z){near(z,0);calls++;if(!covered)return {wet:.72};}}};
const dryPatch=bikeContacts(sim);
assert.equal(sim.riding.grip,dryPatch);
assert.equal(dryPatch.front.surface,'grass');assert.equal(dryPatch.rear.surface,'rubber');
assert.equal(bikeContacts(sim),dryPatch);assert.equal(samples,2);assert.equal(calls,0);
sim.renderer.mode='rain';
const split=bikeContacts(sim);
near(split.front.wet,1);near(split.rear.wet,.72);assert.equal(calls,1);
sim.position.x+=.14;covered=true;
near(bikeContacts(sim).rear.wet,0);
sim.riding.angle=Math.PI/2;
assert.equal(bikeContacts(sim).front.surface,'stone');
sim.riding.angle=0;sim.position.y=1;sim.renderer.mode='day';
sim.riding.grip=null;sim.riding.steerRequest=sim.riding.steer=0;
for(let i=0;i<90;i++){
    const a=sim.riding;a.rideSpeed=rideBike(sim,1,1,true,dt);
    near(sim.yaw-a.angle,.237);
}
assert.ok(sim.riding.rideSpeed>2.3&&sim.riding.angle<0&&sim.lean<0);
assert.ok(sim.riding.grip&&sim.riding.steerRequest<0);
sim.keys.Space=true;
for(let i=0;i<120;i++)sim.riding.rideSpeed=rideBike(sim,0,1,true,dt);
near(sim.riding.rideSpeed,0);

// Fixed-seed broad test across split grip, coasting, reversals and air time.
let seed=91882137;
const random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
const randomTire=()=>tire(['stone','grass','rubber','wood','steel'][Math.floor(random()*5)],random());
for(let i=0;i<50000;i++){
    const s={speed:random()*(fast+reverse)-reverse,steer:(random()-.5)*1.08,lean:(random()-.5)*1.24};
    advance(s,random()*2-1,random()*2-1,random()<.5,random()<.25,
        1/[15,30,60,90,120,144][i%6],randomTire(),randomTire(),random()>.05);
}
console.log('PASS bike · '+steps+' steps · launch / stop / radius in SI, bank in degrees');
console.table(rows.map(r=>Object.fromEntries(Object.entries(r).map(([k,v])=>[k,typeof v==='number'?+v.toFixed(3):v]))));
