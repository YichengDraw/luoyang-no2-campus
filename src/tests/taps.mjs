// Deterministic numerical audit. No Three.js, sound device, or renderer.
import assert from 'node:assert/strict';
import {TapFlow,bowl,slices} from '../client/tapflow.js';
const cfg={sink:[0,-.244,-.363],spout:[0,-.182,-.092]};
const near=(x,y,eps=1e-8)=>assert(Math.abs(x-y)<eps,x+' vs '+y);
let checks=0;
function balance(t) {
    checks++;
    near(t.emitted,t.drained+t.inFlight+t.film,2e-7);
    for(const p of t.drops) {
        assert.ok(Math.abs(p.x)<.245 && Math.abs(p.y)<.17);
        assert(p.z>=bowl(p.x,p.y));
    }
}
function flush(t) {
    t.set(false);t.update(2.81);
    assert(!t.active);near(t.film,0);near(t.inFlight,0);near(t.lever,0);balance(t);
}
const t=new TapFlow(cfg),r=new TapFlow(cfg,271);
for(const [scale,height] of [[.128,0],[.805,.005],[.937,.029],[1,.126]]){
    near(bowl(.245*scale,0),height);near(bowl(0,-.170*scale),height);
}
near(t.hit.z,bowl(t.hit.x,t.hit.y));
assert(t.hit.y>.027&&t.hit.y<.06&&t.flight>.13&&t.flight<.18);
const jet=t.stream[0];let last=jet.radius;
for(const x of t.stream){
    near(x.velocity*x.velocity,jet.velocity**2+2*9.80665*(jet.z-x.z));
    near(1e6*Math.PI*x.radius**2*Math.hypot(x.velocity,.094),98);
    assert(x.radius<=last);last=x.radius;
}
t.set(true);t.update(.088);assert(t.lever>0&&t.lever<1);
assert(!t.film&&!t.received&&!t.drops.length);
assert(!r.active&&r.film===0);
t.update(.14);balance(t);assert(t.film>0&&t.lever===1);
t.update(.94);assert(t.film>13&&t.film<16);assert(t.drained>0);
r.set(true);r.update(.096);assert(!r.received);
t.set(false);t.update(.184);
assert(t.lever===0&&t.water[0]<.05&&t.water[slices]>.49);
t.update(.198);assert.equal(t.plops,0);
t.update(.212);assert.equal(t.plops,1);
r.update(.487);assert(r.water[slices]>.99);
t.update(.42);assert.equal(t.plops,2);flush(t);flush(r);
for(const hz of [15,24,30,60,90,120,144]){
    const w=new TapFlow(cfg,hz);
    for(let i=0;i<hz*8;i++){
        if(i%hz===0)w.set(!w.open);
        w.update(1/hz);balance(w);
    }
    assert.equal(w.plops,8);
    flush(w);
}
const a=new TapFlow(cfg,487),b=new TapFlow(cfg,487);
for(let n=0;n<27;n++){
    a.set(!(n%2));b.set(!(n%2));
    for(let i=0;i<45;i++)a.update(1/120);
    for(let d of [1,4,7,1,9,3,11,6,3])b.update(d/120);
    near(a.film,b.film);near(a.drained,b.drained);near(a.inFlight,b.inFlight);
    balance(a);balance(b);
}
for(let i=0;i<460;i++){
    a.set((i%11)<6);a.update((i%7+1)*.009);balance(a);
}
flush(a);flush(b);
console.log('PASS · hydraulic conservation',checks,'samples · 2 taps · 15–144 Hz · interrupted flow · two final drops · dry stop');
