// Two-contact planar bicycle. Scene units are metres, seconds and radians.
// The wheelbase comes from the campus bicycle mesh. Mass, power,
// aerodynamic area and grip are game parameters, not field measurements.
const {abs,sign,min,max,tan,atan,cos,sin,sqrt,hypot,exp}=Math;
const clip=(x,l,h)=>max(l,min(h,x));
const G=9.80665,L=1.086,F=.44,R=1-F,H=.76,M=83;
const air=.5*1.225*.53/M;
export const bikeSpec=Object.freeze({
    wheelbase:L,mass:M,cgHeight:H,frontShare:F,gravity:G,
    cruise:5.97,fast:8.53,reverse:1.53,
    normalPower:342,sprintPower:735,reversePower:119
});
const terrain={
    // dry longitudinal / lateral friction, rolling coefficient, then wet.
    stone:[.80,.735,.0075, .445,.395,.0115],
    grass:[.465,.389,.035, .294,.241,.052],
    rubber:[.85,.79,.011, .542,.482,.017],
    steel:[.492,.44,.006, .266,.23,.0095],
    wood:[.653,.593,.009, .41,.345,.013]
};

export function tire(surface='stone',wet=0){
    const c=terrain[surface]||terrain.stone,w=clip(wet,0,1);
    return {surface,wet:w,x:c[0]+w*(c[3]-c[0]),y:c[1]+w*(c[4]-c[1]),roll:c[2]+w*(c[5]-c[2])};
}
const dry=tire();

function contact(s,x,y,z,rain){
    // Several visible materials share a single collision slab. Read the top
    // face under each tyre, and ask the existing splash mask about rain cover.
    const p=s.splash,face=p?.ground?.at(x,y);
    const near=face&&abs(face.z-z)<.14;
    const grass=near&&face.grass!=null?face.grass:s.surface==='grass';
    let surface=grass?'grass':near&&face.wet?.startsWith('ath_')?'rubber':s.surface;
    if(!grass&&surface==='grass')surface='stone';
    let wet=0;
    if(rain){
        if(grass)wet=1;
        else if(p?.waterAt)wet=p.waterAt(x,y,z)?.wet||0;
        else if(abs(z)<.265&&!(s.renderer?.indoor>.5))wet=1;
    }
    return tire(surface,wet);
}

export function bikeContacts(s){
    const a=s.riding,{x,y,z:height}=s.position,z=height-.864;
    const rain=(s.renderer?.u?.wet?.value??(s.renderer?.mode==='rain'?1:0))>.29,prev=a.grip;
    // At full speed this resamples every other 90 Hz tick. A stationary
    // bike doesn't raycast repeatedly; a weather change is immediate.
    if(prev&&prev.rain===rain&&s.surface===prev.surface&&abs(prev.z-z)<.037&&
        (prev.x-x)**2+(prev.y-y)**2<.13**2&&abs(a.angle-prev.angle)<.071)return prev;
    const dx=-sin(a.angle)*L/2,dy=cos(a.angle)*L/2;
    a.grip={x,y,z,rain,angle:a.angle,surface:s.surface,
        front:contact(s,x+dx,y+dy,z,rain),rear:contact(s,x-dx,y-dy,z,rain)};
    return a.grip;
}

/** One physics step before the Rapier sweep. tx right, ty forward.
 * The player supplies rear-wheel power, or both brakes. Pressure follows
 * the estimated load transfer; the ellipse check below uses the final load.
 */
export function stepBike(state,tx,ty,fast,brake,dt,front=dry,rear=front,ground=true) {
    const v=state.speed,u=abs(v),sg=sign(v),amount=clip(abs(ty),0,1);
    const t=clip((u-.65)/4.95,0,1),command=-clip(tx,-1,1)*(.54-.295*t*t*(3-2*t));
    // Keep requested steering separate from the feasible rolling direction.
    // Feeding grip-limited steering back into the input filter makes an
    // emergency stop in a turn artificially stronger at high tick rates.
    const prior=state.request??state.steer;
    const request=prior+(command-prior)*(1-exp(-9.7*dt));
    const rel=v-(state.tail??0),cross=state.cross??0;
    let drag=air*rel*hypot(rel,cross);
    if(u<.1&&(!ty||brake))drag=sign(drag)*max(0,abs(drag)-(brake?G*min(front.x,rear.x):.087));
    const direction=ground?sg*G*min(1,u/.16):0;
    const rollFront=direction*front.roll*F,rolling=rollFront+direction*rear.roll*R;
    const cap=ty<0?bikeSpec.reverse:fast?bikeSpec.fast:bikeSpec.cruise;
    let push=0,driving=false;
    if(ground) {
        if(brake) push=-sg*6.15;
        else if(amount<.05)push=-sg*(.38+.327*u); // gentle rider braking on release
        else if(ty*v<0)push=-sg*5.8*amount;
        else if(u>cap+1e-7) {
            // Releasing Shift eases back to cruising speed without erasing
            // momentum in one frame.
            push=-sg*min(2.1,max(0,(u-cap)/dt-abs(drag+rolling)));
        }else{
            driving=true;
            const pow=amount*(ty<0?bikeSpec.reversePower:fast?bikeSpec.sprintPower:bikeSpec.normalPower)/M;
            // Integrate the energy limit over a step, including launch from rest.
            const accel=2*pow/(sqrt(u*u+2*pow*dt)+u);
            push=sign(ty)*min(amount*(ty<0?1.83:fast?4.25:2.75),accel,
                             max(0,(cap-u)/dt+abs(drag+rolling)));
        }
    }
    // Neither rolling resistance nor either brake can propel a stopped wheel.
    if(sg&&sg*(v+(push-rolling-drag)*dt)<0)push=-v/dt+rolling+drag;
    const ax=push-rolling,guess=clip(ax,-G*min(front.x,rear.x),G*min(front.x,rear.x));
    const share=driving?0:clip(F-guess*H/(L*G),.06,.94);
    const xf=share*push-rollFront,xr=ax-xf;
    // Take the greater speed over this step so the centripetal demand can
    // never grow beyond the ellipse while accelerating through a corner.
    const bound=max(u,abs(v+(ax-drag)*dt));
    const raw=ground?bound*bound*tan(request)/L:0;
    const limit=min(front.y,rear.y)*G;
    const ay=clip(raw,-limit,limit);
    // Divide forces by total mass. With common scale k, tyre normal loads are
    // F*g - k*shift and R*g + k*shift. The ellipse then has a linear bound
    // on k at each wheel. Preserve the front/rear lateral force balance.
    const shift=ax*H/L;
    const nF=hypot(xf/front.x,F*ay/front.y)+shift;
    const nR=hypot(xr/rear.x,R*ay/rear.y)-shift;
    const k=1/max(1,nF/(F*G),nR/(R*G));
    const actual=ax*k;
    let speed=v+(actual-drag)*dt;
    if(abs(speed)<1e-8)speed=0;
    const steer=ground&&bound>.00001?atan(k*ay*L/(bound*bound)):request;
    const yawRate=ground?speed*tan(steer)/L:0;
    const side=speed*yawRate,bank=atan((side-air*cross*hypot(rel,cross))/G);
    const lean=state.lean+(bank-state.lean)*(1-exp(-6.8*dt));
    return {speed,steer,request,yawRate,lean,bank,side,actual,drag,rolling,k,
        power:driving?abs(push*k*(speed+v)*.5*M):0,
        frontAx:k*xf,rearAx:k*xr,frontLoad:F*G-k*shift,rearLoad:R*G+k*shift};
}

// Simulation.ride owns wheel spin, collision handling, visual transforms and
// the camera. Commit only the commanded heading and return the proposed speed.
export function rideBike(sim,tx,ty,fast,dt){
    const a=sim.riding,{front,rear}=bikeContacts(sim);
    const wind=sim.renderer?.u?.localAir?.value;
    const tail=wind?-sin(a.angle)*wind.x+cos(a.angle)*wind.y:0;
    const cross=wind?-cos(a.angle)*wind.x-sin(a.angle)*wind.y:0;
    const q=stepBike({tail,cross,speed:a.rideSpeed,steer:a.steer,request:a.steerRequest,lean:sim.lean},tx,ty,fast,
        !!sim.keys.Space,dt,front,rear,sim.ground);
    a.steer=q.steer;a.steerRequest=q.request;sim.lean=q.lean;
    a.angle+=q.yawRate*dt;sim.yaw+=q.yawRate*dt;
    return q.speed;
}
