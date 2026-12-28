/**
 * Particle paths are measured from DualSPHysics BI4 output. One row is a
 * sequence of samples on the same moving water parcel. A GPU pass reconstructs
 * an optically continuous free surface on the coherent part of the jet. When
 * the sheet breaks, draw smaller drop sprites, each with a finite shutter.
 */
import * as T from 'three';
import {quadVert} from './shaders.js';
const {min,max,sqrt,cos,sin,hypot}=Math;
const bankWidth=1024;
export function decodeTracks(bytes) {
    const view=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
    const get=k=>view.getUint32(4*k,true);
    const [magic,banks,rows,width,hz,scale]=Array.from({length:6},(_,i)=>get(i));
    if(magic!==0x33544850||width!==64||banks!==3||rows%16!==0||bytes.length!==24+6*banks*rows*width)
        throw Error('无法读取水流轨迹');
    const n=rows*width*banks,raw=new Int16Array(bytes.buffer,bytes.byteOffset+24,n*3);
    const data=new Int16Array(4*n);
    let peaks=new Float32Array(3);
    for(let i=0;i<rows*banks;i++){
        const base=i*width;
        for(let j=0;j<width;j++){
            let k=base+j;
            for(let c=0;c<3;c++){
                let v=raw[3*k+c];
                if(j===3)v+=2*data[4*(k-1)+c];
                if(j>3)v+=2*data[4*(k-1)+c]-data[4*(k-2)+c];
                data[4*k+c]=v;
            }
        }
        peaks[Math.floor(i/rows)]+=data[base*4+2]/scale/rows;
    }
    const tex=new T.DataTexture(data,bankWidth,n/bankWidth,T.RGBAIntegerFormat,T.ShortType);
    tex.internalFormat='RGBA16I';tex.needsUpdate=true;tex.generateMipmaps=false;
    return {tex,data,hz,rows,scale,peaks:Array.from(peaks)};
}
const paths=/* glsl */`
uniform highp isampler2D jetPaths;
uniform vec3 decodePath;
uniform float pointSizeK, opticallyDense;
uniform vec3 jetWind[9];
attribute vec4 route;
attribute vec2 grain;
varying vec4 bead;
varying vec4 shade;
varying vec4 sphere;
vec3 pathTexel(int k){
    return vec3(texelFetch(jetPaths,ivec2(k&1023,k>>10),0).xyz)*decodePath.z;
}
float rnd(float t){return fract(t*fract(317.1373*t+.241)+t*.31747);}
void main(){
    gl_Position=vec4(2.,2.,2.,1.);gl_PointSize=1.;
    float age=mod(jetTime-route.x,2.);
    float rate=birthRate(age).x;
    if(rate<.012||age>1.32)return;
    int n=int(route.w);
    int address=64*int(route.y);
    vec3 meta=pathTexel(address);
    // Recovery previews from one speed are scaled in flight time; the final
    // three banks are represented in their measured metres and seconds.
    float rt=route.z;
    float flight=meta.x*rt;
    float exitV=(.5*g*flight*flight-.0485)/flight;
    float wetT=(exitV*rate+sqrt(exitV*exitV*rate*rate+2.*g*.0485))/g;
    float ratio=wetT/meta.x;
    float time=age/ratio;
    float tail=age-wetT;
    float key=grain.x,dice=grain.y;
    float rebound=.22+1.01*dice;
    if(tail>0.&&(dice>.57||tail>rebound*(2./g)))return;
    float u=min(meta.x,time)*decodePath.y;
    int j=clamp(int(floor(min(u,meta.x*decodePath.y-.0001))),0,60);
    vec3 a=pathTexel(address+2+j),b=pathTexel(address+3+j);
    float stepLen=clamp(meta.x*decodePath.y-float(j),.0001,1.);
    vec3 vel=(b-a)*(decodePath.y/stepLen);
    vec3 q=mix(a,b,min(1.,(u-float(j))/stepLen));
    // Advance the inertial packet with its original injection head. There is
    // no change to the acceleration due to gravity as the supply winds down.
    float normalized=min(1.,time/meta.x);

    q.z=(q.z-.065)*ratio*ratio+(.0485*normalized)*(ratio*ratio-1.);
    vel.z=vel.z*ratio+(.0485*(ratio*ratio-1.))/max(.04,wetT);
    float sideRadius=length(q.xy);
    float radiusScale=mix(1.,sqrt(max(rate,.03))*sqrt(rt),smoothstep(.018,.073,sideRadius));
    q.xy*=radiusScale;vel.xy*=radiusScale/ratio;
    float t=jetTime-age;
    float phase=mod(t,128.)*.49087385+key;
    float ct=cos(phase),st=sin(phase);
    mat2 spin=mat2(ct,st,-st,ct);
    q.xy=spin*q.xy;vel.xy=spin*vel.xy;
    float thin=smoothstep(.05,1.33,-vel.z)*smoothstep(.04,.14,sideRadius);
    float fragment=smoothstep(.05,.89,thin+.23*dice-.09);
    float size=.00139+.0028*fract(6.924*dice+meta.y*3.14);
    vec2 breeze=jetWind[n].xy;
    float w=length(breeze),tau=min(age,wetT);
    // Relative horizontal momentum is carried through separation. The drop
    // then has a much larger cross-section for the same mass of fluid.
    float freeT=min(tau,max(.0,(-vel.z-.83)/g));
    float boundTime=tau-freeT;
    float ax=.019*w*boundTime;
    float sat=ax/(1.+ax);
    float dx=.000418/(2.*size)*w*(1.-sat)*freeT;
    float hb=ax<.025?ax*(.5+ax*(-.333333+.25*ax)):1.-log(1.+ax)/ax;
    float hd=dx<.025?dx*(.5+dx*(-.333333+.25*dx)):1.-log(1.+dx)/dx;
    vec2 kick=.186*radial(123.*dice+key);
    q.xy+=breeze*(boundTime*hb+freeT*(sat+(1.-sat)*hd))+freeT*kick;
    vel.xy+=breeze*(sat+(1.-sat)*dx/(1.+dx))+kick*fragment;
    vec3 pos=position+q;
    if(tail>0.){
        vec2 v=.26*vel.xy+.55*radial(dice*54.+key);
        pos.xy+=v*tail;pos.z=waterZ+tail*(rebound-.5*g*tail);
        vel=vec3(v,rebound-g*tail);size*=.65;fragment=1.;
    }
    vec4 mv=viewMatrix*vec4(pos,1.);
    if(mv.z>-.041)return;
    float z=-mv.z;vec3 sv=mat3(viewMatrix)*vel;
    float chaos=smoothstep(.022,.095,sideRadius);
    #if defined(DEPTH_PASS) || defined(BULK_PASS)
        if(tail>0.||fragment>.75||rate<.05)return;
        float r=(.0085+.006*chaos)*(1.-.58*fragment)*(.45+.55*sqrt(rate));
        sphere=vec4(z,r,chaos,fragment);
        gl_PointSize=clamp(2.*r*pointSizeK/z,1.,69.);
    #else
        float visible=opticallyDense>.5?fragment:mix(fragment,1.,.36+.64*chaos);
        if(visible<.01)return;
        float cover=mix(.27,.61,fragment);
        float r=mix(.0075+chaos*.001,size,fragment);
        vec2 trail=sv.xy+sv.z*mv.xy/max(.1,z);
        float speed=length(trail);
        float px=jetScale/z;
        float diameter=2.*r*px;
        float pixel=diameter+min(5.*diameter,.0025*speed*px);
        float opacity=cover*visible*min(1.,diameter*1.12)*smoothstep(.03,.39,rate);
        opacity*=1.-smoothstep(24.,78.,z);
        bead=vec4(speed>.0001?trail/speed:vec2(0.,1.),clamp(pixel/max(.94,diameter),1.,5.6),opacity);
        shade=vec4(pos,dice);
        sphere=vec4(z,r,chaos,fragment);
        gl_PointSize=clamp(pixel,1.33,36.);
    #endif
    gl_Position=projectionMatrix*mv;
}
`;
const shape=/* glsl */`
varying vec4 sphere;
uniform mat4 projectionMatrix;
void main(){
    vec2 p=gl_PointCoord*2.-1.;
    float q=1.-dot(p,p);if(q<=0.)discard;
    float b=sqrt(q)*sphere.y;
    #ifdef DEPTH_PASS
        float z=sphere.x-b;
        vec4 clip=projectionMatrix*vec4(0.,0.,-z,1.);
        gl_FragDepth=.5+.5*clip.z/clip.w;
        gl_FragColor=vec4(floor(z*16.)*.0625,fract(z*16.),sphere.y,sphere.z);
    #else
        gl_FragColor=vec4(min(.11,b*.225),.0,.0,1.);
    #endif
}
`;
const drops=/* glsl */`
varying vec4 bead,shade,sphere;
uniform sampler2D poolScene,skyMap;
uniform vec2 poolPixel;
uniform float daylight,skyScale,azimuth,lampFactor;
uniform vec3 sunColor,sunDir,fogColor;
void main(){
    vec2 p=(gl_PointCoord-.5)*vec2(2.,-2.);
    vec2 v=bead.xy,ortho=vec2(-v.y,v.x);
    vec2 q=vec2(dot(p,v),dot(p,ortho)*bead.z);
    float r2=dot(q,q);
    if(r2>=1.)discard;
    vec3 N=vec3(q.x*v+q.y*ortho,sqrt(1.-r2));
    vec3 global=transpose(mat3(viewMatrix))*N,V=normalize(cameraPosition-shade.xyz);
    vec3 refl=reflect(-V,global);
    float f=.02037+.97963*pow(1.-abs(dot(global,V)),5.);
    vec2 skyUV=vec2(.5-(atan(refl.y,refl.x)+azimuth)/6.2831853,.5+asin(clamp(refl.z,-1.,1.))/3.14159265);
    vec3 sky=texture2D(skyMap,skyUV).rgb*sqrt(skyScale);
    vec3 light=vec3(.84,.927,.979)*(.18+.75*daylight+.33*lampFactor)+.078*sunColor;
    vec3 bg=sqrt(fogColor)*.62;
    if(poolPixel.x>0.)
        bg=texture2D(poolScene,clamp(gl_FragCoord.xy*poolPixel+poolPixel*14.*N.xy,.001,.999)).rgb;
    vec3 body=mix(bg*vec3(.83,.94,1.),light,.25+.31*shade.w);
    float dotS=max(0.,dot(refl,sunDir));
    vec3 water=mix(body,mix(.46*sqrt(fogColor),sky,smoothstep(-.25,.11,refl.z)),.18+.81*f);
    water+=sunColor*(.67*pow(dotS,91.)+2.21*pow(dotS,820.));
    water+=lampFactor*vec3(.23,.44,.66)*exp(-3.*shade.z);
    gl_FragColor=vec4(water,bead.w*(.79+.21*r2)*(1.-smoothstep(.56,1.,r2)));
}
`;
const depthRead=/* glsl */`
uniform sampler2D fluidZ;
uniform vec2 texel;
varying vec2 coord;
float unpackZ(vec4 a){return a.r+.0625*a.g;}
`;
const filter=depthRead+/* glsl */`
// A narrow-range filter. A surface may be smoothed inside a packet
// neighbourhood, but it may not join the foreground to a jet behind it.
uniform vec2 filterAxis;
uniform float pointSizeK;
void main(){
    vec4 c=texture2D(fluidZ,coord);
    if(c.b<.0002){gl_FragColor=vec4(0.);return;}
    float z=unpackZ(c),r=c.b;
    float width=clamp(1.24*r*pointSizeK/z,1.2,7.);
    float range=r*3.2;
    float sum=1.,t=0.;
    for(int j=-6;j<=6;j++){
        if(j==0)continue;
        float s=float(j);
        if(abs(s)>width)continue;
        vec4 a=texture2D(fluidZ,coord+filterAxis*s);
        float d=unpackZ(a)-z;
        if(a.b<.0002||abs(d)>range)continue;
        float w=exp(-2.48*s*s/(width*width)-1.3*d*d/(range*range));
        t+=w*d;sum+=w;
    }
    z+=t/sum;
    gl_FragColor=vec4(floor(16.*z)/16.,fract(16.*z),c.ba);
}
`;
const optics=depthRead+/* glsl */`
uniform highp sampler2D fluidBulk,poolScene,skyMap;
uniform vec2 poolPixel;
uniform float daylight,skyScale,azimuth,lampFactor,uTime,haze,sea;
uniform mat4 hp,hv;
uniform vec3 sunColor,sunDir,fogColor,hydroEye;
vec3 xyz(vec2 uv,float z){
    return vec3(z*(uv*2.-1.+vec2(hp[2].xy))/vec2(hp[0].x,hp[1].y),-z);
}
vec3 tangentAt(vec2 axis,vec3 p,float z,float radius){
    vec4 l=texture2D(fluidZ,coord-axis),h=texture2D(fluidZ,coord+axis);
    float a=unpackZ(l),b=unpackZ(h);
    vec3 u=xyz(coord+axis,b)-p,v=p-xyz(coord-axis,a);
    float lim=3.*radius;
    if(abs(a-z)>lim&&abs(b-z)>lim)return xyz(coord+axis,z)-p;
    return abs(a-z)<abs(b-z)?v:u;
}
vec3 zenith(vec3 R){
    vec2 uv=vec2(.5-(atan(R.y,R.x)+azimuth)/6.2831853,.5+asin(clamp(R.z,-1.,1.))/3.14159265);
    vec3 c=texture2D(skyMap,uv).rgb*sqrt(skyScale);
    return mix(.47*sqrt(fogColor),c,smoothstep(-.12,.13,R.z));
}
void main(){
    vec4 record=texture2D(fluidZ,coord);if(record.b<.0002)discard;
    float z=unpackZ(record),radius=record.b;
    vec3 p=xyz(coord,z);
    vec4 clip=hp*vec4(p,1.);
    gl_FragDepth=clip.z/clip.w*.5+.5;
    vec3 x=tangentAt(vec2(texel.x,0.),p,z,radius);
    vec3 y=tangentAt(vec2(0.,texel.y),p,z,radius);
    vec3 normal=normalize(cross(x,y)+vec3(0.,0.,1.e-11));
    vec3 V=normalize(-p);
    if(dot(normal,V)<0.)normal=-normal;
    vec3 world=hydroEye+mat3(hv)*p;
    // Flow texture is used only below the particle spacing.
    float ripple=sin(world.z*847.+world.y*655.-uTime*498.)*sin(721.*world.x+uTime*351.);
    normal=normalize(normal+vec3(-normal.y,normal.x,.03)*.035*ripple);
    float nv=clamp(dot(normal,V),.0,1.);
    float f=.02037+.97963*pow(1.-nv,5.);
    vec3 W=reflect(-V,normal),R=mat3(hv)*W;
    vec3 ray=refract(-V,normal,.75019);
    vec3 rear=normalize(normal-2.*dot(ray,normal)*ray);
    vec3 through=refract(ray,-rear,1.333);
    float column=texture2D(fluidBulk,coord).r;
    float thickness=min(.131,column);
    float zScale=max(.05,z/max(hp[1].y,.001));
    vec2 travel=(ray.xy+V.xy)*thickness/(2.*zScale);
    vec2 offset=travel+(through+V).xy*min(.082,.78*thickness/zScale);
    vec2 uv=clamp(coord+offset,vec2(.001),vec2(.999));
    vec3 transmitted=texture2D(poolScene,uv).rgb;
    transmitted*=exp(-vec3(1.92,.49,.14)*thickness);
    vec3 env=zenith(R);
    vec3 froth=vec3(.79,.87,.93)*(.18+.69*daylight+.21*lampFactor)+sunColor*.109;
    vec3 tint=mix(transmitted,env,.09+.9*f);
    float cloudy=1.-exp(-thickness*(3.8+6.4*record.a));
    tint=mix(tint,froth,clamp(.046+.61*cloudy,.02,.62));
    float h=max(dot(R,sunDir),0.);
    tint+=sunColor*(pow(h,98.)*.39+pow(h,1554.)*1.67);
    tint+=lampFactor*vec3(.21,.45,.68)*exp(-3.9*max(.0,world.z-.135));
    tint=mix(tint,texture2D(poolScene,coord).rgb,.42*(1.-smoothstep(.001,.012,column)));
    gl_FragColor=vec4(tint,1.);
}
`;
const uniform=value=>({value});
function graph(geom,material,isQuad=false){
    const s=new T.Scene();
    const m=isQuad?new T.Mesh(geom,material):new T.Points(geom,material);
    m.frustumCulled=false;s.add(m);
    return s;
}
export class ParticleJets{
    constructor(R,jet,raw,flight){
        this.R=R;this.jet=jet;
        const b=this.bank=decodeTracks(raw);
        const wind=this.wind=jet.flow.outlets.map(()=>new T.Vector3());
        this.sample=new T.Vector3();
        const g=this.g=new T.BufferGeometry(),groups=jet.flow.outlets;
        const maxRows=b.rows*4,N=maxRows*groups.length;
        const vertices=new Float32Array(N*3),route=new Float32Array(N*4),grain=new Float32Array(N*2);
        let k=0,sd=321074;
        const random=()=>(sd=(Math.imul(sd,1664525)+1013904223)>>>0)/4294967296;
        const preview=b.peaks[2]-b.peaks[0]<.24;
        for(let j=0;j<maxRows;j++)for(let n=0;n<groups.length;n++,k++){
            const a=groups[n],bank=a.height>1?2:a.height>.7?1:0;
            vertices.set(a.p,3*k);
            route[4*k]=2*((j*.61803398875+n*.28171817)%1);
            route[4*k+1]=bank*b.rows+Math.floor(random()*b.rows);
            route[4*k+2]=preview?sqrt(a.height/.82):1;
            route[4*k+3]=n;
            const row=route[4*k+1];
            grain[2*k]=((a.p[0]*2.517+a.p[1]*8.102+.031*row+3.73*Math.floor(j/b.rows))%(2*Math.PI));
            grain[2*k+1]=random();
        }
        g.setAttribute('position',new T.BufferAttribute(vertices,3));
        g.setAttribute('grain',new T.BufferAttribute(grain,2));
        // A stratified subset of the drawn parcels carries the impact flux.
        // Both tracks and phase are shared with the GPU. Store endpoint and
        // terminal speed once. A very short last interval can round to zero.
        const sampleCount=324,thisPath=this.splats=[];
        this.sampleCount=sampleCount;
        for(let i=0;i<sampleCount*groups.length;i++){
            const n=route[4*i+3],o=route[4*i+1]*256,d=b.data,life=d[o]/b.scale;
            const j=Math.min(60,Math.floor(life*b.hz-.0001));
            const last=o+4*(2+j),fraction=Math.max(.0001,life*b.hz-j);
            const vz=(d[last+6]-d[last+2])*b.hz/(fraction*b.scale);
            const x=d[o+4]/b.scale,y=d[o+5]/b.scale;
            const t=life*route[4*i+2],g=9.80665;
            const side=Math.min(1,Math.max(0,(hypot(x,y)-.018)/.055));
            const phi=grain[2*i],dice=grain[2*i+1],drop=.00139+.0028*((6.924*dice+d[o+1]/b.scale*3.14)%1);
            thisPath.push({n,x,y,key:phi,age:route[4*i],life,rt:route[4*i+2],
                side:side*side*(3-2*side),exit:(.5*g*t*t-.0485)/t,vz,drop,
                kx:.186*cos(123*dice+phi),ky:.186*sin(123*dice+phi)});
        }
        g.setAttribute('route',new T.BufferAttribute(route,4));
        const u=this.u={...jet.uniforms,jetPaths:uniform(b.tex),jetWind:uniform(wind),pointSizeK:uniform(1),
            opticallyDense:uniform(0),decodePath:uniform(new T.Vector3(b.rows,b.hz,1./b.scale)),
            fluidZ:uniform(null),fluidBulk:uniform(null),texel:uniform(new T.Vector2()),filterAxis:uniform(new T.Vector2()),
            hp:uniform(new T.Matrix4()),hv:uniform(new T.Matrix4()),hydroEye:uniform(new T.Vector3())};
        const material=(vert,frag,opts)=>new T.ShaderMaterial({vertexShader:vert,fragmentShader:frag,uniforms:u,...opts});
        this.points=new T.Points(g,material(flight+paths,drops,{transparent:true,depthWrite:false}));
        this.points.frustumCulled=false;this.points.renderOrder=15;
        this.pointScene=new T.Scene();this.pointScene.add(this.points.clone());
        jet.add(this.points);
        this.supported=R.r.extensions.has('EXT_color_buffer_float');
        if(this.supported){
            this.front=graph(g,material(flight+paths,shape,{defines:{DEPTH_PASS:1}}));
            this.thickness=graph(g,material(flight+paths,shape,{defines:{BULK_PASS:1},depthWrite:false,depthTest:false,
                transparent:true,blending:T.AdditiveBlending}));
            const quad=new T.PlaneGeometry(2,2);
            this.smooth=graph(quad,material(quadVert,filter,{depthWrite:false,depthTest:false}),true);
            this.liquid=graph(quad,material(quadVert,optics,{}),true);
        }
    }
    update(dt,eye){
        const {R,jet,bank:b}=this;
        const dist=eye.distanceToSquared(jet.center);
        const active=jet.visible&&R.grade>0&&dist<25*25;
        jet.drops.visible=!active;this.points.visible=active;
        if(!active){if(dist>25*25||R.grade<2)this.clear();return;}
        for(const [n,a] of jet.flow.outlets.entries()){
            R.weather.sample(this.sample,a.p[0],a.p[1],.135+.68*a.height);
            this.wind[n].lerp(this.sample,this.initialized?1.-Math.exp(-dt*6.6):1.);
        }
        this.initialized=true;
        const rows=dist>150?1410:dist>70?2380:[0,3072,8192,16384][R.grade];
        this.g.setDrawRange(0,min(rows,b.rows*4)*jet.flow.outlets.length);
    }
    impacts(basin,lag){
        const {jet,wind,splats,sampleCount}=this;
        if(!this.points.visible||!this.initialized)return false;
        const flow=jet.flow,g=9.80665,dt=basin.field.dt,t=flow.seconds-lag;
        const radius=max(.034,basin.field.dx*1.42);
        const c=.000418,G=Math.PI*.0175**2;
        const drag=x=>x<.025?x*(.5+x*(-1/3+x*.25)):1-Math.log1p(x)/x;
        for(const path of splats){
            const age=(t-path.age+130)%2;
            if(age>1.32)continue;
            const rate=flow.speedAt(age+lag);
            if(rate<.012)continue;
            const speed=path.exit*rate,wetT=(speed+sqrt(speed*speed+2*g*.0485))/g;
            if(age<wetT||age>=wetT+dt)continue;
            const windAt=wind[path.n],w=hypot(windAt.x,windAt.y),rt=wetT/path.life;
            const down=-path.vz*rt-.0485*(rt*rt-1)/max(.04,wetT);
            const free=min(wetT,max(0,(down-.83)/g)),bound=wetT-free;
            const ax=.019*w*bound,sat=ax/(1+ax),dx=c/(2*path.drop)*w*(1-sat)*free;
            const walk=bound*drag(ax)+free*(sat+(1-sat)*drag(dx));
            const spin=(t-age+128)%128*.49087385+path.key;
            const stretch=1+path.side*(sqrt(max(.03,rate)*path.rt)-1);
            const outlet=flow.outlets[path.n],base=outlet.p;
            const x=base[0]+(path.x*cos(spin)-path.y*sin(spin))*stretch+windAt.x*walk+free*path.kx;
            const y=base[1]+(path.x*sin(spin)+path.y*cos(spin))*stretch+windAt.y*walk+free*path.ky;
            const volume=G*sqrt(2*g*outlet.height)*rate*2/sampleCount;
            // Integral of the Mexican hat impulse squared is pi*r^2/4.
            // Couple part of the returning kinetic energy to resolved waves.
            const v=min(.21,max(0,down)*sqrt(.0028*4*volume*basin.field.depth/(Math.PI*radius**4)));
            const bubbles=min(.67,.25*rate*max(0,down)/4);
            basin.pulse('jet',x,y,radius,v,bubbles);
            if(basin.micro&&down>.9)basin.micro.add(x,y,age-wetT,2*path.drop,down,false);
        }
        return true;
    }
    clear(){
        if(!this.z)return;
        for(let a of [this.z,this.tmp,this.bulk])a.dispose();
        this.z=this.tmp=this.bulk=null;
        this.u.fluidZ.value=this.u.fluidBulk.value=null;
    }
    init(w,h){
        if(this.z&&w===this.w&&h===this.h)return;
        this.clear();
        this.w=w;this.h=h;
        const opts={type:T.HalfFloatType,format:T.RGBAFormat,depthBuffer:false,stencilBuffer:false,
            magFilter:T.NearestFilter,minFilter:T.NearestFilter};
        this.z=new T.WebGLRenderTarget(w,h,{...opts,depthBuffer:true});
        this.tmp=new T.WebGLRenderTarget(w,h,opts);
        this.bulk=new T.WebGLRenderTarget(w,h,{...opts,format:T.RedFormat,magFilter:T.LinearFilter,minFilter:T.LinearFilter});
        this.u.texel.value.set(1/w,1/h);
    }
    ready(C){
        return this.supported&&this.jet.visible&&this.points.visible&&this.R.grade>=2&&C.position.distanceToSquared(this.jet.center)<12.5**2;
    }
    draw(C){
        const R=this.R,{main,r}=R,u=this.u,A=R.quadCamera;
        const factor=min(1,(R.grade===3?3000:1856)/main.width);
        this.init(Math.ceil(main.width*factor),Math.ceil(main.height*factor));
        u.opticallyDense.value=1;
        u.pointSizeK.value=this.h*C.projectionMatrix.elements[5]*.5;
        u.hp.value.copy(C.projectionMatrix);u.hv.value.copy(C.matrixWorld);
        u.hydroEye.value.copy(C.position);
        const wasAuto=r.autoClear;
        r.autoClear=false;
        const bg=r.getClearColor(new T.Color()),alpha=r.getClearAlpha();
        r.setClearColor(0,0);
        // The two passes accumulate the closest sphere and the optical
        // thickness. The background depth is preserved for final testing.
        r.setRenderTarget(this.z);r.clear();r.render(this.front,C);
        r.setRenderTarget(this.bulk);r.clear();r.render(this.thickness,C);
        r.setClearColor(bg,alpha);
        const n=R.grade===3?2:1;
        for(let j=0;j<n;j++){
            u.fluidZ.value=this.z.texture;u.filterAxis.value.set(1/this.w,0);
            r.setRenderTarget(this.tmp);r.render(this.smooth,A);
            u.fluidZ.value=this.tmp.texture;u.filterAxis.value.set(0,1/this.h);
            r.setRenderTarget(this.z);r.render(this.smooth,A);
        }
        u.fluidZ.value=this.z.texture;u.fluidBulk.value=this.bulk.texture;
        r.setRenderTarget(main);r.render(this.liquid,A);
        r.render(this.pointScene,C);
        u.opticallyDense.value=0;r.autoClear=wasAuto;
        this.lastDraw=R.frame;
    }
}
