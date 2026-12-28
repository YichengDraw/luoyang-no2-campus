// Run under Node with a matching campus data folder in PROD.
import {laboratory,glazing} from '../film/wetcut.mjs';
import assert from 'node:assert/strict';
const root=process.env.PROD||'run83';
const state=laboratory({root,stats:true});
const all=Array.from({length:72},(_,n)=>state.read(n/24).jets);
const summary=[];
for(const j of [0,1,2]){
    const flow=all.map(a=>a[j]);
    const frame=cond=>1+flow.findIndex(cond);
    const start=frame(p=>p.top>0),land=frame(p=>p.volume>0),stream=frame(p=>p.bottom>.000045),full=frame(p=>p.angle===Math.PI*.5);
    const stop=frame((p,i)=>i>full&&p.angle===0),dry=frame((p,i)=>i>stop&&p.bottom===0);
    assert(start>1&&full>start&&stop>full&&land>start&&stream>=land-1&&dry>stop);
    const delay=(land-start)/24;
    assert(Math.abs(delay-flow[land].travel)<.065);
    assert(flow.some(p=>p.foamCount>0)&&flow.some(p=>p.split>0)&&flow.some(p=>p.spray>0));
    assert(flow.every(p=>p.error<1e-7&&p.held>=0&&p.volume>=0));
    assert(flow.at(-1).emitted>65&&flow.at(-1).angle===0);
    for(let n=1;n<flow.length;n++){
        const j0=flow[n-1],j1=flow[n];
        assert(Math.abs(j1.angle-j0.angle)<=.493&&j1.emitted>=j0.emitted);
    }
    summary.push({start,land,stream,full,stop,dry,travel:+flow[land].travel.toFixed(4),
        held:flow.filter(p=>p.held>0).length,fly:flow.filter(p=>p.final>0).length,
        mL:+flow.at(-1).emitted.toFixed(3),error:Math.max(...flow.map(p=>p.error))});
}
assert(all.at(-1)[0].held>.070);
assert.deepEqual(state.read(62/24).jets,all[62]);
console.log('Station',state.meta.index,JSON.stringify(summary));
const params={
    rain:29,grade:5,bearing:152,spinup:1.2833333333,panels:[
    {n:[-2.65358979335273e-6,.9999999999964793,0],u:[-.9999999999964793,-2.65358979335273e-6,0],down:[0,0,-1],center:[-46.51399998673205,39.19500000000002,10.433],
        width:.8684444444444445,height:1.71,sky:1,seed:283441551,
        shield:Array.from({length:32},(_,i)=>[.11887902474681379,.1165297183603185,.11427146726504153,.11209907836662998,.1100077461024013,.10799301695423534,.10605075779088968,.10417712756614904][Math.floor(i/4)])}]
};
const film=glazing(params);let first,last,previous;
for(let i=0;i<78;i++){
    const q=film.read(i/24)[0];
    if(!i)first=q;
    assert(q.stats.running>0&&q.stats.glaze>0&&q.films.length>0);
    assert(Math.abs(q.stats.error)<1e-6);
    if(previous){assert(q.stats.deposit>previous.stats.deposit);assert(q.stats.joins>=previous.stats.joins);}
    previous=last=q;
}
const split=glazing(params).read(77/24)[0];
assert.deepEqual(last,split);
console.log('Rain exposure',first.flux.toFixed(3),last.flux.toFixed(3),'mm/h; merges',first.stats.joins,last.stats.joins);
console.log('PASS · 72 tap frames, 78 glass frames, seeded restart and water balances.');

