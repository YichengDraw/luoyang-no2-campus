const path=require('path'),fs=require('fs'),{pathToFileURL}=require('url'),{chromium}=require('playwright'),assert=require('node:assert/strict'),env=process.env;
(async()=>{
 const b=await chromium.launch({headless:true,args:['--enable-gpu','--use-angle=vulkan','--enable-features=Vulkan','--ignore-gpu-blocklist','--disable-vulkan-surface','--disable-dev-shm-usage']});
 try{
  const p=await b.newPage({offline:true,viewport:{width:1280,height:768}}),errors=[];
  p.on('pageerror',e=>errors.push(String(e)));p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
  await p.goto(pathToFileURL(path.resolve(env.HTML)).href+'?go=piano&q=2');
  await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:80000});
  for(const id of (env.SHOT||'piano,tea,food,class_front,dorm_wash,gear,arrival,reading,scope').split(',')){
    const result=await p.evaluate(async(id)=>{
        const {R,sim}=game,C=R.camera,P=R.roomProbe,gl=R.r.getContext();
        const px=new Uint8Array(4),sync=()=>gl.readPixels(1,1,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);
        P.enabled=true;R.time=7;await game.go(id);for(let k=0;k<3;k++)R.display(1/60);
        const a=C.position.clone(),dir=a.clone().set(1,0,0).applyQuaternion(C.quaternion);
        const histogram=[],manual=[];
        for(let phase=0;phase<4;phase++){
            const active=[1,0,0,1][phase];P.enabled=!!active;
            C.position.copy(a);R.display(0,true);
            sync();const t0=performance.now();
            const n=32,at=P.renders;
            for(let i=0;i<n;i++){
                C.position.copy(a).addScaledVector(dir,.17*Math.sin(i*.147));
                R.display(1/60);
            }
            sync();histogram.push([active,+((performance.now()-t0)/n).toFixed(3),P.renders-at]);
        }
        C.position.copy(a);R.display(.01,true);
        for(let j=0;j<3;j++){
            const before=P.renders;
            sync();let stamp=performance.now();P.draw(true);sync();if(P.renders!==before)manual.push(+(performance.now()-stamp).toFixed(3));
        }
        return {id,histogram,manual,error:gl.getError(),origin:R.u.roomOrigin.value.w};
    },id);
    console.log(JSON.stringify(result));assert.equal(result.error,0);
  }
  const low=await p.evaluate(()=>{const R=game.R;R.setQuality(0);R.display(0,true);return !!R.roomProbe.target});
  assert.equal(low,false);assert.deepEqual(errors,[]);
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
