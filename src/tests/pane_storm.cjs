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
const {Glaze,Exposure,CX,CY,FX,FY,spectrum}=entry('pane_storm.mjs');
const {drops,WINDS}=entry('airfield.mjs');
const P=()=>({u:new V(-1,0,0),d:new V(0,0,-1),n:new V(0,1,0),center:new V(0,0,1.853),
    w:.8684,h:1.71,depth:.012,sky:1});
const sample=(speed,overhang=0,side=0,roof=3.14)=>{
    const R=engine(2),ex=new Exposure();
    R.weather={rain:68,dropLaw:drops(68)};
    const image=R.u.rainHeight.value.image;
    if(overhang)image.data.fill(roof,0,128*(64+overhang));
    return ex.update(P(),new V(-side,-speed,0),R);
};
const wind=WINDS.map(v=>[sample(v).fraction,sample(-v).fraction,sample(v,4).fraction]);
for(let i=1;i<WINDS.length;i++){
    assert(wind[i][0]>=wind[i-1][0]-1e-12);
    assert(wind[i][1]<=wind[i-1][1]+1e-12);
    assert(wind[i][2]>=wind[i-1][2]-1e-12);
    assert(wind[i][0]>=wind[i][2]);
}
const e=sample(5.12,4);
assert(e.open>0&&e.open<1&&e.shield>0);
assert(e.weights[0]<e.weights[CX*(CY-1)]);
assert(Math.abs(e.weights.reduce((a,b)=>a+b)/(CX*CY)-1)<1e-12);
const quick=sample(3.4,4);
const distr=new PaneField(868,1710,53,1580);
distr.setClimate(quick);
distr.prime(quick.fraction*quick.rate,1.2);
let topHits=0,baseHits=0;
for(const q of distr.drops){if(q.y<427.5)topHits++;if(q.y>1282.5)baseHits++;}
assert(baseHits>topHits*4);
console.log('Grades 0 to 17, no roof and 1.25 m overhang: projected normal, lee and sheltered rain mm/h.',
    [0,3,7,17].map(i=>wind[i].map(q=>+(q*68).toFixed(3))));
console.log('Shaded top / base quarter particle hits',topHits,baseHits);
const p=P(),turn=new Exposure(),air=new V(0,-8,0),R=engine(2);
R.weather.rain=68;R.weather.dropLaw=drops(68);R.time=0;
const reversal=[0,1/60,.25,.6,2].map(t=>{
    R.time=t;turn.update(p,air.set(0,t>0?8:-8,0),R);
    return [turn.aspect,+turn.dropInto.toFixed(3),+(68*turn.fraction).toFixed(4)];
});
assert(reversal[1][0]==='背风'&&reversal[1][1]>0&&reversal[4][1]<-7.7);
assert(reversal[0][2]>20*reversal[4][2]);
console.log('Wind reverses at t=0+, drop velocity and catch',reversal);
const f=new Glaze(1000,1600),ledger={runoff:0,dried:0};
f.add(510,810,f.area*.072);
let initial=f.total;
const moment=()=>f.mass.reduce((sum,m,i)=>[sum[0]+m*(i%FX)/f.total,sum[1]+m*Math.floor(i/FX)/f.total],[0,0]);
const m0=moment();
for(let i=0;i<45;i++)f.flow(1/60,5,1,0,ledger);
const m1=moment();
assert(m1[0]>m0[0]&&m1[1]>m0[1]);
for(let i=0;i<120;i++)f.flow(1/60,-10,1,0,ledger);
const m2=moment();
assert(m2[0]<m0[0]&&m2[1]>m1[1]);
const caught=f.collect(510,810,1e4);
assert(caught>0);
assert(Math.abs(f.total+ledger.runoff+ledger.dried+caught-initial)<1e-9);
f.flow(200,0,1,.00088,ledger);assert(f.total<1e-8);
console.log('Film drifts in both directions, drains, recoalesces and evaporates. Centroids in cells:',m0,m1,m2);
for(const grade of [1,2,3]){
    const R=engine(grade,false,12),wr=new WindowRain(R);
    R.main={width:grade===1?440:1520,height:900};
    R.weather.rain=110;R.weather.dropLaw=drops(110);
    let high=0;
    const t0=performance.now();
    for(let i=0;i<260;i++){R.time+=1/60;wr.prepare();high=Math.max(high,wr.encode());}
    const elapsed=(performance.now()-t0)/260;
    const a=wr.active[0],co=a.field.coat,c=check(a.field),data=wr.layer.u.glaze.value.image.data;
    assert(c.joins&&c.glaze>0&&c.running&&c.film&&co.trapped&&co.advected&&c.runoff);
    assert(data.some((v,i)=>i%4===0&&v>0));
    const origin=wr.layer.u.panelO.value[0].clone(),q=a.field.drops[0],x=q.x,y=q.y,vol=co.total;
    R.W[12]=-.718;R.W[13]=-.042;wr.prepare();wr.encode();
    assert.equal(wr.active[0],a);assert(co.total===vol&&q.x===x&&q.y===y);
    const pos=wr.layer.u.panelO.value[0];
    assert(Math.abs(pos.x-origin.x+.718)<1e-5&&Math.abs(pos.y-origin.y+.037)<1e-5);
    R.weather.rain=0;R.time+=1/60;wr.prepare();const tail=check(a.field);
    assert(tail.deposit===c.deposit&&tail.glaze>0);
    R.camera.position.y=-6;R.camera.updateMatrixWorld();R.time+=1/60;
    assert.equal(wr.prepare(),0);
    console.log('Grade',grade,'max',high,'instances, liquid',c.liquid.toFixed(2),'unresolved',c.glaze.toFixed(2),
        'uL; error',c.error.toExponential(2),'uL. O(1) caps; ms/pane/step',elapsed.toFixed(3));
}
const low=new WindowRain(engine(0));assert(!low.prepare()&&!low.index);
console.log('PASS · wind, rain, occlusion, coating, capped count, motion and residual.');

