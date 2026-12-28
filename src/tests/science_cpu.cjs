// Run from any location under Linux or macOS. No window, WebGL or audio required.
const assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs');
const model=path.resolve(__dirname,'../model');
const subprocess=require('node:child_process');
const source=JSON.parse(subprocess.execFileSync(process.env.PYTHON||'python3',['-B','-c',
    'import science_pair as p,json;p.build();print(json.dumps([p.S["actions"],p.S["views"]]))'],{cwd:model,encoding:'utf8'}));
const local=path.resolve(__dirname,'../../research/exterior/atlas-check/package.json');
const load=fs.existsSync(path.join(path.dirname(local),'node_modules/three'))?require('node:module').createRequire(local):require;
const T=load('three');
const js=load('esbuild').buildSync({entryPoints:[path.resolve(__dirname,'../client/science_pair.js')],
    platform:'node',format:'cjs',bundle:true,write:false,external:['three']}).outputFiles[0].text;
const moduleRef={exports:{}};
new Function('require','module','exports',js)(load,moduleRef,moduleRef.exports);
const {SciencePair,RollingGear,MagneticBowl}=moduleRef.exports;
const near=(a,b,tol=1e-8)=>assert.ok(Math.abs(a-b)<=tol,[a,b,'tol',tol]);
function prepare(){
    const sim={renderer:{effects:new T.Group()},byType:{},play(){},eye:new T.Vector3()};
    for(const raw of source[0]){
        const a={...raw,center:new T.Vector3().fromArray(raw.p),obj:new T.Group()};
        (sim.byType[a.kind]??=[]).push(a);
        if(a.kind!=='exhibitPiece')a.exhibit=new SciencePair(sim,a);
    }
    return [sim.byType.hypocycloid[0].exhibit,sim.byType.magnet[0].exhibit];
}
const TAU=2*Math.PI;
let verified=0,maxArc=0,maxBallSpeed=0;
for(const hz of [24,30,60,90,120,144,240]){
    const [g,b]=prepare();
    let distance=0,maxrho=0,at=0,constancy=[],release=-1,stopTime=-1,coast=0;
    assert.equal(g.trace.mesh.visible,false);
    near(g.ball?.x||0,0);
    g.toggle();b.toggle();
    for(let i=1;i<=hz*18;i++){
        const ball=b.ball,gear=g.gear,dr=b.drive;
        const x=ball.x,y=ball.y,end=g.drive.angle;
        g.update(1/hz);b.update(1/hz);
        const dx=ball.x-x,dy=ball.y-y;
        distance+=Math.hypot(dx,dy);
        maxrho=Math.max(maxrho,Math.hypot(ball.x,ball.y));
        maxBallSpeed=Math.max(maxBallSpeed,Math.hypot(ball.vx,ball.vy));
        if(!dr.request&&release<0)release=i/hz;
        if(release>=0)coast+=Math.hypot(dx,dy);
        if(!b.active&&stopTime<0)stopTime=i/hz;
        // The sphere is tangent to the curved surface, not to a plane.
        const k=ball.k,u=ball.contact,z=ball.base+k*u*u,rho=Math.hypot(ball.x,ball.y);
        near(Math.hypot(rho-u,ball.z-z),ball.radius);
        near((rho-u)+2*k*u*(ball.z-z),0);
        near(b.piece.obj.quaternion.length(),1,1e-9);
        assert.ok(rho<=ball.cap+1e-9);
        // No-slip constraint, pen radius, and actual contact with the drawn path.
        near(Math.hypot(gear.cx,gear.cy),gear.arm);
        near(gear.arm*g.drive.velocity+gear.r*gear.ratio*g.drive.velocity,0);
        near(Math.hypot(gear.x-gear.cx,gear.y-gear.cy),gear.r);
        assert.ok(g.drive.angle>=end);
        const marker=new T.Vector3(gear.r,0,g.a.pen).applyQuaternion(g.piece.obj.quaternion).add(g.piece.obj.position);
        let tr=g.trace,j=tr.last*6;
        let edge=new T.Vector3((tr.positions[j]+tr.positions[j+3])*.5,(tr.positions[j+1]+tr.positions[j+4])*.5,0);
        edge.applyQuaternion(tr.mesh.quaternion).add(tr.mesh.position);
        near(edge.distanceTo(marker),0,1e-7);
        assert.ok(tr.geometry.drawRange.count<=tr.samples*6&&tr.last>=0);
        if(i===hz||i===hz*2||i===hz*4)constancy.push([ball.x,ball.y]);
        maxArc=Math.max(maxArc,Math.hypot(gear.x,gear.y));
        verified++;
        if(!b.active&&!g.active)break;
    }
    console.log('integration',hz,'Hz','travel',distance.toFixed(4),'outer radius',maxrho.toFixed(5),
        'released',release.toFixed(3),'rest',stopTime.toFixed(3),'coast',coast.toFixed(3),'wall hits',b.ball.impacts);
    if(!global.ref)global.ref=constancy;
    else assert.deepEqual(constancy,global.ref);
    assert.equal(g.active,false);assert.equal(b.active,false);
    assert.ok(distance>.9&&coast>.005&&stopTime>release);
    near(g.drive.angle,TAU);near(b.drive.angle,2*TAU);
    assert.equal(g.trace.geometry.drawRange.count,g.trace.samples*6);
    assert.equal(g.prompt,'重新描画');
    g.toggle();assert.equal(g.trace.mesh.visible,false);
    for(let j=0;j<hz;j++)g.update(1/hz);
    g.toggle();const t=g.drive.angle;
    for(let j=0;j<hz;j++)g.update(1/hz);
    assert.ok(g.drive.angle>t&&g.drive.angle<TAU&&!g.active);
    g.toggle();
    for(let j=0;j<6*hz;j++)g.update(1/hz);
    near(g.drive.angle,TAU);
    // A nearly tangential knock at the edge must reflect with energy loss.
    const test=new MagneticBowl(b.a);
    test.x=test.cap-.00012;test.y=0;test.vx=.29;test.vy=.067;test.surface();
    test.step(1/240,0,false);assert.equal(test.impacts,1);assert.ok(test.vx<0&&Math.abs(test.vx)<.29);
}
const [g,b]=prepare();
for(const [a,v] of [[g,source[1][0]],[b,source[1][1]]]){
    const E=new T.Vector3(...v.eye),D=new T.Vector3(...v.target).sub(E).normalize();
    const result=[g,b].map(q=>{
        const d=q.a.center.clone().sub(E),range=d.length(),edge=d.clone().cross(D).length();
        return [q.a.kind,edge,.245+.093*range,range];
    });
    console.log('selection',v.id,result.map(([k,x,w,d])=>[k,+x.toFixed(3),+w.toFixed(3),+d.toFixed(3)]));
    for(const [k,x,w,d] of result)assert.equal(x<w&&d<2.35,k===a.a.kind);
}
console.log('Verified',verified,'samples, 7 rates; steel ball vmax',maxBallSpeed.toFixed(5),'trace radius',maxArc.toFixed(6));

