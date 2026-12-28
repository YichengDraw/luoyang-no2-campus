// Linux, DEV=1. HTML=web/campus.html RENDER=tests/circuit36 node src/tests/circuit.cjs
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),{chromium}=require('playwright');
const env=process.env,dir=env.RENDER||'tests/circuit36';
const url=pathToFileURL(path.resolve(env.HTML||'web/campus.html'));
url.searchParams.set('go','circuit');url.searchParams.set('q',env.Q||'1');
fs.mkdirSync(dir,{recursive:true});
async function run(browser,mobile){
    const name=mobile?'touch':'desk',errors=[];
    const context=await browser.newContext({offline:true,hasTouch:mobile,isMobile:mobile,
        viewport:mobile?{width:390,height:844}:{width:1440,height:890}});
    const p=await context.newPage();p.setDefaultTimeout(20000);
    p.on('pageerror',e=>{errors.push(e.message);console.error(e.stack);});
    p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,800));});
    p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());});
    const frames=n=>p.evaluate(async n=>{while(n--)await new Promise(requestAnimationFrame);},n);
    const shot=tag=>p.screenshot({path:path.join(dir,name+'-'+tag+'.jpg'),quality:97,timeout:40000});
    const sample=()=>p.evaluate(()=>{
        const {sim:s}=game;
        const a=s.byType.circuit?.[0];
        if(!a?.circuit)throw Error('Missing the series circuit action');
        const c=a.circuit,b=c.state;
        const point=(obj,u,v,w)=>obj.localToWorld(a.center.clone().set(u,v,w));
        const proj=p=>{const q=p.clone().project(s.camera);return [(1+q.x)*innerWidth/2,(1-q.y)*innerHeight/2];};
        const pivot=point(c.needle,0,0,0),tip=point(c.needle,0,0,a.radiusM);
        const t=a.tiltOpen,contact=point(a.obj,a.reach*Math.cos(t),0,a.reach*Math.sin(t));
        const bulbs=a.bulbs.map(x=>proj(point(c.root,...x)));
        const r=proj(point(c.root,a.bulbs[0][0]+.020,...a.bulbs[0].slice(1)))[0]-bulbs[0][0];
        return {count:s.byType.circuit.length,selected:s.selection?.kind,
            label:document.querySelector('#interact').lastElementChild.textContent,
            closed:b.closed,current:b.current,power:b.power,indication:b.indication,
            light:c.light.visible,angle:b.angle,contactHeight:contact.z-a.p[2],
            bulbs,r,tip:proj(tip),pivot:proj(pivot),eye:s.eye.toArray(),at:s.spawn.id,flying:s.flying};
    });
    const use=async closed=>{
        if(mobile)await p.tap('#interact');else await p.keyboard.press('e');
        await p.waitForFunction(closed=>{
            const s=game.sim.byType.circuit[0].circuit.state;
            return !s.active&&s.closed===closed;
        },closed);
        await frames(3);
        const state=await sample();
        assert.equal(state.selected,'circuit');assert.equal(state.closed,closed);
        assert.equal(state.light,closed);
        assert.equal(state.label,closed?'断开电路':'合上刀闸');
        assert.ok(Math.abs(state.power-(closed?.90:0))<1e-6);
        assert.ok(Math.abs(state.indication-(closed?.30:0))<1e-6);
        assert.equal(state.current,state.indication);
        assert.ok(closed?Math.abs(state.contactHeight)<.0001:state.contactHeight>.07);
        return state;
    };
    // Verify the pixels in each handset/desktop capture as well as the model.
    // Measure two independent lamp disks and the red line on the printed dial.
    const read=async (bytes,state)=>p.evaluate(async ({data,s})=>{
        const blob=new Blob([Uint8Array.from(atob(data),v=>v.charCodeAt(0))],{type:'image/jpeg'});
        const image=await createImageBitmap(blob);
        const canvas=document.createElement('canvas');canvas.width=image.width;canvas.height=image.height;
        const ctx=canvas.getContext('2d');ctx.drawImage(image,0,0);
        const k=canvas.width/innerWidth;
        const patch=([u,v],radius)=>{
            const r=Math.max(2,Math.round(radius*k)),x=Math.round(u*k),y=Math.round(v*k);
            const pixels=ctx.getImageData(x-r,y-r,r*2+1,r*2+1).data;
            let brightness=0,red=0,count=0;
            for(let j=-r;j<=r;j++)for(let i=-r;i<=r;i++){
                if(i*i+j*j>r*r)continue;
                const ix=4*((j+r)*(2*r+1)+i+r),[a,b,c]=pixels.slice(ix,ix+3);
                brightness+=(a+b+c)/3;red=Math.max(red,a-Math.max(b,c));count++;
            }
            return {brightness:brightness/count,red};
        };
        const bulbs=s.bulbs.map(x=>patch(x,s.r).brightness);
        const reds=[.33,.45,.55,.65,.77,.86].map(t=>patch(s.tip.map((x,i)=>x*t+s.pivot[i]*(1-t)),3).red);
        return {bulbs,red:reds.reduce((a,b)=>a+b,0)/reds.length};
    },{data:bytes.toString('base64'),s:state});
    try{
        await p.goto(url.href,{timeout:65000});
        await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:95000});
        await p.evaluate(()=>{if(window.failed)throw Error(window.failed);});
        await frames(7);
        if(mobile){
            const portrait=await sample();
            assert.equal(portrait.selected,'circuit');
            await shot('portrait');
            await p.setViewportSize({width:915,height:477});await frames(6);
        }
        const off=await sample();
        assert.equal(off.at,'circuit');assert.equal(off.flying,false);assert.equal(off.count,1);
        assert.equal(off.selected,'circuit');assert.equal(off.label,'合上刀闸');assert.equal(off.current,0);
        const dark=await read(await shot('open'),off);
        const on=await use(true);
        const bright=await read(await shot('closed'),on);
        const after=await use(false);await shot('reset');
        const gain=bright.bulbs.map((v,i)=>v-dark.bulbs[i]);
        const report={off,on,after,dark,bright,gain,errors};
        fs.writeFileSync(path.join(dir,name+'.json'),JSON.stringify(report,null,2));
        console.log(name,'circuit',JSON.stringify({current:on.current,watts:on.power,gain,red:[dark.red,bright.red]}));
        assert.ok(gain.every(x=>x>9),'Both bulbs must visibly brighten');
        assert.ok(dark.red>16&&bright.red>16,'Needle must be visible at 0 and 0.30 A');
        assert.ok(on.tip[0]-off.tip[0]>24,'Needle did not sweep the dial');
        assert.ok(Math.hypot(...after.tip.map((x,i)=>x-off.tip[i]))<3,'Needle did not return to zero');
        assert.deepEqual(errors,[]);
    }catch(e){
        console.error(name,errors.slice(0,3),await sample().catch(()=>null));
        await shot('failure').catch(()=>{});throw e;
    }finally{await context.close();}
}
(async()=>{
    const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan',
        '--ignore-gpu-blocklist','--disable-vulkan-surface','--enable-unsafe-webgpu','--disable-dev-shm-usage',
        '--disable-background-timer-throttling','--disable-renderer-backgrounding']});
    try{for(const m of env.MOBILE===undefined?[false,true]:[env.MOBILE==='1'])await run(browser,m);}
    finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
