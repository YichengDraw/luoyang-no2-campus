const {chromium}=require('playwright'),{pathToFileURL}=require('node:url'),path=require('path'),fs=require('fs'),env=process.env;
const out=env.RENDER||'tests/rain';fs.mkdirSync(out,{recursive:true});
const views={
 stair:[[22.31,288.44,1.92],[22.38,291.74,1.25],73],
 stairTop:[[22.38,293.09,3.95],[22.32,290.52,.80],76],
 canopy:[[-2.65,-.46,1.35],[-2.43,-1.90,.05],78],
 eaves:[[-3.58,-2.67,4.50],[-.52,-1.66,4.86],72],
 corridor:[[-31.18,29.68,10.20],[-31.42,26.45,9.80],74],
 foyer:[[37.53,16.45,1.21],[37.73,19.96,.34],75],
 high:[[-48.38,31.57,22.77],[-48.55,35.83,21.48],76],
 bridgeTop:[[2.55,80.65,10.17],[6.51,81.67,8.75],73],
 road:[[-1.82,-7.98,1.59],[-.3,-4.07,.06],75],
 paving:[[2.36,24.2,1.36],[2.21,27.43,.02],74],
 edge:[[4.24,32.46,1.25],[5.89,34.98,.24],66],
 shelter:[[-1.07,-.72,1.58],[.13,-4.22,.93],78],
 drip:[[-4.21,-4.15,2.91],[1.11,-1.42,5.23],66],
 overpass:[[2.03,80.8,1.61],[3.74,87.6,.04],77],
 roof:[[5,81.32,5.95],[5.51,84.94,4.51],74],
 close:[[-3.57,-4.71,.28],[-2.68,-3.44,.011],65],
 field:[[84.84,151.21,1.22],[84.7,153.4,.12],69],
 porch:[[-45.03,29.44,10.25],[-41.65,25.92,9.58],73],
 low:[[2.14,78.1,.27],[2.76,79.5,.025],68],
};
(async()=>{
const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan','--ignore-gpu-blocklist',
'--disable-vulkan-surface','--disable-dev-shm-usage','--disable-background-timer-throttling','--disable-renderer-backgrounding']});
const p=await browser.newPage({viewport:{width:+(env.W||1280),height:+(env.H||768)},offline:true});let errors=[];
p.on('pageerror',e=>errors.push(e.stack));p.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
try{
 let t=Date.now();await p.goto(pathToFileURL(path.resolve(env.HTML)).href+'?go=arrival&q='+(env.Q||2));
 await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:75000});if(await p.evaluate(()=>window.failed))throw Error('Boot failed');
 console.log('start',Date.now()-t,await p.evaluate(()=>{let g=game.R.r.getContext();return [g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL),game.R.grade]}));
 const pick=env.SHOT||'arrival,road,paving,edge,shelter,drip,overpass,roof,close,field,porch,class_window,class_front,teach_ground,track,spring';
 for(let item of pick.split(',')){
  if(errors.length)throw Error('webgl');
  const [id,quality=env.Q||'2']=item.split(':');
  const result=await p.evaluate(async({id,q,c,bench,t0,compare})=>{
    const {R,sim,fx}=game,g=R.r.getContext(),C=R.camera;
    const sync=()=>{let u=new Uint8Array(4);g.readPixels(1,1,1,1,g.RGBA,g.UNSIGNED_BYTE,u)};
    if(R.grade!==q)R.setQuality(q);if(R.mode!=='rain')game.setPeriod('rain');
    if(c){
       C.position.set(...c[0]);sim.eye.copy(C.position);
       C.up.set(0,0,1);C.lookAt(...c[1]);C.up.set(0,1,0);R.setFov(c[2]);
    }else{await game.go(id);if(sim.spawn.id!==id)throw Error('Missing '+id);}
    const t=performance.now();fx.update(1/60);
    const update=performance.now()-t;
    R.time=t0;R.display(0,true);
    for(let i=0;i<3;i++){fx.update(1/60);R.display(0);}
    const jpg=()=>R.canvas.toDataURL('image/jpeg',.97).split(',')[1];
    const data=jpg(),calls=R.drawCalls;
    let diff=null;
    if(compare){
        const m=new Uint8Array(g.drawingBufferWidth*g.drawingBufferHeight*4),b=new Uint8Array(m.length);
        const pixels=arr=>g.readPixels(0,0,g.drawingBufferWidth,g.drawingBufferHeight,g.RGBA,g.UNSIGNED_BYTE,arr);
        const raw=()=>{R.r.setRenderTarget(null);R.r.clear();R.r.render(R.scene,C)};
        raw();pixels(m);
        if(compare==='all')fx.rain.visible=false;
        if(fx.rain?.children && compare==='only')for(let a of fx.rain.children)if(a!==fx.rain.children[0])a.visible=false;
        raw();pixels(b);
        let n=0,very=0,energy=0;
        for(let i=1;i<m.length;i+=4){
            const d=Math.abs(m[i]-b[i]);
            if(d>6)n++;if(d>28)very++;energy+=d;
        }
        diff=[n,very,+(energy*4/m.length).toFixed(3)];
        fx.rain.visible=true;
        if(compare==='only')for(let a of fx.rain.children)a.visible=true;
        fx.update(1/60);
    }
    let ms=null;
    if(bench){sync();let t=performance.now();
      for(let i=0;i<bench;i++){fx.update(1/60);R.display(1/60);}
      sync();ms=+((performance.now()-t)/bench).toFixed(3);}
    const ground=sim.splash.ground.at(C.position.x,C.position.y);
    const meta={id,q,ms,update:+update.toFixed(2),calls,sky:+(1-R.indoor).toFixed(2),
      floor:[ground?.wet,ground?.z],diff,tags:fx.rain?.userData?.stats};
    return {meta,data};
  },{id,q:+quality,c:views[id],bench:+env.BENCH||0,t0:+env.T0||5.011,compare:env.DIFF||'all'});
  console.log(JSON.stringify(result.meta));fs.writeFileSync(out+'/'+id+'-'+quality+'.jpg',Buffer.from(result.data,'base64'));
 }
 if(errors.length)throw Error('errors');
}finally{if(errors.length)console.error(errors.slice(0,3).join('\n').slice(0,3200));await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
