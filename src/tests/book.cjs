// Ubuntu browser test for the single-file DEV build, with networking off.
// RENDER=tests/book node src/tests/book.cjs
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),{chromium}=require('playwright');
const env=process.env,dir=env.RENDER||'tests/book';
const url=pathToFileURL(path.resolve(env.HTML||'web/campus.html'));
url.searchParams.set('go','lesson_book');url.searchParams.set('q',env.Q||'1');
fs.mkdirSync(dir,{recursive:true});

async function run(browser,mobile){
    const type=mobile?'touch':'desk',issues=[],size=mobile?{width:390,height:844}:{width:1440,height:900};
    const context=await browser.newContext({offline:true,isMobile:mobile,hasTouch:mobile,acceptDownloads:true,viewport:size});
    const p=await context.newPage(),cdp=mobile?await context.newCDPSession(p):null;
    p.setDefaultTimeout(14500);
    p.on('pageerror',e=>{console.error(e.stack);issues.push(e.message);});
    p.on('console',m=>{if(m.type()==='error'){issues.push(m.text().slice(0,2500));console.error(issues.at(-1));}});
    p.on('request',r=>{if(/^https?:/.test(r.url()))issues.push(r.url());});
    const key=k=>p.keyboard.press(k),press=k=>mobile?p.tap(k):p.click(k);
    const action=(cmd,k)=>mobile?press('[data-book="'+cmd+'"]'):key(k);
    const wait=n=>p.evaluate(async n=>{while(n--)await new Promise(requestAnimationFrame);},n);
    const screenshot=what=>p.screenshot({path:path.join(dir,type+'-'+what+'.jpg'),quality:97,timeout:30000});
    const state=()=>p.evaluate(()=>{
        const {sim:s,book:b}=game;
        return {proto:s.holding?.proto,aim:s.selection?.kind,mode:b?.phase,eligible:b?.eligible,active:b?.active,
            t:b?.position,page:b?.page,reading:s.inspecting,lift:b?.lift,eye:s.eye.toArray(),pose:s.holding?.obj.quaternion.toArray(),
            figure:b?.diagram,narrow:b?.narrow,hidden:document.querySelector('#bookTools')?.hidden};
    });
    const controls=async()=>{
        const bad=await p.evaluate(()=>Array.from(document.querySelectorAll('#bookTools button,#interact,#sport'))
            .filter(b=>{
                const rect=b.getBoundingClientRect();
                if(!rect.width||!rect.height)return false;
                return rect.left<-.1||rect.top<0||rect.right>innerWidth+.1||rect.bottom>innerHeight+.1||
                    !b.contains(document.elementFromPoint(rect.left+rect.width/2,rect.top+rect.height/2));
            }).map(v=>v.dataset.book||v.id));
        assert.deepEqual(bad,[],'A control is obstructed or off-screen');
    };
    const page=async i=>{
        await p.waitForFunction(i=>game.book.phase==='read'&&game.book.page===i&&!game.book.drag,i);
        await wait(6);await controls();
        const st=await state();assert.equal(st.narrow,mobile);assert.equal(st.t,i);
    };
    const pose=()=>p.evaluate(()=>{
        const {book:b,sim:s,R}=game;
        const {sheets,fly}=b.book;
        R.display(0,true);
        // Check the actual corners of the recto and of the verso after it
        // has turned. A reversed normal or mirrored page changes this order.
        const corners=(m,back)=>{
            const attr=m.geometry.attributes.position;
            const n=m.geometry.parameters.widthSegments;
            const project=i=>{
                const v=s.eye.clone().fromBufferAttribute(attr,i).applyMatrix4(m.matrixWorld).project(R.camera);
                return [Math.round((1+v.x)*.5*innerWidth),Math.round((1-v.y)*.5*innerHeight)];
            };
            const last=attr.count-1;
            return (back?[n,0,last,last-n]:[0,n,last-n,last]).map(project);
        };
        return {left:corners(b.page?sheets[b.page-1]:fly,true),right:corners(sheets[b.page],false),
            hidden:s.holding.obj.children.every(o=>!o.visible),inWorld:R.effects.children.includes(b.model.root)};
    });
    const verifyPose=async diagram=>{
        const r=await pose();assert.ok(r.hidden&&r.inWorld);
        const sets=mobile?[diagram?r.left:r.right]:[r.left,r.right];
        for(const [lt,rt,lb,rb] of sets){
            assert.ok(rt[0]>lt[0]+100&&rb[0]>lb[0]+100&&lb[1]>lt[1]+155&&rb[1]>rt[1]+155,'Book orientation incorrect');
            for(const [x,y] of [lt,rt,lb,rb])assert.ok(x>0&&x<size.width&&y>0&&y<size.height,'Paper clipped '+JSON.stringify(r));
        }
        return r;
    };
    const figure=async i=>{
        if(!mobile)return;
        await action('figure');await wait(20);assert.ok((await state()).figure);
        await verifyPose(true);await screenshot('diagram'+i);
        await action('figure');await wait(14);
    };
    const swipe=async()=>{
        const {width:w,height:h}=size,x=Math.round(w*.77),y=Math.round(h*.54),delta=Math.round(Math.min(w,h)*.277);
        const touch=(type,x)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:x?[{x,y,id:2}]:[]});
        if(mobile){await touch('touchStart',x);await touch('touchMove',x-delta);}
        else{await p.mouse.move(x,y);await p.mouse.down();await p.mouse.move(x-delta,y,{steps:5});}
        await wait(3);
        const bent=await p.evaluate(()=>{
            const b=game.book,p=b.book.sheets[0].geometry.attributes.position;
            let r=0,length=0;
            for(let i=1;i<=44;i++){
                length+=Math.hypot(p.getX(i)-p.getX(i-1),p.getZ(i)-p.getZ(i-1));
                r=Math.max(r,p.getZ(i));
            }
            return {length,r,t:b.position};
        });
        assert.ok(Math.abs(bent.length-.1835)<1e-5&&bent.r>.14&&bent.t>.4&&bent.t<.5,'Paper did not bend correctly '+JSON.stringify(bent));
        await screenshot('curl');
        if(mobile)await touch('touchEnd');else await p.mouse.up();
        return bent;
    };
    try{
        await p.goto(url.href,{timeout:66000});await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:90000});
        const count=await p.evaluate(()=>{
            if(window.failed)throw Error(window.failed);
            if(!game.book)throw Error('Expose book on window.game in DEV');
            const books=game.sim.byType.book.filter(a=>a.proto==='te-handbook');
            return [books.length,books.filter(a=>a.origin.x<0).length,books.filter(a=>a.origin.x>45).length,books.filter(a=>a.origin.x>30&&a.origin.x<40).length];
        });
        assert.deepEqual(count,[5,3,1,1],'five blue books across classroom, reading area and faculty lounge');await p.waitForFunction(()=>game.sim.selection?.proto==='te-handbook');
        await (mobile?press('#interact'):key('e'));await wait(6);
        assert.equal((await state()).eligible,false);
        await p.evaluate(()=>{window.sampleBook=game.sim.holding;});
        await (mobile?press('#sport'):key('j'));await p.waitForFunction(()=>game.book.ready);
        await wait(28);await controls();await screenshot('cover');
        assert.equal((await state()).active,false);
        await action('open','b');await page(0);
        const positions=await verifyPose(false);await screenshot('page1');await figure(1);
        const bent=await swipe();await page(1);await verifyPose(false);await screenshot('page2');await figure(2);
        await action('next','ArrowRight');await page(2);await verifyPose(false);await screenshot('page3');await figure(3);
        const save=p.waitForEvent('download');
        await key('k');const photo=path.join(dir,type+'-photo.png');await (await save).saveAs(photo);
        assert.ok(fs.statSync(photo).size>16000);
        await action('prev','ArrowLeft');await page(1);
        await action('cover','b');await p.waitForFunction(()=>!game.book.active);await wait(3);
        const folded=await state();assert.ok(folded.reading&&folded.eligible);
        await action('open','b');await page(0);
        await action('hold','j');await p.waitForFunction(()=>!game.book.active&&!game.sim.inspecting);await wait(9);
        assert.equal((await state()).proto,'te-handbook');await screenshot('hand');
        await (mobile?press('#sport'):key('j'));await p.waitForFunction(()=>game.book.ready);
        await action('open','b');await page(0);await action('desk','r');
        await p.waitForFunction(()=>!game.sim.holding&&!game.book.active);await wait(8);
        const returned=await p.evaluate(()=>{
            const a=window.sampleBook;
            return {distance:a.center.distanceTo(a.origin),visible:a.obj.children.every(m=>m.visible),hidden:document.querySelector('#bookTools').hidden};
        });
        assert.ok(returned.distance<.014&&returned.visible&&returned.hidden,JSON.stringify(returned));await screenshot('desk');
        await p.evaluate(()=>game.go('sancai'));await p.waitForFunction(()=>game.sim.selection?.kind==='artifact');
        await (mobile?press('#interact'):key('e'));await wait(4);await (mobile?press('#sport'):key('j'));await wait(6);
        const vessel=await state();assert.ok(vessel.reading&&!vessel.active&&!vessel.eligible&&vessel.hidden);
        await p.evaluate(()=>{game.book.update(9);});assert.ok(await p.evaluate(()=>!game.book.book));
        assert.deepEqual(issues,[]);
        console.log('PASS',type,'cover · three sections · curl · reverse · photo · grip · desktop return · artifact',
            JSON.stringify({positions,bent,returned}));
    }catch(e){
        console.error(type,await state().catch(()=>null),issues.slice(0,2));await screenshot('failure').catch(()=>{});throw e;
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

