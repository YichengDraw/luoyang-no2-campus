// Node-only validation. Exercises physics and instancing without opening a 3D page.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const staged=fs.existsSync(path.join(__dirname,'window_rain.js'));
const local=path.resolve(__dirname,staged?'../../exterior/atlas-check/package.json':'../../research/exterior/atlas-check/package.json');
const load=fs.existsSync(path.join(path.dirname(local),'node_modules/three'))?require('node:module').createRequire(local):require;
const T=load('three'),V=T.Vector3;
function entry(file){
    const input=path.join(__dirname,staged?'':'../client',file);
    const src=load('esbuild').buildSync({entryPoints:[input],platform:'node',format:'cjs',write:false,bundle:true,external:['three']}).outputFiles[0].text;
    const out={exports:{}};
    new Function('require','module','exports',src)(load,out,out.exports);
    return out.exports;
}
const {PaneField,catchRatio,pinRadius,CAP}=entry('pane_field.mjs');
const {WindowRain}=entry('window_rain.js');
const check=f=>{const s=f.stats();assert(Math.abs(s.error)<Math.max(1,s.deposit)*3e-10,'Water balance '+JSON.stringify(s));return s;};
assert(catchRatio(-5,1)<catchRatio(0,1)&&catchRatio(0,1)<catchRatio(4,1));
const f=new PaneField(350,890,683,2200);
const pin=f.add(14,30,.78*pinRadius),free=f.add(150,30,1.38*pinRadius);
pin.drag=free.drag=1;
for(let i=0;i<18;i++)f.advance(1/60,0,0,1);
assert.equal(pin.y,30);assert(free.y>104);
assert(check(f).film>0);
const merge=new PaneField(700,1770);merge.add(40,13,1.63);merge.add(41.6,13,1.78);
merge.advance(1/60,0,0,1);
assert.equal(check(merge).joins,1);assert.equal(merge.drops.length,1);
assert(Math.abs(merge.drops[0].r**3*CAP-merge.stats().liquid)<1e-9);
console.log('Capillary threshold',pinRadius.toFixed(3),'mm. Pinned and mobile, merging, film loss and wind flux passed.');
for(const rate of [.3,2,7,22,90]){
    const a=new PaneField(860,1700,6823,2100);a.prime(rate);
    let start=performance.now();
    for(let i=0;i<300;i++)a.advance(1/60,rate,3,1);
    const cost=(performance.now()-start)/300;
    let s=check(a);
    assert(s.running&&s.film&&s.count<=a.limit&&s.joins&&s.runoff);
    const old=s.liquid+s.film;
    a.advance(1/30,0,0,0);
    const tail=check(a);
    assert(tail.liquid>0&&tail.liquid+tail.film<old);
    a.advance(181,0,.35,0);
    const dry=check(a);assert(dry.liquid<.002&&dry.film<.002);
    console.log('Flux',rate,'mm/h · heads',s.count,'moving',s.running,'joins',s.joins,'runoff',s.runoff.toFixed(2),
        'uL · mass error',s.error.toExponential(2),'uL · CPU',cost.toFixed(3),'ms/pane/step');
}
function engine(grade,roof=false,inward=1.7){
    const C=new T.PerspectiveCamera(61,1.61,.054,580);
    C.up.set(0,0,1);C.position.set(0,-.46,1.62);C.lookAt(.025,0,1.68);C.updateMatrixWorld();
    const W=new Float32Array([-.8684,0,0,11, 0,-.012,0,0, 0,0,1.71,0, 0,-.005,1.853,0]);
    const attr={it:{data:{array:W,stride:16}}};
    const panel={geometry:{index:{count:36},attributes:attr},visible:true,userData:{d:1}};
    const image={width:128,height:128,data:new Float32Array(128*128).fill(roof?4:.12)};
    return {W,grade,camera:C,time:.6,weather:{rain:9},mode:'rain',table:{index:{'te-lightglass':11}},
        statics:{children:[panel]},u:{daylight:{value:.8},wet:{value:1},localAir:{value:new V(1.04,-inward,0)},
        rainHeight:{value:{image}},rainBase:{value:{x:-20,y:-20}}},probe:(x,y,z)=>y>0?.93:.11};
}
for(const grade of [1,2,3]){
    const R=engine(grade),windowRain=new WindowRain(R);
    assert.equal(windowRain.prepare(),1);assert(windowRain.encode()>0);
    const a=windowRain.active[0],s1=check(a.field);
    const mat=windowRain.layer.u.panelO.value[0],o=mat.clone(),u=windowRain.layer.g.attributes.cap.array.slice(0,4);
    assert(a.p.n.y>.99);assert(a.flux>1);
    R.W[12]=-.718;R.W[13]=-.042;
    assert.equal(windowRain.prepare(),1);
    windowRain.encode();
    assert.equal(windowRain.active[0],a);
    assert(Math.abs(mat.x-o.x+.718)<.00001&&Math.abs(mat.y-o.y+.037)<.00001);
    assert.deepEqual(windowRain.layer.g.attributes.cap.array.slice(0,4),u);
    R.time+=1/30;R.weather.rain=0;R.mode='day';R.u.wet.value=0;
    assert.equal(windowRain.prepare(),1);
    const s2=check(a.field);assert(s2.liquid>0&&s2.deposit===s1.deposit);
    R.time+=201;assert.equal(windowRain.prepare(),0);assert.equal(windowRain.cache.size,0);
    const covered=new WindowRain(engine(grade,true));
    assert.equal(covered.prepare(),0);
    const lee=new WindowRain(engine(grade,false,-4));
    assert.equal(lee.prepare(),1);
    assert(lee.active[0].flux<.25*s1.deposit/(8.6*1.71*.8684*1e6/3600));
    console.log('Grade',grade,'· fixed local coordinates during 718 mm + 37 mm translation, blocked rain, residual and drying passed.');
}
const room=engine(2),img=room.u.rainHeight.value.image;
img.data.fill(13.203,0,69*128); // 1.56 m roof overhang, 11.35 m above the glass
room.u.localAir.value.set(0,0,0);
room.weather.sample=(wind,x,y)=>{assert(y>1.40);return wind.set(.71,-.31,0);};
const highEave=new WindowRain(room);assert.equal(highEave.prepare(),1);
assert(highEave.active[0].flux>.1&&highEave.active[0].p.climate.open<1);
img.data.fill(2.73,0,69*128);
assert.equal(new WindowRain(room).prepare(),0);
console.log('Projected shelter regression: high eave admits drift and low canopy blocks it.');
const noStorm=engine(2);noStorm.weather.rain=0;const calm=new WindowRain(noStorm);
assert.equal(calm.prepare(),0);assert.equal(calm.index,undefined);
console.log('PASS. No GL or GPU used.');
