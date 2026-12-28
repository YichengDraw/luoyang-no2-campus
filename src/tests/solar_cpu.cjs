// CPU-only; checks the optical, electrical, mechanical and positioning model.
const assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs');
const model=path.resolve(__dirname,'../model');
const source=JSON.parse(require('node:child_process').execFileSync(process.env.PYTHON||'python3',['-B','-c',
    'import satellite_table as p,json\np._palette()\nwith p.at(63.04,49.32,1.54):p._solar(True)\np.add_view()\nprint(json.dumps([p.S["actions"],p.S["views"][0]]))'],
    {cwd:model,encoding:'utf8'}));
const local=path.resolve(__dirname,'../../research/exterior/atlas-check/package.json');
const load=fs.existsSync(path.join(path.dirname(local),'node_modules/three'))?require('node:module').createRequire(local):require;
const T=load('three');
const js=load('esbuild').buildSync({entryPoints:[path.resolve(__dirname,'../client/solar.js')],
    platform:'node',format:'cjs',bundle:true,write:false,external:['three']}).outputFiles[0].text;
const moduleRef={exports:{}};
new Function('require','module','exports',js)(load,moduleRef,moduleRef.exports);
const {SolarTrainer,SolarMotor}=moduleRef.exports;
const near=(a,b,tol=1e-8)=>assert.ok(Math.abs(a-b)<=tol,[a,b,'tol',tol]);
function prepare(aspect){
    const [actions,view]=source;
    const eye=new T.Vector3(...view.eye),D=new T.Vector3(...view.target).sub(eye).normalize();
    const vfov=360/Math.PI*Math.atan(Math.tan(view.fov*Math.PI/360)/Math.max(aspect,1.21));
    const camera=new T.PerspectiveCamera(vfov,aspect,.021,900);
    camera.position.copy(eye);camera.up.set(0,0,1);camera.lookAt(...view.target);camera.updateMatrixWorld();
    const sim={renderer:{effects:new T.Group()},camera,byType:{},eye,forward:D};
    for(const raw of actions){
        const a={...raw,origin:new T.Vector3().fromArray(raw.p),obj:new T.Group()};
        a.center=a.origin.clone();a.obj.position.copy(a.origin);a.obj.rotation.z=a.rz;
        (sim.byType[a.kind]??=[]).push(a);
        if(a.kind==='solar')sim.solar=new SolarTrainer(sim,a);
    }
    return sim;
}
let samples=0;
const z=new T.Vector3(0,0,1);
for(const aspect of [1440/890,390/844,915/477]){
    const results=[];
    for(const hz of [24,30,60,90,120,144,240]){
        const s=prepare(aspect),tr=s.solar,a=tr.a,m=tr.state,dt=1/hz;
        const aim=s.forward.clone(),rel=a.center.clone().sub(s.eye),distance=rel.length(),edge=rel.clone().cross(aim).length();
        assert.ok(distance<2.46&&edge<.318+.093*distance);
        const advance=(time,expectation)=>{
            for(let i=0;i<Math.round(time*hz);i++){
                const w=m.omega;
                tr.update(dt);
                assert.ok(m.omega>=0&&Number.isFinite(m.angle));
                assert.ok(m.current>=0&&m.current<=m.light*.049+1e-8);
                // At the start of each mechanical integration step the terminal
                // electrical power is split into copper loss and shaft power.
                near(m.current*m.volts,m.current**2*m.resistance+m.current*m.flux*w,1e-11);
                if(expectation==='coast')assert.ok(m.omega<=w&&m.current===0&&m.light===0);
                near(a.obj.quaternion.length(),1);samples++;
            }
        };
        assert.equal(tr.prompt,'拿起手电');
        tr.toggle();advance(3);
        assert.equal(tr.prompt,'放回手电');assert.equal(tr.travel,1);
        assert.ok(tr.spot.visible&&tr.indicator.visible&&m.light>.12&&m.current>.002&&m.rpm>90&&m.rpm<640);
        const lens=tr.lens.clone().project(s.camera);
        const panel=tr.panel.clone().project(s.camera),fan=tr.blade.obj.position.clone().project(s.camera);
        for(const pos of [lens,panel,fan])assert.ok(Math.max(Math.abs(pos.x),Math.abs(pos.y))<1.0,JSON.stringify(pos));
        const w=m.omega,full=m.light;
        const response=yaw=>{s.forward.copy(aim).applyAxisAngle(z,yaw);tr.update(dt);return m.light;};
        const spill=response(.105);
        assert.ok(spill>0&&spill<full*.68,[spill,full]);
        assert.equal(response(.67),0);
        advance(.34,'coast');
        const coast=m.omega;
        assert.ok(coast>0&&coast<w);
        advance(6.4,'coast');assert.equal(m.omega,0);
        near(response(0),full);
        advance(.84);
        tr.toggle();advance(.31,'coast');
        assert.equal(tr.travel,0);assert.ok(!tr.spot.visible);
        near(a.obj.position.distanceTo(a.origin),0);
        near(Math.abs(a.obj.quaternion.dot(tr.restQ)),1);
        tr.toggle();advance(.62);s.eye.y-=3.0;advance(.44,'coast');
        assert.equal(tr.held,false);assert.equal(tr.travel,0);
        s.eye.y+=3.0;tr.toggle();advance(.6);tr.restore();
        assert.ok(!tr.held&&!tr.spot.visible);
        near(a.obj.position.distanceTo(a.origin),0);assert.equal(m.current,0);
        results.push(w);
        if(hz===90)console.log('aspect',aspect.toFixed(4),'select miss',edge.toFixed(3),'lens NDC',lens.toArray().slice(0,2).map(q=>q.toFixed(3)),
            'irradiance centre',full.toFixed(4),'offset',spill.toFixed(4),'rpm',Math.round(w*30/Math.PI),'after coast',Math.round(coast*30/Math.PI));
    }
    assert.ok(Math.max(...results)-Math.min(...results)<.42);
}
const motor=new SolarMotor();
for(let j=0;j<800;j++)motor.step(1/90,0);
assert.equal(motor.omega,0);
console.log('PASS',samples,'optical, electrical, kinematic samples; 7 rates × 3 camera aspects');
