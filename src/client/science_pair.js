import * as T from 'three';

const {sin,cos,sqrt,hypot,min,max,PI,abs}=Math;
const TAU=2*PI, H=1/240;
const magnets=[[.116,0,18],[-.031,.079,7.6],[-.063,-.076,6.1]];

// A uniformly accelerated hand stroke followed by inertial run-down.
// One stroke makes the gear trace exactly once. A second tap brakes it.
export class HandDrive {
    constructor(gear){
        this.limit=TAU*(gear?1:2);
        this.rate=gear?1.38:3.9;
        this.torque=gear?3.84:8.2;
        this.angle=0;
        this.velocity=0;
        this.request=false;
        this.turns=0;
    }
    toggle(){
        if(this.angle>=this.limit){
            this.angle=0;
            this.turns++;
        }
        this.request=!this.request;
    }
    step(h){
        const a=this.torque,left=this.limit-this.angle;
        const goal=this.request?min(this.rate,sqrt(max(0,2*a*left))):0;
        const before=this.velocity;
        this.velocity+=min(a*h,max(-a*h,goal-before));
        this.angle+=.5*h*(before+this.velocity);
        if(this.angle>=this.limit-1.e-10){
            this.angle=this.limit;
            this.request=false;
            this.velocity=0;
        }
    }
}

// Fixed internal ring, pinion carried at R-r. At the pitch point the centre's
// velocity (R-r)·ω cancels r·ωp. The pen is mounted on the pitch circle.
export class RollingGear {
    constructor(a){
        this.ring=a.radius;
        this.r=a.radius*a.pinion/a.teeth;
        this.arm=a.radius-this.r;
        this.ratio=1-a.teeth/a.pinion;
        this.phase=a.phase;
        this.set(0);
    }
    set(travel){
        this.orbit=this.phase+travel;
        this.spin=this.ratio*this.orbit;
        this.cx=this.arm*cos(this.orbit);
        this.cy=this.arm*sin(this.orbit);
        this.x=this.cx+this.r*cos(this.spin);
        this.y=this.cy+this.r*sin(this.spin);
    }
}

// The centre of a finite-radius ball follows the NORMAL OFFSET of z=kρ².
// Recover the contact radius on the actual bowl instead of raising the ball
// by a constant z distance, which would interpenetrate the steel up the sides.
export class MagneticBowl {
    constructor(a){
        this.k=a.slope;
        this.radius=a.ball;
        this.cap=a.cap;
        this.base=a.floor-a.ball;
        [this.x,this.y]=a.initial;
        this.vx=this.vy=0;
        this.impacts=0;
        this.asleep=true;
        this.quiet=0;
        this.roll=new T.Quaternion();
        this.axis=new T.Vector3();
        this.delta=new T.Quaternion();
        this.surface();
    }
    surface(){
        const k2=2*this.k,r=this.radius,rho=hypot(this.x,this.y);
        let u=rho/(1-k2*r);
        for(let i=0;i<3;i++){
            const c=1/sqrt(1+(k2*u)**2);
            u-=(u-r*k2*u*c-rho)/(1-r*k2*c**3);
        }
        const c=1/sqrt(1+(k2*u)**2);
        this.contact=u;
        this.z=this.base+this.k*u*u+r*c;
        // Meridional and transverse derivatives of the offset surface.
        this.radial=k2/(1-r*k2*c**3);
        this.lateral=k2/(1-r*k2*c);
        this.nx=this.lateral*this.x;
        this.ny=this.lateral*this.y;
        this.nz=c;
    }
    step(h,theta,driven){
        const C=cos(theta),S=sin(theta);
        let ax=0,ay=0,az=-9.80665;
        // Simplified attractive potential from three finite poles below
        // the pan: U ∝ -(d² + softening²)^-3. Strengths are illustrative.
        for(const [u,v,pull] of magnets){
            const x=u*C-v*S-this.x,y=u*S+v*C-this.y,z=.018-this.z;
            const q=1+(x*x+y*y+z*z)/(.118*.118);
            const s=pull/(.118*q*q*q*q);
            ax+=x*s;ay+=y*s;az+=z*s;
        }
        // Tangent projection with solid sphere inertia I=2mr²/5.
        const u=this.nx,v=this.ny,k=this.lateral;
        const speed2=this.vx*this.vx+this.vy*this.vy;
        const vr=(this.x*this.vx+this.y*this.vy)/max(1.e-9,hypot(this.x,this.y));
        const curvature=k*speed2+(this.radial-k)*vr*vr;
        const reaction=((u*ax+v*ay-az)*5/7+curvature)/(1+u*u+v*v);
        const damping=1.84+.72*sqrt(speed2);
        ax=5/7*ax-reaction*u-damping*this.vx;
        ay=5/7*ay-reaction*v-damping*this.vy;
        this.vx+=h*ax;this.vy+=h*ay;
        this.x+=h*this.vx;this.y+=h*this.vy;
        const rho=hypot(this.x,this.y);
        if(rho>this.cap){
            const nx=this.x/rho,ny=this.y/rho;
            const outward=this.vx*nx+this.vy*ny;
            this.x=nx*this.cap;this.y=ny*this.cap;
            if(outward>0){
                this.vx-=1.52*outward*nx;
                this.vy-=1.52*outward*ny;
                this.impacts++;
            }
        }
        this.surface();
        const vx=this.vx,vy=this.vy,vz=this.nx*vx+this.ny*vy;
        // Rolling without slip: ω = n × v / r. The quaternion is expressed
        // in the dish frame, before the exhibit's world-space yaw.
        this.axis.set(-this.ny*vz-vy,vx+this.nx*vz,this.ny*vx-this.nx*vy);
        const mag=this.axis.length();
        if(mag>1.e-10){
            this.axis.multiplyScalar(1/mag);
            this.roll.premultiply(this.delta.setFromAxisAngle(this.axis,h*this.nz*mag/this.radius)).normalize();
        }
        this.quiet=!driven&&hypot(vx,vy)<.00052&&hypot(ax,ay)<.009?this.quiet+1:0;
        this.asleep=this.quiet>32;
        if(this.asleep)this.vx=this.vy=0;
    }
}

// Draw the measured locus, not a rotating texture. Keep a moving fractional
// segment at the pen so the end point follows it between display frames.
class InkTrace {
    constructor(sim,a,g,yaw){
        this.samples=600;
        this.step=TAU/this.samples;
        this.positions=new Float32Array((this.samples+1)*6);
        this.slot=new T.BufferAttribute(this.positions,3).setUsage(T.DynamicDrawUsage);
        this.g=g;
        const idx=[];
        for(let i=0;i<=this.samples;i++){
            this.write(i,i*this.step);
            const j=2*i;
            if(i<this.samples)idx.push(j,j+2,j+1,j+2,j+3,j+1);
        }
        this.full=this.positions.slice();
        this.geometry=new T.BufferGeometry();
        this.geometry.setIndex(idx);
        this.geometry.setAttribute('position',this.slot);
        this.geometry.computeBoundingSphere();
        this.geometry.setDrawRange(0,0);
        const m=new T.MeshBasicMaterial({color:0x065fca,side:T.DoubleSide});
        this.mesh=new T.Mesh(this.geometry,m);
        this.mesh.name='蓝笔的内摆线';
        this.mesh.position.fromArray(a.p);this.mesh.position.z+=a.pen;
        this.mesh.rotation.z=yaw;
        this.mesh.renderOrder=1;
        sim.renderer.effects.add(this.mesh);
        this.last=-1;
        this.mesh.visible=false;
    }
    write(j,phi){
        const g=this.g,t=phi+g.phase,q=g.ratio*t;
        const x=g.arm*cos(t)+g.r*cos(q),y=g.arm*sin(t)+g.r*sin(q);
        const m=.5*(t+q);
        // A continuous normal on either side of each zero-speed cusp.
        const u=.00255*sin(m),v=.00255*cos(m);
        this.slot.setXYZ(2*j,x-u,y+v,0);
        this.slot.setXYZ(2*j+1,x+u,y-v,0);
    }
    draw(phi){
        const j=min(this.samples,Math.ceil(phi/this.step));
        if(this.last>=0){
            const k=this.last*6;
            this.positions.set(this.full.subarray(k,k+6),k);
        }
        this.write(j,phi);
        this.last=j;
        this.slot.needsUpdate=true;
        this.geometry.setDrawRange(0,6*j);
        this.mesh.visible=j>0;
    }
}

export class SciencePair {
    constructor(sim,a){
        this.sim=sim;
        this.a=a;
        this.drive=new HandDrive(a.kind==='hypocycloid');
        this.piece=(sim.byType.exhibitPiece||[]).find(b=>b.group===a.kind);
        this.yaw=a.rz-a.phase;
        this.c=cos(this.yaw);this.s=sin(this.yaw);
        this.basis=new T.Quaternion().setFromAxisAngle(new T.Vector3(0,0,1),this.yaw);
        this.accumulator=0;
        this.active=false;
        a.center.z+=a.aim;
        if(a.kind==='hypocycloid'){
            this.gear=new RollingGear(a);
            this.trace=new InkTrace(sim,a,this.gear,this.yaw);
        }else this.ball=new MagneticBowl(a);
        this.paint();
    }
    get prompt(){
        const d=this.drive;
        if(this.gear)return d.request?'停下摇柄':d.angle>=TAU?'重新描画':d.angle>0?'继续摇动':'转动齿轮';
        return d.request?'松开转盘':'转动磁盘';
    }
    toggle(){
        this.drive.toggle();
        this.active=true;
        if(this.ball){this.ball.asleep=false;this.ball.quiet=0;}
        this.sim.play?.(this.gear?'switch':'cradle',this.a.center,.28);
        this.paint();
    }
    paint(){
        const b=this.piece.obj,o=this.a.obj,u=this.a.p;
        o.rotation.z=this.a.rz+this.drive.angle;
        if(this.gear){
            const g=this.gear;
            g.set(this.drive.angle);
            b.rotation.z=this.yaw+g.spin;
            b.position.set(u[0]+this.c*g.cx-this.s*g.cy,u[1]+this.s*g.cx+this.c*g.cy,u[2]);
            this.trace.draw(this.drive.angle);
        }else{
            const q=this.ball;
            b.position.set(u[0]+this.c*q.x-this.s*q.y,u[1]+this.s*q.x+this.c*q.y,u[2]+q.z);
            b.quaternion.copy(this.basis).multiply(q.roll);
        }
    }
    update(dt){
        if(!this.active)return;
        const drive=this.drive;
        this.accumulator+=dt;
        while(this.accumulator+1.e-10>=H&&this.active){
            const hits=this.ball?.impacts;
            this.accumulator-=H;
            drive.step(H);
            const turning=drive.request||drive.velocity>0;
            if(this.ball){
                this.ball.step(H,drive.angle,turning);
                if(this.ball.impacts>hits)this.sim.play?.('cradle',this.a.center,.39);
            }
            this.active=turning||!!(this.ball&&!this.ball.asleep);
        }
        this.paint();
        if(this.sim.eye&&this.a.center.distanceToSquared(this.sim.eye)<128)this.sim.renderer.moved=true;
        if(!this.active)this.accumulator=0;
    }
}

