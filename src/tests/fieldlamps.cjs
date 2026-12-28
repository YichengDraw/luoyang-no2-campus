// Offline WebGL2 smoke tests for the playing surfaces and directional glare.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),{chromium}=require('playwright');
const env=process.env,dir=env.RENDER||'tests/fieldlamps',q=+(env.Q||1);
const file=pathToFileURL(path.resolve(env.HTML||'web/campus.html'));
file.searchParams.set('go','track');file.searchParams.set('mode','day');file.searchParams.set('q',String(q));
fs.mkdirSync(dir,{recursive:true});
(async()=>{
    const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan',
        '--ignore-gpu-blocklist','--disable-vulkan-surface','--disable-dev-shm-usage',
        '--disable-background-timer-throttling','--disable-renderer-backgrounding']});
    try{
        const ctx=await browser.newContext({offline:true,viewport:{width:1280,height:800}});
        const p=await ctx.newPage(),errors=[];
        p.on('console',m=>{if(m.type()==='error'){console.error(m.text().slice(0,3600));errors.push(m.text().slice(0,220));}});
        p.on('pageerror',e=>{console.error(e.stack);errors.push(e.message);});
        p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());});
        await p.goto(file.href,{timeout:60000});
        await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:80000});
        const r=await p.evaluate(()=>{
            if(window.failed)throw Error(window.failed);

            const {R,sim:s,fx,splash:f}=game,gl=R.r.getContext(),layer=R.u.pitchLayer;
            const result={quality:R.grade,images:{},changes:{},layer:layer.value,depth:R.u.patterns.value.image.depth};
            const halo=R.fieldHalos;
            if(!halo)throw Error('Missing lamp heads');
            result.emitters=halo.geometry.index.count/6;
            result.gl=gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info')?.UNMASKED_RENDERER_WEBGL||gl.RENDERER);
            const set=(period,place)=>{
                if(R.mode!==period)R.period(period);
                s.quietInput();s.warp(place);
                for(let i=0;i<4;i++){R.weather.update(1/60,s.eye);s.frame(1/60);fx.update(1/60);f.update(1/60)}
                R.display(0,true);
            };
            const src=R.r.domElement,canvas=document.createElement('canvas');canvas.width=src.width;canvas.height=src.height;
            const draw=canvas.getContext('2d',{willReadFrequently:true});
            const capture=(key,field,glare)=>{
                layer.value=field?result.layer:-1;halo.material.visible=glare;
                R.display(0,true);draw.drawImage(src,0,0);
                if(key)result.images[key]=canvas.toDataURL('image/jpeg',.96);
                return draw.getImageData(0,0,src.width,src.height).data;
            };
            const diff=(name,a,b)=>{
                let changed=0,peak=0,light=0,old=0,count=0,clipped=0;
                for(let i=0;i<a.length;i+=4){
                    let d=Math.max(Math.abs(a[i]-b[i]),Math.abs(a[i+1]-b[i+1]),Math.abs(a[i+2]-b[i+2]));
                    peak=Math.max(peak,d);if(d>6)changed++;
                    if(a[i]>252&&a[i+1]>252&&a[i+2]>252)clipped++;
                    if(i>a.length*.57&&i<a.length*.95){
                        count++;
                        light+=a[i]*.213+a[i+1]*.715+a[i+2]*.072;
                        old+=b[i]*.213+b[i+1]*.715+b[i+2]*.072;
                    }
                }
                const round=a=>Math.round(a*10)/10;
                result.changes[name]={changed,peak,clipped,low:[round(old/count),round(light/count)]};
            };
            const compare=(name,eye,target,fov=72)=>{
                const c=R.camera;c.position.set(...eye);c.lookAt(...target);c.updateMatrixWorld(true);R.setFov(fov);
                capture(null,false,false);const a=capture(name+'-base',false,false);
                const b=capture(name+'-field',true,false);diff(name,b,a);
                const h=capture(name,true,true);diff(name+'-halo',h,b);
            };
            const sprint=name=>compare(name,[84.704,151.21,1.666],[85.27,214.8,-.88],80);
            set('day','track');sprint('sun');
            set('blue','track');sprint('track');
            compare('beam',[104.1,160,1.72],[76.9,138,15.69],58);
            compare('window',[66.45,121.0,4.58],[76.9,138,15.69],56);
            compare('back',[71.17,132.73,15.258],[76.9,138,15.69],43);
            compare('parallel',[81.11,144.09,13.919],[76.78,138.092,15.051],44);
            compare('flood',[82.52,141.906,15.819],[76.78,138.092,15.051],44);
            set('blue','football');
            compare('football',[126.73,238.82,1.666],[125.36,252.43,-.235],78);
            compare('field',[70.016,267.6,6.36],[214.0532,132.4655,-25.1353],62.5248);
            compare('overhead',[137.2,220.63,149.85],[133.,194.,0.],79);
            set('blue','arrival');
            compare('gate',[-1.62,-7.7,1.62],[0,8.35,2.8],72);
            set('gold','track');sprint('gold');
            result.error=gl.getError();
            result.programs=R.r.info.programs.length;
            result.unlinked=R.r.info.programs.filter(p=>!gl.getProgramParameter(p.program,gl.LINK_STATUS)).map(p=>p.name);
            return result;
        });
        for(const [name,img] of Object.entries(r.images))fs.writeFileSync(path.join(dir,name+'.jpg'),Buffer.from(img.split(',')[1],'base64'));
        delete r.images;
        fs.writeFileSync(path.join(dir,'test.json'),JSON.stringify(r,null,2));
        console.log(JSON.stringify(r));
        assert(!errors.length&&r.error===0&&!r.unlinked.length);
        assert.equal(r.emitters,16);
        assert.equal(r.layer,r.depth-1);
        for(const k of ['gate','sun','gate-halo','sun-halo','back-halo','window-halo'])assert.equal(r.changes[k].changed,0,k);
        for(const k of ['track','football','field'])assert(r.changes[k].changed>15000,k);
        assert(r.changes['beam-halo'].changed>125);
    }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
