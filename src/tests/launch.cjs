/* Open the actual ship files without the diagnostics object or network. */
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
const {chromium}=require('playwright'),assert=require('node:assert/strict');
const html=path.resolve(process.env.HTML||'delivery/自由漫游.html'),root=process.env.RENDER||'tests/release';
fs.mkdirSync(root,{recursive:true});
(async()=>{
const b=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan','--ignore-gpu-blocklist','--disable-vulkan-surface','--disable-dev-shm-usage','--disable-background-timer-throttling','--disable-renderer-backgrounding']});
try{
 for(let touch of [false,true]){
   let name=touch?'phone':'desktop';
   const ctx=await b.newContext({offline:true,hasTouch:touch,isMobile:touch,viewport:touch?{width:393,height:852}:{width:1520,height:884}});
   const p=await ctx.newPage(),errs=[];
   p.on('pageerror',e=>errs.push(e.stack));p.on('console',m=>{if(m.type()==='error')errs.push(m.text().slice(0,180))});
   p.on('request',r=>{if(/^https?:/.test(r.url()))errs.push(r.url().slice(0,100))});p.on('crash',()=>errs.push('crash'));
   p.setDefaultTimeout(65000);
   const shot=t=>p.screenshot({path:root+'/'+name+'-'+t+'.jpg',quality:94});
   const u=pathToFileURL(html);
   if(!touch)u.search='go=spring&q=3&mode=gold&weather=after&wind=6&dir=135';
   await p.goto(u.href,{waitUntil:'domcontentloaded'});
   if(touch){await p.waitForSelector('#cover');await shot('cover');await p.tap('button[data-click=start]')}
   await p.waitForSelector('#hud',{state:'visible'});await p.waitForTimeout(1400);
   assert.equal(await p.evaluate(()=>typeof window.game),'undefined');await shot('walk');
   let place=await p.textContent('#area');console.log(name,place,await p.getAttribute('#climateButton','title'));
   if(touch)await p.tap('#climateButton');else await p.keyboard.press('y');
   await p.waitForSelector('#climatePanel');
   if(!touch){assert.equal(await p.inputValue('#windGrade'),'6');assert.equal(await p.inputValue('#windDir'),'135')}
   await p.locator('[data-climate=snow]').click();
   await p.waitForTimeout(380);await shot('weather');
   await p.click('#foldClimate');await p.waitForSelector('#climatePanel',{state:'hidden'});
   if(touch)await p.tap('#areaLabel');else await p.keyboard.press('m');
   await p.waitForSelector('#mapTip');await shot('map');await p.keyboard.press('Escape');
   await p.waitForSelector('#mapTip',{state:'hidden'});
   if(!touch){await p.keyboard.press('u');await p.waitForSelector('#dayPanel');await shot('sun');await p.click('#foldSun');await p.keyboard.press('w')}
   assert.deepEqual(errs,[]);console.log('PASS',name,'local, no development hooks, climate, map');await ctx.close();
 }
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
