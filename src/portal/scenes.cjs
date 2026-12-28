const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
const cfg=require('./weather.json'),env=process.env;
(async()=>{
 const b=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan','--ignore-gpu-blocklist','--disable-vulkan-surface','--disable-dev-shm-usage','--disable-background-timer-throttling','--disable-renderer-backgrounding']});
 const dir=env.WEATHER_DIR||'delivery/校园图集/预览';
 fs.mkdirSync(dir,{recursive:true});
 let errs=[];
 try{
   const ctx=await b.newContext({viewport:{width:2240,height:1260},offline:true});
   const p=await ctx.newPage();
   p.on('pageerror',e=>errs.push(String(e)));p.on('console',m=>{if(m.type()==='error')errs.push(m.text().slice(0,175))});
   const file=pathToFileURL(path.resolve(env.HTML||'web/dev.html'));
   file.search='go=spring&q=3';
   await p.goto(file.href);await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:90000});
   for(const [weather,label,go,mode,wind,dirAngle] of cfg){
      if(env.SEL&&!env.SEL.split(',').includes(weather))continue;
      const data=await p.evaluate(async ({weather,go,mode,wind,dirAngle})=>{
         const {R,sim}=game;
         R.weather.userWind=false;
         game.setPeriod(mode);R.weather.set(weather);
         R.weather.setWind(wind,dirAngle,R.weather.gust);
         await game.go(go);
         const frames=(n)=>new Promise(r=>requestAnimationFrame(()=>n?frames(n-1).then(r):r()));
         await frames(13);
         for(let i=0;i<20;i++){R.weather.update(.016,sim.eye);R.display(.016,i===0)}
         return {where:sim.spawn.id,type:R.weather.id,level:R.weather.level,angle:R.weather.angle,w:R.canvas.width,h:R.canvas.height,pic:R.canvas.toDataURL('image/webp',.945).split(',')[1]};
      },{weather,go,mode,wind,dirAngle});
      const bytes=Buffer.from(data.pic,'base64');delete data.pic;
      if(data.where!==go||data.type!==weather||data.level!==wind||bytes.length<8000)throw Error(JSON.stringify({...data,bytes:bytes.length}));
      let base=path.join(dir,'weather-'+weather+'.webp');
      fs.writeFileSync(base+'.part',bytes);fs.renameSync(base+'.part',base);console.log(label,JSON.stringify(data),bytes.length);
   }
   if(errs.length)throw Error(errs.slice(0,2).join(' | '));
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
