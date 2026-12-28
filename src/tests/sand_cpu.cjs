// CPU only. Run from this directory or the integrated source tests.
const assert=require('node:assert/strict'),fs=require('fs'),path=require('path');
const staged=fs.existsSync(path.join(__dirname,'scene_test.json'));
const source=staged?require('./scene_test.json'):JSON.parse(require('child_process').execFileSync(process.env.PYTHON||'python3',['-B','-c',
    "from geom import *\nimport resource,wellbeing as w\nresource.materials();w._materials();w._tray_models()\nwith at(-8.206,298.758,4.39):w._landscape()\nw.add_views();print(json.dumps([S['actions'],S['views'][0]]))"],
    {cwd:path.resolve(__dirname,'../model'),encoding:'utf8'}));
const local=path.resolve(__dirname,staged?'../../exterior/atlas-check/package.json':'../../research/exterior/atlas-check/package.json');
const load=fs.existsSync(path.join(path.dirname(local),'node_modules/three'))?require('node:module').createRequire(local):require;
const T=load('three'),V=T.Vector3;
const fn=path.join(__dirname,staged?'sandplay.js':'../client/sandplay.js');
const code=load('esbuild').buildSync({entryPoints:[fn],platform:'node',format:'cjs',write:false,bundle:true,external:['three']}).outputFiles[0].text;
const out={exports:{}};
new Function('require','module','exports',code)(load,out,out.exports);
const {SandPlay}=out.exports;
const [actions,v]=source;
const sim={byType:{},eye:new V(...v.eye),forward:new V(...v.target).sub(new V(...v.eye)).normalize()};
for(const a of actions){
    a.obj=new T.Group();a.origin=new V(...a.p);a.obj.position.copy(a.origin);
    if(a.kind==='sandbed'){
        const g=new T.BufferGeometry();g.setAttribute('attr',new T.BufferAttribute(new Float32Array([2,0]),2));a.obj.add(new T.Mesh(g));
    }
    (sim.byType[a.kind]??=[]).push(a);
}
const R={camera:new T.PerspectiveCamera(65,1,.054,4280),setFov(h){
    this.camera.fov=360/Math.PI*Math.atan(Math.tan(Math.PI*h/360)/Math.max(this.camera.aspect,1.21));
    this.camera.updateProjectionMatrix();this.fov=h;
}};
const t=new SandPlay(R,sim,{wake(){}});
assert.equal(t.prompt(),'摆沙盘');
t.init();
const f=t.state,initial=()=>f.items.map(o=>[o.x,o.y,o.z,o.a]);
const original=initial();
assert.equal(f.items.length,26);assert(f.items.every(p=>!f.overlaps(p)));
for(const [w,h] of [[1440,864],[3840,2160],[390,844],[320,520],[915,477],[844,390],[341,750]]){
    global.innerWidth=w;global.innerHeight=h;R.camera.aspect=w/h;t.camera();
    for(const x of [-.36,.36])for(const y of [-.285,.285]){
        const [u,v]=t.screen(x,y,.75);assert(u>2&&u<w-2&&v>10&&v<h-10);
        const p=t.point(...t.screen(x,y,.725));assert(Math.hypot(x-p[0],y-p[1])<1e-7);
    }
    for(const p of f.items)assert.equal(t.pick(...t.screen(p.x,p.y,p.z+p.h*.36),true),p);
}
console.log('Projection and pick',f.items.length,'objects across 7 aspect ratios.');
let count=0,g=217;
function rand(){g=(g*1664525+1013904223)>>>0;return g/4294967296;}
for(const rate of [24,30,60,90,120,144]){
    for(let trial=0;trial<200;trial++){
        const p=f.items[(rand()*f.items.length)|0];f.lift(p);
        for(let j=0;j<12;j++){
            f.place(p,rand()-.5,(rand()-.5)*.76,Math.PI*rand()*2);
            assert(!f.overlaps(p),'Overlap at '+p.index);
            assert(Math.abs(p.x)+p.ex<.341&&Math.abs(p.y)+p.ey<.266);
            count++;
        }
        f.end();
        for(let j=0;j<rate&&f.falling;j++){
            f.step(1/rate);assert(p.z>=p.floor&&Number.isFinite(p.z));
        }
        assert.equal(p.z,p.floor);assert(!f.falling);
    }
}
f.reset();assert.deepEqual(initial(),original);
console.log(count,'placement and edge checks,',1200,'drops at six frame rates.');
f.startStroke();f.stroke(-.319,-.230);f.stroke(-.316,-.014);f.end();
const metrics=()=>Array.from(f.h,(z,i)=>1000*(z-f.base[i]));
const d=metrics();console.log('Ridge, trench mm',Math.max(...d),Math.min(...d));
assert(Math.max(...d)>.7&&Math.min(...d)<-4.3);
t.refresh();assert(t.high.attributes.normal.array.every(Number.isFinite));
const marked=f.h.slice();
f.startStroke();f.stroke(-.319,-.230,true);f.stroke(-.316,-.014,true);f.end();
assert(Math.min(...metrics())>-.1);
f.undo();assert.deepEqual(f.h,marked);f.undo();assert.deepEqual(f.h,f.base);
f.startStroke();f.stroke(-.307,-.228);f.end();f.reset();assert.deepEqual(f.h,f.base);
console.log('Drawing, smoothing, undo, reset, vertex normals and spawn targeting passed.');

