import * as T from 'three';
import {BallNets} from './ballnets.js';
import {aero,immersion} from './fluidforces.js';
import {rideBike} from './bike.mjs';
import {Circuit} from './circuit.js';
import {SciencePair} from './science_pair.js';
import {SolarTrainer} from './solar.js';
import R from '@dimforge/rapier3d-compat';
const V=T.Vector3,Q=T.Quaternion;
const {cos,sin,abs,max,min,sqrt,hypot,PI,exp}=Math;
const {damp,clamp}=T.MathUtils;
const Z=new V(0,0,1),Y=new V(0,1,0),down=new V(0,0,-1),o=new V(),rotUp=new Q().setFromAxisAngle(new V(1,0,0),PI*.5);
const ROT=z=>new Q().setFromAxisAngle(Z,z),vec=a=>new V().fromArray(a),set=v=>new V(v.x,v.y,v.z);
const mass={artifact:.58,book:.408,chair:4.65,box:2.7,basketball:.625,football:.432};
export const names={solar:'手电',hypocycloid:'内摆线齿轮',magnet:'磁力钢球',studio:'录播台',circuit:'串联电路',tap:'水龙头',artifact:'三彩',book:'书本',chair:'椅子',box:'纸箱',basketball:'篮球',football:'足球',bicycle:'自行车',slide:'校门',fan:'吊扇',globe:'地球仪',pendulum:'牛顿摆',seat:'座位',jet:'喷泉',switch:'照明',door:'门',screen:'大屏'};
const positive=(a,b)=>a+(b-a)*.5;
const dt=1/90,HEIGHT=.864,EYE=1.615,RADIUS=.262,BOTTOM=EYE-HEIGHT;
const GROUP=0x0001ffff,HUMAN=0x0002ffff,PROP=0x0004ffff,HELD=0x0004fffd,DOOR=0x0008ffff;
const directions=new Map([['KeyW',0],['KeyS',1],['KeyA',2],['KeyD',3]]);
const arrow=(k)=>k?1:0;
const chord=(k1,k2)=>arrow(k1)-arrow(k2);
const isBall=a=>a.kind==='basketball'||a.kind==='football';
// Only free sporting balls bypass the original goal-net barriers.
const NET=0x0010ffff,propGroup=a=>isBall(a)?(PROP&~0x10):PROP;
const ydir=(yaw)=>new V(-sin(yaw),cos(yaw),0),xdir=(yaw)=>new V(cos(yaw),sin(yaw),0);
export async function bootPhysics(){
    await R.init();
}
function materialContact(name){
    if(/turf|grass|lawn|soil/.test(name))return [.78,.035,'grass'];
    if(/ath_|rubber|court|track/.test(name))return [.73,.22,'rubber'];
    if(/wood|table|parquet|pine|oak|walnut/.test(name))return [.58,.36,'wood'];
    if(/steel|gm_metal|alu/.test(name))return [.31,.42,'steel'];
    return [.63,.16,'stone'];
}
function rigid(world,p,yaw,dynamic=true){
    let desc=(dynamic?R.RigidBodyDesc.dynamic():R.RigidBodyDesc.kinematicPositionBased()).setTranslation(...p).setRotation(ROT(yaw));
    return world.createRigidBody(desc);
}
function speed(q){return Math.hypot(q.x,q.y,q.z);}
const stepEase=n=>n*n*(3-2*n);
export class Simulation{
    constructor(renderer,scene,notify=()=>{}){
        this.renderer=renderer;this.scene=scene;this.notify=notify;this.camera=renderer.camera;
        this.world=new R.World({x:0,y:0,z:-9.80665});
        const W=this.world;
        W.timestep=dt;W.numSolverIterations=6;W.maxCcdSubsteps=3;
        this.solids=new Map();this.objects=new Map();
        this.actions=scene.actions;this.byType={};this.things=[];this.gates=[];this.opening=new Set();
        this.ground=true;this.flying=false;this.speed=0;this.vz=0;this.yaw=0;this.pitch=0;
        this.forward=new V(0,1,0);this.eye=new V();this.eyePath=new V();this.position=new V();
        this.velocity=new V();this.phase=0;this.lean=0;
        this.time=0;this.bob=0;this.accum=0;this.keys={};this.stick={x:0,y:0};this.ticks=0;
        this.score={basketball:0,football:0};this.charging=false;this.power=0;this.fountain=true;
        this.lightToggles=[];this.spawn=null;this.lastGround=0;this.surface='stone';this.dist=0;
        this.grouped={};this.basketballHit=false;
        this.keysTurn=true;this.zoom=false;this.gateHold=0;this.doorsAuto=false;
        const started=performance.now();
        for(const s of renderer.campus.solids)this.fixed(s);
        for(const [idx,a] of this.actions.entries()){
            a.id=idx;a.origin=vec(a.p);a.yaw0=a.rz||0;a.center=a.origin.clone();
            (this.byType[a.kind]??=[]).push(a);
            if(a.kind==='circuit')a.circuit=new Circuit(this,a);
            if(a.kind==='solar')this.solar=new SolarTrainer(this,a);
            if(a.kind==='hypocycloid'||a.kind==='magnet')a.exhibit=new SciencePair(this,a);
            if(a.kind==='hoop')this.rim(a);
            if(a.kind==='door'||a.kind==='slide')this.door(a);
            if(a.kind==='bicycle')this.cycle(a);
            if(mass[a.kind])this.prop(a);
            if(a.kind==='globe'||a.kind==='pendulum'){
                a.axisV=vec(a.axis).normalize();a.baseQ=ROT(a.rz);a.phi=0;a.omega=0;
                if(a.kind==='pendulum'){
                    (this.grouped[a.group]??=[]).push(a);
                    a.center.z-=a.length;
                }
            }
            if(a.kind==='fan'){a.on=true;a.rate=8;a.phase=a.p[1]%PI;}
        }
        for(let group of Object.values(this.grouped))group.sort((a,b)=>a.index-b.index);
        if(renderer.campus.netting)this.nets=new BallNets(this,renderer.campus.netting);
        this.createController();
        W.step();this.syncObjects();
        console.info('Physics',W.colliders.len(),'shapes,',W.bodies.len(),'bodies,',Math.round(performance.now()-started),'ms');
    }
    fixed({k,m,pos,q,scale,softNet}){
        if(k==='b'&&scale.x>900&&scale.y>900){
            // Avoid loss of GJK precision when a centimetre-scale capsule
            // is swept across a kilometre-sized exactly flat slab.
            const cells=44;
            const unit=new V(scale.x/cells+.012,scale.y/cells+.012,scale.z);
            for(let i=0;i<cells;i++)for(let j=0;j<cells;j++){
                const center=new V(pos.x+((i+.5)/cells-.5)*scale.x,pos.y+((j+.5)/cells-.5)*scale.y,pos.z);
                this.fixed({k,m,pos:center,q,scale:unit});
            }
            return;
        }
        let desc;
        if(k==='c'){
            desc=R.ColliderDesc.cylinder(scale.z/2,scale.x);q=q.clone().multiply(rotUp);
        }else if(k==='s')desc=R.ColliderDesc.ball(scale.x);
        else desc=R.ColliderDesc.cuboid(max(.001,scale.x/2),max(.001,scale.y/2),max(.001,scale.z/2));
        let [f,r,surface]=materialContact(m);
        desc.setTranslation(pos.x,pos.y,pos.z).setRotation(q).setFriction(f).setRestitution(r).setCollisionGroups(softNet?NET:GROUP);
        const col=this.world.createCollider(desc);this.solids.set(col.handle,{surface,m});
    }
    rim(a){
        const n=20,r=.231,ir=.011;
        for(let j=0;j<n;j++){
            let t=2*PI*j/n,desc=R.ColliderDesc.cuboid(r*sin(PI/n),ir,ir);
            desc.setTranslation(a.p[0]+r*cos(t),a.p[1]+r*sin(t),a.p[2]).setRotation(ROT(t+PI/2)).setFriction(.41).setRestitution(.61).setCollisionGroups(GROUP);
            this.world.createCollider(desc);
        }
    }
    door(a){
        a.slide=a.kind==='slide';a.t=a.opened||0;a.goalFraction=a.t;a.startFraction=a.t;
        a.theta=a.rz+(a.slide?0:a.t*a.swing*a.sign*PI*.49);
        a.body=rigid(this.world,a.p,a.theta,false);
        let col=R.ColliderDesc.cuboid(a.w*.498,a.slide?.055:.032,a.h*.494);
        col.setTranslation(a.slide?0:a.w*a.sign*.5,0,a.h*.5).setCollisionGroups(DOOR).setFriction(.31).setRestitution(.2);
        a.col=this.world.createCollider(col,a.body);this.objects.set(a.col.handle,a);
        if(a.slide)this.gates.push(a);
        this.doorTransform(a,true);
    }
    doorTransform(a,initial){
        const p=a.obj.position.copy(a.origin);
        if(a.slide)p.x+=a.dx*a.t;
        else a.theta=a.rz+a.t*a.swing*a.sign*PI*.49;
        a.obj.rotation.z=a.theta;
        a.center.copy(p);a.center.z+=a.h*.51;
        if(!a.slide)a.center.addScaledVector(xdir(a.theta),a.sign*a.w*.5);
        if(!initial){
            if(a.slide)a.body.setNextKinematicTranslation(p);
            else a.body.setNextKinematicRotation(a.obj.quaternion);
        }
    }
    startDoor(a,target){
        if(a.goalFraction===target)return;
        a.startFraction=a.t;a.doorTime=0;a.duration=(a.slide?2.49:.79)*max(.25,abs(target-a.t));a.goalFraction=target;
        this.opening.add(a);
    }
    gate(requested,manual=false){
        if(manual)this.gateHold=this.time+9.5;
        if(this.gates[0]?.goalFraction===requested)return;
        for(let a of this.gates)this.startDoor(a,requested);
        this.play('slide',new V(-2.6,.2,1),.87);
    }
    doors(){
        const p=this.position;
        if(!this.flying&&this.time>this.gateHold&&p.z<3&&abs(p.y)<4.2&&p.x>-8.35&&p.x<2.65)this.gate(1);
        for(let a of this.opening){
            let t=min(1,(a.doorTime+dt)/a.duration);
            let next=a.startFraction+(a.goalFraction-a.startFraction)*stepEase(t);
            if(!this.flying&&p.z+HEIGHT>a.p[2]&&p.z-HEIGHT<a.p[2]+a.h&&abs(a.center.y-p.y)<a.w+1&&abs(a.center.x-p.x)<a.w+1){
                const gap=(u)=>{
                    let ang=a.slide?0:a.rz+u*a.sign*a.swing*PI*.49;
                    let dx=p.x-a.p[0]-(a.slide?a.dx*u:0),dy=p.y-a.p[1];
                    let x0=cos(ang)*dx+sin(ang)*dy,y0=cos(ang)*dy-sin(ang)*dx;
                    x0-=a.slide?0:a.w*a.sign*.5;
                    return hypot(max(0,abs(x0)-a.w*.5),y0);
                };
                if(gap(next)<RADIUS+.059&&gap(next)<gap(a.t)-.00001){
                    if(!a.warned||this.time-a.warned>4){this.notify('让开一点，门就能继续转动');a.warned=this.time;}
                    continue;
                }
            }
            a.t=next;a.doorTime+=dt;this.doorTransform(a,false);
            if(t>=1)this.opening.delete(a);
            this.renderer.moved=true;
        }
    }
    prop(a){
        let b=a.body=rigid(this.world,a.p,a.rz);
        const ball=isBall(a);
        const add=(d,weight,x=0,y=0,z=0)=>{
            d.setTranslation(x,y,z).setMass(weight).setCollisionGroups(propGroup(a));
            d.setFriction(ball?.59:.63).setRestitution(a.kind==='basketball'?.818:a.kind==='football'?.69:.12);
            if(ball)d.setRestitutionCombineRule(R.CoefficientCombineRule.Max);
            const c=this.world.createCollider(d,b);
            this.objects.set(c.handle,a);(a.cols??=[]).push(c);
        };
        if(ball){
            a.radius=a.kind==='basketball'?.12:.1099;add(R.ColliderDesc.ball(a.radius),mass[a.kind]);
        }else if(a.kind==='book')add(R.ColliderDesc.cuboid(.095,.13,.014),mass.book);
        else if(a.kind==='artifact'){
            // Convex hull of the foot and shoulders. Rotates and tips in all axes.
            const r=a.radius,h=a.height,jar=h<.21;
            const base=jar?[[.575,-.5],[.692,-.366],[.84,-.245],[.947,-.118],[1,.026],[.98,.13],[.926,.233],[.798,.309],[.628,.462],[.553,.5]]:
                [[.541,-.5],[.85,-.283],[.954,-.193],[1,-.106],[.974,-.051],[.863,.02],[.696,.071],[.4,.146]];
            const neck=[[.4,.146],[.284,.209],[.264,.291],[.27,.362],[.309,.406],[.454,.472],[.402,.5]];
            const section=(profile,weight)=>{
                const pts=[];
                for(const [rr,z] of profile)for(let j=0;j<24;j++){
                    let u=j*PI/12;pts.push(r*rr*cos(u),r*rr*sin(u),z*h);
                }
                add(R.ColliderDesc.convexHull(new Float32Array(pts)),(a.mass||mass.artifact)*weight);
            };
            section(base,jar?1:.844);if(!jar)section(neck,.156);
        }else if(a.kind==='chair'){
            add(R.ColliderDesc.cuboid(.20,.20,.021),1.88,0,0,-.02);
            add(R.ColliderDesc.cuboid(.20,.023,.218),.97,0,-.19,.171);
            for(let x of [-.17,.17])for(let y of [-.16,.16])add(R.ColliderDesc.cuboid(.019,.019,.214),.45,x,y,-.246);
        }else add(R.ColliderDesc.cuboid(.17,.147,.15),mass.box);
        b.setLinearDamping(ball?.072:.22);b.setAngularDamping(ball?.271:.36);b.enableCcd(true);
        a.before=a.origin.clone();a.v0=new V();a.cool=0;
        this.things.push(a);
    }
    cycle(a){
        a.body=rigid(this.world,a.p,a.rz,false);a.steer=0;a.wheel=0;
        a.col=this.world.createCollider(R.ColliderDesc.cuboid(.205,.85,.50).setTranslation(0,0,.545).setCollisionGroups(DOOR),a.body);
        this.objects.set(a.col.handle,a);
        a.center.z+=.848;a.angle=a.rz;
    }
    createController(){
        const world=this.world;
        this.body=rigid(world,[0,-7,2],0,false);
        this.col=world.createCollider(R.ColliderDesc.capsule(HEIGHT-RADIUS,RADIUS).setRotation(rotUp).setCollisionGroups(HUMAN),this.body);
        const c=this.controller=world.createCharacterController(.011);
        c.setUp(Z);c.setSlideEnabled(true);
        c.setMaxSlopeClimbAngle(.84);c.setMinSlopeSlideAngle(.91);
        c.enableAutostep(.252,.14,false);c.enableSnapToGround(.25);
        c.setCharacterMass(63);c.setApplyImpulsesToDynamicBodies(true);
    }
    play(k,pos,gain=1){this.audio?.one(k,pos,gain);}
    quietInput(){
        this.pitchGoal=null;
        this.keys={};this.stick={x:0,y:0};this.charging=false;this.zoom=false;this.power=0;
    }
    actionAt(kind,pos=this.eye){
        let found=null,m=Infinity;
        for(let a of this.byType[kind]||[]){
            const x=pos.distanceToSquared(a.center);if(x<m){m=x;found=a;}
        }return found;
    }
    floorAt(x,y,z,to=320){
        let r=new R.Ray({x,y,z},down);
        const hit=this.world.castRay(r,to,true,R.QueryFilterFlags.ONLY_FIXED,undefined,this.col);
        if(!hit)return null;
        return {z:z-hit.timeOfImpact,surface:this.solids.get(hit.collider.handle)?.surface||'stone',collider:hit.collider};
    }
    clearAt(p){
        const c=this.world.intersectionWithShape(p,rotUp,this.col.shape,undefined,HUMAN,this.col,this.body,col=>col.handle!==this.riding?.col?.handle);
        return !c;
    }
    fit(p,search=1.72,depth=2.65){
        for(let i=0;i<8;i++){
            let d=[0,.155,.294,.426,.64,.91,1.24,1.70][i];if(d>search)break;
            let steps=i===0?1:i<3?8:16;
            for(let j=0;j<steps;j++){
                let x=p.x+d*cos(2*PI*j/steps),y=p.y+d*sin(2*PI*j/steps);
                const drop=this.floorAt(x,y,p.z+.082,depth);if(!drop)continue;
                let k=new V(x,y,drop.z+HEIGHT+.024);
                if(k.z-BOTTOM>p.z+1.11)continue;
                if(this.clearAt(k))return k;
            }
        }return null;
    }
    at(p,fly=false){
        const q=fly?null:this.fit(p);
        this.flying=!q;
        this.position.copy(q||p.clone().addScaledVector(Z,-BOTTOM));
        this.body.setTranslation(this.position,true);
        this.body.setNextKinematicTranslation(this.position);
        this.col.setEnabled(!this.flying);
        this.ground=!this.flying;
        this.velocity.setScalar(0);this.vz=0;this.speed=0;this.lean=0;this.bob=0;this.phase=0;this.phaseZ=0;this.accum=0;
        this.eye.copy(this.position).addScaledVector(Z,BOTTOM);
        this.eyePath.copy(this.eye);
        this.updateCamera(0,true);this.renderer.moved=true;
    }
    warp(v){
        if(typeof v==='string')v=this.scene.views.find(x=>x.id===v);
        if(!v)return false;
        this.solar?.restore();
        this.release(false);this.unsit();if(this.riding)this.dismount(true);
        this.quietInput();this.spawn=v;
        let p=vec(v.eye),t=vec(v.target).sub(p);
        this.yaw=Math.atan2(-t.x,t.y);this.pitch=Math.atan2(t.z,hypot(t.x,t.y));
        this.nativeFov=v.fov;this.cameraFov=v.fov;this.renderer.setFov(v.fov);
        this.at(p,v.mode==='fly');
        this.selection=null;this.raycache=null;this.striding=false;
        return true;
    }
    fly(){
        this.unsit();if(this.riding)this.dismount(true);
        if(this.flying){
            let q=this.fit(this.eye,1.72,500);
            if(!q){this.notify('下面没有可站立的位置，稍微挪开再降落');return;}
            this.at(q.addScaledVector(Z,BOTTOM),false);
        }else this.at(this.eye.clone(),true);
        this.notify(this.flying?'自由飞行 · 空格上升，C 下降':'回到地面');
    }
    get canInspect(){return this.holding?.kind==='book'||this.holding?.kind==='artifact';}
    inspect(){
        if(!this.canInspect)return false;
        this.inspecting=!this.inspecting;this.pitchGoal=null;
        this.examX=0;this.examZ=0;this.charging=false;this.power=0;
        if(this.inspecting){
            const book=this.holding.kind==='book',obj=this.holding;
            const vertical=Math.tan(this.camera.fov*PI/360);
            const w=book?.196:obj.radius*2.1,h=book?.26:obj.height;
            this.examLength=clamp(Math.max(h/(1.07*vertical),w/(1.57*vertical*this.camera.aspect))+(book?.024:obj.radius*.57),.365,1.02);
            this.notify('拖动旋转 · 缩放查看细节',2.2);
        }
        return true;
    }
    look(x,y){
        if(this.inspecting){
            this.examZ+=x*.0064;this.examX+=y*.0064;return;
        }
        this.pitchGoal=null;
        const sensitivity=this.zoom?.00142:.00234;
        this.yaw-=x*sensitivity;this.pitch=clamp(this.pitch-y*sensitivity,-1.548,1.548);
        if(this.riding)this.yaw=this.riding.angle+clamp(this.yaw-this.riding.angle,-1.58,1.58);
    }
    jump(){
        if(this.seated){this.unsit();return;}
        if(this.flying||this.riding)return;
        if(this.ground||this.time-this.lastGround<.102){
            this.vz=4.24;this.ground=false;this.lastGround=-1;
            this.play('jump',this.eye,.58);
        }else this.jumpUntil=this.time+.124;
    }
    direction(){
        this.forward.set(-sin(this.yaw)*cos(this.pitch),cos(this.yaw)*cos(this.pitch),sin(this.pitch));
    }
    walk(){
        const k=this.keys;
        let tx=chord(k.KeyD,k.KeyA)+this.stick.x,ty=chord(k.KeyW,k.KeyS)+this.stick.y;
        const moving=hypot(tx,ty),fast=k.ShiftLeft||k.ShiftRight||k.Run;
        if(this.seated){
            if(moving>.1)this.unsit();else return;
        }
        if(moving>1){tx/=moving;ty/=moving;}
        if(this.riding){
            this.ride(tx,ty,fast);return;
        }
        const dv=this.flying?this.forward.clone():ydir(this.yaw);
        const v=dv.multiplyScalar(ty).addScaledVector(xdir(this.yaw),tx);
        if(this.flying)v.z+=chord(k.Space||k.KeyQ,k.KeyC||k.ControlLeft);
        const topSpeed=this.flying?(fast?25.1:7.76):this.holding?.kind==='chair'?1.71:fast?5.63:2.19;
        const s=this.flying?9.3:this.ground?17.1:3.62;
        this.velocity.lerp(v.multiplyScalar(topSpeed),1-exp(-s*dt));
        const dp=this.velocity.clone().multiplyScalar(dt);
        if(this.flying){
            this.position.add(dp);
            this.position.x=clamp(this.position.x,-451,476);this.position.y=clamp(this.position.y,-210,547);
            this.position.z=clamp(this.position.z,.23-BOTTOM,330);
            this.body.setNextKinematicTranslation(this.position);
            this.speed=this.velocity.length();this.ground=false;this.bob=0;return;
        }
        this.vz=max(-36,this.vz-9.80665*dt);
        // Gravity already contributes once per fixed tick. Keeping that same small
        // displacement on a landing permits the controller to climb a kerb.
        dp.z=this.vz*dt;
        this.stepBody(dp);
        this.phase+=this.speed*dt*(fast?4.32:5.63);
        this.bob=damp(this.bob,this.ground?Math.min(1,this.speed*.49)*(fast?.029:.016):0,13,dt);
        this.dist+=this.speed*dt;
        if(this.position.z < -12)this.warp(this.spawn);
    }
    stepBody(dp){
        const ctrl=this.controller;
        ctrl.computeColliderMovement(this.col,dp,undefined,HUMAN,this.riding?(c=>c.handle!==this.riding.col.handle):undefined);
        const delta=ctrl.computedMovement();let land=ctrl.computedGrounded()&&this.vz<=.02;
        if(land){
            if(!this.ground&&this.vz<-2.28)this.play('land',this.eye,Math.min(1.36,-this.vz*.16));
            this.vz=0;this.lastGround=this.time;
        }else if(this.vz>0&&delta.z<dp.z-.0006)this.vz=0;
        this.ground=land;
        this.position.add(delta);
        this.speed=hypot(delta.x,delta.y)/dt;
        this.body.setNextKinematicTranslation(this.position);
        if(land&&this.jumpUntil>this.time){this.jumpUntil=0;this.jump();}
        if(land&&this.ticks%13===0){
            let f=this.floorAt(this.position.x,this.position.y,this.position.z,.984);
            this.surface=f?.surface||'stone';
        }
    }
    ride(tx,ty,fast){
        const a=this.riding;
        let v=rideBike(this,tx,ty,fast,dt);
        const next=ydir(a.angle).multiplyScalar(v*dt);next.z=-.00135;
        const xy=ydir(a.angle).multiplyScalar(Math.sign(v));
        const point=this.position.clone().addScaledVector(Z,-.427);
        const h=v&&this.world.castRay(new R.Ray(point,xy),.96,true,undefined,HUMAN,this.col,this.body,col=>col.handle!==a.col.handle);
        if(h&&h.timeOfImpact<=.89+abs(v)*dt){v=0;next.x=0;next.y=0;}
        this.vz=max(-16,this.vz-9.81*dt);
        if(!this.ground)next.z=this.vz*dt;
        this.stepBody(next);
        if(this.speed<abs(v)*.44&&abs(v)>.33)v*=.22;
        this.dist+=this.speed*dt;
        this.bob=.005*Math.min(1,this.speed);this.phase+=dt*this.speed*4.5;
        const ground=this.position.clone().addScaledVector(Z,-HEIGHT-.009);
        a.obj.position.copy(ground);a.obj.rotation.set(0,-this.lean,a.angle,'ZXY');
        a.rideSpeed=v;a.wheel-=Math.sign(v)*this.speed*dt/.339;
        a.body.setNextKinematicTranslation(ground);a.body.setNextKinematicRotation(ROT(a.angle));
        for(let m of a.obj.children)if(m.userData.spin){
            m.rotation.x=a.wheel;m.rotation.z=m.userData.spin==='rim_front'?a.steer:0;
        }
        a.center.copy(ground);a.center.z+=.83;
        this.renderer.moved=this.speed>.01||abs(a.steer)>.02;
    }
    mount(a){
        if(this.holding)this.release(false);
        a.col.setEnabled(false);a.rideSpeed=0;a.grip=null;a.steerRequest=a.steer=0;
        this.riding=a;
        this.yaw=a.angle;this.pitch=-.36;
        this.at(a.obj.position.clone().addScaledVector(Z,EYE+.003),false);
        if(this.flying){a.col.setEnabled(true);this.riding=null;this.notify('请先将车移到平地');return;}
        this.play('bike',a.center);this.notify('W 蹬车　A D 转向　空格刹车　B 车铃　E 下车');
    }
    dismount(force=false){
        let a=this.riding;if(!a)return;
        a.col.setEnabled(true);
        let landing;
        if(!force){
            for(let d of [-.71,.71,-1.24,1.24]){
                let trial=this.eye.clone().addScaledVector(xdir(a.angle),d);
                let foot=this.fit(trial,.42,3.7);if(foot){landing=foot;break;}
            }
            if(!landing){this.notify('两侧空间不足，向前骑一点再下车');a.col.setEnabled(false);return;}
        }
        a.obj.rotation.set(0,0,a.angle,'ZXY');a.rideSpeed=0;
        this.riding=null;this.lean=0;this.play('bike',a.center,.56);
        if(landing)this.at(landing.addScaledVector(Z,BOTTOM));
    }
    sit(a){
        this.savedEyes={yaw:this.yaw,pitch:this.pitch};
        this.seated=a;this.yaw=a.yaw;this.pitch=-.095;this.play('sit',a.center);
        this.velocity.setScalar(0);this.speed=0;this.bob=0;
        this.notify('已坐下 · 按 E 或前进键起身');
        this.updateCamera(.03,false);
    }
    unsit(){
        if(!this.seated)return;
        this.play('sit',this.seated.center,.65);
        this.seated=null;
    }
    pickup(a){
        this.holding=a;a.rim=null;this.charging=false;this.power=0;a.body.wakeUp();
        for(let c of a.cols)c.setCollisionGroups(HELD);
        if(!isBall(a))a.grip=ROT(-this.yaw).multiply(new Q().copy(a.body.rotation()));
        this.length=a.kind==='chair'?1.21:a.kind==='book'?.71:.77;
        this.play('pickup',a.center);
        if(a.kind==='basketball'){
            if(this.pitch<.01)this.pitchGoal=.168;
            this.notify('瞄向篮筐，按 J 辅助投篮 · 长按左键自行蓄力',3.6);
            return;
        }
        if(this.canInspect){this.notify('按 J 近看，拖动旋转 · E 放下');return;}
        this.notify((isBall(a)?'按住鼠标左键或 T 蓄力，松开投出':'按住鼠标左键或 T 抛出')+' · E 放下');
    }
    charge(active,sideSpin=0){
        if(!this.holding||this.inspecting)return;
        if(!active&&this.charging){this.release(true,sideSpin);return;}
        this.charging=active;this.power=0;
    }
    throwVelocity(a){
        const dir=this.forward.clone(),v=this.power;
        let base=a.kind==='basketball'?5.71+v*7.24:a.kind==='football'?6.34+v*12.1:a.kind==='book'?2.63+v*5.71:1.3+v*3.37;
        return dir.multiplyScalar(base).addScaledVector(this.velocity,.72).addScaledVector(Z,isBall(a)?.32:.15);
    }
    release(launch=false,sideSpin=0){
        let a=this.holding;if(!a)return;
        this.holding=null;this.inspecting=false;
        let v=launch?this.throwVelocity(a):this.velocity.clone().multiplyScalar(.55);
        const spin=xdir(this.yaw).multiplyScalar(launch?(isBall(a)?8.94:2.51):0);
        if(launch&&isBall(a))spin.z=-clamp(sideSpin,-1,1)*(a.kind==='football'?31:17);
        a.body.setLinvel(v,true);a.body.setAngvel(spin,true);
        this.play(launch?'throw':'pickup',a.center,launch?.64:.39);
        this.charging=false;this.power=0;
        if(isBall(a))for(const c of a.cols)c.setCollisionGroups(HELD&~0x10);
        a.noClip=this.time+.168;
    }
    grabStep(){
        const a=this.holding;
        if(!a)return;
        if(this.charging)this.power=clamp(this.power+dt/1.24,0,1);
        const goal=this.eye.clone().addScaledVector(this.forward,this.length).addScaledVector(Z,a.kind==='chair'?-.329:-.164);
        goal.addScaledVector(xdir(this.yaw),.171+this.power*.077);
        if(this.inspecting)goal.copy(this.eye).addScaledVector(this.forward,this.examLength);
        const d=goal.sub(a.body.translation());
        if(d.lengthSq()>13){this.release(false);return;}
        const v=set(a.body.linvel());
        const force=d.multiplyScalar(760).addScaledVector(v,-51).addScaledVector(Z,9.807);
        force.clampLength(0,180);
        a.body.applyImpulse(force.multiplyScalar(a.body.mass()*dt),true);
        if(a.grip){
            let target=ROT(this.yaw).multiply(a.grip);
            if(this.inspecting){
                const rx=this.pitch+this.examX+(a.kind==='book'?PI*.5:0);
                target=ROT(this.yaw).multiply(new Q().setFromAxisAngle(new V(1,0,0),rx)).multiply(ROT(this.examZ));
            }
            const delta=target.multiply(new Q().copy(a.body.rotation()).invert());
            const turn=delta.w>=0?1:-1;
            const omega=new V(delta.x,delta.y,delta.z).multiplyScalar(turn*19.51).clampLength(0,6.);
            a.body.setAngvel(omega,true);
        }else a.body.setAngvel(set(a.body.angvel()).multiplyScalar(.85),true);
    }
    sport(){
        if(this.canInspect)return this.inspect();
        if(this.holding?.kind==='basketball')return this.bank();
        if(!this.kick())this.notify('面向球门靠近足球，或拿起篮球面向篮筐');
    }
    bank(){
        // Compute one feasible impulse at release. It is an assisted shot:
        // after that instant all contacts and the score come from the simulation.
        const ball=this.holding;
        if(!ball||ball.kind!=='basketball')return false;
        const dir=ydir(this.yaw);let h=null,best=1.e6;
        for(const hoop of this.byType.hoop||[]){
            const diff=hoop.center.clone().sub(this.eye);
            let r=hypot(diff.x,diff.y),align=dir.dot(diff)/max(.001,r);
            if(r>11.5||r<1.67||align<.804||abs(diff.z)>3.43)continue;
            let penalty=r+10*(1-align);
            if(penalty<best){best=penalty;h=hoop.center;}
        }
        if(!h||this.flying){this.notify('请在篮筐前约 2 到 11 米处面向它');return false;}
        if(ball.center.distanceToSquared(this.eye)>1.71){this.notify('等球到手，再投一次');return false;}
        const launch=ball.center.clone(),displacement=h.clone().sub(launch);
        const horizontal=hypot(displacement.x,displacement.y),spin=xdir(this.yaw).multiplyScalar(8.94);
        const seconds=clamp(sqrt(horizontal/4.26)+.135,.91,1.78);
        const steps=Math.round(seconds/dt),T=steps*dt;
        const velocity=displacement.clone().multiplyScalar(1/T).addScaledVector(Z,4.903325*T);
        for(let i=0;i<5;i++){
            const p=launch.clone(),v=velocity.clone(),w=spin.clone(),acc=new V();
            for(let j=0;j<steps;j++){
                const air=this.renderer?.weather;
                aero(acc,air,p,(air?.time||0)+j*dt,ball.radius,ball.body.mass(),v,w);
                v.addScaledVector(acc,dt).addScaledVector(Z,-9.80665*dt);
                p.addScaledVector(v,dt);
                v.multiplyScalar(1/(1+dt*.072));w.multiplyScalar(1/(1+dt*.271));
            }
            velocity.addScaledVector(h.clone().sub(p),1/T);
        }
        this.release(true);
        ball.body.setLinvel(velocity,true);ball.body.setAngvel(spin,true);
        this.pitchGoal=Math.atan2(h.z-this.eye.z+.48,hypot(h.x-this.eye.x,h.y-this.eye.y));
        this.notify('辅助投篮 · 初速 '+velocity.length().toFixed(1)+' 米/秒',1.32);
        return true;
    }
    netResponse(a,v){
        if(a.kind==='football'){
            for(let goal of this.byType.goal||[]){
                if(a.center.distanceToSquared(goal.center)>25)continue;
                const delta=a.center.clone().sub(goal.center),normal=ydir(goal.rz);
                const inward=delta.dot(normal),x=delta.dot(xdir(goal.rz)),z=delta.z;
                if(inward<.18||z>goal.h||z<.09||abs(x)>goal.w*.5)return;
                // Retire the normal component of velocity as the mesh cups the ball.
                const stretch=inward-(2.04-1.282*(z-.042)/2.429-.256);
                if(stretch>-.034 && v.dot(normal)>1.01 && this.time>(a.netTime||0)){
                    a.netTime=this.time+.32;
                    const speed=v.dot(normal);
                    const slow=v.clone().addScaledVector(normal,-speed*.979).multiplyScalar(.51);
                    slow.addScaledVector(normal,-min(1.69,speed*.098));slow.z=min(.08,slow.z*.5);
                    a.body.setLinvel(slow,true);a.body.setAngvel(set(a.body.angvel()).multiplyScalar(.46),true);
                    this.netWave={pos:a.center.clone(),push:normal.multiplyScalar(min(.62,speed*.046)),type:1,birth:this.time};
                    this.play('swish',a.center,.76);
                }
                return;
            }
        }else if(a.kind==='basketball'&&a.rim){
            const z=a.rim.z-a.center.z;
            if(z>.65||z<-.15||a.center.distanceToSquared(a.rim)>.56){a.rim=null;return;}
            if(z>=0&&v.z<0){
                let t=clamp(z/.42,0,1);
                let accel=a.rim.clone().sub(a.center);accel.z=0;
                accel.multiplyScalar(179*t).addScaledVector(v,-(1.1+5.7*t));
                a.body.applyImpulse(accel.multiplyScalar(a.body.mass()*dt),false);
            }
        }
    }
    kick(){
        let a=this.actionAt('football');
        if(!a||this.position.distanceTo(a.center)>2.27||this.flying||this.holding||this.seated||this.riding)return false;
        let toward=ydir(this.yaw),delta=a.center.clone().sub(this.position);
        if(toward.dot(delta)<-.32)return false;
        let shot=toward.multiplyScalar(16.31+max(0,this.speed)*1.04);
        shot.z=clamp(4.61+sin(this.pitch)*6.2,1.25,9.58);
        if(this.pitch<-.1)this.pitchGoal=-.048;
        a.body.setLinvel(shot,true);a.body.setAngvel(xdir(this.yaw).multiplyScalar(-18),true);
        this.play('kick',a.center);return true;
    }
    resetProp(a){
        if(this.holding===a)this.release(false);
        a.body.setTranslation(a.origin,true);
        a.body.setRotation(ROT(a.rz),true);
        a.body.setLinvel(o,true);a.body.setAngvel(o,true);
        for(let c of a.cols)c.setCollisionGroups(propGroup(a));
        a.noClip=0;a.before.copy(a.origin);a.center.copy(a.origin);
        this.renderer.moved=true;
    }
    resetNearby(){
        if(this.solar?.held){this.solar.toggle();return;}
        if(this.seated){this.unsit();return;}
        if(this.holding){this.resetProp(this.holding);this.notify('物件已放回原处');return;}
        if(this.riding){this.riding.rideSpeed=0;this.play('bell',this.eye);return;}
        let count=0;
        for(let a of this.things)if(a.origin.distanceTo(this.eye)<(isBall(a)?76:6.9)&&abs(a.origin.z-this.eye.z)<3.37){
            this.resetProp(a);count++;
        }
        if(count)this.notify('附近的可移动物件已归位');
        else{this.warp(this.spawn);this.notify('已回到当前起点');}
    }
    showTarget(a){
        if(!a)return '';
        switch(a.kind){
        case 'door':return a.goalFraction>.46?'关门':'开门';
        case 'slide':return a.goalFraction>.46?'合上校门':'推开校门';
        case 'seat':return '坐下';
        case 'switch':return a.lightState===1?'关灯':'开灯';
        case 'circuit':return a.circuit.prompt;
        case 'solar':return this.solar.prompt;
        case 'hypocycloid':case 'magnet':return a.exhibit.prompt;
        case 'studio':return a.channel?'切到讲台近景':'切到全班广角';
        case 'tap':return this.taps?.caption(a)||(a.on?'关闭水龙头':'打开水龙头');
        case 'fan':return a.on?'关闭吊扇':'启动吊扇';
        case 'screen':return a.lessonOn?'切换课件':'打开大屏';
        case 'jet':return this.fountain?'关闭喷泉':'开启喷泉';
        case 'bicycle':return '骑上自行车';
        case 'pendulum':return '拉起牛顿摆';
        case 'globe':return '转动地球仪';
        default:return '拿起'+(a.kind==='artifact'?(a.label||'三彩'):names[a.kind]);
        }
    }
    prompt(){
        if(this.riding)return '下车';
        if(this.seated)return '起身';
        if(this.holding)return '放下'+names[this.holding.kind];
        return this.showTarget(this.selection);
    }
    choose(){
        if(this.holding||this.seated||this.riding)return null;
        if(this.solar?.held)return this.solar.a;
        let best=Infinity,found=null;
        const p=this.eye,D=this.forward,hit=new V(),ray=new V();
        for(const a of this.actions){
            const k=a.kind;if(k==='goal'||k==='hoop')continue;
            const dist2=p.distanceToSquared(a.center);if(dist2>(k==='screen'?888:272))continue;
            let before=0,offset=.43,limit=2.25,priority=.12,range=.43;
            hit.copy(a.center);
            if(k==='door'||k==='slide'||k==='screen'){
                const theta=a.theta??a.rz,w=a.w*.487,h=a.h*.49,x=cos(theta),y=sin(theta);
                let ux=p.x-a.center.x,uy=p.y-a.center.y,z=(y*D.x-x*D.y);
                let q=abs(z)>.004?(-y*ux+x*uy)/z:-1;
                let u0=clamp(ux*x+uy*y+max(0,q)*(D.x*x+D.y*y),-w,w);
                hit.x+=x*u0;hit.y+=y*u0;hit.z+=clamp(p.z-a.center.z+max(0,q)*D.z,-h,h);
                if(k==='slide'){limit=5.61;offset=.64;priority=.02;}
                if(k==='screen'){limit=min(23,max(3.82,a.w*1.24+1.89));offset=.39;priority=.11;}
                else if(k==='door'){limit=2.36;offset=.32;priority=.092;}
            }else if(k==='seat'){limit=1.86;hit.z-=.32;priority=.28;offset=.52;}
            else if(k==='bicycle'){limit=2.7;priority=.071;offset=.77;}
            else if(k==='studio'){offset=.469;priority=.004;limit=2.64;}
            else if(k==='tap'){offset=.186;limit=1.93;priority=.008;}
            else if(k==='fan'){limit=4.39;offset=.74;}
            else if(k==='switch'){offset=.28;priority=.024;}
            else if(k==='globe'){limit=2.84;offset=.69;}
            else if(k==='jet'){limit=3.86;offset=.71;hit.z+=.37;}
            else if(k==='circuit'){offset=.43;priority=.004;limit=2.14;}
            else if(k==='solar'){offset=.318;priority=.003;limit=2.46;}
            else if(a.exhibit){offset=.245;priority=.004;limit=2.35;}
            else if(k==='pendulum'){offset=.179;priority=.01;}
            else if(mass[k]){limit=isBall(a)?2.91:2.15;offset=isBall(a)?.47:k==='chair'?.48:.261;priority=.005;}
            else continue;
            ray.copy(hit).sub(p);
            let d2=ray.lengthSq();if(d2>limit*limit||d2<.0004)continue;
            let t=ray.dot(D),d=sqrt(d2);if(t<-.045)continue;
            let edge=sqrt(max(0,d2-t*t)),rad=offset+.093*d;
            if(isBall(a)&&!this.flying&&this.pitch<.39){
                const reach=hypot(ray.x,ray.y);
                if(reach<2.47&&ray.dot(ydir(this.yaw))>.858*reach&&ray.z<-.51){
                    edge=min(edge,.137+reach*.109);
                }
            }
            if(edge>rad&&!(d<1.15&&t>.07&&['door','seat','bicycle'].includes(k)))continue;
            let cost=edge/rad*.71+d/limit*.172+priority;
            if(cost>best)continue;
            if(k!=='jet'){
                if(k==='seat'){
                    const sight=hit.clone().sub(p);sight.z+=.363;
                    if(sight.length()>.25&&this.world.castRay(new R.Ray(p,sight.clone().normalize()),sight.length()-.18,true,R.QueryFilterFlags.ONLY_FIXED,HUMAN,this.col,this.body))continue;
                }else{
                const allowance=k==='bicycle'?.75:k==='chair'?.43:k==='globe'?.715:k==='switch'?.188:.203;
                if(d>allowance){
                    const obstruction=this.world.castRay(new R.Ray(p,ray.multiplyScalar(1/d)),d-allowance,true,undefined,HUMAN,this.col,this.body,
                        c=>this.objects.get(c.handle)!==a);
                    if(obstruction)continue;
                }
            }
            }
            found=a;best=cost;
        }
        return found;
    }
    use(a=null){
        if(this.holding){this.release(false);return;}
        if(this.riding){this.dismount();return;}
        if(this.seated){this.unsit();return;}
        a=a||this.choose();
        if(!a){this.notify('靠近物件，把画面中心对准它');return;}
        const k=a.kind;
        if(mass[k])this.pickup(a);
        else if(k==='slide')this.gate(+(a.goalFraction<.47),true);
        else if(k==='door'){
            this.startDoor(a,+(a.goalFraction<.47));this.play('door',a.center);
        }else if(k==='seat')this.sit(a);
        else if(k==='bicycle')this.mount(a);
        else if(k==='jet'){this.fountain=!this.fountain;this.play('switch',a.center);this.notify(this.fountain?'喷泉已开启':'喷泉已关闭');}
        else if(k==='circuit')a.circuit.toggle();
        else if(k==='solar')this.solar.toggle();
        else if(a.exhibit)a.exhibit.toggle();
        else if(k==='studio')this.studio?.toggle(a);
        else if(k==='tap')this.taps?.toggle(a);
        else if(k==='fan'){a.on=!a.on;this.play('switch',a.center);}
        else if(k==='switch'){
            a.lightState=a.lightState===1?-1:1;
            this.lightToggles=this.lightToggles.filter(x=>x!==a);this.lightToggles.unshift(a);
            this.play('switch',a.center);this.notify(a.lightState===1?'已打开附近照明':'已关闭附近照明');
        }else if(k==='screen'){
            this.play('switch',a.center,.82);
            const tip=this.lessons?.toggle(a);
            a.lessonOn=!!tip&&tip!=='屏幕已关闭';if(tip)this.notify(tip);
        }else if(k==='globe'){
            const sh=xdir(a.rz).dot(this.forward);
            a.omega=clamp(a.omega+(sh<-.05?-1:1)*3.85,-9.11,9.11);
            this.play('switch',a.center,.42);this.notify('转轴倾斜 23.44° · 再按 E 施力');
        }else if(k==='pendulum'){
            const row=this.grouped[a.group];
            for(let x of row){x.omega=0;x.phi=0;}
            const right=a.index>=row.length*.5;
            const pair=!!(this.keys.ShiftLeft||this.keys.ShiftRight);
            (right?row[row.length-1]:row[0]).phi=right?-.79:.79;
            if(pair)(right?row[row.length-2]:row[1]).phi=right?-.79:.79;
            this.notify('放开'+(pair?'两颗':'一颗')+'钢球 · Shift + E 可同时拉起两颗');
        }
    }
    updateExhibits(){
        for(const a of this.byType.circuit||[])a.circuit.update(dt);
        this.solar?.update(dt);
        for(const k of ['hypocycloid','magnet'])for(const a of this.byType[k]||[])a.exhibit.update(dt);
        const renderer=this.renderer;
        for(let a of this.byType.globe||[])if(abs(a.omega)>.001){
            a.phi+=a.omega*dt;a.omega*=exp(-dt*.48);
            a.obj.quaternion.setFromAxisAngle(a.axisV,a.phi).premultiply(a.baseQ);
            if(a.center.distanceToSquared(this.eye)<240)renderer.moved=true;
        }
        for(let row of Object.values(this.grouped)){
            if(row.every(a=>abs(a.omega)<.0004&&abs(a.phi)<.00025))continue;
            const L=row[0].length,D=row[0].radius*2,sub=dt/12;
            // A damped pendulum for each bob, with an impulse projected onto
            // the tangents of the two arcs at every steel-to-steel contact.
            for(let step=0;step<12;step++){
                for(let a of row){
                    a.omega+=(-9.80665/L*sin(a.phi)-.055*a.omega)*sub;
                    a.phi+=a.omega*sub;
                }
                for(let pass=0;pass<3;pass++)for(let j=0;j<row.length-1;j++){
                    let k=pass===1?row.length-2-j:j,a=row[k],b=row[k+1];
                    let xa=sin(a.phi),za=cos(a.phi),xb=sin(b.phi),zb=cos(b.phi);
                    let dx=D+L*(xa-xb),dz=L*(za-zb),distance=hypot(dx,dz);
                    if(distance>D+.000002)continue;
                    let da=(-za*dx+xa*dz)/distance,db=(-zb*dx+xb*dz)/distance;
                    const w=max(.001,da*da+db*db);
                    const closing=(a.omega*da-b.omega*db)*L;
                    if(closing>0){
                        const jn=1.989*closing/w;
                        a.omega-=jn*da/L;b.omega+=jn*db/L;
                        if(closing>.17&&this.time>(this.nextClick||0)){
                            this.play('cradle',a.center,min(1,closing*.73));this.nextClick=this.time+.052;
                        }
                    }
                    let delta=max(0,D-distance)*.78/w;
                    a.phi-=delta*da/L;b.phi+=delta*db/L;
                }
            }
            for(let a of row){
                a.obj.quaternion.setFromAxisAngle(a.axisV,a.phi).premultiply(a.baseQ);
                a.center.set(0,0,-a.length).applyQuaternion(a.obj.quaternion).add(a.origin);
            }
            if(this.eye.distanceToSquared(row[0].origin)<180)renderer.moved=true;
        }
        for(let a of this.byType.fan||[]){
            if(this.eye.distanceToSquared(a.center)>3700)continue;
            a.rate=damp(a.rate,a.on?10.22:0,1.3,dt);a.phase+=a.rate*dt;
            a.obj.rotation.z=a.rz+a.phase;
        }
    }
    beforeStep(){
        for(let a of this.things){
            if(a.noClip&&this.time>=a.noClip&&a!==this.holding){
                if(a.center.distanceToSquared(this.position)>.392||this.flying){
                    for(let c of a.cols)c.setCollisionGroups(propGroup(a));a.noClip=0;
                }
            }
            if(a.body.isSleeping())continue;
            a.before.copy(a.body.translation());a.v0.copy(a.body.linvel());
            if(isBall(a)&&a!==this.holding){
                const v=a.v0,w=set(a.body.angvel());
                const air=this.renderer?.weather;
                if(v.lengthSq()>.005||air?.ref||a.before.z<a.radius+.11){
                    if(!this.nets)this.netResponse(a,v);
                    const force=aero(new V(),air,a.before,air?.time,a.radius,a.body.mass(),v,w);
                    immersion(force,this.renderer?.basin?.field,a.before,v,a.radius,a.body.mass(),dt);
                    a.body.applyImpulse(force.multiplyScalar(a.body.mass()*dt),false);
                }
            }
        }
    }
    scored(a){
        const p=a.center,b=a.before;
        if(a.kind==='basketball'&&b.z>p.z){
            for(let hoop of this.byType.hoop||[]){
                let ring=hoop.center;
                if(b.z<=ring.z||p.z>ring.z)continue;
                let t=(b.z-ring.z)/(b.z-p.z);
                if(hypot(b.x+(p.x-b.x)*t-ring.x,b.y+(p.y-b.y)*t-ring.y)<.144){
                    a.rim=ring;
                    this.netWave={pos:ring.clone(),push:vec([a.v0.x*.044,a.v0.y*.044,-.162]),type:2,birth:this.time};
                    return true;
                }
            }
        }
        if(a.kind==='football')for(let goal of this.byType.goal||[]){
            let y=ydir(goal.rz),d0=b.clone().sub(goal.center),d1=p.clone().sub(goal.center);
            if(d0.dot(y)<=a.radius&&d1.dot(y)>a.radius&&abs(d1.dot(xdir(goal.rz)))<goal.w*.5-a.radius&&d1.z<goal.h-a.radius&&d1.z>0)return true;
        }
        return false;
    }
    syncObjects(){
        for(let a of this.things){
            if(a.body.isSleeping()&&a.asleep)continue;
            a.asleep=a.body.isSleeping();
            a.center.copy(a.body.translation());
            a.obj.position.copy(a.center);a.obj.quaternion.copy(a.body.rotation());
            if(a.center.z< -5||a.center.distanceToSquared(a.origin)>550*550){this.resetProp(a);continue;}
            const near=a.center.distanceToSquared(this.eye);
            if(near<420&&a.before.distanceToSquared(a.center)>1.e-7)this.renderer.moved=true;
            if(this.holding===a)continue;
            if(near<870&&this.time>a.cool){
                const kick=a.v0.distanceTo(a.body.linvel());
                if(kick>1.45){
                    this.play(isBall(a)?'ball':a.kind,a.center,min(1.38,kick*.134));
                    a.cool=this.time+.093;
                }
            }
            if(isBall(a)&&this.time>(a.lastScore||0)&&this.scored(a)){
                a.lastScore=this.time+1.2;this.score[a.kind]++;
                this.notify((a.kind==='basketball'?'进篮':'进球')+'！本次累计 '+this.score[a.kind]+' 球');
                this.play('swish',a.center);
            }
        }
    }
    setLights(){
        const n=this.netWave,u=this.renderer.u;
        if(u.netPush&&!this.nets){
            let dt=n?this.time-n.birth:100;
            u.netPush.value.w=dt<1.42?n.type:0;
            if(u.netPush.value.w){
                u.netAnchor.value.copy(n.pos);
                let a=dt<.14?Math.sin(11.22*dt):Math.exp(-3.6*(dt-.14))*Math.cos(16.7*(dt-.14));
                u.netPush.value.set(n.push.x*a,n.push.y*a,n.push.z*a,n.type);
            }
        }
        let lamps=this.renderer.u.localLamp.value;
        let i=0;
        for(let a of this.lightToggles){
            if(this.eye.distanceToSquared(a.center)>Math.pow((a.radius||6)+55,2))continue;
            lamps[i++].set(a.p[0],a.p[1],a.p[2],(a.radius||6)*a.lightState);
            if(i===lamps.length)break;
        }
        for(;i<lamps.length;i++)lamps[i].setScalar(0);
    }
    updateCamera(d,instant=false){
        let a=this.seated;
        const C=this.camera;
        let desired=this.position.clone().addScaledVector(Z,BOTTOM);
        if(a)desired.copy(a.center);
        if(this.riding)desired.addScaledVector(ydir(this.riding.angle),.038).addScaledVector(Z,.13);
        if(instant)this.eyePath.copy(desired);
        else{
            const v=a?10.5:15.7;
            this.eyePath.z=damp(this.eyePath.z,desired.z,this.ground?v:47,d);
            if(a){this.eyePath.x=damp(this.eyePath.x,desired.x,v,d);this.eyePath.y=damp(this.eyePath.y,desired.y,v,d);}
            else{this.eyePath.x=desired.x;this.eyePath.y=desired.y;}
        }
        this.eye.copy(this.eyePath);this.eye.z+=sin(this.phase*2)*this.bob*.53;
        this.eye.addScaledVector(xdir(this.yaw),cos(this.phase)*this.bob*.64);
        C.position.copy(this.eye);
        C.rotation.set(PI*.5+this.pitch,-clamp(this.lean,-.266,.266)*.42,this.yaw,'ZXY');
        this.direction();
        const target=this.zoom?max(26,this.nativeFov*.44):this.nativeFov+(this.riding?min(8,this.speed):0);
        const f=instant?target:damp(this.cameraFov??target,target,15,d);
        if(abs(f-this.cameraFov)>.001){this.cameraFov=f;this.renderer.setFov(f);}
    }
    frame(d){
        d=clamp(d,0,.142);this.accum+=d;
        const k=this.keys;
        if(this.pitchGoal!=null){
            this.pitch=damp(this.pitch,this.pitchGoal,9.39,d);
            if(abs(this.pitch-this.pitchGoal)<.002)this.pitchGoal=null;
        }
        if(this.keysTurn){
            let x=chord(k.ArrowRight,k.ArrowLeft),y=chord(k.ArrowDown,k.ArrowUp);
            if(x||y)this.look(x*697*d,y*549*d);
        }
        this.direction();
        while(this.accum>=dt){
            this.time+=dt;this.ticks++;
            this.doors();this.walk();this.updateExhibits();this.grabStep();this.beforeStep();
            this.world.step();this.nets?.step(dt);
            this.syncObjects();this.accum-=dt;
        }
        this.nets?.draw();this.updateCamera(d);this.setLights();
        this.selection=this.choose();
        this.lessons?.update(d,this.time);
        this.audio?.update(d,{eye:this.eye,forward:this.forward,mode:this.renderer.mode,rain:this.renderer.weather?.rain,wind:this.renderer.u?.localAir?.value?.length(),snow:this.renderer.weather?.snow,indoors:this.renderer.indoor||0,aperture:this.windows?.openFactor(this.eye)||0,
           speed:this.speed,grounded:this.ground,fly:this.flying,riding:!!this.riding,water:this.fountain,surface:this.surface});
    }
}
