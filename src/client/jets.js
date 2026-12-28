import * as T from 'three';
import {ParticleJets} from './hydro.js';

// World units are metres and seconds. The steel nozzles are a little above
// the pool. Each packet keeps the exit speed it had at its time of birth.
const G=9.80665, surface=.0865, hz=120, historySize=256, mask=historySize-1;
const levels=[430,920,1540,2180];
export class JetFlow {
    constructor(outlets,on=true){
        this.outlets=outlets;
        this.time=0;this.tick=0;this.gate=+on;this.lastWet=on?0:-1e6;
        this.history=new Float32Array(historySize).fill(+on);
        this.impacts=new Float32Array(outlets.length).fill(+on);
        this.impact=+on;
        this.lines=outlets.map(a=>{
            const speed=Math.sqrt(2*G*a.height),fall=2*G*(a.p[2]-surface);
            // Seed the arrival queue as though the fountain had been running.
            const queue=new Float32Array(historySize);
            if(on)for(let t=-Math.ceil((speed+Math.sqrt(speed*speed+fall))*hz/G);t<=0;t++)this.emit(queue,t,speed,fall,1);
            return {speed,fall,queue};
        });
    }
    emit(q,t,speed,fall,flow){
        // Three representative packet velocities account for the spread in
        // arrival times. Distribute the impact between adjacent time steps.
        for(let j=0;j<3;j++){
            const v=speed*flow*(j===0?.85:j===1?.941:1);
            const flight=(v+Math.sqrt(v*v+fall))*(hz/G);
            const n=Math.floor(flight),frac=flight-n,w=flow*(j===0?.19:j===1?.42:.39);
            if(t+n>0)q[(t+n)&mask]+=w*(1-frac);
            if(t+n+1>0)q[(t+n+1)&mask]+=w*frac;
        }
    }
    update(dt,on){
        this.time+=dt;
        const tick=Math.floor(this.time*hz+1e-8);
        let dirty=false;
        while(this.tick<tick){
            const i=++this.tick&mask;
            this.gate=Math.min(1,Math.max(0,this.gate+(on?1/24:-1/17)));
            const f=this.gate*this.gate*(3-2*this.gate);
            if(f>0)this.lastWet=this.tick;
            if(this.history[i]!==f){this.history[i]=f;dirty=true;}
            let sum=0;
            for(let k=0;k<this.lines.length;k++){
                const {speed,fall,queue}=this.lines[k];
                if(f>0)this.emit(queue,this.tick,speed,fall,f);
                const hit=this.impacts[k]+.127*(queue[i]-this.impacts[k]);
                this.impacts[k]=hit<.0001?0:hit;queue[i]=0;
                sum+=this.impacts[k];
            }
            this.impact=sum/Math.max(1,this.lines.length);
        }
        return dirty;
    }
    get pressure(){return this.history[this.tick&mask]**2;}
    get active(){return this.tick-this.lastWet<1.36*hz;}
    get seconds(){return this.time%128;}
    // Mirrors birthRate() below, also used for deterministic trajectory tests.
    speedAt(age){
        const p=Math.min(this.tick,this.time*hz-age*hz),i=Math.floor(p),t=p-i;
        return this.history[i&mask]*(1-t)+this.history[(i+1)&mask]*t;
    }
}

const flight=/* glsl */`
uniform highp sampler2D jetHistory;
uniform float jetClock,jetTime,jetTick,jetScale;
uniform vec3 jetAir;
// Distance/time in a transverse air stream, quadratic resistance. Taylor
// expansion for very small x avoids subtracting nearly equal values.
float sweep(float age,float k){
    float x=k*length(jetAir.xy)*age;
    return x<.025?x*(.5+x*(-.333333+x*.25)):1.-log(1.+x)/x;
}
const float g=9.80665,waterZ=.0865,pi2=6.2831853;
vec2 birthRate(float age){
    float p=min(jetTick,jetClock-age*120.);
    int i=int(floor(p));
    float a=texelFetch(jetHistory,ivec2(i&255,0),0).r;
    float b=texelFetch(jetHistory,ivec2((i+1)&255,0),0).r;
    return vec2(mix(a,b,fract(p)),(b-a)*120.);
}
vec2 radial(float a){return vec2(cos(a),sin(a));}
float nozzlePhase(vec3 p){return p.x*2.57+p.y*7.48;}
// Periodic perturbations use whole cycles over the wrapped clock. At a fixed
// birth time a packet therefore retains both its speed and its initial tilt.
vec2 drift(float seed,float t){
    return vec2(.035,-.022)+.052*vec2(sin(seed+pi2*t*1.3125),cos(seed*1.49+pi2*t*1.875));
}
`;

const streamVertex=flight+/* glsl */`
attribute vec4 profile; // nominal launch speed, age, azimuth, strand
varying vec3 vP,vN;
varying vec4 vFluid;
void main(){
    float age=profile.y,theta=profile.z,id=profile.w,side=step(.5,id);
    float t=jetTime-age,seed=nozzlePhase(position),root=seed+id*2.0944;
    vec2 pump=birthRate(age);
    float jitter=sin(seed+pi2*t*.6875);
    float speed=profile.x*(.987+.011*jitter-side*(.016+.025*cos(root)));
    float vz=speed*pump.x,phase=g*age/max(.04,vz);
    float u=min(phase,1.),crest=smoothstep(.25,.94,u);
    float phi=root+.56*sin(root*3.+pi2*t*1.4375);
    float pulse=sin(t*pi2*9.5+root)+.52*sin(t*pi2*15.375+seed);
    float wave=sin(3.*theta+pi2*t*7.+root)+.57*cos(5.*theta-pi2*t*11.0625);
    // Volume flux over the axial spacing between neighbouring emissions.
    // The tail thins as the pump loses pressure and packets stretch apart.
    float growth=vz-age*(g+speed*pump.y);
    float area=clamp(vz/max(.04,growth),.052,4.)*pump.x;
    float radius=mix(.0176,.0054,side)*sqrt(max(.001,area));
    radius*=1.+(.059+.087*crest)*wave+.116*pulse;
    vec2 axis=drift(seed,t);
    axis+=side*(.089+.082*crest+.032*sin(root+pi2*t*2.5))*radial(phi);
    axis+=(.012+.014*crest)*radial(root+pi2*t*5.5);
    vec2 n=radial(theta);
    axis+=jetAir.xy*sweep(age,.024+.035*side);
    vec3 p=position+vec3(age*pump.x*axis+radius*n,age*(vz-.5*g*age));
    // Faster water can catch the slowly rising front at switch-on.
    // Leave the folded part to the free droplets instead of inverting faces.
    float fade=smoothstep(.016,.21,pump.x)*smoothstep(.0,.18,growth)
        *(1.-smoothstep(1.8,4.5,growth/speed))
        *(1.-smoothstep(.57+.08*side,.91+.045*side,phase));
    vec4 mv=viewMatrix*vec4(p,1.);
    vP=p;
    vN=vec3(n,.13*pulse+.047*wave+crest*.22*sin(theta+root+pi2*t*5.5));
    vFluid=vec4(fade,crest,jetScale*radius/max(.1,-mv.z),side);
    gl_Position=projectionMatrix*mv;
}
`;

const streamFragment=/* glsl */`
uniform sampler2D skyMap,poolScene;
uniform vec2 poolPixel;
uniform float jetTime,daylight,lampFactor,skyScale,azimuth;
uniform vec3 sunDir,sunColor,fogColor;
varying vec3 vP,vN;
varying vec4 vFluid;
void main(){
    if(vFluid.x<.012)discard;
    vec3 N=normalize(vN),V=normalize(cameraPosition-vP);
    float w=sin(vP.z*141.+N.x*4.+vP.y*29.-jetTime*6.2831853*13.125);
    float w2=sin(vP.z*83.+N.y*3.+vP.x*14.-jetTime*6.2831853*6.875);
    float detail=smoothstep(1.2,5.5,vFluid.z);
    float ridges=sin(N.x*13.7+N.y*8.3+w*.91+w2*1.02)*detail;
    N=normalize(N+vec3(-N.y,N.x,.87)*(.101*w+.139*w2+.118*ridges));
    float nv=clamp(dot(N,V),0.,1.),f=.0204+.9796*pow(1.-nv,5.);
    vec3 R=reflect(-V,N),T0=refract(-V,N,.7502);
    vec2 skyUV=vec2(.5-(atan(R.y,R.x)+azimuth)/6.2831853,.5+asin(clamp(R.z,-1.,1.))/3.14159265);
    vec3 sky=texture2D(skyMap,skyUV).rgb*sqrt(skyScale);
    vec3 refl=mix(.81*sqrt(fogColor),sky,smoothstep(-.21,.12,R.z));
    vec3 trans=mix(sqrt(fogColor),refl,.22)*vec3(.78,.87,.94);
    float scene=0.;
    if(poolPixel.x>0.){
        // Approximate both interfaces of the round column. At a grazing
        // incidence the second bend is what gives the jet its lensing.
        vec3 backN=normalize(N-2.*dot(N,T0)*T0);
        vec3 through=refract(T0,-backN,1.333);
        vec2 bend=(mat3(viewMatrix)*(through+V)).xy;
        vec2 uv=gl_FragCoord.xy*poolPixel+poolPixel*min(vFluid.z*3.55,33.)*bend;
        trans=texture2D(poolScene,clamp(uv,vec2(.001),vec2(.999))).rgb*vec3(.94,.986,1.);
        scene=1.;
    }
    float foam=clamp(.168+.39*vFluid.y+.105*vFluid.w+.11*(w+w2)+.085*ridges,0.,.78);
    vec3 light=vec3(.77,.875,.95)*(.24+.73*daylight+.27*lampFactor)+sunColor*.088;
    float edge=smoothstep(.3,.71,1.-nv);
    vec3 tint=mix(trans,refl,.156+.821*f);
    tint*=1.+.085*ridges-.23*edge*(1.-f);
    tint=mix(tint,light,foam);
    float h=max(dot(R,sunDir),0.);
    vec3 shine=sunColor*(pow(h,73.)*.43+pow(h,620.)*1.28);
    float filament=smoothstep(.72,1.,.56*ridges+.28*w+.31*w2);
    shine+=vec3(.83,.936,1.)*((.14+.13*lampFactor)*pow(1.-nv,2.)+.28*filament);
    shine+=vec3(.53,.75,1.)*lampFactor*.41*exp(-3.2*max(vP.z-.135,0.));
    float alpha=(.54+.30*scene+.32*f+.16*foam)*vFluid.x;
    gl_FragColor=vec4(tint+shine,min(alpha,.965));
}
`;

const dropsVertex=flight+/* glsl */`
attribute vec4 packet; // birth slot, initial heading, spread, bead size
attribute float speed;
uniform float wind,grade;
varying vec4 vStreak;
varying vec3 vShade;
void main(){
    float age=mod(jetTime-packet.x,2.);
    float rate=birthRate(age).x;
    if(rate<.012||age>1.34){gl_Position=vec4(2.,2.,2.,1.);gl_PointSize=1.;return;}
    float seed=nozzlePhase(position),t=jetTime-age,a=packet.y;
    float wide=packet.z,bead=packet.w;
    float vz=rate*speed*(1.-.173*wide*wide+.016*sin(a*11.+pi2*t*1.125));
    float hit=(vz+sqrt(vz*vz+2.*g*(position.z-waterZ)))/g;
    float bounce=age-hit;
    float rebound=.23+.91*bead;
    if(bounce>0.&&(wide<.45||bounce>2.*rebound/g)){
        gl_Position=vec4(2.,2.,2.,1.);gl_PointSize=1.;return;
    }
    float tau=min(age,hit),phase=g*tau/max(.04,vz);
    float split=smoothstep(.21,.95,phase+.19*wide);
    vec2 d=radial(a+.41*sin(pi2*t*.9375+seed));
    vec2 bias=rate*drift(seed,t);
    vec2 lateral=d*(.054+.39*wide*wide)*rate*(.19+.81*split);
    float diameter=.0034+.0082*bead*bead;
    // Continuous centreline -> fragments, which present more area per mass.
    float k=mix(.024,.000418/diameter,split);
    vec2 driftWind=jetAir.xy*sweep(tau,k);
    vec3 p=position+vec3(d*.017*wide+tau*(bias+lateral+driftWind),tau*(vz-.5*g*tau));
    float dragRatio=k*length(jetAir.xy)*tau;
    vec3 velocity=vec3(bias+lateral+jetAir.xy*(dragRatio/(1.+dragRatio)),vz-g*tau);
    float opacity=(.48+.34*bead)*smoothstep(.005,.25,rate)*(.19+.81*split);
    if(bounce>0.){
        vec2 flick=.41*d+.25*radial(seed+a*8.);
        p.xy+=bounce*(flick+.29*velocity.xy+jetAir.xy*sweep(bounce,1.5*k));
        p.z=waterZ+bounce*(rebound-.5*g*bounce);
        velocity=vec3(flick,rebound-g*bounce);
        diameter*=.65;opacity*=.85;
    }
    vec4 mv=viewMatrix*vec4(p,1.);
    vec3 vel=mat3(viewMatrix)*velocity;
    vec2 travel=vel.xy+mv.xy*vel.z/max(.1,-mv.z);
    float motion=length(travel),px=jetScale/max(.15,-mv.z);
    float width=diameter*px,extent=width+min(5.*width,.0068*motion*px);
    float size=clamp(extent,1.45,grade<1.?13.:29.);
    float aspect=clamp(extent/max(1.1,width),1.,5.);
    opacity*=min(1.,width*.94)*(.63+.37*min(1.,extent/size));
    opacity*=1.-smoothstep(34.,84.,-mv.z);
    vStreak=vec4(motion>.001?travel/motion:vec2(0.,1.),aspect,opacity);
    vShade=vec3(width,.5+.5*cos(a+pi2*t*3.75+age*27.),max(0.,p.z-.135));
    gl_Position=projectionMatrix*mv;gl_PointSize=size;
}
`;
const dropsFragment=/* glsl */`
varying vec4 vStreak;
varying vec3 vShade;
uniform float daylight,lampFactor;
uniform vec3 sunColor,sunDir;
uniform sampler2D poolScene;
uniform vec2 poolPixel;
void main(){
    vec2 q=(gl_PointCoord-.5)*vec2(2.,-2.);
    vec2 d=vec2(dot(q,vec2(-vStreak.y,vStreak.x))*vStreak.z,dot(q,vStreak.xy));
    float r2=dot(d,d);
    if(r2>1.)discard;
    vec2 n=vec2(-vStreak.y,vStreak.x)*d.x+vStreak.xy*d.y;
    vec2 shine=(mat3(viewMatrix)*sunDir).xy;
    float side=dot(n,shine);
    vec2 delta=n-.46*shine;
    float glint=1.-smoothstep(.016,.23,dot(delta,delta));
    float rim=smoothstep(.15,.78,r2);
    vec3 light=vec3(.80,.907,.98)*(.286+.73*daylight+.21*lampFactor);
    if(poolPixel.x>0.&&vShade.x>2.8){
        vec2 uv=(gl_FragCoord.xy-n*min(14.,vShade.x*1.85))*poolPixel;
        vec3 behind=texture2D(poolScene,clamp(uv,.001,.999)).rgb;
        light=mix(light,behind,(.54-.28*rim)*smoothstep(2.8,6.,vShade.x));
    }
    light*=.93+.17*side;
    light+=vec3(.41,.72,1.)*lampFactor*.52*exp(-2.8*vShade.z);
    light+=sunColor*(.065+.88*glint+.39*max(0.,-side)*rim)*(.28+.72*vShade.y);
    float alpha=vStreak.w*(.52+.23*rim+.58*glint)*(1.-smoothstep(.52,1.,r2));
    gl_FragColor=vec4(light,alpha);
}
`;

function attributes(geometry,values){
    for(const [key,[list,dim]] of Object.entries(values))
        geometry.setAttribute(key,new T.Float32BufferAttribute(list,dim));
    geometry.boundingSphere=new T.Sphere(new T.Vector3(0,12.76,.8),5.85);
    return geometry;
}
function streams(outlets){
    const geom=new T.BufferGeometry(),position=[],profile=[],indices=[];
    for(let strand=0;strand<4;strand++){
        const sides=strand?5:12,rows=strand?23:43;
        for(const a of outlets){
            const speed=Math.sqrt(2*G*a.height);
            for(let j=0;j<=rows;j++){
                const start=position.length/3;
                for(let k=0;k<sides;k++){
                    position.push(...a.p);
                    profile.push(speed,j/rows*speed/G,k*Math.PI*2/sides,strand);
                    if(j===rows)continue;
                    const i=start+k,b=start+(k+1)%sides;
                    indices.push(i,b,i+sides,b,b+sides,i+sides);
                }
            }
        }
        if(!strand)geom.userData.basic=indices.length;
    }
    geom.setIndex(indices);
    return attributes(geom,{position:[position,3],profile:[profile,4]});
}
function droplets(outlets){
    const geom=new T.BufferGeometry(),position=[],packet=[],speed=[];
    let seed=164237;
    const random=()=>((seed=seed*48271%2147483647)/2147483647);
    for(let j=0;j<levels[3];j++)for(let k=0;k<outlets.length;k++){
        const a=outlets[k];
        position.push(...a.p);
        packet.push(2*((j*.61803398875+k*.28171817)%1),random()*Math.PI*2,random(),random());
        speed.push(Math.sqrt(2*G*a.height));
    }
    return attributes(geom,{position:[position,3],packet:[packet,4],speed:[speed,1]});
}

export class FountainJets extends T.Group {
    constructor(renderer,outlets,press,scale){
        super();
        const u=renderer.u;
        u.poolScene??={value:null};u.poolPixel??={value:new T.Vector2()};
        this.press=press;
        this.flow=new JetFlow(outlets,press.value>0);
        this.impacts=this.flow.impacts;
        this.center=new T.Vector3(0,12.76,.37);
        this.history=new T.DataTexture(this.flow.history,historySize,1,T.RedFormat,T.FloatType);
        this.history.needsUpdate=true;
        const uniforms=this.uniforms={...u,jetHistory:{value:this.history},jetTime:{value:0},jetTick:{value:0},jetClock:{value:0},jetScale:scale};
        const water=(vertexShader,fragmentShader)=>new T.ShaderMaterial({uniforms,vertexShader,fragmentShader,transparent:true,depthWrite:false});
        this.core=new T.Mesh(streams(outlets),water(streamVertex,streamFragment));
        this.drops=new T.Points(droplets(outlets),water(dropsVertex,dropsFragment));
        this.core.renderOrder=14;this.drops.renderOrder=15;
        this.add(this.core,this.drops);
        if(renderer.data?.waterData){
            this.hydro=new ParticleJets(renderer,this,renderer.data.waterData,flight);
            delete renderer.data.waterData;
        }
        this.update(0,press.value>0,this.center);
    }
    get impact(){return this.flow.impact;}
    update(dt,on,eye){
        const flow=this.flow,u=this.uniforms;
        if(flow.update(dt,on))this.history.needsUpdate=true;
        this.press.value=flow.pressure;
        this.visible=flow.active&&eye.distanceToSquared(this.center)<7500;
        this.hydro?.update(dt,eye);
        u.jetTime.value=flow.seconds;
        u.jetTick.value=flow.tick&mask;
        u.jetClock.value=u.jetTick.value+Math.max(0,flow.time*hz-flow.tick);
        const g=u.grade.value;
        if(this.quality!==g){
            this.quality=g;
            const a=this.core.geometry;
            a.setDrawRange(0,g===0?a.userData.basic:a.index.count);
            this.drops.geometry.setDrawRange(0,levels[g]*flow.outlets.length);
        }
    }
}
