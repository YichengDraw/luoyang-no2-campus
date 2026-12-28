// Compatibility test for I + actual off-axis points at the selected depth.
const {chromium}=require('playwright'),{pathToFileURL}=require('node:url'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const e=process.env;
(async()=>{
 const b=await chromium.launch({headless:true,args:['--enable-gpu','--use-angle=vulkan','--enable-features=Vulkan','--ignore-gpu-blocklist','--disable-vulkan-surface','--disable-dev-shm-usage']});
 const p=await b.newPage({offline:true,viewport:{width:1366,height:768},acceptDownloads:true});
 const errors=[];p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())});
 const key=k=>p.keyboard.press(k);
 const frames=k=>p.evaluate(async n=>{while(n--)await new Promise(requestAnimationFrame)},k);
 const go=async id=>{await p.evaluate(k=>game.go(k),id);await frames(8)};
 const check=async(field)=>{
    const taking=()=>p.evaluate(name=>name==='panel'?game.panel==='classcard':name==='piano'?game.sim.piano?.active:game[name].active,field);
    await p.waitForFunction(n=>n==='panel'?game.panel==='classcard':n==='piano'?game.sim.piano?.active:game[n].active,field,{timeout:7000});await frames(3);
    await key('i');await frames(2);assert(!await p.locator('#finder').isVisible(),field);assert(await taking(),field);
    console.log(field,'no key conflict');await key('Escape');await frames(4);
 };
 try{
    await p.goto(pathToFileURL(path.resolve(e.HTML)).href+'?go=piano&q=2');
    await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:80000});await frames(10);
    await key('e');await check('piano');
    await go('classcard');await key('e');await check('panel');
    await go('scope');await key('e');await check('scope');
    await go('lesson_light');
    await p.evaluate(()=>game.sim.warp({...game.views.find(v=>v.id==='lesson'),eye:[-43,36.62125,10.20],target:[-41.696,36.76125,10.29],fov:76,mode:'walk'}));await frames(6);
    await key('e');await check('chalk');
    await go('lesson_book');await key('e');await frames(7);await key('j');await p.waitForFunction(()=>game.book.ready);await frames(27);await key('b');await check('book');
    await go('director');
    assert(await p.evaluate(()=>!!game.R.studio.live));await key('i');await frames(4);
    if(await p.locator('#finder').isVisible()){
        await p.waitForFunction(()=>document.querySelector('#finder').dataset.ready==='1');
        await key('Escape');await frames(4);
    }
    assert(await p.evaluate(()=>!!game.R.studio.live));console.log('studio restored');
    await go('class_desk');await key('i');
    await p.waitForFunction(()=>document.querySelector('#finder[open]')?.dataset.ready==='1');
    await p.evaluate(()=>{
        const R=game.R,C=R.camera;
        const idx=348,dist=.155*Math.exp(Math.log(400/.155)*idx/1000);
        const dir=C.getWorldDirection(C.position.clone());
        const a=C.position.clone().addScaledVector(dir,dist),b=C.position.clone().addScaledVector(dir,dist*4);
        const old=R.lens.render.bind(R.lens);window.readings=[];
        R.lens.render=(cut,out,n)=>{
            if(out){
                const project=W=>{const v=W.clone().project(C);return [v.x*R.main.width*.5,v.y*R.main.height*.5]};
                window.readings.push([project(a),project(b)]);
            }
            return old(cut,out,n);
        };
        for(let [id,v] of [['Mm',85],['Stop',0],['Focus',idx]]){const a=document.querySelector('#vf'+id);a.value=v;a.dispatchEvent(new Event('input'));}
    });
    await p.waitForFunction(()=>document.querySelector('#finder[open]').dataset.ready==='1');
    const x=await p.evaluate(()=>window.readings);
    const e1=Math.max(...x.flatMap(r=>r[0].map(Math.abs))),e2=Math.max(...x.flatMap(r=>r[1].map(Math.abs)));
    console.log('samples',x.length,'focus_plane_max_xy_px',e1,'4x_distance_px',e2);
    assert(x.length>=10);assert(e1<=.501&&e2>2.);
    await key('Escape');await frames(4);
    assert.equal(await p.evaluate(()=>game.R.r.getContext().getError()),0);assert.deepEqual(errors,[]);
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
