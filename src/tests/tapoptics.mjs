// Node + the normal client dependencies, no renderer. Both the offline mesh
// and the game sample the exact same moving height and focusing arrays.
import {TapFlow,slices} from '../client/tapflow.js';
import {WetBed} from '../client/tapwater.js';
import {surfaceJets} from '../client/bedwaves.mjs';
import assert from 'node:assert/strict';
const wash={sink:[0,-.244,-.363],spout:[0,-.182,-.092]};
const pp={lab:true,sink:[-.369,.040,-.443],spout:[-.231,0,.052]};
const side=s=>({...pp,spout:[-.162,.103*s,-.142]});
const setup=[[wash],[pp,side(-1),side(1)]];
for(const station of setup){
    const flows=station.map((a,i)=>new TapFlow(a,153+921*i));
    const bed=new WetBed(station[0].lab),width=Math.sqrt(bed.height.length);
    let gain0=0,gain1=0,maxErr=0,fieldError=0,covered=0,surface=0,capped=0,front=0;
    let prev=null,changed=0,elapsed=0,calls=0;
    for(let frame=0;frame<184;frame++){
        if(!frame)for(const flow of flows)flow.set(true);
        if(frame===90)for(const flow of flows)flow.set(false);
        const active=flows.filter(f=>f.active);
        for(const flow of active)flow.update(1/30);
        const t=performance.now();
        bed.step(flows[0],active);
        if(frame>=31&&frame<90){elapsed+=performance.now()-t;calls++;}
        let mass=0,area=0;
        for(const f of flows){
            maxErr=Math.max(maxErr,Math.abs(f.emitted-f.inFlight-f.drained-f.film));
            if(f.water[slices]>.95){
                const j=surfaceJets([f],slices)[0];
                assert(j.R>.02&&j.R<.05&&Number.isFinite(j.p1));
            }
        }
        for(let i=0;i<bed.height.length;i++){
            const v=bed.coverage[i],g=bed.light[i];
            assert(Number.isFinite(g)&&Math.abs(g)<=1);
            if(!v){assert(g===0);continue;}
            gain0=Math.min(g,gain0);gain1=Math.max(g,gain1);
            if(Math.abs(g)>.999)capped++;
            covered+=1;
            const z=bed.height[i]-bed.support[i];
            assert(Number.isFinite(z)&&z>=0&&z<.024);
            mass+=bed.weight[i];area+=z;
            if(prev&&frame>=32&&frame<85&&Math.abs(g-prev[i])>.035)changed++;
        }
        prev=bed.light.slice();
        const mismatch=Math.abs(area-mass)*bed.dx**2*1e6;
        fieldError=Math.max(fieldError,mismatch);
        if(frame<90&&area>0)front++;
        surface=Math.max(surface,area*bed.dx**2*1e6);
    }
    assert(maxErr<1e-7&&fieldError<.002&&front>75);
    assert(Math.max(...bed.coverage)===0&&Math.max(...bed.light)===0);
    assert(gain1>.19&&gain0<-.19&&changed>covered*.014);
    console.log('Outlets',station.length,'power interval',gain0.toFixed(2),gain1.toFixed(2),
        'variation',changed,'saturation',(100*capped/covered).toFixed(2)+'%',
        'film mL',surface.toFixed(2),'volume error mL',maxErr.toExponential(2),
        'raster conservation mL',fieldError.toExponential(2),'ms / step',(elapsed/calls).toFixed(3));
}
console.log('PASS · normalized impact relief, moving optical gain, dry cutoff and mass balance.');
