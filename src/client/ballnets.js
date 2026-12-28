/* WebGL and Rapier bridge for the campus nets. Blender geometry is untouched. */
import * as T from 'three';
import {fitBallSurfaces} from './sportsball.js';
import {netTemplate,NetField,knotPositions} from './netfield.mjs';
const {sin,cos,max,min,sqrt,hypot,abs}=Math;

// p is an authored primitive from a prototype. The same reference reaches
// geometry.visit once for each physical instance. Keep the metal tubes, ties,
// volleyball nets, and all rigid barriers for pedestrians.
export function prepareNetting(scene,index){
    const panels=new WeakSet(),cloth=new WeakSet(),practice=[];
    let junior;
    for(const name of ['ath_goal','ath_practice','ath_hoop']){
        for(const p of scene.protos[name]||[]){
            if(name!=='ath_hoop'&&p[1]==='collision'&&p[12]&&p[3]>0)panels.add(p);
            if(p[0]==='m'&&p[1]==='ath_net'){
                cloth.add(p);
                if(name==='ath_practice')junior=p;
            }
        }
    }
    function replace(p,m){
        if(p===junior){
            // Mesh positions in the scene file are centred on their centroid.
            const origin=j=>m[9+j]-m[j]*p[2]-m[3+j]*p[3]-m[6+j]*p[4];
            practice.push({p:[origin(0),origin(1),origin(2)],rz:Math.atan2(m[1],m[0]),
                scale:Math.round(hypot(m[0],m[1])*10000)/10000});
        }
        return p[1]==='gm_net'||cloth.has(p);
    }
    return {panels,practice,index,replace};
}

// Reuse CampusRenderer's regular instanced cylinders, material rows, sun
// shadows and tone mapping. Every resting mesh of one type shares one buffer.
function wireMesh(spec,row,dynamic){
    const base=new T.CylinderGeometry(1,1,1,5,1,!spec.hoop).rotateX(Math.PI*.5);
    const g=new T.InstancedBufferGeometry(),n=spec.strands.length/2+(spec.hoop?72:0);
    const buf=new T.InstancedInterleavedBuffer(new Float32Array(16*n),16);
    if(dynamic)buf.setUsage(T.DynamicDrawUsage);
    for(const a of ['position','normal','uv'])g.setAttribute(a,base.attributes[a]);
    for(const [i,a] of ['ix','iy','iz','it'].entries())
        g.setAttribute(a,new T.InterleavedBufferAttribute(buf,4,4*i));
    g.setIndex(base.index);g.instanceCount=n;
    g.boundingSphere=new T.Sphere(new T.Vector3(),spec.hoop?1:1+hypot(spec.w,spec.depth,spec.h));
    const knots=knotPositions(spec);
    const mesh={g,buf,knots,row};
    updateWire(mesh,spec,spec.rest);return mesh;
}

function updateWire(mesh,spec,pos){
    const {buf,row}=mesh,v=knotPositions(spec,pos,mesh.knots);
    const {strands:e,radius:r}=spec,t=buf.array;
    for(let i=0,j=0;i<e.length;i+=2,j+=16){
        const a=e[i],b=e[i+1];
        const x=v[b]-v[a],y=v[b+1]-v[a+1],z=v[b+2]-v[a+2];
        const d=sqrt(x*x+y*y+z*z)||1e-6;
        let u=0,w=0,h=0;
        if(abs(x)>abs(z)){
            const k=r/(sqrt(x*x+y*y)||1);u=-y*k;w=x*k;
        }else{
            const k=r/(sqrt(y*y+z*z)||1);w=-z*k;h=y*k;
        }
        t[j]=u;t[j+1]=w;t[j+2]=h;t[j+3]=row;
        t[j+4]=(y*h-z*w)/d;t[j+5]=(z*u-x*h)/d;t[j+6]=(x*w-y*u)/d;
        const overlap=1+1.2*r/d;
        t[j+8]=x*overlap;t[j+9]=y*overlap;t[j+10]=z*overlap;
        t[j+12]=v[a]+x*.5;t[j+13]=v[a+1]+y*.5;t[j+14]=v[a+2]+z*.5;
    }
    // Compact knots at each diamond crossing. The 12 top loops seat directly
    // on the metal hooks. Every other tie follows the two adjacent rows.
    if(spec.hoop){
        for(let j=e.length*8,k=0;k<v.length;k+=3,j+=16){
            const top=k<36,bottom=k>=180;
            const a=top?k:k-36,b=bottom?k:k+36;
            let x=v[b]-v[a],y=v[b+1]-v[a+1],z=v[b+2]-v[a+2];
            if(top){x=0;y=0;z=-1;}
            const d=hypot(x,y,z)||1;
            x/=d;y/=d;z/=d;
            const angle=(k/3+((k/36|0)%2)*.5)*Math.PI/6;
            const u=-sin(angle),w=cos(angle);
            let tx=-z*w,ty=z*u,tz=x*w-y*u;
            const len=hypot(tx,ty,tz)||1;
            tx/=len;ty/=len;tz/=len;
            const width=r*(top?1.9:bottom?1.62:1.72);
            t[j]=(y*tz-z*ty)*width;t[j+1]=(z*tx-x*tz)*width;t[j+2]=(x*ty-y*tx)*width;t[j+3]=row;
            t[j+4]=tx*width;t[j+5]=ty*width;t[j+6]=tz*width;
            const h=top?.015:.011;
            t[j+8]=x*h;t[j+9]=y*h;t[j+10]=z*h;
            t[j+12]=v[k];t[j+13]=v[k+1];t[j+14]=v[k+2]+(top?(spec.kind==='indoor'?.001:-.009):0);
        }
    }
    buf.needsUpdate=true;
}

function packFor(kind,scale,index){
    const spec=netTemplate(kind,scale),row=index[kind==='indoor'?'gm_net':'ath_net'];
    return {spec,row,free:[],rest:wireMesh(spec,row,false)};
}

// Bounds include the ball's swept segment and any residual oscillation.
// The sloped-back test avoids activating a net for a ball resting in the goal.
function nearby(t,x,y,z,pad){
    if(t.hoop)return z<pad&&z>-.45-pad&&x*x+y*y<(.231+pad)**2;
    if(z< -pad||z>t.h+pad||y< -pad||y>t.depth+.13*t.scale+pad||abs(x)>t.w+pad)return false;
    if(abs(abs(x)-t.w)<pad&&y<t.split+(t.depth-t.split)*(1-z/t.h)+1.5*pad)return true;
    if(y<t.split+pad&&z>t.h*.99-pad)return true;
    const line=t.split+(t.depth-t.split)*(.99*t.h-z)/(.99*t.h-.042*t.scale);
    return y>line-1.25*pad&&y<line+.13*t.scale+1.25*pad;
}

class Unit{
    constructor(renderer,a,pack){
        this.a=a;this.pack=pack;this.spec=pack.spec;
        this.c=cos(a.rz||0);this.s=sin(a.rz||0);
        this.balls=[];this.live=null;this.dirty=false;
        this.peak=0;this.impacts=0;this.restores=0;this.lastHit=-Infinity;
        const obj=this.obj=new T.Group();
        obj.position.fromArray(a.p);obj.rotation.z=a.rz||0;
        obj.userData.kind='net';
        const part=this.mesh=renderer.shaded(pack.rest.g,true,false);
        obj.add(part);renderer.campus.moving.add(obj);
    }
    consider(a,p,dt){
        const {spec:t,c,s}=this,q=this.obj.position;
        const X=p.x-q.x,Y=p.y-q.y,z=p.z-q.z;
        const x=c*X+s*Y,y=c*Y-s*X;
        const prev=a.before;
        const path=hypot(p.x-prev.x,p.y-prev.y,p.z-prev.z);
        if(!nearby(t,x,y,z,path+a.radius+t.radius+(this.live?.field.offset||0)))return;
        const v=a.body.linvel(),w=a.body.angvel();
        // Rapier has resolved the rigid rim, crossbar, posts and floor already.
        // When a hard impact occurred, start from the outgoing segment.
        const dx=p.x-prev.x,dy=p.y-prev.y,dz=p.z-prev.z;
        const hard=(dx-v.x*dt)**2+(dy-v.y*dt)**2+(dz-v.z*dt)**2>.0001;
        const ux=hard?v.x:dx/dt,uy=hard?v.y:dy/dt,uz=hard?v.z:dz/dt;
        const vx=c*ux+s*uy,vy=c*uy-s*ux;
        if(!this.live&&path<.00006&&v.x*v.x+v.y*v.y+v.z*v.z<.0004)return;
        this.balls.push({a,x:x-vx*dt,y:y-vy*dt,z:z-uz*dt,vx,vy,vz:uz,
            wx:c*w.x+s*w.y,wy:c*w.y-s*w.x,wz:w.z,r:a.radius,m:a.body.mass(),
            dvx:v.x-ux,dvy:v.y-uy,dvz:v.z-uz});
    }
    apply(sim,b){
        const {a}=b,{c,s}=this,q=this.obj.position;
        const p={x:q.x+c*b.x-s*b.y,y:q.y+s*b.x+c*b.y,z:q.z+b.z};
        const v={x:c*b.vx-s*b.vy+b.dvx,y:s*b.vx+c*b.vy+b.dvy,z:b.vz+b.dvz};
        a.body.setTranslation(p,true);
        a.body.setLinvel(v,true);
        a.body.setAngvel({x:c*b.wx-s*b.wy,y:s*b.wx+c*b.wy,z:b.wz},true);
        a.cool=max(a.cool||0,sim.time+.075);
        if(sim.time-this.lastHit>.13&&b.impulse>.008){
            this.impacts++;
            // Keep the existing event channel for UI/tests, without the old
            // full-net vertex displacement. Scoring still uses line crossings.
            if(!this.spec.hoop){
                const pos=new T.Vector3(p.x,p.y,p.z);
                const push=a.v0.clone().sub(v).multiplyScalar(.04).clampLength(0,.6);
                sim.netWave={pos,push,type:1,birth:sim.time};
                if(sim.time>(a.lastScore||0)-1.0)sim.play('swish',pos,min(.84,.2+.08*a.v0.length()));
            }
        }
        if(b.impulse>.008)this.lastHit=sim.time;
    }
    step(sim,dt){
        const {pack,balls}=this;
        if(!this.live){
            if(balls.length===0)return;
            this.live=pack.free.pop()||{field:new NetField(pack.spec),wire:null};
        }
        const live=this.live,f=live.field;
        if(f.advance(dt,balls))for(const b of balls)if(b.impulse>1e-8)this.apply(sim,b);
        balls.length=0;
        this.peak=max(this.peak,f.offset);
        if(f.hits===0||f.quiet>.08){
            if(this.mesh.geometry!==pack.rest.g){this.mesh.geometry=pack.rest.g;this.restores++;sim.renderer.moved=true;}
            f.reset();pack.free.push(live);this.live=null;this.dirty=false;
        }else this.dirty=true;
    }
    draw(sim){
        if(!this.dirty)return;
        const {pack,live}=this;
        if(!live.wire)live.wire=wireMesh(pack.spec,pack.row,true);
        updateWire(live.wire,pack.spec,live.field.pos);
        this.mesh.geometry=live.wire.g;
        this.dirty=false;
        if(this.obj.position.distanceToSquared(sim.eye)<1800)sim.renderer.moved=true;
    }
}

export class BallNets{
    constructor(sim,netting){
        this.sim=sim;this.units=[];this.balls=sim.things.filter(a=>a.kind==='football'||a.kind==='basketball');
        fitBallSurfaces(this.balls);
        const packs=new Map();
        const add=(a,kind,scale=1)=>{
            const key=kind+':'+scale;
            if(!packs.has(key))packs.set(key,packFor(kind,scale,netting.index));
            this.units.push(new Unit(sim.renderer,a,packs.get(key)));
        };
        for(const a of sim.byType.goal||[])add(a,'goal');
        for(const a of sim.byType.hoop||[])add(a,a.area?.includes('体育馆')?'indoor':'hoop');
        for(const a of netting.practice)add(a,'practice',a.scale);
    }
    step(dt){
        const {sim,units}=this;
        for(const a of this.balls){
            if(a===sim.holding||a.body.isSleeping())continue;
            const p=a.body.translation();
            if(a.rim&&a.rim.distanceToSquared(p)>.56)a.rim=null;
            for(const u of units)if(u.obj.position.distanceToSquared(p)<(u.spec.hoop?2.4:38))u.consider(a,p,dt);
        }
        for(const u of units)if(u.live||u.balls.length)u.step(sim,dt);
    }
    draw(){
        for(const u of this.units)if(u.dirty)u.draw(this.sim);
    }
}
