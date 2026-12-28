// World units: metres, kilograms, seconds. The air velocity is relative to the
// centre of the ball. Logged 10 m wind is never applied directly to an object.
import {Vector3} from 'three';
import {centre,radiusX,radiusY} from './waves.mjs';
const {hypot,sqrt,max,min,acos,PI}=Math;
const air=new Vector3(),rel=new Vector3();
const rhoWater=998.2, g=9.80665;
export function aero(acc,weather,p,t,r,m,v,w){
    if(weather?.ref)weather.sample(air,p.x,p.y,p.z,t);
    else air.set(0,0,0);
    rel.subVectors(v,air);
    const speed=rel.length();
    // Basketball/football effective drag, smooth transition for a seamed ball.
    const soccer=r<.115,cd=soccer?.46-.218/(1+Math.exp((14-speed)*.91)):.51;
    const rho=353/(273.15+(weather?.temp??20));
    const areaMass=.5*rho*PI*r*r/m;
    // Lift coefficient proportional to spin parameter, bounded at high spin.
    acc.crossVectors(w,rel);
    const lift=min(areaMass*r*.91,.33*areaMass*speed*speed/max(1e-5,acc.length()));
    return acc.multiplyScalar(lift).addScaledVector(rel,-areaMass*cd*speed);
}
export function immersion(acc,field,p,v,r,m,dt){
    if(p.z>r+.112+max(0,-v.z*dt)||Math.abs(p.x)>radiusX||Math.abs(p.y-centre)>radiusY)return 0;
    const surface=.0865+(field?.elevation?.(p.x,p.y)||0);
    // The ball can cross the 16.5 mm sheet and hit the slab on the same tick.
    // Integrate over just the time in contact, retaining the Rapier collision.
    const h0=surface+r-p.z, h1=h0-v.z*dt;
    const limit=max(.0001,surface-.070);
    let frac=1;
    if(max(h0,h1)<=0)return 0;
    if(min(h0,h1)<0)frac=max(h0,h1)/max(.000001,Math.abs(h1-h0));
    const h=min(limit,(max(0,h0)+max(0,h1))*.5),a=r-h;
    const port=PI*h*(2*r-h),stripe=r*r*acos(a/r)-a*sqrt(max(0,r*r-a*a));
    const disp=PI*h*h*(r-h/3),ratio=frac*rhoWater/m;
    // Resolve normal entry and tangential drag with different projected areas.
    // A semi-implicit impulse is dissipative also at high entry speeds.
    const k=.5*.53*ratio*stripe*hypot(v.x,v.y),l=.5*(v.z<0?.87:.39)*ratio*port*Math.abs(v.z);
    acc.x-=v.x*k/(1+dt*k);acc.y-=v.y*k/(1+dt*k);
    acc.z+=g*ratio*disp-v.z*l/(1+dt*l);
    return disp;
}
