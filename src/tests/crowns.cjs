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

    s.warp('spring');draw(156);
    const M=B.micro;
    if(!M||!M.enabled)throw Error('impact layer unavailable');
    const view=(tag,detail,towards)=>{
        const camera=towards||[.94,12.13,.176];
        C.position.set(...camera);C.lookAt(.27,12.66,.088);R.setFov(51);C.updateMatrixWorld(true);
        M.enabled=detail;
        R.display(0,true);for(let n=0;n<9;n++)R.display(0);
        const gl=R.r.getContext();
        stats[tag]={draw:M.visible,total:M.count,events:[...M.counts],target:[M.target?.width,M.target?.height],error:gl.getError()};
        shots[tag]=R.canvas.toDataURL('image/jpeg',.985).split(',')[1];
    };
    view('01-hydro',true);
    const buf=new Uint16Array(M.target.width*M.target.height*4);
    R.r.readRenderTargetPixels(M.target,0,0,M.target.width,M.target.height,buf);
    let used=0,sum=0,peak=0,pulls=0,high=0;
    function hf(x){const a=x&32767;return (x&32768?-1:1)*(a<1024?a*5.960464477539063e-8:2**((a>>10)-15)*(1+(a&1023)/1024));}
    for(let k=0;k<buf.length;k+=4){
        if((buf[k+2]&32767)<1)continue;
        const z=hf(buf[k+2]);sum+=z*z;used++;
        if(z<0)pulls++;else high++;
        peak=Math.max(peak,Math.abs(z));
    }
    stats.range={used,pulls,high,peak,rms:Math.sqrt(sum/used)};
    view('02-coarse',false);
    s.fountain=false;M.enabled=true;draw(155);view('03-rest',true);
    game.setPeriod('rain');draw(130);view('04-rain',true,[.58,12.32,.155]);
    s.warp('class_front');draw(2);R.display(0,true);
    stats.packed=M.groups;stats.released=!M.target&&!B.back;
    return {shots,stats};
 });
 for(let [name,data] of Object.entries(results.shots))fs.writeFileSync(path.join(dir,name+'.jpg'),Buffer.from(data,'base64'));
 console.log(JSON.stringify(results.stats));
 const a=results.stats;
 fs.writeFileSync(path.join(dir,'signals.json'),JSON.stringify(a,null,2));
 if(errors.length)throw Error(errors.join('\n').slice(0,700));
 assert(a.packed>=7 && a.released && a.range.used>20 && a.range.pulls>0 && a.range.high>0 && Number.isFinite(a.range.peak));
 assert(a['01-hydro'].draw>0 && a['01-hydro'].events[0]>0 && !a['01-hydro'].error);
 assert(a['03-rest'].draw===0 && a['04-rain'].draw>0 && a['04-rain'].events[1]>0 && !a['04-rain'].error);
 console.log('CROWNS OK');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
