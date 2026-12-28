const {chromium}=require('playwright');
const path=require('path'),fs=require('fs');
const env=process.env;
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan','--ignore-gpu-blocklist','--disable-vulkan-surface','--enable-unsafe-webgpu','--disable-dev-shm-usage','--disable-background-timer-throttling','--disable-renderer-backgrounding']});
 const page=await browser.newPage({viewport:{width:+(env.W||1200),height:+(env.H||720)}});
 const dir=env.RENDER||'tests/w1';
 fs.mkdirSync(dir,{recursive:true});
 let errorCount=0;
 page.on('console',msg=>{
  if(msg.type()==='error'){if(errorCount++>9)return;}
  console.log(msg.type(),msg.text().slice(0,2400))
 });
 page.on('pageerror',e=>console.log('ERROR',e.stack));page.on('crash',()=>console.log('GPU crash'));
 try{
  await page.goto('file://'+path.resolve(env.HTML||'web/campus.html')+'?go=arrival&q='+(env.Q||1),{timeout:60000});
  await page.waitForFunction(()=>window.ready||window.failed,null,{timeout:90000});
  if(await page.evaluate(()=>window.failed))throw Error('Boot failed');
  for(let id of (env.SHOT||'gate_drone,arrival,class_front,track').split(',')){
    let [key,mode='day']=id.split(':');
    const {data,stats}=await page.evaluate(async([id,mode,frames])=>{
       const {R,sim}=game;
       if(mode!==R.mode)game.setPeriod(mode);
       await game.go(id);
       R.display(0,true);
       for(let j=0;j<frames;j++)R.display(0);
       return {stats:{...game.snapshot(),quality:game.q},data:R.canvas.toDataURL('image/jpeg',.965).split(',')[1]};
    },[key,mode,+(env.FRAMES||6)]);
    fs.writeFileSync(path.join(dir,key+'-'+mode+'.jpg'),Buffer.from(data,'base64'));
    console.log('view',id,JSON.stringify(stats));
  }
  if(errorCount)throw Error('WebGL errors '+errorCount);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
