import {readFileSync} from 'node:fs';
const source=readFileSync(new URL('../client/navigation.js',import.meta.url),'utf8');
const moduleURL='data:text/javascript;base64,'+Buffer.from(source+'\nexport {visible,STAIRS};').toString('base64');
const {routeTo,CampusNavigation,NAV_DESTINATIONS:D,visible}=await import(moduleURL);
const sources=Object.keys(D),destinations=Object.keys(D);
let blocked=new Map(),count=0;
const sep=(p,q)=>Math.hypot(p.x-q.x,p.y-q.y,p.z-q.z);
let nCase=0,drift=0,doorCount=0,t0=performance.now(),td=0,maxratio=0,worst='',nSteps=0,fail=[];
for(const src of sources)for(const id of destinations) {
 let n=new CampusNavigation();let t=performance.now();
 const route=n.start(D[src].p,id);td+=performance.now()-t;nCase++;
 if(!route){fail.push([src,id,'no route']);continue;}
 const pts=route.points;
 if(!pts.every(p=>Number.isFinite(p.x+p.y+p.z+p.remaining)))fail.push([src,id,'invalid point']);
 if(Math.abs(route.distance-pts[0].remaining)>.01)fail.push([src,id,'length mismatch']);
 let done=false,aggregate=0,dd=Math.hypot(...D[src].p.map((x,k)=>x-D[id].p[k])),ratio=route.distance/(1+dd);
 if(ratio>maxratio){maxratio=ratio;worst=src+'->'+id;}
 for(let i=1;i<pts.length&&!done;i++) {
    const a=pts[i-1],b=pts[i],nParts=Math.max(1,Math.ceil(sep(a,b)/.25));
    if(b.door)doorCount++;
    const fmt=p=>[+p.x.toFixed(3),+p.y.toFixed(3),p.floor];
    if(!a.step&&a.floor===b.floor&&!visible(a,b)) {
       const coords=JSON.stringify([fmt(a),fmt(b)]);
       count++;
       if(!blocked.has(coords))blocked.set(coords,[src,id]);
    }
    for(let k=0;k<=nParts&&!done;k++){
        const p={x:a.x+(b.x-a.x)*k/nParts,y:a.y+(b.y-a.y)*k/nParts,z:a.z+(b.z-a.z)*k/nParts};
        let yaw=Math.atan2(a.x-b.x,b.y-a.y);
        const frame=n.update(p,yaw);nSteps++;
        if(!frame||!Number.isFinite(frame.distance+frame.turn+frame.toTurn)){fail.push([src,id,i,k,'frame']);break}
        if(frame.done)done=true;
        if(!done&&route!==n.route)aggregate++;
    }
 }
 if(!done||n.active||n.update(pts.at(-1),0)!==null)fail.push([src,id,'not done']);
 if(aggregate)drift++;
}
console.log({nCase,drift,doorCount,wallMs:Math.round(performance.now()-t0),routeMs:td.toFixed(),avgMs:(td/nCase).toFixed(3),maxratio,worst,nSteps,fail:fail.length});console.log(fail.slice(0,6));
console.log('uncleared links',count,'distinct',blocked.size,[...blocked.entries()].slice(0,10));
if(fail.length||blocked.size||drift)process.exitCode=1;
// Travel state transitions and orientation are independent of WebGL.
const asserts=[];
function expect(value,key) { if(!value)asserts.push(key); }
const guide=new CampusNavigation();
const east=[0,120,0];
guide.start(east,'gym');
let a=guide.update(east,0),b=guide.update(east,Math.PI/2);
expect(Math.abs(Math.atan2(Math.sin(b.turn-a.turn),Math.cos(b.turn-a.turn))-Math.PI/2)<1e-7,'clockwise');
let direct=guide.update(east,-a.turn);
expect(Math.abs(direct.turn)<1e-7,'aligned bearing');
for(const mode of ['flying','teleporting']) {
 guide.start(D.arrival.p,'dorm_room');
 expect(guide.update(D.arrival.p,0,{[mode]:true})===null&&!guide.active,mode);
}
guide.start(D.axis.p,'gym');
let old=guide.route;
let reroute=guide.update({x:12,y:21,z:0},0);
expect(reroute&&guide.route!==old&&reroute.id==='gym','drift');
expect(guide.update(D.football.p,0)===null&&!guide.active,'warp');
expect(!guide.start([0,0,0],'roofs'),'flight view');
guide.start([-68.23,201.64,.18],'dorm_room');
expect(!guide.update([-68.23,201.78,.18],0)?.done,'corridor is outside the dorm');
expect(guide.update([-68.22,202.45,.18],0)?.done,'arrival inside the dorm');
let ramps=0;
for(const [low,high,knots] of (await import(moduleURL)).STAIRS) {
 for(let j=1;j<knots.length;j++) {
    const p=knots[j-1],q=knots[j];
    if(Math.abs(p[2]-q[2])<1) continue;
    for(const t of [.2,.5,.8]) {
        const f=p.map((v,k)=>v+(q[k]-v)*t);
        for(const id of ['arrival','class_south']) {
            const path=routeTo(f,id);
            const up=D[id].floor>=high;
            const z=path?.points[1].z;
            ++ramps;
            expect(path&&path.points[0].step&&(up?z>f[2]:z<f[2]),'stair '+f.join(','));
        }
    }
 }
}
console.log('mid-flight directions',ramps,'state errors',asserts.length,asserts.slice(0,3));
for(const [position,exit,x] of [
    [[.57,223.659,5.703],'lecture',-3.0115],
    [[-4.7755,255.906,5.74],'lecture_one',-4.7755],
    [[-4.272,239.302,4.698],'lectern',-6.25]
]) {
    const q=routeTo(position,exit);
    expect(q?.points[0].step&&Math.abs(q.points[1].x-x)<.01&&q.points.some(p=>p.door),'lecture aisle '+exit);
}
if(asserts.length)console.log(asserts.slice(0,4));
if(asserts.length)process.exitCode=1;

