// No browser, Three.js or physics world. Feed metre positions and the same
// 1/90 s simulation clock used by client/physics.js to the real Track class.
import assert from 'node:assert/strict';
import {Track} from '../client/track.js';

const y0=157.805,y1=257.805,radius=lane=>36.5+1.22*(lane-1)+.61;
const {PI,abs,sin,cos}=Math;
const ticks=[1,3,2,10,8,1,13,5];
const close=(x,y,tol=1e-6)=>assert(abs(x-y)<tol,x+' vs '+y+' ±'+tol);
const straight=(lane,y,dy=1,off=0)=>({x:126-radius(lane)-off,y,z:.907,yaw:dy===1?0:PI});
// Independent construction of the painted starts and lane centreline.
// Travel argument d is actual distance run along the centre of the lane,
// including additional distance relative to the measuring line on bends.
function lap(lane,offset=0){
    const measure=36.5+(lane-1)*1.22+(lane===1?.30:.20);
    const r=radius(lane)+offset,angle=2*PI*(measure-36.8)/measure,arc=PI*r;
    const lead=angle*r,lap=168.78+2*arc,total=lap-lead;
    function pos(d){
        let s=(d+lead+lap)%lap;
        if(s<arc)return {x:126-r*cos(s/r),y:y0-r*sin(s/r),z:.91,yaw:s/r-PI};
        s-=arc;
        if(s<84.39)return {x:126+r,y:y0+s,z:.91,yaw:0};
        s-=84.39;
        if(s<arc)return {x:126+r*cos(s/r),y:242.195+r*sin(s/r),z:.91,yaw:s/r};
        return {x:126-r,y:242.195-(s-arc),z:.91,yaw:PI};
    }
    return {lead,total,pos,measure};
}
function make(p,hud=null){
    const messages=[];
    const sim={position:p,time:93.2,yaw:p.yaw,ground:true,spawn:{id:'track'}};
    const t=new Track(sim,hud,msg=>messages.push(msg));t.update();
    const step=(p,n=3)=>{
        sim.position=p;sim.yaw=p.yaw;sim.time+=n/90;
        t.update();
    };
    return {t,sim,step,messages};
}
function move(r,from,end,pose,v=5,stride=ticks){
    let s=from,n=0;
    while(s<end){
        const m=stride[n++%stride.length];
        s+=v*m/90;r.step(pose(s),m);
    }
    return s;
}

// Standard straight, reverse training, equal result at irregular frame rates.
for(const lane of [1,4,8])for(const sign of [-1,1])for(const stride of [[1],[13],ticks]){
    const pose=s=>straight(lane,(sign===1?y0:y1)+sign*s,sign);
    const r=make(pose(-1.237)),t=r.t;
    assert(t.prompt());
    assert(t.use());assert.equal(t.lane,lane);
    assert.equal(t.phase,'armed');assert.equal(t.startTime,null);
    for(let k=0;k<40;k++)r.step(pose(-1.237),9);
    const ts=r.sim.time;
    move(r,-1.237,100.11,pose,5.63,stride);
    assert.equal(t.phase,'finished');
    assert.equal(t.event,sign===1?'training':'sprint');
    close(t.startTime-ts,1.237/5.63);
    close(t.result.time,100/5.63);close(t.result.splits[0],50/5.63);
    close(t.distance,100);assert.equal(t.active,false);
}
console.log('✓ 18 sprint runs, both directions. Sub-frame start, 50 m and finish crossings.');

// Default view faces slightly across lane 4. Simply running straight from the
// real camera should reach the second white line without changing lanes.
{
    const pose=s=>({x:84.704+s*(85.27-84.704)/(214.8-151.21),y:151.21+s,z:.908,yaw:-.0089});
    const r=make(pose(0));assert(r.t.invite.choices);
    assert(r.t.use());move(r,0,107,pose,5.4);
    close(r.t.result.time,100/5.4);assert.equal(r.t.lane,4);
}
// Standard 100 m from the common line: the walk to the start is untimed.
// The separate hurdles line 10 m beyond must not also offer a sprint start.
{
    const r=make(straight(5,y0));
    assert(r.t.use('sprint'));assert.equal(r.t.phase,'approach');
    let n=move(r,0,101,s=>straight(5,y0+s));
    assert.equal(r.t.phase,'armed');assert.equal(r.t.startTime,null);
    move(r,100-n,100,s=>straight(5,y1-s,-1));
    close(r.t.result.time,20);
    assert.equal(make(straight(5,y1+10)).t.use(),false);
}
console.log('✓ Real track camera, approach to official 100 m start, and separate 110 m paint.');

// Run both from the common line and directly from each staggered start.
// Centreline laps correctly cover slightly more ground than measuring-line laps.
for(let lane=1;lane<=8;lane++)for(const direct of [true,false]){
    const path=lap(lane),s0=-(direct?.83:path.lead+.83);
    const r=make(path.pos(s0));
    assert.equal(r.t.invite?.lane,lane);
    assert(r.t.use('lap'));
    const t0=r.sim.time,cur=move(r,s0,path.total-.85,path.pos,5.25);
    assert.equal(r.t.phase,'running');assert(r.t.distance>398&&r.t.distance<400);
    move(r,cur,path.total+.1,path.pos,5.25);
    assert.equal(r.t.phase,'finished');assert.equal(r.t.result.lane,lane);
    close(r.t.startTime-t0,-s0/5.25,.00002);
    close(r.t.result.time,path.total/5.25,.00003);
    assert.equal(r.t.result.splits.length,4);
    assert(r.t.result.splits.every((v,i,a)=>!i||v>a[i-1]));
    close(r.t.distance,400);
}
for(let lane=1;lane<=8;lane++){
    const offset=lane===1?-.31:-.41,path=lap(lane,offset),r=make(path.pos(-.92));
    r.t.use('lap');move(r,-.92,path.total+.08,path.pos,5);
    close(r.t.result.time,(168.78+2*PI*36.8)/5,.00003);
    for(let i=0;i<4;i++)close(r.t.result.splits[i],(i+1)*r.t.elapsed/4,.00003);
}
console.log('✓ 24 full laps. Lanes 1–8, independent stagger/centreline calculation and four splits.');

// Waiting on the exact line does not run the clock. Reversing a little
// really subtracts distance. After 2 m backwards the attempt is void.
{
    const r=make(straight(3,y0));assert(r.t.use('training'));
    for(let k=0;k<240;k++)r.step(straight(3,y0));
    assert.equal(r.t.phase,'armed');
    for(let k=1;k<=40;k++)r.step(straight(3,y0+k*.10));
    close(r.t.distance,4);
    for(let k=1;k<=10;k++)r.step(straight(3,y0+4-k*.10));
    close(r.t.distance,3);
    for(let k=11;k<=21;k++)r.step(straight(3,y0+4-k*.10));
    assert.match(r.t.cause,/逆向/);assert.equal(r.t.result,null);
}
// A short brush of one lane line is recoverable. Cutting to another lane,
// remaining over the line, or cutting through grass can't post a result.
for(const mode of ['brush','switch','straddle','grass']){
    const lane=mode==='grass'?1:4,r=make(straight(lane,y0));
    r.t.use('training');r.step(straight(lane,y0+.12));
    const n=mode==='switch'?11:7;
    for(let k=1;k<=n;k++)r.step(straight(lane,y0+.12,1,k*(mode==='grass'?-.1:.1)));
    if(mode==='straddle')for(let j=0;j<16;j++)r.step(straight(lane,y0+.12,1,.7));
    if(mode==='brush'){
        for(let k=6;k>=0;k--)r.step(straight(lane,y0+.12,1,k*.1));
        assert.equal(r.t.phase,'running');continue;
    }
    assert.equal(r.t.active,false);assert.equal(r.messages.length,1);assert.equal(r.t.result,null);
}
{
    const path=lap(1),r=make(path.pos(-1));r.t.use('lap');
    let d=move(r,-1,45,path.pos,5.5),p=path.pos(d);
    // Cut straight in towards the centre of the first bend.
    for(let i=1;i<=7;i++)r.step({...p,x:p.x+(126-p.x)*i/370,y:p.y+(y0-p.y)*i/370});
    assert.equal(r.t.active,false);assert.match(r.t.cause,/跑出/);
}
console.log('✓ Waiting, brief line contact, backtracking, sustained lane changes and bend shortcuts.');

for(const state of ['flying','riding','holding','seated','spawn','warp','nav','home','clock']){
    const r=make(straight(2,y0));r.t.use('training');
    r.step(straight(2,y0+.12));assert.equal(r.t.phase,'running');
    if(state==='warp')r.step(straight(2,y1));
    else if(state==='nav')r.t.update(true);
    else if(state==='home')r.t.cancel();
    else if(state==='clock')r.step(r.sim.position,90);
    else {r.sim[state]={};r.t.update();}
    assert.equal(r.t.active,false);assert.equal(r.t.result,null);assert.deepEqual(r.t.best,{});
}
{
    const r=make(straight(4,y0));r.sim.selection={kind:'basketball'};
    assert.equal(r.t.use(),false);
    r.sim.selection=null;r.t.update();assert(r.t.prompt());
    r.t.update(true);assert.equal(r.t.prompt(),'');
    r.sim.position={x:0,y:-5,z:.86};r.t.update();assert.equal(r.t.prompt(),'');
}
console.log('✓ Flying, riding, carrying, sitting, warp, navigation, cancel, time gaps and interaction priority.');

// A driver with access only to the HUD arrow: adjust heading every 133 ms,
// wait while facing the wrong direction, otherwise run at 5.62 m/s. The
// tests don't get to read the lane shape or snap the runner to the path.
let furthest=0;
for(let lane=0;lane<=8;lane++)for(const event of ['lap','sprint','training']){
    const r=make(lane?straight(lane,y0):{x:84.704,y:151.21,z:.91,yaw:-.0089});
    assert(r.t.use(event));
    let steps=0;
    while(r.t.active&&steps++<3300){
        const p=r.sim.position,turn=r.t.turn;
        const yaw=p.yaw-(steps%4===0?Math.min(.4,Math.max(-.4,turn)):0);
        const stride=abs(turn)<.55?5.62/30:0;
        r.step({x:p.x-sin(yaw)*stride,y:p.y+cos(yaw)*stride,z:.91,yaw},3);
        if(r.t.phase==='running')furthest=Math.max(furthest,abs(r.t._previous.off));
    }
    assert.equal(r.t.phase,'finished',lane+' '+event+' '+r.t.cause);
}
assert(furthest<.35);
console.log('✓ 27 arrow-only runs from actual view and all lanes. Max centre deviation '+furthest.toFixed(3)+' m.');

// One session retains its own quickest valid result. No timing state or
// personal records are put in localStorage or shared between users.
{
    const pose=s=>straight(2,y0+s);
    const r=make(pose(-1));
    for(const speed of [4,5,3]){
        r.t.cancel();r.sim.position=pose(-1);r.t.update();
        assert(r.t.use('training'));move(r,-1,100.2,pose,speed);
        close(r.t.result.best,speed===4?25:20);
        assert.equal(r.t.result.record,speed!==3);
    }
    r.t.dispose();
    const next=make(pose(0));
    assert.deepEqual(next.t.best,{});
}
console.log('✓ Per-session best excludes slower attempts and resets for a new instance.');
