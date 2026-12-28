// Frame-driven offline pass for the calibrated flight. Only the WebGL buffer is recorded.
const fs=require('node:fs'),http=require('node:http'),path=require('node:path'),{once}=require('node:events');
const {execFileSync}=require('node:child_process'),{chromium}=require('playwright');
const env=process.env,source=env.HTML||'web/film.html',w=+(env.W||1920),h=+(env.H||1080),q=+(env.Q||3);
const scale=+(env.SS||1),quality=+(env.JPEG||.98);
const out=env.OUT||'out/frames',per=+(env.PER||0),start=+(env.START||0),stop=+(env.STOP||5760),warm=+(env.WARM||4);
const here=name=>path.join(__dirname,name);
const data=JSON.parse(execFileSync(env.PYTHON||'python',[here('paths.py')],{maxBuffer:10e6})),fps=data.fps;
const wanted=(env.TAKES||'').split(',').filter(Boolean),samples=+(env.PREVIEW||0);
const skip=(env.SKIP??'').split(',').filter(Boolean).map(Number);
fs.mkdirSync(out,{recursive:true});
const file=j=>path.join(out,String(j).padStart(6,'0')+'.jpg');
let selected=data.cuts.filter(c=>!skip.includes(c.key)&&c.start<stop&&c.end>start&&(!wanted.length||wanted.includes(c.name)||wanted.includes(String(c.slot))));
if(env.SUN)selected=require(here('noon.cjs')).cuts(selected);
if(env.DETAIL==='1'){
    for(const cut of selected){
        if(cut.name==='sandplay'){
            // Keep the village and river at the centre of the sand table in focus.
            for(const p of cut.frames)p[7]=Math.hypot(p[3]-p[0],p[4]-p[1],p[5]-p[2]);
        }
        if(cut.name==='sancai'){
            // Set focus between the two forward pieces and the plate stand.
            cut.f=5.6;
            for(const p of cut.frames)p[7]=.53*p[7]+.47*Math.hypot(p[3]-p[0],p[4]-p[1],p[5]-p[2]);
        }
    }
}
for(const c of selected){
    const a=Math.max(c.start,start)-c.start,b=Math.min(c.end,stop)-c.start;
    const head=per?Math.max(a,Math.floor((a+b-per)/2)):a;
    c.order=samples?Array.from({length:samples},(_,i)=>Math.round(a+(b-1-a)*(samples===1?.5:i/(samples-1)))):Array.from({length:per?Math.min(b-a,per):b-a},(_,i)=>head+i);
}
for(const c of selected)c.order=c.order.filter(j=>!fs.existsSync(file(c.start+j)));
const expect=selected.reduce((n,c)=>n+c.order.length,0);
if(!expect){console.log('All selected frames are complete');process.exit(0)}
if(!per&&!samples&&!wanted.length&&!env.START&&!env.STOP&&!env.FULL)throw Error('Use FULL=1 for production');
fs.mkdirSync(path.dirname(out),{recursive:true});
const t0=Date.now(),ts=()=>((Date.now()-t0)/1e3).toFixed(2);
const log=(...a)=>console.log(ts(),...a);
async function main(){
    let frames=0,bytes=0;
    const server=http.createServer(async(req,res)=>{
        if(req.method==='GET'&&req.url.startsWith('/film')){
            res.setHeader('content-type','text/html; charset=utf-8');fs.createReadStream(source).pipe(res);
        }else if(req.method==='POST'&&req.url.startsWith('/frame/')){
            const j=Number(req.url.split('/')[2]);
            if(!Number.isInteger(j)||j<0||j>=data.cuts.at(-1).end)throw Error('Frame index '+j);
            const stream=[];
            for await(const chunk of req)stream.push(chunk);
            const bytesFrame=Buffer.concat(stream);
            if(bytesFrame.length<8000||bytesFrame[0]!==255||bytesFrame[1]!==216||bytesFrame.at(-1)!==217)throw Error('JPEG '+j);
            fs.writeFileSync(file(j)+'.part',bytesFrame);fs.renameSync(file(j)+'.part',file(j));
            frames++;bytes+=bytesFrame.length;res.end();
            if(frames%72===0)log('frame',j,'done',frames+'/'+expect,'avg',((Date.now()-t0)/1000/frames).toFixed(3),'s/frame');
        }else{res.statusCode=204;res.end()}
    });
    server.listen(0,'127.0.0.1');await once(server,'listening');
    const url='http://127.0.0.1:'+server.address().port+'/film?go=gate&mode=day&q='+q;
    const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan',
        '--ignore-gpu-blocklist','--disable-vulkan-surface','--disable-dev-shm-usage',
        '--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows']});
    try{
        const p=await browser.newPage({viewport:{width:w*scale,height:h*scale},deviceScaleFactor:1});
        p.on('console',m=>{if(m.type()==='error')console.error(m.text().slice(0,800));else if(m.text().startsWith('MOV'))log(m.text())});
        p.on('pageerror',e=>console.error(e.stack));
        await p.addInitScript(()=>{const raf=requestAnimationFrame.bind(window);window.requestAnimationFrame=cb=>window.ready?0:raf(cb)});
        await p.goto(url,{timeout:60000});
        await p.waitForFunction(()=>window.ready||window.failed,null,{polling:100,timeout:95000});
        log('ready',w,h,q,expect);
        await p.addScriptTag({path:here('actors.js')});
        if(selected.some(c=>c.name==='hoops'||c.name==='circuit')){
            const root=env.SNAPSHOT==='1'?__dirname:(env.MOVIE_SRC||'src');
            const ball=fs.readFileSync(root+'/film/basket.json','utf8');
            const sw=fs.readFileSync(root+'/film/contact.json','utf8');
            await p.addScriptTag({content:'window.movieBall='+ball+';window.movieSwitch='+sw});
            await p.addScriptTag({path:here('extras.js')});
        }
        await p.evaluate(o=>Object.assign(window,o),{filmOptics:env.DOF!=='0',filmKeys:env.KEYS==='1',filmDetail:env.DETAIL==='1'});
        await p.addScriptTag({path:here('optical.js')});
        if(env.SUN)await require(here('noon.cjs')).install(p);
        const exposure=Number(env.EXPOSE||1),shutter=Number(env.SHUTTER||.205);
        if(!Number.isInteger(exposure)||exposure<1||!(shutter>=0&&shutter<=1))throw Error('EXPOSE must be a positive integer, SHUTTER must be in [0,1].');
        if(exposure>1)await p.addScriptTag({path:here("shutter.js")});
        const begin=Date.now();
        await p.evaluate(async({selected,w,h,fps,warm,scale,quality,exposure,shutter})=>{
            if(window.failed)throw Error(window.failed);
            const {R,sim:s,fx,splash,windows}=game;
            const gl=R.r.getContext(),camera=R.camera;
            if(gl.drawingBufferWidth!==w*scale||gl.drawingBufferHeight!==h*scale)throw Error('Drawing buffer '+gl.drawingBufferWidth+'x'+gl.drawingBufferHeight);
            console.log('MOV '+gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info')?.UNMASKED_RENDERER_WEBGL||gl.RENDERER));
            const raw=R.r.domElement,canvas=scale===1?raw:document.createElement('canvas');
            let down;
            if(scale!==1){
                canvas.width=w;canvas.height=h;
                down=canvas.getContext('2d',{alpha:false});
                down.imageSmoothingEnabled=true;down.imageSmoothingQuality='high';
            }
            const save=async(j)=>{
                if(down)down.drawImage(raw,0,0,w,h);
                const image=await new Promise(resolve=>canvas.toBlob(resolve,'image/jpeg',quality));
                if(!image)throw Error('Blob '+j);
                const response=await fetch('/frame/'+j,{method:'POST',body:image});
                if(!response.ok)throw Error('Frame '+j);await response.text();
            };
            const draw=(c,j,dt,instant,pose=c.frames[j],tick=j)=>{
                const [x,y,z,a,b,d,fov]=pose;
                if(c.name==='cascade')dt*=.25;
                s.time+=dt;
                s.eye.set(x,y,z);camera.position.set(x,y,z);camera.lookAt(a,b,d);camera.updateMatrixWorld(true);
                if(Math.abs(R.fov-fov)>1e-5)R.setFov(fov);
                if(typeof window.actFilm==='function')window.actFilm(game,c,tick,dt);
                R.weather.update(dt,s.eye);fx.update(dt);splash.update(dt);s.taps.update(dt);
                window.aimFilm?.(game,c,j,pose);
                R.display(dt,instant);
            };
            const expose=exposure>1?window.runShutter(game,draw,exposure,shutter,fps):(c,j)=>draw(c,j,1/fps,false);
            for(const c of selected){
                if(!c.order.length)continue;
                if(R.mode!==c.mode)R.period(c.mode);
                s.quietInput();s.warp(c.id);s.frame(1/60);R.invalidate();
                s.fountain=true;
                R.time=R.weather.time=(c.start+c.order[0])/fps;
                R.lens.history=0;
                const tasks=[];
                if(typeof window.beginFilm==='function')window.beginFilm(game,c);
                for(let n=0;n<warm;n++)draw(c,c.order[0],1/60,n===0);
                gl.finish();const a=performance.now();
                for(const j of c.order){
                    expose(c,j);
                    tasks.push(save(c.start+j));
                    if(tasks.length>=3)await tasks.shift();
                }
                await Promise.all(tasks);
                const err=gl.getError();if(err)throw Error('WebGL '+err);
                const secs=(performance.now()-a)/1000;
                console.log('MOV '+c.slot+' '+c.name+' '+c.order.length+' '+secs.toFixed(2)+'s '+(c.order.length/secs).toFixed(2)+' fps');
            }
        },{selected,w,h,fps,warm,scale,quality,exposure,shutter});
        if(frames!==expect)throw Error('Failed encoding '+frames+'/'+expect);
        const elapsed=(Date.now()-begin)/1000;
        log('done',out,frames,(frames/elapsed).toFixed(2),'fps',Math.round(elapsed/frames*5760),'s projected');
    }finally{
        await browser.close();server.close();
    }
}
main().catch(e=>{console.error(String(e.stack));process.exitCode=1});
