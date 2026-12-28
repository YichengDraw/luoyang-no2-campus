// Ubuntu / WebGL2. Uses the real Rapier player, snow shader, visible surface
// and rain height atlas in a DEV=1 build. No network or browser audio needed.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),{chromium}=require('playwright');
const env=process.env,dir=env.RENDER||'tests/snow',q=+(env.Q||1);
const file=pathToFileURL(path.resolve(env.HTML||'web/campus.html'));
file.searchParams.set('go','axis');file.searchParams.set('mode','day');file.searchParams.set('q',String(q));
fs.mkdirSync(dir,{recursive:true});
(async()=>{
    const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan',
        '--ignore-gpu-blocklist','--disable-vulkan-surface','--disable-dev-shm-usage',
        '--disable-background-timer-throttling','--disable-renderer-backgrounding']});
    try{
        const ctx=await browser.newContext({offline:true,viewport:{width:1440,height:900}});
        const p=await ctx.newPage(),errors=[];
        p.on('console',m=>{if(m.type()==='error'){console.error(m.text().slice(0,3600));errors.push(m.text().slice(0,220));}});
        p.on('pageerror',e=>{console.error(e.stack);errors.push(e.message);});
        p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());});
        await p.goto(file.href,{timeout:60000});
        await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:80000});
        const r=await p.evaluate(()=>{
            if(window.failed)throw Error(window.failed);
            const {sim:s,R,splash:f,fx}=game,w=R.weather,pack=f.snow;
            const result={quality:R.grade,images:{},changes:{},counts:{},dry:{},mask:{},samples:[]};
            const gl=R.r.getContext();
            result.maxUnits=gl.getParameter(gl.MAX_TEXTURE_IMAGE_UNITS);
            result.programs=()=>R.r.info.programs.map(p=>[p.name,gl.getProgramParameter(p.program,gl.LINK_STATUS)]);
            const tick=(dt=1/60)=>{w.update(dt,s.eye);s.frame(dt);fx.update(dt);f.update(dt)};
            const wait=n=>{while(n--)tick()};
            const go=id=>{s.quietInput();s.warp(id);wait(9)};
            const set=id=>{w.set(id);wait(3)};
            const round=n=>Math.round(n*1000)/1000;
            const src=R.r.domElement,canvas=document.createElement('canvas');canvas.width=src.width;canvas.height=src.height;
            const draw=canvas.getContext('2d',{willReadFrequently:true});
            const capture=(name,eye,target,fov=68)=>{
                if(eye){
                    const c=R.camera;
                    c.position.set(...eye);c.lookAt(...target);
                    c.updateMatrixWorld(true);R.setFov(fov);
                }
                R.display(0,true);
                draw.drawImage(src,0,0);
                if(name)result.images[name]=canvas.toDataURL('image/jpeg',.95);
                return draw.getImageData(0,0,src.width,src.height).data;
            };
            const compare=(name,a,b)=>{
                let changed=0,peak=0;
                for(let i=0;i<a.length;i+=4){
                    const delta=Math.max(Math.abs(a[i]-b[i]),Math.abs(a[i+1]-b[i+1]),Math.abs(a[i+2]-b[i+2]));
                    if(delta>6)changed++;
                    peak=Math.max(peak,delta);
                }
                result.changes[name]={changed,peak};
            };
            const close=(key,m)=>{
                const c=m.kind==='wheel'?[m.x+1.08,m.y-.32,m.z+.55]:[m.x+.236,m.y-.54,m.z+.571];
                const all=capture(key,c,[m.x,m.y,m.z],71);
                const win=pack.u.snowWindow.value,saved=win.z;win.z=0;
                const orig=capture(null);win.z=saved;
                compare(key,all,orig);
            };
            go('axis');result.dry.lazy=!pack.tracks;capture('clear');
            set('snow');
            const atlas=pack.tracks;
            result.depth=round(pack.balance.depth);
            result.canopy=round(atlas.sample(8.01,16.034,2));
            const walk=n=>{s.keys.KeyW=true;wait(n);s.quietInput()};
            walk(138);
            const steps=atlas.marks.filter(m=>m.kind==='step');
            result.counts.walk=steps.length;result.samples=steps.slice(-4);
            if(steps.length){
                close('shoe',steps.at(-2)||steps.at(-1)); close('single',steps.at(-1));
                const m=steps.at(-1);
                capture('trail',[m.x+.46,m.y+.74,m.z+1.24],[m.x+.14,m.y-1.06,m.z],84);
            }
            s.quietInput();go('track');const previous=atlas.marks.length;walk(84);
            result.counts.track=atlas.marks.length-previous;
            if(result.counts.track)close('track',atlas.marks.at(-2));
            go('football');const prev=atlas.marks.length;walk(94);
            result.counts.turf=atlas.marks.length-prev;
            if(result.counts.turf)close('turf',atlas.marks.at(-2));
            go('bike');s.mount(s.actionAt('bicycle'));
            s.keys.KeyW=true;s.keys.ShiftLeft=true;wait(106);s.keys.KeyA=true;wait(27);s.quietInput();
            const tyre=atlas.marks.filter(m=>m.kind==='wheel');
            result.counts.tyres=tyre.length;
            if(tyre.length){
                const m=tyre[Math.max(0,tyre.length-7)];
                close('wheel',m);
                capture('turn',[m.x+1.36,m.y-.86,m.z+1.65],[m.x,m.y,m.z],86);
            }
            s.dismount(true);go('arrival');w.setRate(0);wait(7);
            const samples=[['north',-.97,.6],['entry',-.96,-5],['pool',0,12.76]];
            for(const [id,x,y] of samples)result.mask[id]=pack.exposed(x,y,0);
            const before=atlas.marks.length;walk(147);
            result.counts.gate=atlas.marks.length-before;
            result.counts.roof=atlas.marks.slice(before).filter(m=>!pack.exposed(m.x,m.y,m.z)).length;
            capture('gate',[-1,-7.1,1.62],[.2,3.6,1.18],82);
            go('museum');const museum=atlas.marks.length;walk(79);
            result.counts.museum=atlas.marks.length-museum;
            go('axis');set('flurry');capture('flurry',[2.5,19,1.58],[3,32,1.56],81);
            set('snow');capture('snow',[2.5,19,1.58],[3,32,1.56],81);
            set('after');go('axis');
            const eye=[2.65,20.5,.93],look=[2.61,23.94,.20];
            const a=capture('rain-end',eye,look,75);
            const check=()=>{let n=0;for(let i=0;i<51;i++)for(let j=0;j<76;j++){
                const x=-4+i*.16,y=17+j*.15;
                const face=f.ground.at(x,y);
                if(face&&f.waterAt(x,y,face.z))n++;
            }return n};
            const wet=check();w.update(960,s.eye);f.update();
            const b=capture('rain-dry',eye,look,75);
            result.dry.sun=round(pack.balance.sun);result.dry.ambient=round(pack.balance.ambient);
            result.dry.wet=[wet,check()];compare('drain',a,b);
            set('clear');result.dry.finalMode=pack.balance.mode;
            result.dry.finalMarks=atlas.marks.length;
            const version=pack.u.snowMap.value.version;walk(27);
            result.dry.uploads=pack.u.snowMap.value.version-version;
            result.samplers=0;result.maxFrag=0;
            const tex=new Set([gl.SAMPLER_2D,gl.SAMPLER_3D,gl.SAMPLER_CUBE,gl.SAMPLER_2D_ARRAY,gl.SAMPLER_2D_SHADOW]);
            for (const {program} of R.r.info.programs){
                let count=0,fragCount=0;
                for(let i=0;i<gl.getProgramParameter(program,gl.ACTIVE_UNIFORMS);i++){
                    const u=gl.getActiveUniform(program,i);
                    if(tex.has(u.type)){
                        count+=u.size;
                        if(!['materials','uFlow'].includes(u.name))fragCount+=u.size;
                    }
                }
                result.samplers=Math.max(count,result.samplers);result.maxFrag=Math.max(fragCount,result.maxFrag);
            }
            result.unlinked=result.programs().filter(z=>!z[1]);delete result.programs;
            return result;
        });
        for(const [name,img] of Object.entries(r.images))fs.writeFileSync(path.join(dir,name+'.jpg'),Buffer.from(img.split(',')[1],'base64'));
        delete r.images;
        fs.writeFileSync(path.join(dir,'test.json'),JSON.stringify(r,null,2));
        delete r.samples;
        console.log(JSON.stringify(r));
        assert.deepEqual(errors,[]);assert.deepEqual(r.unlinked,[]);
        assert.equal(r.dry.lazy,true);assert.equal(r.dry.finalMode,0);assert.equal(r.dry.finalMarks,0);assert.equal(r.dry.uploads,0);
        assert.ok(r.maxFrag<=16);assert.equal(r.mask.pool,false);assert.equal(r.mask.north,false);assert.equal(r.mask.entry,true);
        assert.equal(r.counts.roof,0);assert.equal(r.counts.museum,0);
        assert.ok(r.counts.walk>=2&&r.counts.track>=1&&r.counts.turf>=1&&r.counts.tyres>=2);
        for(const key of ['shoe','track','turf','wheel','drain'])assert.ok(r.changes[key].changed>112&&r.changes[key].peak>8,key);
        assert.ok(r.dry.wet[0]>r.dry.wet[1]);
        console.log('PASS Q='+q+' real steps, tyres, roof, wet film, snow-to-clear, WebGL');
    }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
