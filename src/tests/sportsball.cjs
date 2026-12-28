// Offline WebGL detail and spin test on the Ubuntu build.
// HTML=web/campus.html RENDER=tests/ballskins SPIN=1 node src/tests/sportsball.cjs
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),{chromium}=require('playwright');
const env=process.env,dir=env.RENDER||'tests/ballskins',url=pathToFileURL(path.resolve(env.HTML||'web/campus.html'));
url.searchParams.set('go','basket');url.searchParams.set('mode','day');url.searchParams.set('q',env.Q||'1');
fs.mkdirSync(dir,{recursive:true});
(async()=>{
    const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan',
        '--ignore-gpu-blocklist','--disable-vulkan-surface','--enable-unsafe-webgpu','--disable-dev-shm-usage',
        '--disable-background-timer-throttling','--disable-renderer-backgrounding']});
    try{
        const page=await browser.newPage({offline:true,viewport:{width:1480,height:920}}),errors=[];
        page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,1000));});
        page.on('pageerror',e=>errors.push(e.stack));
        page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());});
        await page.goto(url.href,{timeout:60000});
        await page.waitForFunction(()=>window.ready||window.failed,null,{timeout:90000});
        const {shots,runs}=await page.evaluate((spin)=>{
            if(window.failed)throw Error(String(window.failed));
            const {sim:s,R}=window.game,cam=R.camera,shots={},runs=[];
            const canvas=document.createElement('canvas'),c=canvas.getContext('2d');
            const advance=n=>{while(n--)s.frame(1/60);};
            const round=n=>Math.round(n*10000)/10000;
            function photograph(key,ball,off){
                const p=ball.center;
                cam.position.set(p.x+off[0],p.y+off[1],p.z+off[2]);
                cam.up.set(0,0,1);cam.lookAt(p);R.setFov(46);
                cam.updateMatrixWorld(true);R.display(0,true);
                canvas.width=R.canvas.width;canvas.height=R.canvas.height;c.drawImage(R.canvas,0,0);
                shots[key]=canvas.toDataURL('image/jpeg',.975);
            }
            for(const [id,off,side] of [['hoops',[-.287,-.54,.221],0],['basket',[.24,-.552,.224],.72],['football',[-.208,-.506,.252],-.72]]){
                s.warp(id);advance(16);
                const b=s.selection,soccer=id==='football';
                if(b?.kind!==(soccer?'football':'basketball'))throw Error('Unexpected selection '+b?.kind);
                const mesh=b.obj.children[0],triangles=mesh.geometry.index.count/3;
                if(mesh.userData.face?.name!=='Panel grain')throw Error('Missing panel shader '+id);
                photograph(id+'-ground',b,off);
                s.use();advance(28);
                if(s.holding!==b)throw Error(id+' pickup');
                s.charge(true);advance(26);s.charge(false,side);
                const w=b.body.angvel(),q=b.obj.quaternion.clone();
                const expected=spin?-side*(soccer?31:17):0;
                if((spin||!side)&&Math.abs(w.z-expected)>.0001)throw Error(id+' spin '+w.z+' vs '+expected);
                advance(7);
                const q1=b.obj.quaternion,body=b.body.rotation();
                const turn=q.angleTo(q1);
                const mismatch=Math.max(...['x','y','z','w'].map(k=>Math.abs(q1[k]-body[k])));
                if(turn<.25||mismatch>.0001)throw Error('Mesh rotation mismatch '+id);
                photograph(id+'-spin',b,[.25,-.54,.081]);
                runs.push({id,proto:b.proto,triangles,turn:round(turn),sideSpin:round(w.z),mismatch});
                s.resetProp(b);advance(7);
            }
            return {shots,runs};
        },env.SPIN==='1');
        for(const [key,data]of Object.entries(shots))fs.writeFileSync(path.join(dir,key+'.jpg'),Buffer.from(data.split(',')[1],'base64'));
        fs.writeFileSync(path.join(dir,'results.json'),JSON.stringify({runs,errors},null,2));
        console.log('Sports balls',JSON.stringify(runs));
        assert.equal(Object.keys(shots).length,6);assert.deepEqual(errors,[]);
    }finally{await browser.close();}
})().catch(e=>{console.error(e.stack);process.exitCode=1;});
