// Travel and light-adaptation diagnostics for a local, instrumented build.
const {chromium}=require('playwright'),path=require('node:path'),fs=require('node:fs');
const {pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
const env=process.env,out=env.RENDER||'tests/photometry';
const ids=(env.SHOT||'teach_corridor,teach_bridge,teach_loggia,class_front,class_desk,class_window,sash,chemistry,dine,arena,reading,tea,dorm_wash,meeting,houde,teach_match,arrival,wall,teach_corridor:gold,class_front:gold,class_front:blue,tea:blue,teach_corridor:rain,class_window:rain').split(',');
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan','--ignore-gpu-blocklist','--disable-vulkan-surface','--disable-dev-shm-usage','--disable-background-timer-throttling','--disable-renderer-backgrounding']});
 const page=await browser.newPage({offline:true,viewport:{width:+(env.W||800),height:+(env.H||450)}});
 fs.mkdirSync(out,{recursive:true});
 const errors=[],list=[];
 page.on('console',msg=>{if(msg.type()==='error')errors.push(msg.text().slice(0,500))});
 page.on('pageerror',e=>errors.push(e.stack));page.on('crash',()=>errors.push('GPU crash'));
 try{
  const url=pathToFileURL(path.resolve(env.HTML||'web/campus.html'));
  url.searchParams.set('go',ids[0].split(':')[0]);url.searchParams.set('q',env.Q||'1');
  await page.goto(url.href,{timeout:130000});
  await page.waitForFunction(()=>window.ready||window.failed,null,{timeout:130000});
  if(await page.evaluate(()=>window.failed))throw Error('Boot failed');
  for(let id of ids){
    let [key,mode='day']=id.split(':');
    const {data,stats}=await page.evaluate(async([id,mode,frames])=>{
       const {R,sim}=game;
       if(mode!==R.mode)game.setPeriod(mode);
       await game.go(id);
       R.display(0,true);
       for(let j=0;j<frames;j++)R.display(0);
       const eye=R.camera.position;
       const ray=R.camera.getWorldDirection(eye.clone());
       const xyz=eye.toArray();
       const sample=p=>[0,1,2,3].map(i=>+R.probe(...p.toArray(),i).toFixed(3));
       const probe=[0,1,2,4,7,12].map(x=>sample(eye.clone().addScaledVector(ray,x)));
       const stats={id:sim.spawn.id,mode:R.mode,eye:xyz,ray:ray.toArray(),quality:game.q,
        time:R.time,weather:R.weather.ev,sea:R.u.sea.value,in:R.indoor,meter:R.u.insideEV.value,
        factor:R.photometer?.gain,view:R.photometer?.view,solar:R.u.sunColor.value.toArray(),probe};
       return {stats,data:R.canvas.toDataURL('image/jpeg',.975).split(',')[1]};
    },[key,mode,+(env.FRAMES||4)]);
    assert.equal(key,stats.id);
    assert.equal(mode,stats.mode);
    assert(Number.isFinite(stats.sea));
    fs.writeFileSync(path.join(out,key+'-'+mode+'.jpg'),Buffer.from(data,'base64'));
    list.push(stats);
  }
  fs.writeFileSync(path.join(out,'meter.json'),JSON.stringify(list));
  assert.deepEqual(errors.slice(0,3),[]);
  console.log('PASS',list.length,'views;',list[0].quality,'quality');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
