const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict'),zlib=require('node:zlib');
const env=process.env,out=env.RENDER||'tests/mapweather',root=path.resolve(env.DEST||'delivery');
fs.mkdirSync(out,{recursive:true});
(async()=>{
 const lib=await import('../client/airfield.mjs');
 const wind=new lib.AirField(zlib.gunzipSync(fs.readFileSync('web/assets/air.gz')));
 const b=await chromium.launch({channel:'chrome',headless:true,args:['--disable-dev-shm-usage']});
 try{
  const c=await b.newContext({viewport:{width:1480,height:990},offline:true,hasTouch:true,reducedMotion:'reduce'});
  const p=await c.newPage(),bad=[];
  p.on('pageerror',e=>bad.push(e.message));
  p.on('console',m=>{if(m.type()==='error')bad.push(m.text().slice(0,172))});
  p.setDefaultTimeout(10000);
  const snap=async n=>p.locator('#winds').screenshot({path:path.join(out,n+'.jpg'),quality:93});
  await p.goto(pathToFileURL(path.join(root,'打开校园.html')).href+'#winds');
  await p.waitForSelector('#winds[data-ready="1"]');
  await p.locator('#airBack').evaluate(u=>u.decode());
  await snap('campus');
  const stations=await p.evaluate(()=>C.anemos);
  await p.click('#airMotion');
  const a=()=>p.locator('#airTrace').evaluate(el=>el.toDataURL().slice(-5000));
  const at=await a();await p.waitForTimeout(290);assert.notEqual(await a(),at);
  await p.click('#airMotion');
  let report=[];
  for (const [deg,g,h] of [[0,0,.6],[45,3,1.6],[117,17,9.6],[270,5,6],[359,9,45.6],[135,7,1.6]]){
    let result=await p.evaluate(([d,g,h])=>{
      for(let [key,v] of [['airGrade',g],['airFrom',d],['airFloor',h]]){
        const el=document.getElementById(key);el.value=v;el.dispatchEvent(new Event(key==='airFloor'?'change':'input'))
      }
      return {values:Array.from(document.querySelectorAll('#airSpots small')).map(i=>i.textContent),href:document.getElementById('airVisit').href};
    },[deg,g,h]);
    wind.set(deg);const vals=stations.map(([id,,x,y])=>{const [u,v]=wind.lookup(x,y,h);return (Math.hypot(u,v)*lib.WINDS[g]).toFixed(1)});
    assert.deepEqual(result.values,vals);
    const qs=new URL(result.href).searchParams;
    assert.equal(+qs.get('dir'),deg);assert.equal(+qs.get('wind'),g);assert.equal(qs.get('go'),'spring');
    report.push([deg,g,h,vals]);if(g===17)await snap('high')
  }
  await p.click('#airSpots button:nth-child(6)');
  assert.ok((await p.getAttribute('#airVisit','href')).includes('go=track'));
  await p.tap('#airTrace');assert.equal(await p.textContent('#airStation'),'图上选点');
  await p.click('#sunPage');assert(await p.isHidden('#winds'));await p.click('#rainPage');assert.equal(await p.inputValue('#wxFrom'),'135');
  await p.tap('#airPage');await p.tap('#airSpots button:first-child');
  for(let w of [390,320,667,844,1024]){
    await p.setViewportSize({width:w,height:824});
    const width=await p.evaluate(()=>document.documentElement.scrollWidth);
    assert.equal(width,w,'layout '+w+'/'+width);
    if(w===390)await snap('mobile');
  }
  console.log('SE field',report[5].join(' '));
  assert.deepEqual(bad,[]);fs.writeFileSync(path.join(out,'report.json'),JSON.stringify(report));
  console.log('PASS 48 wind probes, calm, 17 and 359°, local/offline, streamlines, 6 layouts');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
