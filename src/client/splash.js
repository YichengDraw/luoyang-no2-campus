import * as T from 'three';
import Rapier from '@dimforge/rapier3d-compat';
import {frag} from './shaders.js';
import {SnowCover,withSnow} from './snowcover.js';

const G=9.80665, HALF_AXLE=.543, STEP_HEIGHT=.864, LIMIT=14, DROPS=22;
const {clamp,lerp,smoothstep}=T.MathUtils;
const up={x:0,y:0,z:1};
const cell=(i,j)=>2048*i+j;

// Slope, sky exposure, material roughness and the final reflection mask are
// evaluated by the campus shader itself. Disturb only the actual wet floor:
// no second plane, no screen-space sprites for the ripples, no reflected UI.
const rippleGLSL=/* glsl */`
uniform int touchCount;
uniform vec4 touchArea;
uniform vec4 waveFront[${LIMIT}],waveFlow[${LIMIT}];
vec3 wetContact(vec3 p){
    vec3 effect=vec3(0.);
    if(touchCount==0 || any(lessThan(p.xy,touchArea.xy)) || any(greaterThan(p.xy,touchArea.zw)))return effect;
    for(int j=0;j<${LIMIT};++j){
        if(j>=touchCount)break;
        vec4 a=waveFront[j];
        vec2 delta=p.xy-a.xy;
        float rr=dot(delta,delta);
        if(abs(p.z-a.z)>.024 || rr>(a.w+.065)*(a.w+.065))continue;
        vec4 b=waveFlow[j];
        float dist=sqrt(rr+.000002);
        vec2 dir=delta/dist;
        float alignment=dot(dir,b.xy);
        // An almost circular wave from a ball. A rolling tire displaces
        // more water to the sides, leaving a short, split wake behind it.
        float q=dist-a.w*(1.-b.w*alignment*alignment*.34);
        if(q<-.233)continue;
        float profile=exp(-abs(q)*36.)+.4*exp(-abs(q+.071)*32.);
        float phase=q*92.;
        float amplitude=profile*b.z*(1.-b.w*(.68*alignment*alignment+.25*alignment));
        float slope=cos(phase)*amplitude;
        effect.xy+=dir*slope;
        effect.z+=amplitude*(.34+.43*sin(phase)+.57*max(0.,dot(dir,vec2(-.68,.731))));
    }
    return effect;
}
`;

const movingWet=frag.replace('void main(){',rippleGLSL+'\nvoid main(){')
    .replace('vec3 R=reflect(-V,N);',`
        vec3 contact=vec3(0.);
        if(touchCount>0 && wetness>.08 && mask>.5 && abs(vP.z)<.265 &&
           tag!=12 && tag!=13 && tag!=4 && d<23. && metal<.25){
            contact=wetContact(vP);
            N=normalize(N+vec3(contact.xy*.19,0.));
        }
        vec3 R=reflect(-V,N);
    `)
    .replace('vec2 uv=pr.xy/pr.w*.5+.5;', 'vec2 uv=pr.xy/pr.w*.5+.5+contact.xy*.011;')
    .replace('gl_FragColor=vec4(outColor,alpha);',
        'gl_FragColor=vec4(outColor+vec3(.144,.171,.184)*clamp(contact.z,-.41,1.),alpha);');

// A number of campus surfaces (paving, lawn, water features and track) sit
// over the same invisible collision slab. Index their flat visible faces at
// build time. Keep only inverse 2x2 transforms, never the source scene arrays.
class Paving{
    constructor(scene){
        this.cells=new Map();this.large=[];
        for(const parts of Object.values(scene.parts))for(const p of parts){
            if((p[0]!=='b'&&p[0]!=='m')||p[1]==='collision'||p[11]>3)continue;
            const [shape,name,x,y,z,w,h,d,angle,ry,rx]=p;
            const top=shape==='b'?z+.5*d:z;
            if(top<-.265||top>.304||rx||ry||name.startsWith('ctx_'))continue;
            const mat=scene.mats[name],kind=mat[3];
            // Keep broad hardscape and court faces. Interior floor finishes,
            // furnishings, turf, sand, kerbs and the fountain occlude them.
            const rain=(name.startsWith('hdPave')||kind==='paving'||kind==='asphalt'||/^ath_(track|hard_)/.test(name)||
                /^(whiteTrim|fineBlack|roadLine|roadStripe)$/.test(name))&&mat[1]>=.42&&mat[2]<.25;
            const wet=rain?name:null,grass=kind==='grass'||kind==='dirt';
            if(shape==='b'){
                if(w*h<.024||w<.035||h<.035)continue;
                const c=Math.cos(angle),s=Math.sin(angle),u=w*c,v=w*s,a=-h*s,b=h*c;
                this.add(x-(u+a)*.5,y-(v+b)*.5,top,u,v,a,b,false,wet,grass);
            }else if(rain||grass){
                const verts=p[14];
                for(const f of p[15]){
                    const a=verts[f[0]];
                    for(let i=1;i+1<f.length;i++){
                        const b=verts[f[i]],c=verts[f[i+1]];
                        if(Math.abs(a[2]-b[2])+Math.abs(a[2]-c[2])>.012)continue;
                        this.add(x+a[0],y+a[1],z+a[2],b[0]-a[0],b[1]-a[1],c[0]-a[0],c[1]-a[1],true,wet,grass);
                    }
                }
            }
        }
    }
    add(x,y,z,u,v,a,b,tri,wet,grass){
        const det=u*b-v*a;
        if(Math.abs(det)<.00005)return;
        const t={x,y,z,ax:b/det,ay:-a/det,bx:-v/det,by:u/det,tri,wet,grass};
        const x0=Math.floor((x+Math.min(0,u,a,u+a))/8),x1=Math.floor((x+Math.max(0,u,a,u+a))/8);
        const y0=Math.floor((y+Math.min(0,v,b,v+b))/8),y1=Math.floor((y+Math.max(0,v,b,v+b))/8);
        if((x1-x0+1)*(y1-y0+1)>96){this.large.push(t);return;}
        for(let i=x0;i<=x1;i++)for(let j=y0;j<=y1;j++){
            const id=cell(i,j);
            let faces=this.cells.get(id);
            if(!faces)this.cells.set(id,faces=[]);
            faces.push(t);
        }
    }
    at(x,y){
        let top;
        for(const group of [this.large,this.cells.get(cell(Math.floor(x/8),Math.floor(y/8)))]){
            if(!group)continue;
            for(const t of group){
                if(top&&top.z>t.z)continue;
                const dx=x-t.x,dy=y-t.y,u=dx*t.ax+dy*t.ay;
                if(u<-.00001||u>1.00001)continue;
                const v=dx*t.bx+dy*t.by;
                if(v<-.00001||v>1.00001||(t.tri&&u+v>1.00001))continue;
                top=t;
            }
        }
        return top;
    }
}

// Match the trilinear lookup in shaders.js rather than the nearest-voxel
// approximation used for camera exposure. The floor lookup sits 254 mm up.
function openSky(data,x,y,z){
    const {grid,probeData:{size,origin,scale}}=data;
    const [w,h,d]=size;
    const u=(x-origin[0])/scale[0],v=(y-origin[1])/scale[1],q=(z+.254-origin[2])/scale[2];
    if(u<0||v<0||q<0||u>w||v>h||q>d)return 1;
    const fx=clamp(u-.5,0,w-1),fy=clamp(v-.5,0,h-1),fz=clamp(q-.5,0,d-1);
    const i=Math.floor(fx),j=Math.floor(fy),k=Math.floor(fz);
    const dx=i<w-1?4:0,dy=j<h-1?4*w:0,dz=k<d-1?4*w*h:0;
    const plane=n=>lerp(lerp(grid[n],grid[n+dx],fx-i),lerp(grid[n+dy],grid[n+dy+dx],fx-i),fy-j);
    const n=4*(i+w*(j+h*k));
    return lerp(plane(n),plane(n+dz),fz-k)/255;
}

const dropsVert=/* glsl */`
attribute vec3 droplet;
uniform float pixelHeight;
varying vec2 appearance;
void main(){
    vec4 p=modelViewMatrix*vec4(position,1.);
    gl_Position=projectionMatrix*p;
    float px=projectionMatrix[1][1]*pixelHeight*.5* droplet.x/max(.08,-p.z);
    gl_PointSize=clamp(px,1.13,7.);
    appearance=vec2(droplet.y*min(1.,px)*(1.-smoothstep(7.,18.,-p.z)),droplet.z);
}
`;
const dropsFrag=/* glsl */`
varying vec2 appearance;
void main(){
    vec2 d=gl_PointCoord-.5;
    d.x*=1.11;
    float r=dot(d,d);
    if(r>.25)discard;
    float sparkle=1.-smoothstep(.0,.103,dot(d+vec2(.105,.17),d+vec2(.105,.17)));
    vec3 c=vec3(.61,.723,.777)+vec3(.274,.231,.213)*sparkle;
    gl_FragColor=vec4(c*appearance.y,appearance.x*(1.-smoothstep(.036,.25,r)));
}
`;

function spray(R){
    const geometry=new T.BufferGeometry();
    for(const name of ['position','droplet']){
        geometry.setAttribute(name,new T.BufferAttribute(new Float32Array(LIMIT*DROPS*3),3).setUsage(T.DynamicDrawUsage));
    }
    const material=new T.ShaderMaterial({vertexShader:dropsVert,fragmentShader:dropsFrag,
        uniforms:{pixelHeight:{value:R.main.height}},transparent:true,depthWrite:false});
    const points=new T.Points(geometry,material);
    points.name='雨后水花';points.frustumCulled=false;points.renderOrder=16;points.visible=false;
    R.effects.add(points);
    return points;
}


// Velocity, count and ejection angle are sampled once at contact. All drops
// then follow the same gravity as the rigid bodies. A fixed seed per impact
// keeps a paused frame (and its photograph) stable.
function crown(event,seed){
    const {kind,energy,dx,dy}=event;
    let state=seed>>>0;
    const rnd=()=>((state=Math.imul(1664525,state)+1013904223>>>0)/4294967296);
    const tire=kind==='wheel',ball=kind==='ball';
    const count=Math.round(tire?3+energy*4:ball?9+energy*13:5+energy*9);
    const drops=[];
    for(let j=0;j<count;j++){
        const a=2*Math.PI*(j+rnd()*.8)/count;
        const r=ball?.068:tire?.018:.055;
        let ux=Math.cos(a),uy=Math.sin(a);
        if(tire){
            const side=j%2?-1:1,back=.19+.55*rnd();
            ux=side*dy-dx*back;uy=-side*dx-dy*back;
        }
        const spread=(.37+.71*rnd())*(.4+energy*.62);
        const vx=ux*spread+dx*.11,vy=uy*spread+dy*.11;
        const vz=(.49+.64*rnd())*(.53+energy*(ball?1.76:tire?.92:1.16));
        drops.push({x:r*ux,y:r*uy,vx,vy,vz,size:(.0023+.0054*rnd())*(.55+energy*.67),
            alpha:.39+.39*rnd(),light:.81+.24*rnd()});
    }
    return drops;
}

const seasonal=withSnow(movingWet);

export class Splash{
    constructor(renderer,sim){
        this.R=renderer;this.sim=sim;
        this.ground=new Paving(sim.scene);
        this.snow=new SnowCover(renderer,sim.scene.flora);
        this.events=[];this.sequence=0;
        this.counts={step:0,wheel:0,ball:0};
        this.balls=sim.things.filter(b=>b.kind==='basketball'||b.kind==='football')
            .map(b=>({b,pos:new T.Vector3(),vz:0,last:-1}));
        this.previous=new T.Vector3();
        this.flow={touchCount:{value:0},touchArea:{value:new T.Vector4()},
            waveFront:{value:Array.from({length:LIMIT},()=>new T.Vector4())},
            waveFlow:{value:Array.from({length:LIMIT},()=>new T.Vector4())}};
        this.patched=[];
        for(const material of Object.values(renderer.programs)){
            if(material.fragmentShader!==frag||material.transparent||material.defines?.SPRITE||material.defines?.BRANCHES)continue;
            this.patched.push([material,material.uniforms]);
            material.uniforms={...material.uniforms,...this.flow};
            if(material.defines?.BASIN)material.fragmentShader=movingWet;
            else {
                Object.assign(material.uniforms,this.snow.u);
                material.fragmentShader=seasonal;
            }
            material.needsUpdate=true;
        }
    }
    // Check the contact itself, not the camera. A wet exterior seen through
    // a doorway should never turn a nearby indoor floor into a puddle.
    waterAt(x,y,z){
        if((this.R.u?.wet?.value??(this.R.mode==='rain'?1:0))<.27||Math.abs(z)>.32)return;
        const ground=this.ground.at(x,y);
        if(!ground?.wet||Math.abs(ground.z)>=.265||Math.abs(z-ground.z)>.059)return;
        const sky=openSky(this.R.data,x,y,ground.z);
        let wet=smoothstep(sky,.32,.78);
        if(wet<.13)return;
        const s=this.sim;
        const floor=s.floorAt(x,y,ground.z+.26,.36);
        if(!floor||Math.abs(floor.z-ground.z)>.064)return;
        if(s.world.castRay(new Rapier.Ray({x,y,z:ground.z+.041},up),10,true,Rapier.QueryFilterFlags.ONLY_FIXED,undefined,s.col))return;
        if(this.snow.after){
            const sun=this.R.u.sunDir.value;
            const shade=sun.z<=0||s.world.castRay(new Rapier.Ray({x,y,z:ground.z+.044},sun),74,true,Rapier.QueryFilterFlags.ONLY_FIXED,undefined,s.col);
            wet*=this.snow.film(x,y,shade?0:1);
            if(wet<.13)return;
        }
        return {z:ground.z,wet,material:ground.wet};
    }
    hit(kind,x,y,z,dx,dy,speed,birth,part){
        if(this.snow.active){
            const face=this.ground.at(x,y);
            if(kind!=='ball'&&face&&Math.abs(face.z-z)<.104&&this.snow.exposed(x,y,face.z)&&
               openSky(this.R.data,x,y,face.z)>.38)
                this.snow.contact(kind,x,y,face.z,this.sim.yaw,dx,dy,part);
            else if(kind==='wheel')this.snow.tracks.breakTrail();
            return;
        }
        const water=this.waterAt(x,y,z);
        if(!water)return;
        const tire=kind==='wheel',ball=kind==='ball';
        const intensity=ball?.26+speed*.099:tire?.17+speed*.087:.25+.112*speed;
        const energy=clamp(intensity,.21,1)*Math.sqrt(water.wet);
        const life=(tire?.26:ball?.48:.39)+energy*(tire?.22:.35);
        const e={kind,x,y,z:water.z,dx,dy,speed,energy,birth,life,radius:0,material:water.material};
        e.drops=crown(e,++this.sequence*6137+this.sim.ticks);
        this.counts[kind]++;
        if(this.events.length===LIMIT)this.events.shift();
        this.events.push(e);
        // Footstep splashes already come from Acoustics. Only add tire hiss
        // and brief ball contacts, inheriting its spatial falloff and mute.
        if(ball||(tire&&speed>2&&birth-(this.lastHiss??-1)>.177)){
            this.sim.play('splash',e,energy*(ball?.58:.18));
            if(tire)this.lastHiss=birth;
        }
    }
    player(dt){
        const s=this.sim,p=s.position,q=this.previous;
        if(!s.ground||s.flying||s.seated||p.z>1.21||p.z<.52){
            this.stepPhase=0;this.wheelTravel=0;return;
        }
        const deltaX=p.x-q.x,deltaY=p.y-q.y,dist=Math.hypot(deltaX,deltaY);
        const speed=dist/dt;
        if(speed>11)return;
        if(s.riding){
            const b=s.riding;
            if(this.bike!==b||speed<.55){this.wheelTravel=0;return;}
            // Emit at fixed travel intervals, including both hubs on turns.
            const spacing=this.snow.active ? .116+Math.min(.108,speed*.011) : .215+Math.min(.135,speed*.018);
            let next=spacing-this.wheelTravel;
            for(;next<=dist;next+=spacing){
                const t=clamp(next/dist,0,1),birth=this.time-dt*(1-t);
                const yaw=lerp(this.oldYaw,b.angle,t),sign=b.rideSpeed<0?-1:1;
                const x=lerp(q.x,p.x,t),y=lerp(q.y,p.y,t),z=lerp(q.z,p.z,t)-STEP_HEIGHT;
                for(const axle of [-HALF_AXLE,HALF_AXLE]){
                    const a=yaw+(axle>0?b.steer:0);
                    this.hit('wheel',x-axle*Math.sin(yaw),y+axle*Math.cos(yaw),z,-Math.sin(a)*sign,Math.cos(a)*sign,speed,birth,axle);
                }
            }
            this.wheelTravel=dist+spacing-next;
            this.stepPhase=0;return;
        }
        if(!this.wasGround&&this.lastVz< -1.1){
            for(const side of [-.119,.119]){
                this.hit('step',p.x+Math.cos(s.yaw)*side,p.y+Math.sin(s.yaw)*side,p.z-STEP_HEIGHT,
                    -Math.sin(s.yaw),Math.cos(s.yaw),Math.max(-this.lastVz,speed),this.time,side);
            }
            this.stepPhase=0;return;
        }
        if(speed<.18){this.stepPhase=.579;return;}
        // Match the same gait as the existing left/right sound model.
        this.stepPhase+=Math.min(3.47,speed/(.469+.189*speed))*dt;
        if(this.stepPhase<1)return;
        this.stepPhase%=1;this.side=-this.side;
        const dx=deltaX/dist,dy=deltaY/dist,ahead=.148+Math.min(.261,speed*.062);
        this.hit('step',p.x+dx*ahead+Math.cos(s.yaw)*this.side,p.y+dy*ahead+Math.sin(s.yaw)*this.side,
            p.z-STEP_HEIGHT,dx,dy,speed,this.time,this.side);
    }
    bounce(item,dt){
        const {b,pos,vz}=item,s=this.sim,p=b.center;
        const velocity=b.body.linvel();
        // The simulation makes multiple fixed steps per displayed frame.
        // Recover the contact within the frame from incoming speed and height.
        if(b!==s.holding&&vz<-.76&&velocity.z>-.17&&velocity.z-vz>1.05&&
           this.time-item.last>.079&&p.z<2.24&&p.distanceToSquared(s.eye)<380&&p.distanceToSquared(pos)<11){
            const floor=s.floorAt(p.x,p.y,p.z+.03,2.76);
            if(floor&&Math.abs(floor.z)<.29){
                const gap=Math.max(0,pos.z-b.radius-floor.z);
                const impulse=Math.sqrt(vz*vz+2*G*gap);
                const flight=(impulse+vz)/G;
                if(flight<dt+.031&&p.z-floor.z-b.radius<.059+Math.max(0,velocity.z)*(dt+.025)){
                    const t=clamp(flight/dt,0,1),dx=p.x-pos.x,dy=p.y-pos.y;
                    const l=Math.max(.001,Math.hypot(dx,dy));
                    this.hit('ball',lerp(pos.x,p.x,t),lerp(pos.y,p.y,t),floor.z,dx/l,dy/l,impulse,this.time-(1-t)*dt);
                    item.last=this.time;
                }
            }
        }
        pos.copy(p);item.vz=b===s.holding?0:velocity.z;
    }
    draw(){
        if(!this.points)this.points=spray(this.R);
        const m=this.points,g=m.geometry,xyz=g.attributes.position,info=g.attributes.droplet;
        const u=this.flow;
        let n=0,lowX=Infinity,lowY=Infinity,highX=-Infinity,highY=-Infinity;
        for(const [i,e] of this.events.entries()){
            const elapsed=Math.max(0,this.time-e.birth),t=elapsed/e.life;
            const tire=e.kind==='wheel',ball=e.kind==='ball';
            const waveSpeed=.398+e.energy*(ball?.493:tire?.269:.346);
            e.radius=(ball?.067:tire?.029:.046)+waveSpeed*elapsed*(1-.148*t);
            const reach=e.radius+.067;
            lowX=Math.min(lowX,e.x-reach);lowY=Math.min(lowY,e.y-reach);
            highX=Math.max(highX,e.x+reach);highY=Math.max(highY,e.y+reach);
            u.waveFront.value[i].set(e.x,e.y,e.z,e.radius);
            u.waveFlow.value[i].set(e.dx,e.dy,e.energy*(1-t)**1.31,tire?1:ball?.021:.28);
            for(const drop of e.drops){
                const z=.004+elapsed*(drop.vz-G*.5*elapsed);
                if(z<0)continue;
                xyz.setXYZ(n,e.x+drop.x+drop.vx*elapsed,e.y+drop.y+drop.vy*elapsed,e.z+z);
                info.setXYZ(n,drop.size,drop.alpha*smoothstep(z,.0,.021),drop.light);
                n++;
            }
        }
        u.touchCount.value=this.events.length;
        u.touchArea.value.set(lowX,lowY,highX,highY);
        m.visible=n>0;
        if(n){
            xyz.needsUpdate=info.needsUpdate=true;
            m.material.uniforms.pixelHeight.value=this.R.main.height;
        }
        g.setDrawRange(0,n);
    }
    clear(){
        this.events.length=0;this.flow.touchCount.value=0;
        this.stepPhase=.579;this.wheelTravel=0;this.side=-.14;
        if(this.points){this.points.visible=false;this.points.geometry.setDrawRange(0,0);}
    }
    update(){
        const s=this.sim;
        const changed=this.snow.update(s.position);
        if(!this.snow.active&&(this.R.u?.wet?.value??(this.R.mode==='rain'?1:0))<.27){
            if(this.wet)this.clear();
            this.wet=false;return;
        }
        const dt=s.time-(this.time??s.time);
        const jump=changed||!this.wet||this.spawn!==s.spawn||dt>.36||this.previous.distanceToSquared(s.position)>8;
        this.time=s.time;this.wet=true;this.spawn=s.spawn;
        if(this.snow.active&&(jump||!s.ground||s.seated||s.flying||this.bike!==s.riding||!s.riding))
            this.snow.tracks.breakTrail();
        if(jump){
            this.clear();
            for(const item of this.balls){
                item.pos.copy(item.b.center);item.vz=item.b.body.linvel().z;
            }
        }else if(dt>0){
            for(let i=this.events.length-1;i>=0;i--){
                if(this.time-this.events[i].birth>=this.events[i].life)this.events.splice(i,1);
            }
            this.player(dt);
            if(!this.snow.active)for(const item of this.balls)this.bounce(item,dt);
            if(this.events.length||this.flow.touchCount.value)this.draw();
        }
        if(this.snow.active)this.snow.upload();
        this.wasGround=s.ground&&!s.flying;this.lastVz=s.vz;
        this.bike=s.riding;this.oldYaw=s.riding?.angle;
        this.previous.copy(s.position);
    }
    dispose(){
        this.snow.dispose();this.clear();
        if(this.points){
            this.points.removeFromParent();this.points.geometry.dispose();this.points.material.dispose();
        }
        for(const [material,uniforms] of this.patched){
            material.fragmentShader=frag;material.uniforms=uniforms;material.needsUpdate=true;
        }
        this.patched.length=0;
    }
}

