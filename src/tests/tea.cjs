/* Ubuntu, DEV=1. Exercise the tea-counter's own input and inspect both dorm taps. */
const {chromium}=require('playwright'),{pathToFileURL}=require('node:url');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const env=process.env,dir=env.RENDER||'tests/tea',q=+(env.Q||2);
const url=pathToFileURL(path.resolve(env.HTML||'web/campus.html'));
url.searchParams.set('go','tea');url.searchParams.set('mode','day');url.searchParams.set('q',String(q));
fs.mkdirSync(dir,{recursive:true});
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan','--ignore-gpu-blocklist','--disable-vulkan-surface','--disable-dev-shm-usage','--disable-background-timer-throttling','--disable-renderer-backgrounding']});
 try{
  const p=await browser.newPage({viewport:{width:+(env.W||1280),height:+(env.H||750)},offline:true});let errors=[];
  p.on('pageerror',e=>errors.push(e.stack));p.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
  await p.goto(url.href,{timeout:60000});await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:80000});
  const ret=await p.evaluate(async()=>{
   if(window.failed)throw Error(window.failed);
   const {sim:s,R,sound,fx,command}=game;
   if(!sound.enabled)await sound.enable();
   const things=k=>s.byType[k].filter(v=>v.area?.includes('教师发展中心一层'));
   const tap=things('tap')[0],a=s.taps.units.find(v=>v.a===tap),dst={images:{},events:[],passes:{}};
   const others=s.taps.units.filter(t=>t.a.area.includes('六人间'));
   const V=s.eye.constructor, point=v=>v.toArray().map(x=>+x.toFixed(3));
   const tick=n=>{while(n-->0){s.frame(1/60);s.taps.update(1/60);s.lessons?.update?.(1/60);fx.update(1/60)}};
   const at=(x,y,z=1.82)=>{s.at(new V(x,y,z));tick(13);};
   const aim=(thing,high=0)=>{
    const d=thing.center.clone().sub(s.eye);d.z+=high;
    s.yaw=Math.atan2(-d.x,d.y);s.pitch=Math.atan2(d.z,Math.hypot(d.x,d.y));
    tick(3);
    const ok=s.choose()===thing; dst.events.push([thing.kind,point(s.eye),s.prompt(),ok]); return ok;
   };
   const shoot=(name,fov=63)=>{
     R.setFov(fov);R.display(.016,true);
     for(let j=0;j<3;j++)R.display(.016);
     dst.images[name]=R.canvas.toDataURL('image/jpeg',.94).split(',')[1];
   };
   try{
    tick(12);dst.arrive=[point(s.eye),s.prompt(),s.flying];
    dst.passes.arrive=s.choose()===tap&&!s.flying;
    dst.passes.others=others.length===2&&others.every(b=>!b.a.on);
    at(tap.p[0]+1.17,tap.p[1]-.178);
    dst.passes.tap=aim(tap);
    if(dst.passes.tap){
      command('use');tick(48);dst.passes.flow=tap.on&&a.flow.film>10&&a.shape.mesh.visible&&others.every(b=>!b.a.on)&&!!a.audio;
      s.pitch-=.155;tick(3);shoot('pour',51);aim(tap);command('use');tick(180);
      dst.passes.dry=!tap.on&&!a.shape.mesh.visible&&a.flow.plops===2&&!a.audio&&!a.flow.active;
    }
    const book=things('book')[0];at(book.p[0]+.86,book.p[1]+.064);
    dst.passes.bookAim=aim(book);dst.bookHeight=book.center.z;
    if(dst.passes.bookAim){
      command('use');tick(37);dst.passes.bookHold=s.holding===book;
      shoot('book');command('use');tick(72);dst.passes.bookReleased=!s.holding;
    }
    const screen=things('screen')[0];at(38.079,27.034);
    dst.passes.screen=aim(screen);
    if(dst.passes.screen){
      command('use');tick(9);dst.passes.lesson=screen.lessonOn&&s.lessons.active.get(screen.p.join(','))?.page===0;
      shoot('lesson');command('use');tick(9);dst.passes.slide=screen.lessonOn&&s.lessons.active.get(screen.p.join(','))?.page===1;
    }
    for(const [ix,seat] of things('seat').entries()){
     at(seat.p[0]-Math.sin(seat.yaw)*.985,seat.p[1]+Math.cos(seat.yaw)*.985);
     dst.passes['chair'+ix]=aim(seat,-.27);
     if(dst.passes['chair'+ix]){
      command('use');tick(38);dst.passes['sit'+ix]=s.seated===seat;shoot('seated'+ix,78);
      command('use');tick(23);dst.passes['stand'+ix]=!s.seated&&!s.flying;
     }
    }
   }catch(e){dst.error=e.stack}
   return dst;
  });
  for(let [k,img] of Object.entries(ret.images))fs.writeFileSync(path.join(dir,k+'.jpg'),Buffer.from(img,'base64'));
  delete ret.images;ret.errors=errors;console.log(JSON.stringify(ret));fs.writeFileSync(path.join(dir,'actions.json'),JSON.stringify(ret,null,2));
  assert(!ret.error);assert.equal(errors.length,0);assert(Object.values(ret.passes).every(Boolean));assert.equal(ret.passes.stand1,true);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
