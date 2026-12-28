// Re-render both solstices at the same eye point, aperture and civil time.
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path');
const {pathToFileURL}=require('node:url'),e=process.env;
(async()=>{
 const b=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan','--ignore-gpu-blocklist','--disable-vulkan-surface','--disable-dev-shm-usage','--disable-background-timer-throttling','--disable-renderer-backgrounding']});
 const dir=e.RENDER||'delivery/校园图集/日照';
 fs.mkdirSync(dir,{recursive:true});
 try{
  const p=await b.newPage({viewport:{width:+(e.W||1696),height:+(e.H||954)},offline:true});
  const errors=[];
  p.on('pageerror',ex=>errors.push(String(ex)));p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
  const file=pathToFileURL(path.resolve(e.HTML));
  const ids=e.PLACES.split(',');
  file.search='go='+ids[0]+'&q=3&date=2026-12-22&minute=570';
  await p.goto(file.href);await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:90000});
  for (const id of ids){
   await p.evaluate(id=>game.go(id),id);
   for(const date of ['2026-06-21','2026-12-22']){
    const start=Date.now();
    for(const t of e.TIMES.split(',').map(Number)){
     const {base,sun,clock,w,h}=await p.evaluate(({date,t})=>{
        const {R}=game;
        const a=document.getElementById('sunDate'),s=document.getElementById('sunMinute');
        a.value=date;a.dispatchEvent(new Event('input'));s.value=t;s.dispatchEvent(new Event('change'));
        R.weather.update(0,game.sim.eye);R.display(0,true);
        for(let i=0;i<11;i++)R.display(0);
        return {base:R.canvas.toDataURL('image/webp',.945).split(',')[1],clock:+s.value,
            sun:R.preset.elevation,w:R.canvas.width,h:R.canvas.height};
     },{date,t});
     const data=Buffer.from(base,'base64');
     if(errors.length||clock!==t||!sun||data.length<5000)throw Error(JSON.stringify({errors:errors.slice(0,2),date,t,clock,sun,w,h}).slice(0,1800));
     let name=path.join(dir,id+'-'+date.slice(5,7)+'-'+t+'.webp');
     fs.writeFileSync(name+'.part',data);fs.renameSync(name+'.part',name);
    }
    console.log(id,date,e.TIMES.split(',').length,((Date.now()-start)/1000).toFixed(1)+'s');
   }
  }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
