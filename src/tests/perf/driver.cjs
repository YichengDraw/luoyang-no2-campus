const {pathToFileURL}=require('node:url'),path=require('node:path'),fs=require('node:fs'),{chromium}=require('playwright'),env=process.env;
const defaults=['arrival','spring','class_front','class_notes','class_window','sash','teach_corridor','dorm_wash','reading','food','gym','track','director','overall'];
async function run(job){
    const output=env.RENDER||'tests/profile';fs.mkdirSync(output,{recursive:true});
    const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan','--ignore-gpu-blocklist','--disable-vulkan-surface','--disable-dev-shm-usage','--disable-background-timer-throttling','--disable-renderer-backgrounding']});
    const p=await browser.newPage({isMobile:!!env.MOBILE,hasTouch:!!env.MOBILE,viewport:{width:+(env.W||1280),height:+(env.H||768)},offline:true});const errors=[];
    p.on('pageerror',e=>errors.push(e.stack));p.on('console',m=>{if(m.type()==='error')errors.push(m.text());if(m.text().includes('Built campus'))console.log(m.text());});
    try{
        await p.goto(pathToFileURL(path.resolve(env.HTML)).href+'?go=arrival&q='+(env.Q||2));
        await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:75000});
        if(await p.evaluate(()=>window.failed))throw Error('Boot failed');
        const {views,device}=await p.evaluate(()=>{const {R}=game,g=R.r.getContext();return {views:game.views.map(v=>v.id),device:g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)};});
        console.log(device,views.length);
        const cases=(env.SHOT==='all'?views:env.SHOT?.split(',')||defaults),all=[];
        for(const item of cases){
            const [id,mode=env.MODE||'day',qs=env.Q||'2']=item.split(':'),q=Number(qs);
            const result=await p.evaluate(job,{id,mode,q,steps:+(env.N||10),count:+(env.COUNT||2),moves:!!env.MOVE,save:!!env.SAVE,debug:!!env.DEBUG,variant:env.VAR||'',skip:env.SKIP||''});
            if(errors.length)throw Error(errors.slice(0,3).join('\n').slice(0,1800));
            if(result.images){for(const [suffix,img] of Object.entries(result.images))fs.writeFileSync(path.join(output,[id,mode,q,suffix].join('-')+'.png'),Buffer.from(img,'base64'));delete result.images;}
            all.push(result);console.log(JSON.stringify(result));
        }
        fs.writeFileSync(path.join(output,'summary.json'),JSON.stringify(all));
    }finally{await browser.close()}
}
module.exports=job=>run(job).catch(e=>{console.error(e);process.exitCode=1});
