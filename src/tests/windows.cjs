// On the Ubuntu host, after DEV=1 node src/client/pack.cjs:
// RENDER=tests/windows node src/tests/windows.cjs
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),{chromium}=require('playwright');
const env=process.env,dir=env.RENDER||'tests/windows';
const url=pathToFileURL(path.resolve(env.HTML||'web/campus.html'));
url.searchParams.set('go','lesson');url.searchParams.set('q',env.Q||'1');
fs.mkdirSync(dir,{recursive:true});

async function run(browser,mobile){
    const name=mobile?'touch':'desk',errors=[];
    const context=await browser.newContext({offline:true,hasTouch:mobile,isMobile:mobile,
        viewport:mobile?{width:390,height:844}:{width:1440,height:890}});
    const p=await context.newPage();p.setDefaultTimeout(15500);
    p.on('pageerror',e=>{errors.push(e.message);console.error(e.stack);});
    p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,1200));});
    p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());});
    const use=()=>mobile?p.tap('#interact'):p.keyboard.press('e');
    const shot=tag=>p.screenshot({path:path.join(dir,name+'-'+tag+'.jpg'),quality:96,timeout:40000});
    const frames=n=>p.evaluate(async n=>{while(n--)await new Promise(requestAnimationFrame);},n);
    const approach=async sign=>{
        await p.evaluate(sign=>{
            const {sim:s,views}=game;
            s.warp({...views.find(v=>v.id==='class_window'),eye:[-46.48,38.742,10.20],
                target:[-46.514+.203*sign,39.20,10.236],mode:'walk',fov:78});
        },sign);
        await frames(4);
    };
    const sample=()=>p.evaluate(()=>{
        const {windows:w,sim:s}=game;
        const b=w.bays.find(b=>Math.hypot(b.x+46.514,b.y-39.2,b.z-8.58)<.025);
        if(!b)throw Error('Missing the classroom window next to the sample desks');
        const l=b.leaves[1];
        const solid=(x,z)=>!!s.world.castRay({origin:{x:b.x+x,y:b.y-.302,z:b.z+z},dir:{x:0,y:1,z:0}},
            .56,true,undefined,0x0002ffff,s.col,s.body);
        const changes=w.bays.flatMap(b=>b.leaves).filter(a=>a!==l).flatMap(a=>a.rows)
            .filter(({x,y,data,k})=>x!==data.array[k]||y!==data.array[k+1]).length;
        return {count:w.bays.length,active:w.bays.filter(a=>a.active).length,
            aim:w.prompt(),overlay:document.querySelector('#interact').lastElementChild.textContent,
            t:l.t,goal:l.goal,moving:w.moving.size,
            same:w.pick()?.leaf===l,selection:s.selection?.kind,flying:s.flying,eye:s.eye.toArray(),changes,
            panes:[solid(0,1.82),solid(.91,1.82),solid(-.91,1.82),solid(0,2.971),solid(0,.726)],
            body:l.body?.translation().x-b.x,
            shifts:l.rows.map(({x,y,data,k})=>[data.array[k]-x,data.array[k+1]-y]),
            sound:[w.openFactor(s.eye),w.openFactor([b.x,b.y-1.8,b.z+1.63]),
                w.openFactor([b.x,b.y-4,b.z+1.63]),w.openFactor([b.x,b.y-.52,b.z+5.83])]};
    });
    const toggle=async sign=>{
        await use();await frames(3);
        await p.waitForFunction(sign=>{
            const w=game.windows;
            return !w.moving.size&&(sign===0?!w.open.size:[...w.open].some(l=>l.t===sign));
        },sign);
        await frames(2);
        const v=await sample();
        assert.equal(v.t,sign);assert.equal(v.changes,0,'A different sash moved');
        assert.equal(v.active,1,'Only the classroom in use needs new colliders');
        assert.deepEqual(v.panes,[!sign,true,true,true,true],'Glass, side panes, upper light and sill');
        assert.equal(v.shifts.length,9,'Glass, verticals, seals, pulls and rails');
        assert.ok(Math.abs(v.body+.718*sign)<.00015,'Sliding collider and pane disagree');
        for(const [dx,dy] of v.shifts){
            assert.ok(Math.abs(dx+.718*sign)<.00015&&Math.abs(dy+(sign?.037:0))<.00015,'A frame part detached');
        }
        if(sign){
            assert.equal(v.aim,'合上窗扇');assert.equal(v.sound[0],1);
            assert.ok(v.sound[1]>0&&v.sound[1]<1);assert.deepEqual(v.sound.slice(2),[0,0]);
        }else assert.deepEqual(v.sound,[0,0,0,0]);
        return v;
    };
    // Send the very same physical basketball at the same point, once with
    // an opening and once with a closed pane. Move the player out of its way.
    const ball=()=>p.evaluate(()=>{
        const {sim:s,windows:w}=game;
        s.warp('class_front');
        const a=s.actionAt('basketball');
        a.body.setTranslation({x:-46.514,y:38.675,z:10.51},true);
        a.body.setLinvel({x:0,y:3.87,z:.08},true);
        a.body.setAngvel({x:0,y:0,z:0},true);
        let furthest=-99;
        for(let i=0;i<25;i++){w.update(1/90);s.frame(1/90);furthest=Math.max(furthest,a.center.y-39.2);}
        const result={furthest,vy:a.body.linvel().y};
        s.resetProp(a);s.frame(1/60);return result;
    });
    try{
        await p.goto(url.href,{timeout:65000});
        await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:95000});
        const count=await p.evaluate(()=>{
            if(window.failed)throw Error(window.failed);
            if(!game.windows)throw Error('Expose windows on window.game in the DEV build');
            return game.windows.bays.length;
        });
        assert.equal(count,66,'60 regular and 6 study classrooms');
        for(const [key,kind] of [['lesson','screen'],['lesson_light','switch'],['lesson_book','book']]){
            await p.evaluate(key=>game.go(key),key);await frames(3);
            assert.deepEqual(await p.evaluate(()=>[game.sim.selection?.kind,game.windows.prompt()]),[kind,'']);
        }
        await approach(1);const before=await sample();
        assert.ok(before.same&&!before.flying);assert.equal(before.aim,'向左推窗');assert.equal(before.active,0);
        assert.deepEqual(before.panes,[true,true,true,true,true]);
        const miss=await p.evaluate(()=>{
            const {sim:s,windows:w}=game,old=s.forward.clone(),out=[];
            for(const target of [[-46.514,39.20,11.55],[-45.60,39.20,10.35],[-46.51,38.10,10.14]]){
                s.forward.fromArray(target).sub(s.eye).normalize();out.push(w.prompt());
            }
            s.forward.copy(old);return out;
        });
        assert.deepEqual(miss,['','',''],'Upper, fixed and opposite panes are not interactive');
        await shot('closed');const left=await toggle(1);await shot('left');
        const through=await ball();assert.ok(through.furthest>.28&&through.vy>0,'Open window blocks a ball');
        await approach(1);assert.equal((await sample()).aim,'合上窗扇');
        await toggle(0);const rebound=await ball();
        assert.ok(rebound.furthest<-.06&&rebound.vy<0,'Closed sash allowed penetration');
        await approach(-1);assert.equal((await sample()).aim,'向右推窗');
        await toggle(-1);await shot('right');
        await toggle(0);const end=await sample();assert.deepEqual(end.shifts,before.shifts);
        assert.deepEqual(errors,[]);
        console.log('PASS',name,count*3,'sashes · both runners · side panes · operating hardware · ball · sound',
            JSON.stringify({through,rebound,sound:left.sound,eye:left.eye}));
    }catch(e){
        console.error(name,errors.slice(0,3),await sample().catch(()=>null));
        await shot('failure').catch(()=>{});throw e;
    }finally{await context.close();}
}
(async()=>{
    const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan',
        '--ignore-gpu-blocklist','--disable-vulkan-surface','--enable-unsafe-webgpu','--disable-dev-shm-usage',
        '--disable-background-timer-throttling','--disable-renderer-backgrounding']});
    try{
        for(const mobile of env.MOBILE===undefined?[false,true]:[env.MOBILE==='1'])await run(browser,mobile);
    }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});

