// Dynamics of the PP laboratory sink and the enamel basin. SI, except mL.
import assert from 'node:assert/strict';
import {TapFlow,slices} from '../client/tapflow.js';
const basin={sink:[0,-.244,-.363],spout:[0,-.182,-.092]};
const pp={lab:true,sink:[-.369,.040,-.443],spout:[-.231,0,.052]};
const wing=s=>({...pp,spout:[-.162,.103*s,-.142]});
const g=9.80665;
let worst=0,samples=0,paths=0,outlets=0,wallContacts=0;
function near(a,b,e=1e-9){assert(Math.abs(a-b)<e,a+' vs '+b);}
function budget(f){
    const mass=f.sheet.particles.reduce((s,q)=>s+q.vol,0);
    near(mass,f.film,1e-7);
    const err=Math.abs(f.emitted-(mass+f.inFlight+f.drained));
    worst=Math.max(err,worst);
    assert(err<2e-8);
    samples++;
}
function audit(cfg){
    const f=new TapFlow(cfg,814);
    const inside=(x,y)=>cfg.lab?(x>-.135&&x<.315&&y>-.220&&y<.140):(Math.abs(x)<.245&&Math.abs(y)<.170);
    if(cfg.lab)for(let i=0;i<48;i++){
        const t=i*Math.PI/24;
        near(f.sheet.floor(.036*Math.cos(t),.036*Math.sin(t)),0);
    }
    f.stream.forEach((p,i)=>{
        const t=f.tick*i;
        near(p.x,f.x+f.ux*t);near(p.y,f.y+f.uy*t);near(p.z,f.z-1.08*t-g*t*t/2);
        near(p.velocity,1.08+g*t);
        near(1e6*Math.PI*p.radius*p.radius*Math.hypot(p.velocity,f.ux,f.uy),98);
        if(i<slices)assert(p.z>f.sheet.floor(p.x,p.y));
    });
    near(f.hit.z,f.sheet.floor(f.hit.x,f.hit.y));
    f.set(true);
    let wet=0,cuts=0,plops=0,air=0;
    const shut=Math.floor(1.1/f.tick);
    for(let i=0;i<Math.ceil(3.0/f.tick);i++){
        if(i===shut)f.set(false);
        const old=f.drops.map(p=>[p,p.x,p.y,p.z,p.vz,p.age,p.vx,p.vy]);
        const before=f.drained;
        let exit=0;
        for(const q of f.sheet.particles){
            assert(inside(q.x,q.y));
            if(q.age+f.tick>.012&&Math.hypot(q.x,q.y)<f.sheet.radius){
                exit+=q.vol;outlets++;
            }
        }
        f.update(f.tick);
        budget(f);
        near(f.drained-before,exit);
        if(i<slices){assert(f.film===0&&f.drained===0);}
        if(i===shut-1){
            assert(f.water.every(x=>x===1));wet=f.film;assert(wet>10);
        }
        if(i===shut+Math.floor(.166/f.tick))assert(!f.lever&&f.water[0]<.079&&f.water.at(-1)>.75);
        for(const [p,x,y,z,vz,age,vx,vy] of old){
            assert(inside(p.x,p.y)); const dt=p.age-age;near(dt,f.tick);
            const cross=(u,v,lo,hi)=>{
                const end=u+dt*v,a=lo+p.r,b=hi-p.r;
                if(!cfg.lab||end>=a&&end<=b)return [end,v];
                const stop=end<a?a:b;
                wallContacts++;
                return [stop-.18*(end-stop),-.18*v];
            };
            const [xx,ux]=cross(x,vx,-.135,.315),[yy,uy]=cross(y,vy,-.220,.140);
            near(p.x,xx);near(p.y,yy);near(p.vx,ux);near(p.vy,uy);
            near(p.z,z+vz*dt-g*dt*dt/2);near(p.vz,vz-g*dt);
            if(p.last)plops++;else if(p.fragment)cuts++;else air++;
            paths++;
        }
    }
    assert(!f.active&&f.drained>90);near(f.emitted,f.drained);assert.equal(f.plops,2);
    assert(cuts>0&&plops>0&&air>0&&f.splashes>20);
    const fmt=(x,d=2)=>x.toFixed(d);
    console.log(cfg.lab?'lab '+cfg.spout[1]:'enamel','flight_ms',fmt(f.flight*1000),'impact_mps',fmt(f.hit.velocity,4),
        'sheet_mL',fmt(wet),'spray',f.splashes,'fragments',f.fragments,'tail',f.plops,'outflow_mL',fmt(f.drained));
}
for(const cfg of [basin,pp,wing(-1),wing(1)]){
    audit(cfg);
    const fingerprints=[];
    for(const fps of [15,30,60,144]){
        const f=new TapFlow(cfg,271);
        const run=s=>{for(let n=0;n<s*fps-1e-10;n++){f.update(Math.min(1/fps,s-n/fps));budget(f);}};
        f.set(true);run(1.11);
        for(const t of [.266,.31,.09,.54,.038,.404,.589]){
            f.set(false);run(t);
            const v=f.pendant;
            if((t>.221&&t<.324)||(t>.46&&t<.67))assert(v>0);
            const old=f.inFlight;
            f.set(true);
            assert(f.pendant===0);near(old,f.inFlight);run(.492);
        }
        f.set(false);run(2.25);
        assert(!f.active);near(f.drained,f.emitted);
        fingerprints.push([f.splashes,f.fragments,f.plops,f.emitted]);
    }
    for(const sig of fingerprints)assert.deepEqual(sig,fingerprints[0]);
}
// Keep both short taps running long enough to hit both near and far
// walls. They discharge into the same basin from opposed rows.
let contacts=0;
for(const s of [-1,1]){
    const f=new TapFlow(wing(s),90+s);
    f.set(true);
    for(let i=0;i<3300;i++){
        f.update(f.tick);budget(f);
        for(const p of f.drops){
            assert(p.x-p.r>=-.135&&p.x+p.r<=.315&&p.y-p.r>=-.220&&p.y+p.r<=.140);
        }
        for(const q of f.sheet.particles)assert(q.x>=-.135&&q.x<=.315&&q.y>=-.220&&q.y<=.140);
    }
    contacts+=f.contacts;f.set(false);f.update(2.31);budget(f);assert(!f.active);
}
assert(wallContacts>0&&contacts>10);
console.log('Sustained flow',contacts,'confined spray impacts');
console.log('PASS',wallContacts,'verified wall collisions,',samples,'volume audits,',paths,'ballistic advances,',outlets,'drain events. Max balance error',worst,'mL.');
