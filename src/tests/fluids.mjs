import assert from 'node:assert/strict';
import {Vector3 as V} from 'three';
import {aero,immersion} from '../client/fluidforces.js';
import {stepBike} from '../client/bike.mjs';
import {RippleField} from '../client/waves.mjs';
const dt=1/90,m=.625,r=.12,g=9.80665;
function toss(x,y){
    const sky={ref:5,sample(out){out.set(x,y,0)}};
    const p=new V(0,0,1.65),v=new V(0,6,6),w=new V(8.94,0,0),a=new V();
    let peak=0;
    for(let i=0;i<210;i++){
        aero(a,sky,p,i*dt,r,m,v,w);
        a.z-=g;
        v.addScaledVector(a,dt);
        if(p.z+v.z*dt<r){p.addScaledVector(v,(r-p.z)/v.z);break}
        p.addScaledVector(v,dt);peak=Math.max(peak,p.z);
        v.multiplyScalar(1/(1+.072*dt));w.multiplyScalar(1/(1+.271*dt));
    }
    return [p.x,p.y,peak].map(x=>Math.round(x*1e4)/1e4);
}
const left=toss(-6,0),right=toss(6,0),up=toss(0,-6),down=toss(0,6),calm=toss(0,0);
console.log({left,right,up,down,calm});
assert(left[0]<-.1&&left[0]===-right[0]&&left[1]===right[1]&&calm[0]===0);
assert(up[1]<calm[1]&&calm[1]<down[1]);
const field=new RippleField(),a=new V(),p=new V(.2,13,r+.07),v=new V();
const vol=immersion(a,field,p,v,r,m,dt);
const expected=Math.PI*.0165**2*(r-.0165/3);
assert(Math.abs(vol-expected)<1e-10&&Math.abs(a.z*m-g*998.2*expected)<1e-7);
console.log('displaced mL',vol*1e6,'upward N',m*a.z);
for(const vz of [-25,-6,-1,0,1,5,22])for(const speed of [-8,0,8]){
    a.set(0,0,0);v.set(speed,0,vz);
    const buoy=immersion(a,field,p,v,r,m,dt);
    assert(buoy>0&&a.x*speed<=0&&Math.abs(speed+a.x*dt)<=Math.abs(speed)+1.e-10);
}
const ride=tail=>stepBike({speed:5,tail,lean:0,steer:0},0,0,false,false,dt).speed;
assert(ride(-4)<ride(0)&&ride(0)<ride(4));
console.log('pass');
