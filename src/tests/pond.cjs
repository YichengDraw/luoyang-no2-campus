const env=process.env,dir=env.RENDER||'tests/pond';
const fs=require('fs'),path=require('path'),{pathToFileURL}=require('url'),{chromium}=require('playwright'),assert=require('node:assert/strict');
fs.mkdirSync(dir,{recursive:true});
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan','--ignore-gpu-blocklist','--disable-vulkan-surface','--disable-dev-shm-usage','--disable-background-timer-throttling','--disable-renderer-backgrounding']});
 const p=await browser.newPage({viewport:{width:1280,height:768},offline:true});
 let errors=[];p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});p.on('pageerror',e=>errors.push(e.stack));
 try{
 await p.goto(pathToFileURL(path.resolve(env.HTML)).href+'?go=spring&q='+(env.Q||2));
 await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:90000});
 const results=await p.evaluate(()=>{
    const {sim:s,fx,R,splash:f}=game,B=R.basin,C=R.camera;
    const draw=(n=1)=>{for(let i=0;i<n;i++){s.frame(1/60);f.update(1/60);fx.update(1/60);}};
    const shots={},stats={};
    const rms=()=>Math.sqrt(B.field.height.reduce((a,b)=>a+b*b,0)/B.field.count);
    const view=(tag,at=[2.83,11.13,.60],focus=[.33,12.9,.09])=>{
       C.position.set(...at);C.lookAt(...focus);R.setFov(66);C.updateMatrixWorld(true);R.display(0,true);
       for(let i=0;i<6;i++)R.display(0);
       shots[tag]=R.canvas.toDataURL('image/jpeg',.945).split(',')[1];
       stats[tag]={counts:{...B.counts},peak:B.field.height.reduce((a,b)=>Math.max(a,Math.abs(b)),0),rms:rms(),jet:fx.jet.impact,
          press:fx.press.value,ready:R.u.poolReady.value,enabled:!!B.back,tris:R.triangles};
    };
    s.warp('spring');draw(135);view('01-spray');fx.jet.visible=false;view('02-jet-rings');
    s.fountain=false;draw(144);view('03-decaying');draw(340);view('04-calm');
    s.warp({id:'walk-test',eye:[3.57,12.85,1.64],target:[0,12.85,1.55],fov:73,mode:'walk'});draw(7);
    s.keys.KeyW=true;draw(58);s.quietInput();view('05-walk',[2.55,11.67,.539],[1.54,12.91,.076]);
    stats.walkPos=s.position.toArray();
    let ball=s.things.find(b=>b.kind==='basketball');
    ball.body.setTranslation({x:.47,y:12.15,z:1.35},true);ball.body.setLinvel({x:.35,y:.24,z:-1.97},true);
    draw(26);view('06-drop',[1.36,11.35,.52],[.62,12.32,.16]);s.resetProp(ball);
    let bike=s.byType.bicycle[0];
    bike.angle=Math.PI*.5;bike.obj.position.set(4.15,13.16,.031);bike.body.setTranslation(bike.obj.position,true);
    s.mount(bike);s.keys.KeyW=true;s.keys.ShiftLeft=true;draw(78);s.quietInput();
    view('07-wheel',[3.35,11.83,.68],[1.69,13.05,.25]);stats.bikePos=s.position.toArray();
    s.dismount(true);s.warp('spring');game.setPeriod('rain');draw(119);
    view('08-rain');game.setPeriod('day');s.fountain=true;draw(120);
    view('09-return');
    s.warp('class_front');draw(3);R.display(.016,true);
    stats.released=!B.back&&R.u.poolReady.value===0&&C.layers.mask===1&&R.r.autoClear;
    return {shots,stats};
 });
 for(let [name,data] of Object.entries(results.shots))fs.writeFileSync(path.join(dir,name+'.jpg'),Buffer.from(data,'base64'));
 const S=results.stats;fs.writeFileSync(path.join(dir,'state.json'),JSON.stringify(S,null,2));
 for(let [k,v] of Object.entries(S))console.log(k,v.rms===undefined?v:[v.peak.toFixed(5),v.rms.toFixed(6),v.jet.toFixed(3),v.enabled,JSON.stringify(v.counts)].join(' '));
 if(errors.length)throw Error(errors.join('\n').slice(0,900));assert.ok(S.released);
 assert.ok(S['04-calm'].rms<.000018);assert.ok(S['05-walk'].counts.foot>0);
 assert.ok(S['06-drop'].counts.ball>0);assert.ok(S['07-wheel'].counts.wheel>0);
 assert.ok(S['08-rain'].counts.rain>0);assert.ok(S['09-return'].jet>.6);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
