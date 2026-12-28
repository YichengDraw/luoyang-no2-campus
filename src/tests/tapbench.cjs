// Run in an Ubuntu DEV build. This checks each reachable valve from a
// standing location and measures the local-to-world jet/sink registration.
const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('node:path');
const {pathToFileURL}=require('node:url'),fs=require('node:fs'),env=process.env;
const out=env.RENDER||'tests/tapbench';fs.mkdirSync(out,{recursive:true});
const url=pathToFileURL(path.resolve(env.HTML||'web/campus.html'));
url.searchParams.set('go','lab_taps');url.searchParams.set('q',env.Q||'2');
(async()=>{
    const b=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan',
        '--ignore-gpu-blocklist','--disable-vulkan-surface','--disable-dev-shm-usage','--disable-background-timer-throttling']});
    try{
        const p=await b.newPage({offline:true,viewport:{width:+(env.W||1490),height:+(env.H||930)}});
        const errors=[];p.on('pageerror',e=>errors.push(e.stack));
        p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,1500));});
        p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());});
        await p.goto(url.href,{timeout:70000});await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:120000});
        const state=await p.evaluate(async()=>{
            if(window.failed)throw Error(window.failed);
            const {R,sim:s,fx,command}=game,C=R.camera,U=s.taps.units;
            const labs=U.filter(v=>v.a.lab),wash=U.filter(v=>v.a.area.includes('六人间'));
            const tea=U.find(v=>v.a.area.includes('教师发展中心'));
            const V=s.eye.constructor,world=(a,x,y,z)=>new V(a.p[0]+x*Math.cos(a.rz)-y*Math.sin(a.rz),
                a.p[1]+x*Math.sin(a.rz)+y*Math.cos(a.rz),a.p[2]+z);
            const res={checked:0,count:U.length,labs:labs.length,unreached:[],shots:{},units:[],angles:[],reach:[]};
            const aim=a=>{
                const d=a.center.clone().sub(s.eye);
                s.yaw=Math.atan2(-d.x,d.y);s.pitch=Math.atan2(d.z,Math.hypot(d.x,d.y));
                s.frame(1/60);return s.choose()===a;
            };
            const stand=a=>{
                const H=a.lab?.753:.56;
                for(const [x,y] of [[0,-1.403],[0,1.403],[.13,-1.39],[.13,1.39],[-.2,-1.44],[-.2,1.44],[0,-1.20]]){
                    s.at(world(a,x,y,H));s.frame(1/60);s.frame(1/60);
                    if(aim(a)&&!s.flying){res.reach.push(s.eye.toArray());return true;}
                }
                return false;
            };
            const tick=n=>{for(let i=0;i<n;i++)s.taps.update(1/120);};
            const snap=(name,a,eye,target,fov)=>{
                C.position.copy(world(a,...eye));C.up.set(0,0,1);C.lookAt(world(a,...target));C.updateMatrixWorld(true);
                R.setFov(fov);R.weather?.update(.016,C.position);fx.update(.016);
                R.display(1/60,true);
                res.shots[name]=R.canvas.toDataURL('image/jpeg',.985).split(',')[1];
            };
            const address=(v,b,feature='lever')=>{
                const target=world(v.a,...b.port[feature]),d=target.sub(s.eye);
                s.yaw=Math.atan2(-d.x,d.y);s.pitch=Math.atan2(d.z,Math.hypot(d.x,d.y));
                s.frame(1/60);
                const label=(b.flow.open?'关闭':'打开')+b.port.tag;
                return s.choose()===v.a&&s.taps.select(v)===b&&s.prompt()===label;
            };
            const rack=labs.find(v=>Math.abs(v.a.p[0]-48.848)<.002&&Math.abs(v.a.p[1]-73.787)<.002&&Math.abs(v.a.p[2]-5.345)<.002);
            if(!rack)throw Error('Missing lab_taps workstation');
            const {a:trio,ports}=rack;
            res.start=s.eye.toArray();
            const start=s.eye.clone();
            const snapDesk=name=>snap(name,trio,[.855,-.282,.666],[-.136,-.01,-.081],43);
            const snapClose=name=>snap(name,trio,[.038,-.551,.28],[-.158,.0,-.147],47);
            const snapFilm=name=>snap(name,trio,[-.15,-.32,.257],[-.243,-.012,-.408],35);
            snapDesk('station');
            for(const i of [1,0,2]){
                const b=ports[i];
                if(!address(rack,b))throw Error('Start cannot select '+i+' '+s.prompt()+' '+s.eye.toArray());
                command('use');tick(86);
                if(!b.flow.open||Math.abs(b.angle-Math.PI/2)>.0001)throw Error('Handle '+i);
                if(i===1){
                    if(ports[0].flow.open||ports[2].flow.open||rack.flow.film>0)throw Error('Leaking valve');
                    snapClose('side');
                }
            }
            snapDesk('all');snapClose('all-close');snapFilm('all-film');
            res.triple=ports.map(b=>{
                const f=b.flow,m=b.shape.mesh;m.updateMatrixWorld(true);
                const gap=new V(f.x,f.y,f.z).applyMatrix4(m.matrixWorld).distanceTo(world(trio,...b.port.tip));
                return {tag:b.port.tag,angle:b.angle,flight:f.flight,film:f.film,bed:b.shape.bed===rack.shape.bed,
                    grid:b.shape.owner,hit:f.hit,flux:f.water.at(-1),gap};
            });
            res.turn=[];
            for(const i of [0,2,1]){
                const b=ports[i];
                if(!address(rack,b,'tip'))throw Error('Start tip misses '+i+' '+s.prompt());
                command('use');tick(18);
                res.turn.push(ports.map(q=>[q.flow.open,q.angle,q.flow.water.at(-1)]));
                if(i===0)snapClose('shut-upper');
                tick(173);
                if(b.flow.active||b.flow.plops!==2||Math.abs(b.flow.emitted-b.flow.drained)>1e-6)throw Error('Shutdown '+i);
            }
            res.startDrift=start.distanceTo(s.eye);
            res.stationDry=ports.every(b=>!b.flow.active&&!b.audio&&!b.shape.mesh.visible&&b.angle===0);
            snapDesk('dry');
            res.valves=0;res.reaim=0;
            for(const v of labs){
                if(!stand(v.a)){res.unreached.push(v.a.p);continue;}
                for(const b of v.ports){
                    const tail=b.flow.plops;
                    if(!address(v,b))throw Error('Misses '+v.a.p+' '+b.port.tag+' '+s.prompt());
                    command('use');b.flow.update(.71);
                    if(!v.a.on||b.flow.film<10||!b.flow.open)throw Error('No first flow '+v.a.p);
                    if(!address(v,b,'tip'))res.reaim++;
                    if(!address(v,b))throw Error('Cannot close '+v.a.p);
                    command('use');b.flow.update(2.13);
                    if(v.a.on||b.flow.active||b.flow.plops-tail!==2)throw Error('No first shutoff '+v.a.p);
                    res.valves++;
                }
                res.checked++;
            }
            const examples=[['wash',wash[0]],['tea',tea],['lab',labs.find(v=>v.a.rz<.01)],
                ['bio',labs.find(v=>v.a.rz>2.8)]];
            for(const [name,v] of examples){
                const {a,flow:f}=v;
                if(!stand(a))throw Error('Cannot stand by '+name);
                const plops=v.flow.plops,fragments=v.flow.fragments;
                command('use');tick(95);
                if(!a.on||!v.shape?.mesh.visible)throw Error('No live water for '+name);
                const m=v.shape.mesh;
                m.updateMatrixWorld(true);
                const source=new V(f.x,f.y,f.z).applyMatrix4(m.matrixWorld);
                const gap=source.distanceTo(world(a,...a.spout));
                res.units.push({name,gap,film:f.film,spray:f.drops.length,water:f.water.at(-1),hit:f.hit,
                    angle:a.ports?v.angle:a.lab?a.obj.rotation.y:a.obj.rotation.x,sink:m.position.toArray(),draw:v.shape.geo.drawRange.count});
                if(a.lab){
                    snap(name,a,[-.007,-.915,.69],[-.222,0,-.087],54);
                    if(name==='lab')snap('lab-jet',a,[-.052,-.463,.395],[-.227,-.028,-.331],27);
                }else{
                    snap(name,a,[.172,-.935,.272],[0,-.138,-.158],51);
                    if(name==='wash')snap('impact',a,[.11,-.433,-.024],[0,-.206,-.338],36);
                }
                if(!aim(a))throw Error('Cannot aim for closing '+name);
                command('use');tick(30);
                if(name==='wash')snap('tail',a,[.104,-.636,.097],[0,-.168,-.202],45);
                tick(7);
                if(name==='wash')snap('lip',a,[.074,-.453,-.173],[0,-.184,-.092],31);
                tick(23);
                if(name==='wash')snap('fall',a,[.10,-.733,.137],[0,-.189,-.20],42);
                tick(310);
                res.angles.push([+a.on,+f.active,f.plops-plops,f.fragments-fragments,Math.abs(f.emitted-f.drained),+v.shape.mesh.visible]);
            }
            return res;
        });
        for(const [k,jpg] of Object.entries(state.shots))fs.writeFileSync(path.join(out,k+'.jpg'),Buffer.from(jpg,'base64'));
        delete state.shots;fs.writeFileSync(path.join(out,'checks.json'),JSON.stringify(state,null,2));
        console.log('Targeted',state.valves,'redirects',state.reaim,'arrival',state.start,'drift',state.startDrift,'group dry',state.stationDry);
        console.log('Valves',state.count,'labs',state.labs,'standing failures',state.unreached.length,JSON.stringify(state.unreached.slice(0,3)));
        console.log('Positions',state.units.map(o=>[o.name,o.gap,+o.film.toFixed(2)]),'shutdown',state.angles);
        assert.deepEqual(errors,[]);assert.equal(state.count,87);assert.equal(state.checked,84);assert.equal(state.labs,84);assert.equal(state.unreached.length,0);
        for(const a of state.units)assert(a.gap<.00001&&a.film>10&&a.spray>0&&a.water>.98&&Math.abs(a.angle)>.38);
        for(const [on,active,tail,cuts,vol,shown] of state.angles)assert(!on&&!active&&tail===2&&cuts>0&&vol<1e-6&&!shown);
        assert.equal(state.valves,252);assert.equal(state.reaim,0);assert(state.stationDry&&state.startDrift<.07);
        assert(state.triple.length===3&&state.triple.filter(b=>b.grid).length===1);
        assert(state.triple.every(b=>b.bed&&b.gap<1e-5&&b.film>10&&b.flux>.98&&Math.abs(b.angle-Math.PI/2)<1e-6));
        console.log('PASS · 84 lab stations with three independent valves, washroom and tea, exact outlet and drain, interrupted column, residuals, dry stop.');
    }finally{await b.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});

