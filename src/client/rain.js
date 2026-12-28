import * as T from 'three';

// The irradiance grid has 80 cm cells. A narrow canopy can still see a lot
// of sky, so use the overhead slabs themselves to clip rain. This 40 m
// window is fixed to a world grid and only follows the player in 6.25 m steps.
const N=512,S=40,step=S/N;
const V=T.Vector3;
const fract=x=>x-Math.floor(x);
const rand=x=>fract(Math.sin(x*74.981)*46513.1);

class Shelter {
    constructor(scene){
        this.faces=[];
        for(const ls of Object.values(scene.parts))for(const p of ls){
            const [kind,name,x,y,z,w,d,h,a,b,c]=p;
            if(kind!=='b'||name==='collision'||p[11]>3||z+h*.5<.085||Math.abs(b)+Math.abs(c)>.76)continue;
            const finish=scene.mats[name][3],flat=!b&&!c;
            const landing=flat&&(finish==='paving'||finish==='concrete'||finish==='terrazzo'||
                /^(stair|granite|warmSlab|rcStone|rcBluestone|gateTrim|ath_stand[0-3])$/.test(name));
            if(landing?(Math.min(w,d)<.16||w*d<.28):(z+h*.5<1.75||Math.min(w,d)<.26||w*d<.65))continue;
            const rotation=new T.Euler(c,b,a,'ZYX'),origin=new V(x,y,z);
            const points=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([u,v])=>
                new V(u*w*.5,v*d*.5,h*.5).applyEuler(rotation).add(origin));
            const bounds=new T.Box3().setFromPoints(points);
            this.faces.push({points,bounds,flat,landing,angle:a,x,y,w,d,lip:flat&&z>1.85&&z<9.8&&Math.min(w,d)>.8&&w*d>4});
        }
        this.faces.sort((a,b)=>Number(b.flat)-Number(a.flat)||a.bounds.max.z-b.bounds.max.z);
        for(let i=0;i<this.faces.length;i++)this.faces[i].id=i+1;
        this.surfaces=new Uint16Array(N*N);
        this.corner=new T.Vector2(Infinity,Infinity);
        this.heights=new Float32Array(N*N);
        this.tex=new T.DataTexture(this.heights,N,N,T.RedFormat,T.FloatType);
        this.near=[];
    }
    update(pos){
        const x=Math.round(pos.x/6.25)*6.25-S*.5,y=Math.round(pos.y/6.25)*6.25-S*.5;
        if(x===this.corner.x&&y===this.corner.y)return false;
        this.corner.set(x,y);
        const H=this.heights;
        H.fill(0);this.surfaces.fill(0);this.near.length=0;
        for(const face of this.faces){
            const {points:v,bounds:{min,max},flat,lip}=face;
            if(x>max.x||x+S<min.x||y>max.y||y+S<min.y)continue;
            if(lip)this.near.push(face);
            // Scan the projected top face. Flat slabs arrive bottom first.
            const first=Math.max(0,Math.ceil((min.y-y)/step-.5)),last=Math.min(N,Math.ceil((max.y-y)/step-.5));
            for(let j=first;j<last;j++){
                const py=y+(j+.5)*step;
                let l=Infinity,r=-Infinity,z0=0,z1=0;
                for(let i=0;i<4;i++){
                    const a=v[i],b=v[(i+1)&3];
                    if((a.y>py)===(b.y>py))continue;
                    const t=(py-a.y)/(b.y-a.y),px=a.x+(b.x-a.x)*t,z=a.z+(b.z-a.z)*t;
                    if(px<l){l=px;z0=z;}
                    if(px>r){r=px;z1=z;}
                }
                const u=Math.max(0,Math.ceil((l-x)/step-.5)),w=Math.min(N,Math.ceil((r-x)/step-.5));
                if(u>=w)continue;
                if(flat){
                    H.fill(z0,N*j+u,N*j+w);
                    this.surfaces.fill(face.landing?face.id:0,N*j+u,N*j+w);
                }
                else for(let i=u;i<w;i++){
                    const f=j*N+i,t=(x+(i+.5)*step-l)/(r-l);
                    const z=z0+t*(z1-z0);
                    if(H[f]<z){H[f]=z;this.surfaces[f]=0;}
                }
            }
        }
        this.tex.needsUpdate=true;
        return true;
    }
    landing(x,y){
        const i=Math.floor((x-this.corner.x)/step)+N*Math.floor((y-this.corner.y)/step);
        const f=this.faces[this.surfaces[i]-1];
        if(!f)return 0;
        // Reject the texel fringe on narrow treads. The contact uses the
        // actual, unquantized top face of an exposed landing or roof.
        const dx=x-f.x,dy=y-f.y,c=Math.cos(f.angle),s=Math.sin(f.angle);
        if(Math.abs(dx*c+dy*s)>f.w*.5-.008||Math.abs(dy*c-dx*s)>f.d*.5-.008)return 0;
        return f.bounds.max.z;
    }
    at(x,y){
        const u=Math.floor((x-this.corner.x)/step),v=Math.floor((y-this.corner.y)/step);
        return u<0||u>=N||v<0||v>=N?0:this.heights[v*N+u];
    }
}

const sky=/* glsl */`
precision highp sampler3D;
uniform sampler3D probes;
uniform vec3 corner,extent;
uniform float uTime;
uniform vec3 sleetDrift,localAir;
uniform vec4 timeDrift;
uniform float rainRate,snowRate,dropSlope,daylight;

float exposure(vec3 p){
    vec3 uv=(p-corner)/extent;
    if(any(greaterThan(uv,vec3(1.)))||any(lessThan(uv,vec3(0.))))return 1.;
    return texture(probes,uv).r;
}
`;
const streaks=sky+/* glsl */`
attribute vec3 style;
uniform sampler2D shelter;
uniform vec2 origin;
varying float vAlpha;
void main(){
    // Area-weighted sampling of an exponential drop-size distribution.
    // The sum of three exponential draws has the required D^2 exp(-lambda D) density.
    float mm=clamp(-log(max(.0000001,style.x*style.y*style.z))/dropSlope,.15,6.2);
    float fall=max(.45,9.65-10.3*exp(-.6*mm));
    float coupling=1.-min(.26,mm*.048);
    float t=uTime+style.x*.012;
    vec3 domain=vec3(29.,29.,23.);
    vec3 p=position+timeDrift.xyz*coupling-vec3(0.,0.,fall*t);
    p.xy+=.047*vec2(sin(t*2.13+position.x),cos(2.3*t+position.y));
    // Wrap once per drop, then extrude a short shutter trail. Wrapping
    // endpoints separately produced a full-width line when one crossed.
    p=mod(p-cameraPosition+domain*.5,domain)-domain*.5+cameraPosition;
    float d=length(p-cameraPosition),tail=float(gl_VertexID&1);
    float shutter=min(.0058+.0084*style.z,.0062*d);
    vec3 vel=sleetDrift*coupling-vec3(0.,0.,fall);
    p-=tail*shutter*vel;
    float h=texture(shelter,(p.xy-origin)/40.).r;
    float sky=smoothstep(.37,.74,exposure(p))*smoothstep(.0,.068,p.z-h);
    float ripple=clamp(.074+.104*mm,.091,.43)*mix(.72,1.20,style.y);
    vAlpha=ripple*mix(1.,.27,tail)*sky*smoothstep(.48,1.73,d)*(1.-smoothstep(8.,14.,d));
    vAlpha*=min(1.46,.62+.122*sqrt(rainRate));
    gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}
`;
const streakColor=/* glsl */`
varying float vAlpha;
uniform float daylight;
void main(){gl_FragColor=vec4(vec3(.821,.896,.952)*mix(.46,1.,sqrt(daylight)),vAlpha);}
`;

// A snowflake tumbles under gravity and fluctuating drag. Wind displacement
// is integrated independently of the fall speed and spin of each flake.
const crystals=sky+/*glsl*/`
attribute vec3 style;
uniform sampler2D shelter;
uniform vec2 origin;
uniform float scale;
varying vec4 mark;
void main(){
    vec3 domain=vec3(29.,29.,23.);
    float phi=style.z*6.2831853;
    float radius=.0014+.0032*style.x*style.x;
    float velocity=.47+.98*style.x+.198*style.y;
    float t=uTime;
    float w=1.85+3.*style.y;
    float rot=t*w+phi;
    float size=.54+.46*abs(cos(rot*.42+style.x));
    vec3 p=position+timeDrift.xyz*(.92+.043*style.z)-vec3(0.,0.,velocity*t);
    p+=vec3(.149*sin(rot)+.16*cos(1.36*t+position.y),.133*cos(rot*.81)+.105*sin(t*1.6+position.x),.034*sin(rot*1.52));
    p=mod(p-cameraPosition+domain*.5,domain)-domain*.5+cameraPosition;
    vec3 view=(modelViewMatrix*vec4(p,1.)).xyz;
    float d=length(view);
    float h=texture(shelter,(p.xy-origin)/40.).r;
    float sky=smoothstep(.28,.84,exposure(p))*smoothstep(0.,.04,p.z-h);
    float fade=sky*smoothstep(.34,1.45,d)*(1.-smoothstep(9.7,14.,d));
    float shutter=(.003+style.z*.004);
    vec3 motion=(mat3(viewMatrix)*(sleetDrift-vec3(0.,0.,velocity)))*shutter;
    float real=scale*2.*radius/max(.1,-view.z);
    float trail=min(14.,scale*length(motion.xy)/max(.1,-view.z));
    float blur=smoothstep(.4,1.33,d);
    float width=clamp(real+1.15+2.34*(1.-blur),1.44,14.);
    float aspect=1.+trail/width;
    float a=atan(motion.y,motion.x);
    float alpha=fade*size*clamp(real*1.34,.38,1.)*(.37+.48*blur)*inversesqrt(aspect);
    mark=vec4(cos(a),sin(a),aspect,alpha);
    gl_PointSize=width*aspect;
    gl_Position=projectionMatrix*vec4(view,1.);
}
`;
const crystalColour=/*glsl*/`
varying vec4 mark;
uniform float daylight;
void main(){
    vec2 q=gl_PointCoord*2.-1.;q.y=-q.y;
    float x=dot(q,mark.xy),y=dot(q,vec2(-mark.y,mark.x))*mark.z;
    float dx=max(abs(x)*mark.z-(mark.z-1.),0.);
    float alpha=mark.w*(1.-smoothstep(.11,.99,dx*dx+y*y));
    gl_FragColor=vec4(vec3(.943,.97,1.)*mix(.53,1.,sqrt(daylight)),alpha);
}
`;

// Use exactly the same phase and scattering cells as the existing wet road
// reflection. The bright core of an impact is also the origin of its ring.
const beads=sky+/* glsl */`
attribute vec3 impact;
uniform float scale;
varying vec2 style;
float hash(vec2 p){
    vec3 q=fract(vec3(p.xyx)*.1031);
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
float smoothNoise(vec2 p){
    vec2 f=fract(p);p=floor(p);f=f*f*(3.-2.*f);
    return mix(mix(hash(p),hash(p+vec2(1,0)),f.x),mix(hash(p+vec2(0,1)),hash(p+vec2(1,1)),f.x),f.y);
}
void main(){
    gl_Position=vec4(2.,2.,2.,1.);gl_PointSize=1.;style=vec2(0.);
    int role=gl_VertexID%4;
    vec3 p=position;
    bool lip=impact.y>0.;
    float t,energy=impact.x,seed=impact.z;
    float stretch=1.,size=.0052,alpha=.75;
    if(lip){
        vec2 normal=vec2(cos(energy),sin(energy));
        energy=1.24;
        float freefall=sqrt((impact.y-p.z)/4.905);
        float cycle=freefall+(.31+seed*1.13)*clamp(sqrt(11./max(.01,rainRate)),.33,6.);
        t=mod(uTime+17.1*seed,cycle)-freefall;
        seed=fract(12.4*seed+floor((uTime+17.1*seed)/cycle)*.383);
        float age=freefall+min(t,0.);
        p.xy+=normal*.116*age+.063*sleetDrift.xy*age*age;
        if(role==0&&t<0.){
            p.z=impact.y-4.905*age*age;
            size=.0113;
            stretch=1.08+min(3.1,age*4.1);
            alpha=.90;
        }else if(t<0.||role==0)return;
    }else{
        vec2 co=floor(p.xy*4.5);
        float phase=uTime*2.24+smoothNoise(co*3.44);
        t=(fract(phase+.067)-.067)/2.24;
        seed=hash(co+floor(phase+.067)*vec2(1.28,1.09));
        if(seed>(.078+.342*energy)*min(2.75,sqrt(.1*rainRate)))return;
        seed=fract(seed*23.421);
        if(t<0.&&role==0){p.z-=t*7.7;p.xy+=sleetDrift.xy*t;size=.0053;stretch=3.6;alpha=.66;}
        else if(t<0.||role==0)return;
        alpha*=mix(step(.265,p.z)*.36,1.,smoothstep(.32,.78,exposure(p+vec3(0.,0.,.254))));
    }
    if(role>0){
        float child=fract(seed*7.13+.427*float(role));
        float vz=(.28+.59*child)*(.64+.46*energy);
        float life=vz/4.905;
        if(t>=life)return;
        float a=6.283185*seed+2.39996*float(role);
        p.xy+=vec2(cos(a),sin(a))*(.168+.265*child)*t+.33*sleetDrift.xy*t*t;
        p.z+=.0013+t*(vz-4.905*t);
        alpha*=1.-smoothstep(life*.51,life,t);
        size=(.0033+.0039*child)*(.86+.37*energy);
        stretch=1.+.57*abs(1.-t*2./life);
    }
    vec4 q=viewMatrix*vec4(p,1.);
    float d=length(p-cameraPosition),limit=lip?13.5:6.5;
    if(q.z>=-.12||d>limit)return;
    float pixels=size*scale/max(.31,-q.z);
    gl_PointSize=clamp(stretch*pixels,1.5,14.);
    style=vec2(alpha*smoothstep(.18,.63,d)*(1.-smoothstep(limit*.63,limit,d))*min(1.,pixels*1.19),stretch);
    gl_Position=projectionMatrix*q;
}
`;
const beadColor=/* glsl */`
varying vec2 style;
void main(){
    vec2 q=(gl_PointCoord-.5)*vec2(style.y,1.);
    float d=dot(q,q);
    if(d>.25)discard;
    vec3 c=mix(vec3(.57,.72,.81),vec3(.95,.98,1.),smoothstep(-.30,.17,-q.y));
    gl_FragColor=vec4(c,style.x*(1.-smoothstep(.018,.25,d)));
}
`;

const F=Math.fround,seedFactor=F(.1031),bias=F(33.33);
function hash(i,j){
    const x=fract(F(i*seedFactor)),y=fract(F(j*seedFactor));
    const a=F(x*F(y+bias)),b=F(y*F(x+bias)),c=F(x*F(x+bias));
    const k=F(F(a+b)+c),u=F(x+k),v=F(y+k);
    return fract(F(F(u+v)*u));
}
function contact(i,j){
    // The second noise sample is always offset by (23.82,16.453).
    const u=.82*.82*(3-2*.82),v=.453*.453*(3-2*.453);
    const a=hash(i+23,j+16)*(1-u)+hash(i+24,j+16)*u;
    const b=hash(i+23,j+17)*(1-u)+hash(i+24,j+17)*u;
    return (j+.245+.51*(a*(1-v)+b*v))/4.5;
}
function strength(name){
    if(/^ath_track/.test(name))return .24;
    if(/^ath_hard/.test(name))return .52;
    if(name==='asphalt'||name==='road2')return .69;
    if(name==='plazaDark'||name==='pathDark')return 1;
    return .83;
}

const MAX=6400;
export class Rain extends T.Group {
    constructor(R,sim,scale){
        super();
        this.R=R;this.sim=sim;
        this.cells=new Int32Array(128*128).fill(0x7fffffff);
        this.sample=new Float32Array(128*128*4);
        this.cover=new Shelter(sim.scene);
        R.u.rainHeight={value:this.cover.tex};R.u.rainBase={value:this.cover.corner};
        const u={...R.u,shelter:R.u.rainHeight,origin:R.u.rainBase,scale};
        const material=(vertexShader,fragmentShader)=>new T.ShaderMaterial({
            vertexShader,fragmentShader,uniforms:u,transparent:true,depthTest:true,depthWrite:false});
        const p=[],style=[];
        let seed=216252;
        const random=()=>((seed=seed*48271%2147483647)/2147483647);
        for(let i=0;i<32768;i++){
            const x=random()*29,y=random()*29,z=random()*23;
            const a=random(),b=random(),c=random();random(); // keep the original drop distribution
            p.push(x,y,z,x,y,z);style.push(a,b,c,a,b,c);
        }
        const g=new T.BufferGeometry();
        g.setAttribute('position',new T.Float32BufferAttribute(p,3));
        g.setAttribute('style',new T.Float32BufferAttribute(style,3));
        const traces=this.traces=new T.LineSegments(g,material(streaks,streakColor));
        const points=new T.BufferGeometry();
        for(const key of ['position','impact'])
            points.setAttribute(key,new T.BufferAttribute(new Float32Array(MAX*12),3).setUsage(T.DynamicDrawUsage));
        points.setDrawRange(0,0);
        const spray=this.spray=new T.Points(points,material(beads,beadColor));
        traces.frustumCulled=spray.frustumCulled=false;
        traces.renderOrder=18;spray.renderOrder=19;
        const fg=new T.BufferGeometry();
        const d=new Float32Array(3*32768),props=new Float32Array(3*32768);
        for(let i=0;i<32768;i++){
            d.set(p.slice(6*i,6*i+3),3*i);props.set(style.slice(6*i,6*i+3),3*i);
        }
        fg.setAttribute('position',new T.BufferAttribute(d,3));fg.setAttribute('style',new T.BufferAttribute(props,3));
        const flakes=this.flakes=new T.Points(fg,material(crystals,crystalColour));
        flakes.renderOrder=18;flakes.frustumCulled=false;
        this.add(traces,spray,flakes);
    }
    addHit(x,y,z,force,source,seed){
        if(this.count>=MAX)return;
        const a=this.spray.geometry.attributes;
        const i=4*this.count++;
        for(let j=i;j<i+4;j++){
            a.position.setXYZ(j,x,y,z);
            a.impact.setXYZ(j,force,source,seed);
        }
    }
    hits(cx,cy,cz){
        this.count=0;
        const ground=this.sim.splash.ground,cover=this.cover;
        {
            // Direct-mapped world cells retain overlapping ground queries.
            // Only a new strip of pavement is sampled as the viewer walks.
            const x0=Math.round(cx*4.5),y0=Math.round(cy*4.5),a=this.sample;
            for(let i=x0-36;i<x0+36;i++)for(let j=y0-36;j<y0+36;j++){
                if((i-x0)**2+(j-y0)**2>36*36)continue;
                const slot=(i&127)*128+(j&127),id=i*65536+j,idx=slot*4;
                if(this.cells[slot]!==id){
                    this.cells[slot]=id;
                    const x=(i+.245+.51*hash(i,j))/4.5,y=contact(i,j);
                    a[idx]=x;a[idx+1]=y;
                    if(cover.at(x,y)>0){
                        a[idx+2]=cover.landing(x,y);
                        a[idx+3]=a[idx+2]>.08?.72:0;
                    }else{
                        const p=ground.at(x,y);
                        a[idx+2]=p?.z||0;a[idx+3]=p?.wet&&Math.abs(p.z)<.265?strength(p.wet):0;
                    }
                }
                const h=a[idx+2];
                if(a[idx+3]&&h<cz+1.05&&h>cz-7.6)this.addHit(a[idx],a[idx+1],h,a[idx+3],0,0);
            }
        }
        const count=this.count;
        // Runoff can only start at the exposed uppermost edge of a real
        // slab with an unobstructed drop onto a hard surface below.
        for(const {points:v} of cover.near){
            for(let n=0;n<4;n++){
                const a=v[n],b=v[(n+1)&3],dx=b.x-a.x,dy=b.y-a.y,len=Math.hypot(dx,dy);
                if(cx<Math.min(a.x,b.x)-15||cx>Math.max(a.x,b.x)+15||
                   cy<Math.min(a.y,b.y)-15||cy>Math.max(a.y,b.y)+15)continue;
                const nx=dy/len,ny=-dx/len;
                for(let i=0;i<len/.33;i++){
                    const seed=rand(i+3.29*a.x+4.21*a.y),t=(i+.14+.71*seed)*.33/len;
                    if(t>=1||seed<.19)continue;
                    const x=a.x+dx*t,y=a.y+dy*t;
                    if((x-cx)**2+(y-cy)**2>15*15)continue;
                    if(Math.abs(cover.at(x-nx*.14,y-ny*.14)-a.z)>.015||cover.at(x+nx*.12,y+ny*.12)>.5)continue;
                    let offset=.012;
                    while(offset<.126&&cover.at(x+nx*offset,y+ny*offset)>.5)offset+=.034;
                    const u=x+nx*offset,w=y+ny*offset,fall=Math.sqrt(a.z/4.905);
                    const px=u+.116*nx*fall+.054*fall*fall,py=w+.116*ny*fall-.043*fall*fall;
                    if(cover.at(px,py)>.5)continue;
                    const p=ground.at(px,py);
                    if(p?.wet)this.addHit(u,w,p.z,Math.atan2(ny,nx),a.z,seed);
                }
            }
        }
        const g=this.spray.geometry;
        g.setDrawRange(0,this.count*4);
        for(const a of Object.values(g.attributes)){
            a.clearUpdateRanges();a.addUpdateRange(0,12*this.count);a.needsUpdate=true;
        }
        if(__TEST__)this.userData.stats={ground:count,edge:this.count-count};
    }
    update(){
        const R=this.R,pos=R.camera.position;
        const s=R.weather;
        this.visible=s.rain>0||s.flakes>0;
        if(!this.visible){
            // The ground still needs a current roof map when flakes stop.
            if(s.snow>0||s.id==='after')this.cover.update(pos);
            return;
        }
        const rebuild=this.cover.update(pos);
        this.traces.visible=s.rain>0;
        this.flakes.visible=s.flakes>0;
        const budget=R.grade>1?1:R.grade?.82:.60;
        if(this.flakes.visible){
            this.flakes.geometry.setDrawRange(0,Math.round(Math.min(32768,13544*Math.pow(s.flakes/2.,.66))*budget));
            this.spray.visible=false;this.cx=null;return;
        }
        this.traces.geometry.setDrawRange(0,2*Math.round(Math.min(32768,13368*Math.pow(s.rain/10.,.48))*budget));
        if(!R.grade||pos.z>37){
            this.spray.visible=false;this.cx=null;return;
        }
        const x=Math.round(pos.x/2)*2,y=Math.round(pos.y/2)*2,z=Math.round(pos.z/2)*2;
        if(rebuild||x!==this.cx||y!==this.cy||z!==this.cz){
            this.cx=x;this.cy=y;this.cz=z;
            this.hits(x,y,z);
        }
        this.spray.visible=!!this.count;
    }
}
