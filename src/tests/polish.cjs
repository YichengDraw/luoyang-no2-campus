const path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('url'),assert=require('assert/strict'),{chromium}=require('playwright');
const env=process.env,out=env.RENDER||'tests/gloss';
fs.mkdirSync(out,{recursive:true});
(async()=>{
 const b=await chromium.launch({headless:true,args:['--enable-gpu','--use-angle=vulkan','--enable-features=Vulkan','--ignore-gpu-blocklist','--disable-vulkan-surface','--disable-dev-shm-usage']});
 try{
  const p=await b.newPage({offline:true,viewport:{width:1280,height:768}}),errors=[];
  p.on('pageerror',e=>errors.push(String(e)));p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
  await p.goto(pathToFileURL(path.resolve(env.HTML||'web/dev.html')).href+'?go=food&q=2');
  await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:80000});
  const list=(env.SHOT||'dine,food,class_window,vinyl,dorm_wash,recording,spring,arrival:rain,food:day:0,food:rain:1,food:day:3').split(',');
  for(const item of list){
    const [id,mode='day',q='2']=item.split(':');
    const r=await p.evaluate(async({id,q,mode,bench})=>{
        const {R,sim}=game,gl=R.r.getContext(),C=R.camera;
        if(R.grade!==q)R.setQuality(q);
        if(mode!==R.mode)game.setPeriod(mode);
        await game.go(id);
        if(sim.spawn.id!==id)throw Error('Missing '+id);
        const PO=C.position.clone(),D=C.quaternion.clone();
        const start=R.floors.count,planes=[],images=[];
        const sync=()=>gl.readPixels(1,1,1,1,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(4));
        const shot=()=>R.canvas.toDataURL('image/jpeg',.958).split(',')[1];
        const results=[];
        if(bench)for(let phase=0;phase<6;phase++){
            const yes=[true,false,false,true,true,false][phase];R.floors.enabled=yes;
            C.quaternion.copy(D);C.position.copy(PO);
            R.display(0,true);let t=R.time;
            sync();let stamp=performance.now();
            for(let i=1;i<=23;i++){
                C.position.x=PO.x+i*.021;
                C.quaternion.copy(D);C.rotateY(.004*i);
                R.display(1/60);if(yes)planes.push(R.u.hasMirror.value);
            }
            sync();results.push([yes,+((performance.now()-stamp)/23).toFixed(3)]);
            if(phase<2)images.push(shot());R.time=t;
        }
        R.floors.enabled=true;C.position.copy(PO);C.quaternion.copy(D);R.display(0,true);
        for(let k=0;k<6;k++)R.display(0);
        return {id,q,mode,plane:R.u.hasMirror.value,types:[...new Set(planes)],count:R.floors.count-start,error:gl.getError(),results,images:[shot(),...images]};
    },{id,mode,q:+q,bench:+q===2&&['dine','food','class_window','vinyl'].includes(id)});
    r.images.forEach((data,i)=>fs.writeFileSync(path.join(out,id+'-'+mode+'-'+q+'-'+i+'.jpg'),Buffer.from(data,'base64')));
    delete r.images;console.log(JSON.stringify(r));
    assert.equal(r.error,0);if(r.results.length)assert.deepEqual(r.types,[3]);
    if(+q<2)assert.notEqual(r.plane,3);
    if(['spring','arrival'].includes(id))assert.equal(r.plane,1);
  }
  if(errors.length)throw Error(errors.join(' ').slice(0,930));
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
