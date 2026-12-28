// Offline Playwright test. HTML=web/campus.html RENDER=tests/nets node src/tests/ballnets.cjs
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),{chromium}=require('playwright');
const exercise=require('./netscenario.cjs'),env=process.env,dir=env.RENDER||'tests/nets';
const pageURL=pathToFileURL(path.resolve(env.HTML||'web/campus.html'));
pageURL.searchParams.set('go','hoops');pageURL.searchParams.set('mode','day');pageURL.searchParams.set('q',env.Q||'1');
fs.mkdirSync(dir,{recursive:true});
(async()=>{
    const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan',
        '--ignore-gpu-blocklist','--disable-vulkan-surface','--enable-unsafe-webgpu','--disable-dev-shm-usage',
        '--disable-background-timer-throttling','--disable-renderer-backgrounding']});
    try{
        const page=await browser.newPage({offline:true,viewport:{width:1420,height:900}}),errors=[];
        page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,500));});
        page.on('pageerror',e=>errors.push(e.stack));
        page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());});
        await page.goto(pageURL.href,{timeout:60000});
        await page.waitForFunction(()=>window.ready||window.failed,null,{timeout:90000});
        const error=await page.evaluate(()=>window.failed||'');assert(!error,error);
        const {shots,...result}=await page.evaluate(exercise);
        for(const [key,data]of Object.entries(shots))fs.writeFileSync(path.join(dir,key+'.jpg'),Buffer.from(data.split(',')[1],'base64'));
        fs.writeFileSync(path.join(dir,'results.json'),JSON.stringify({...result,errors},null,2));
        console.log('Nets in WebGL',JSON.stringify(result));
        assert.equal(Object.keys(shots).length,9);assert.deepEqual(errors,[]);
    }finally{await browser.close();}
})().catch(e=>{console.error(e.stack);process.exitCode=1;});
