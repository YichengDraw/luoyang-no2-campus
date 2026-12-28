const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const {chromium}=require('playwright');
const e=process.env;
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan',
   '--ignore-gpu-blocklist','--disable-vulkan-surface','--disable-dev-shm-usage','--disable-background-timer-throttling','--disable-renderer-backgrounding']});
 const p=await browser.newPage({viewport:{width:1280,height:768},offline:true}),errors=[];
 p.on('pageerror',m=>errors.push(m.stack));
 p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,1500));});
 try{
   await p.goto(pathToFileURL(path.resolve(e.HTML)).href+'?go=spring&q=2&mode=rain');
   await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:75000});
   const result=await p.evaluate(async()=>{
     const {sim,R,fx,views}=game,g=R.r.getContext(),C=R.camera,rain=fx.rain;
     const exposures=[],samples=[];
     for(const v of views){
       C.position.fromArray(v.eye);
       const {x,y,z}=C.position;
       rain.cover.update(C.position);
       const sky=R.probe(x,y,z),top=rain.cover.at(x,y);
       exposures.push([v.id,+sky.toFixed(2),+z.toFixed(2),+top.toFixed(2)]);
     }
     const loc={outdoorStairs:[22.38,291.42,2.93],street:[-1.62,-7.7,1.62],canopy:[-1.07,-.72,1.58],bridge:[2,81,1.61],upperDeck:[2,81,10.17],
       roof:[-48,31.5,22.77],desk:[-50,35,10.2],track:[84.84,151.21,1.22],walk:[2.36,24.2,1.36],terrace:[-22.08,30.32,10.2],
       steps:[-37.54,24.88,10.2],dining:[53.3,300.24,2.1],fountain:[3.48,11.45,1.61]};
     for(const [id,eye] of Object.entries(loc)){
        C.position.fromArray(eye);rain.update();
        const a=rain.spray.geometry.attributes;
        const o={id,top:+rain.cover.at(...eye).toFixed(3),floor:0,raised:0,lip:0,stepHits:0,uncovered:0,match:0,mismatch:0,foreign:0,walk:0};
        for(let k=0;k<rain.count;k++){
            const i=4*k,x=a.position.getX(i),y=a.position.getY(i),z=a.position.getZ(i);
            if(a.impact.getY(i)>0){o.lip++;continue;}
            const h=rain.cover.at(x,y);
            if(h>.066){
                o.raised++;
                if(id==='outdoorStairs'&&x>20.9&&x<23.87&&y>289.38&&y<294){
                    const k=Math.round((y-289.50653)/.27306);
                    if(k>=0&&k<17&&Math.abs(z-(.165165+.165167*k))<.003)o.stepHits++;
                }
                if(Math.abs(rain.cover.landing(x,y)-z)<.003)o.match++;
                else o.mismatch++;
                if(Math.abs(z-(eye[2]-1.61))<.26)o.walk++;
            }else{
                o.floor++;
                const v=sim.splash.ground.at(x,y);
                if(v?.wet&&Math.abs(v.z-z)<.002)o.match++;
                else o.mismatch++;
            }
            if(h<z+.01)o.uncovered++;
            if(z>eye[2]+.5)o.foreign++;
        }
        samples.push(o);
     }
     for(const id of ['arrival','class_front','class_window','track','spring']){
       await game.go(id);R.display(0,true);
     }
     const types=new Set(['SAMPLER_2D','SAMPLER_CUBE','SAMPLER_3D','SAMPLER_2D_SHADOW','SAMPLER_2D_ARRAY',
       'SAMPLER_2D_ARRAY_SHADOW','SAMPLER_CUBE_SHADOW','INT_SAMPLER_2D','INT_SAMPLER_3D','INT_SAMPLER_CUBE',
       'INT_SAMPLER_2D_ARRAY','UNSIGNED_INT_SAMPLER_2D','UNSIGNED_INT_SAMPLER_3D','UNSIGNED_INT_SAMPLER_CUBE',
       'UNSIGNED_INT_SAMPLER_2D_ARRAY'].map(k=>g[k]));
     const usages=[];
     for(const rec of R.r.info.programs){
        const p=rec.program;
        const shaders=g.getAttachedShaders(p);
        const fs=shaders.find(sh=>g.getShaderParameter(sh,g.SHADER_TYPE)===g.FRAGMENT_SHADER);
        const vs=shaders.find(sh=>g.getShaderParameter(sh,g.SHADER_TYPE)===g.VERTEX_SHADER);
        const frag=fs?g.getShaderSource(fs):'',vertex=vs?g.getShaderSource(vs):'';
        let total=0,fragment=0,vert=0,names=[];
        for(let i=0;i<g.getProgramParameter(p,g.ACTIVE_UNIFORMS);i++){
            const u=g.getActiveUniform(p,i);
            if(!types.has(u.type))continue;
            total+=u.size;const key=u.name.replace('[0]','');
            names.push(key);
            const token=new RegExp('\\b'+key+'\\b');
            if(token.test(frag))fragment+=u.size;
            if(token.test(vertex))vert+=u.size;
        }
        if(total)usages.push({fragment,vert,total,names});
     }
     game.setPeriod('day');fx.update(.016);
     const dryOff=!rain.visible;
     game.setPeriod('rain');R.setQuality(0);fx.update(.016);R.display(0,true);
     const low={spray:rain.spray.visible,vertices:rain.traces.geometry.drawRange.count};
     return {dryOff,low,samples,views:exposures.length,indoor:exposures.filter(t=>t[1]<.28).length,
       possibleGaps:exposures.filter(t=>t[1]<.28&&t[2]>t[3]+.1),programs:usages.length,
       byFrag:usages.sort((a,b)=>b.fragment-a.fragment)[0],byTotal:usages.sort((a,b)=>b.total-a.total)[0],
       rain:usages.find(a=>a.names.includes('rainHeight')),
       pool:usages.find(a=>a.names.includes('poolField')),limit:g.getParameter(g.MAX_TEXTURE_IMAGE_UNITS)};
   });
   fs.mkdirSync(e.RENDER,{recursive:true});fs.writeFileSync(path.join(e.RENDER,'checks.json'),JSON.stringify(result,null,1));
   const {samples,byTotal,...rest}=result;
   console.log(JSON.stringify(rest));for(const s of samples)console.log(JSON.stringify(s));
   assert(result.dryOff&&!result.low.spray);assert(result.rain&&result.rain.fragment>0&&result.byFrag.fragment<=16);
   assert(!result.pool.names.includes('rainHeight'));assert(!samples.some(x=>x.mismatch));
   assert(samples.some(s=>s.id==='upperDeck'&&s.walk>0)&&samples.some(s=>s.id==='roof'&&s.walk>0));
   assert.deepEqual(errors,[]);console.log('PASS');
 }finally{if(errors.length)console.error(errors.slice(0,3));await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
