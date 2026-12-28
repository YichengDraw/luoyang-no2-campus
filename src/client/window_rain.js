// Near-window pass. The original scene supplies colour, occlusion and the
// exterior reflection. One draw of instanced liquid caps and strips reads
// that resolved image. No extra samplers on the campus material program.
import * as T from 'three';
import {PaneField,paneBudget} from './pane_field.mjs';
import {Exposure,FX,FY} from './pane_storm.mjs';
const V=T.Vector3,{abs,min,max,ceil,sqrt,floor,hypot}=Math;
const glass=new Set(['glass','tint','blueglass','shadowglass','gateGlass','te-lightglass',
    'gm_glass','dinerGlass','dinerTint','d_window_glass','d_gallery_glass','bc_glass']);
const SLOTS=6, SCALE=1e3, RANGE=4.6;
const stress=(x,a,b)=>{const k=min(1,max(0,(x-a)/(b-a)));return k*k*(3-2*k);};
const vs=/* glsl */`
attribute vec4 cap;    // centre, half-width, half-length in mm. Strips have negative length
attribute vec4 axis;   // motion direction on glass, shape / film occupancy, pane index
uniform vec4 panelO[6],panelU[6],panelD[6],panelN[6];
uniform vec2 res;
varying vec3 loc,side,down,norm,wetCoord;
varying vec2 paneSize;
varying vec4 state;    // profile coordinate, strip core half length, shape
varying vec3 info;     // edge clip, fade, wetting time
void main(){
    int i=int(axis.w+.01);
    vec4 origin=panelO[i],u=panelU[i],d=panelD[i],n=panelN[i];
    norm=n.xyz;
    side=u.xyz*axis.y-d.xyz*axis.x;
    down=u.xyz*axis.x+d.xyz*axis.y;
    vec3 center=origin.xyz+.001*(cap.x*u.xyz+cap.y*d.xyz);
    vec4 eye=viewMatrix*vec4(center,1.);
    // The conservative quad includes the one-pixel AA fringe of a tiny cap.
    float pad=max(.015,1200.*(-eye.z)/(res.y*projectionMatrix[1][1]));
    float lane=step(cap.w,0.);
    float len=abs(cap.w);
    vec2 extent=vec2(cap.z,len+lane*cap.z);
    vec2 point=position.xy*(extent+vec2(pad)+vec2(.169*cap.z*step(0.,axis.z)*(1.-lane),0.));
    loc=center+.001*(point.x*side+point.y*down);
    vec2 p=cap.xy+mat2(axis.y,-axis.x,axis.x,axis.y)*point;
    wetCoord=vec3(p,axis.w);
    paneSize=vec2(u.w,d.w);
    info=vec3(0.,origin.w,n.w);
    state=vec4(point.x/cap.z,point.y/mix(len,cap.z,lane),mix(-len/cap.z,len/cap.z,lane),axis.z);
    gl_Position=projectionMatrix*viewMatrix*vec4(loc,1.);
}`;
const fs=/* glsl */`
precision highp float;
uniform sampler2D frame,distances,skyMap,glaze;
uniform vec2 res,focal;
uniform float clipN,clipF,daylight,azimuth;
uniform vec3 sunDir;
varying vec3 loc,side,down,norm,wetCoord;
varying vec2 paneSize;
varying vec4 state;
varying vec3 info;
float metres(vec2 p){
    float z=texture2D(distances,p).r;
    return clipN/(1.-z+z*clipN/clipF);
}
vec3 envColour(vec3 v){
    vec2 uv=vec2(.5-(atan(v.y,v.x)+azimuth)/6.28318531,.5+asin(clamp(v.z,-.9999,.9999))/3.14159265);
    vec3 sky=textureLod(skyMap,uv,1.3).rgb;
    return mix(vec3(.065,.086,.104)+daylight*.053,sky,smoothstep(-.45,.11,v.z));
}
void main(){
    vec2 uv=gl_FragCoord.xy/res;
    float z=1./gl_FragCoord.w;
    float back=metres(uv);
    vec2 edgeDist=min(wetCoord.xy,paneSize-wetCoord.xy);
    if(min(edgeDist.x,edgeDist.y)<0.||back+.0019<z)discard;
    if(state.w<0.){
        // The broad wetting layer occupies only a fraction of a millimetre.
        // Perturb the transmitted rays, with the long waves advected by the
        // film and fine ripples fixed to the actual glass coordinates.
        vec2 t=state.xy*.5+.5;
        t.y=(clamp(t.y,.015625,.984375)+wetCoord.z)/6.;
        vec4 layer=texture2D(glaze,t);
        float wet=smoothstep(.0018,.059,layer.r*.18);
        if(wet<.009)discard;
        vec2 q=wetCoord.xy*.112;
        vec2 flow=(layer.gb-.5)*2.;
        vec2 v=vec2(sin(q.x*.74+sin(q.y*.15)+flow.x*3.8),
                    sin(q.x*.41-q.y*.36+flow.y*6.1)+.52*cos(q.y*.75-flow.y*8.2));
        vec2 bend=(.32+.68*wet)*(v*.009+vec2(layer.a-.50,.0)*.093);
        vec3 normalShift=mat3(viewMatrix)*(side*bend.x+down*bend.y);
        vec2 arg=uv+normalShift.xy*focal*.34*clamp(1.-z/max(.03,back),.0,1.);
        vec2 border=min(arg,1.-arg);
        if(min(border.x,border.y)<0.||metres(arg)+.003<z)discard;
        vec3 colour=texture2D(frame,arg).rgb;
        gl_FragColor=vec4(colour,info.y*wet*.54);
        return;
    }
    bool film=state.z>=0.;
    vec2 p=state.xy;
    // Adjacent film strips meet on the same centre line. Blend their
    // ends rather than putting a second curved lens at every time step.
    float cut=abs(p.y)-state.z,fy=max(.002,.54*fwidth(p.y));
    if(film)p.y=0.;
    // Slight pinning asymmetry, with a broad leading contact on a runner.
    else {
        float run=clamp(-state.z-1.,0.,.88),bulge=(.053+.083*state.w+(.28+.26*state.w)*run);
        p.x*=1.+bulge*max(-1.,-p.y)-.025*state.w;
        p.x+=run*(.013+.044*state.w)*sin(4.3*p.y+15.*state.w);
    }
    float r=length(p);
    float aa=max(.002,.58*fwidth(r));
    float coverage=(1.-smoothstep(1.-aa,1.+aa,r))/max(1.,aa*.91);
    if(film)coverage*=1.-smoothstep(-fy,fy,cut);
    if(coverage<.006)discard;
    float fill=film?smoothstep(.0,.80,state.w):1.;
    float opacity=coverage*info.y*(film?.45*fill:.972);
    if(opacity<.004)discard;
    vec3 I=normalize(loc-cameraPosition);
    bool inside=dot(I,norm)>.0;
    vec3 N=inside?-norm:norm;
    vec3 slope=(p.x*side+p.y*down)/max(1.,r);
    slope*=film?.069+.14*fill:.772+.083*state.w;
    float nz=sqrt(max(.0001,1.-dot(slope,slope)));
    vec3 tilted=normalize(nz*N+(inside?-1.:1.)*slope);
    // Reverse ray tracing through the curved air/water boundary and the
    // parallel interfaces. The two sides traverse them in opposite order.
    vec3 bend=refract(I,inside?N:tilted,.75019);
    vec3 leave=inside?tilted:N;
    vec3 ray=refract(bend,leave,1.333);
    float tir=1.-step(.05,dot(ray,ray));
    vec3 echo=reflect(inside?bend:I,tilted);
    ray=mix(ray,echo,tir);
    vec3 iv=mat3(viewMatrix)*I,rv=mat3(viewMatrix)*ray;
    vec2 delta=focal*(rv.xy/max(.07,-rv.z)-iv.xy/max(.07,-iv.z));
    delta*=clamp(1.-z/max(back,.001),.05,1.);
    vec2 q=uv+delta;
    vec2 border=min(q,1.-q);
    float screen=smoothstep(-.001,.027,min(border.x,border.y))*smoothstep(.0,.11,-rv.z);
    q=clamp(q,.001,.999);
    // An opaque curtain or hand in front of the glass is never a
    // transmitted background. Off-screen rays use the current sky.
    screen*=smoothstep(z-.008,z+.025,metres(q));
    vec3 original=texture2D(frame,uv).rgb;
    vec3 through=mix(envColour(ray),texture2D(frame,q).rgb,screen);
    vec3 reflected=envColour(echo);
    float incidence=clamp(-dot(inside?bend:I,tilted),0.,1.);
    float fresnel=.02037+.97963*pow(1.-incidence,5.);
    vec3 colour=mix(through,reflected,max(fresnel,tir));
    // The glint and inverted sky at the rim are view-dependent. Preserve a
    // small part of the pane's own planar reflection beneath the water.
    float halo=pow(max(.0,dot(echo,sunDir)),95.);
    float edge=smoothstep(.69,1.,r);
    float line=pow(max(.0,echo.z),5.5);
    colour=colour*(1.-.22*edge-.116*tir)+vec3(.94,.974,1.)*(.41*halo*daylight+.33*line*(.53+.47*daylight));
    colour=mix(colour,original,film?.19:.137);
    gl_FragColor=vec4(clamp(colour,0.,1.),opacity);
}`;


// Index the original glass boxes by site cell. Read positions from the live
// instanced rows, so the meniscus, head and trail all travel with a sash.
export function windowIndex(R){
    const ids=new Set(Object.entries(R.table.index).filter(([k])=>glass.has(k)).map(pair=>pair[1]));
    const cells=new Map();
    for(const obj of R.statics.children){
        const g=obj.geometry,b=g?.attributes.it?.data;
        if(!b||b.stride!==16||g.index?.count!==36||obj.userData.d>1)continue;
        const a=b.array;
        for(let k=0;k<a.length;k+=16){
            if(!ids.has(a[k+3])||abs(a[k+10])<.34)continue;
            const x=new V().fromArray(a,k),y=new V().fromArray(a,k+4),z=new V().fromArray(a,k+8);
            const lenX=x.length(),lenY=y.length(),h=z.length(),width=max(lenX,lenY),depth=min(lenX,lenY);
            if(width<.396||depth>.242||h>50||width>80||depth<.0001||abs(z.z)<.86*h)continue;
            const u=(lenX>=lenY?x:y).normalize(),d=z.normalize().multiplyScalar(z.z>0?-1:1);
            if(abs(u.z)>.18)continue;
            const n=new V().crossVectors(u,d).normalize();
            const xc=a[k+12],yc=a[k+13],zc=a[k+14];
            // Split very long curtain walls into narrow catchments. Each
            // retains the full height so rivulets pass transoms continuously.
            const columns=ceil(width/2.45),w=width/columns;
            for(let j=0;j<columns;j++){
                const offset=(j+.5)*w-.5*width;
                const center=new V(xc,yc,zc).addScaledVector(u,offset);
                const dx=.5*(abs(u.x)*w+abs(d.x)*h+abs(n.x)*depth);
                const dy=.5*(abs(u.y)*w+abs(d.y)*h+abs(n.y)*depth);
                const dz=.5*(abs(u.z)*w+abs(d.z)*h+abs(n.z)*depth);
                const seed=(Math.imul((xc*1e3)|0,182533)+Math.imul((yc*1e3)|0,3943)+Math.imul((zc*1e3)|0,2791)+j*767)>>>0;
                const panel={a,k,obj,u,d,n:n.clone(),center,offset,half:new V(dx,dy,dz),w,h,depth,seed};
                const margin=RANGE+.78;
                for(let i=floor((center.x-dx-margin)/8);i<=floor((center.x+dx+margin)/8);i++)
                    for(let m=floor((center.y-dy-margin)/8);m<=floor((center.y+dy+margin)/8);m++){
                        const key=i+8192*m;
                        if(!cells.has(key))cells.set(key,[]);
                        cells.get(key).push(panel);
                    }
            }
        }
    }
    return cells;
}
const fallbackAir={x:1.04,y:-.83,z:0};
function signedSky(R,p,sign){
    const {center:o,n,h}=p,distances=[.44,1.13,1.97];
    let best=0;
    for(const t of distances){
        const x=o.x+sign*t*n.x,y=o.y+sign*t*n.y,z=o.z+sign*t*n.z;
        const v=R.probe(x,y,z)*.64+R.probe(x,y,z+min(.49,h*.28))*.36;
        best=max(best,v*(t>1.5?.84:1));
    }
    return best;
}
export function wetting(R,p,air){
    if(p.sky===undefined){
        const a=signedSky(R,p,1),b=signedSky(R,p,-1);
        if(b>a)p.n.multiplyScalar(-1);
        p.sky=stress(max(a,b),.315,.658);
    }
    const {u,n,center:o}=p;
    // localAir is sampled at the eye. Inside a classroom its velocity is
    // correctly zero, so sample the very same wind field outside the glass.
    if(R.weather?.sample){
        const wind=p.wind??=new V();
        R.weather.sample(wind,o.x+1.48*n.x,o.y+1.48*n.y,o.z+.32);
        air=wind;
    }
    return (p.exposure??=new Exposure()).update(p,air,R);
}
function effectiveRange(grade){return grade===1?2.66:grade===2?4.05:RANGE;}

// Project the four viewport corners onto the pane. Close-ups commonly
// contain less than 5% of the glass, so crop before sending the instances.
// A grazing view straddling the horizon falls back to the whole pane.
function crop(R,p,o,b){
    const {camera:C,main}=R,{u,d,n}=p;
    b.x0=b.y0=-Infinity;b.x1=b.y1=Infinity;b.small=0;
    if(!main)return;
    const e=C.matrixWorld.elements,f=C.projectionMatrix.elements,eye=C.position;
    let left=Infinity,right=-Infinity,top=Infinity,bottom=-Infinity;
    const x=eye.x-o.x,y=eye.y-o.y,z=eye.z-o.z,l=-x*n.x-y*n.y-z*n.z;
    for(let i=0;i<4;i++){
        const a=(i&1?1:-1)/f[0],k=(i&2?1:-1)/f[5];
        const X=a*e[0]+k*e[4]-e[8],Y=a*e[1]+k*e[5]-e[9],Z=a*e[2]+k*e[6]-e[10];
        const t=l/(X*n.x+Y*n.y+Z*n.z);
        if(!(t>0)||t>65)return;
        const px=x+X*t,py=y+Y*t,pz=z+Z*t;
        const h=SCALE*(px*u.x+py*u.y+pz*u.z),v=SCALE*(px*d.x+py*d.y+pz*d.z);
        left=min(left,h);right=max(right,h);top=min(top,v);bottom=max(bottom,v);
    }
    b.x0=left-16;b.x1=right+16;b.y0=top-16;b.y1=bottom+16;
    b.small=(R.grade===1?.36:R.grade===2?.23:.13)*2*SCALE*p.distance/(main.height*f[5]);
}
// A compact per-pane texture contains thickness, phases from integrated
// local flow, and the horizontal ridge slope. One 15 kB transfer at most.
function packFilm(tex,k,coat){
    const a=coat.mass,area=coat.area,buf=tex.image.data;
    for(let i=0;i<a.length;i++){
        const j=4*(k*FX*FY+i);
        buf[j]=min(255,.5+255*a[i]/(.18*area));
        buf[j+1]=127.5+127.5*Math.sin(.049*coat.slideX[i]);
        buf[j+2]=127.5+127.5*Math.sin(.036*coat.slideY[i]);
        const last=i%FX?i-1:i,next=(i+1)%FX?i+1:i;
        buf[j+3]=min(255,max(0,128+(a[next]-a[last])*1500/area));
    }
    tex.needsUpdate=true;
}
function surface(R){
    const g=new T.InstancedBufferGeometry(),cam=R.camera;
    g.setAttribute('position',new T.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));
    g.setIndex([0,1,2,0,2,3]);
    const attr=()=>new T.InstancedBufferAttribute(new Float32Array(4*SLOTS*ceil(paneBudget(3)*2.25)),4).setUsage(T.DynamicDrawUsage);
    g.setAttribute('cap',attr());g.setAttribute('axis',attr());
    const rows=()=>({value:Array.from({length:SLOTS},()=>new T.Vector4())});
    const tex=new T.DataTexture(new Uint8Array(FX*FY*SLOTS*4),FX,FY*SLOTS);
    tex.minFilter=tex.magFilter=T.LinearFilter;tex.needsUpdate=true;
    const u={glaze:{value:tex},panelO:rows(),panelD:rows(),panelU:rows(),panelN:rows(),
        frame:{value:null},distances:{value:null},res:{value:new T.Vector2()},focal:{value:new T.Vector2()},
        clipN:{value:cam.near},clipF:{value:cam.far},daylight:R.u.daylight,skyMap:R.u.skyMap,azimuth:R.u.azimuth,sunDir:R.u.sunDir};
    const mat=new T.ShaderMaterial({vertexShader:vs,fragmentShader:fs,uniforms:u,side:T.DoubleSide,
        depthWrite:false,depthTest:false,transparent:true});
    mat.forceSinglePass=true;
    const mesh=new T.Mesh(g,mat);mesh.frustumCulled=false;
    const scene=new T.Scene();scene.add(mesh);
    return {scene,g,u};
}
export class WindowRain{
    constructor(R){
        this.R=R;
        this.target=new T.WebGLRenderTarget(1,1,{depthBuffer:false,stencilBuffer:false});
        this.target.texture.name='Water on exterior glass';
        this.clear=new T.Color();this.cache=new Map();
        this.pending=[];this.active=[];
        this.frustum=new T.Frustum();this.pv=new T.Matrix4();this.box=new T.Box3();
        this.direction=new V();this.delta=new V();this.bounds={};this.slots=[];
        this.lastRain=-Infinity;this.before=0;this.total=0;
    }
    find(air){
        const R=this.R,C=R.camera,eye=C.position;
        this.index??=windowIndex(R);
        const cell=floor(eye.x/8)+8192*floor(eye.y/8);
        const list=this.pending;list.length=0;
        const inRange=this.index.get(cell);
        if(!inRange)return list;
        this.frustum.setFromProjectionMatrix(this.pv.multiplyMatrices(C.projectionMatrix,C.matrixWorldInverse));
        C.getWorldDirection(this.direction);
        for(const p of inRange){
            const {k,a,half,center:o,u,d,n,w,h,offset}=p;
            if(!p.obj.visible)continue;
            o.fromArray(a,k+12).addScaledVector(u,offset);
            const q=this.delta.subVectors(eye,o);
            const z=q.dot(n),x=max(0,abs(q.dot(u))-.5*w),y=max(0,abs(q.dot(d))-.5*h);
            const dist=x*x+y*y+z*z;
            if(dist>effectiveRange(R.grade)**2||abs(z)<.032)continue;
            this.box.min.copy(o).sub(half);this.box.max.copy(o).add(half);
            if(!this.frustum.intersectsBox(this.box))continue;
            const env=wetting(R,p,air);
            if(p.sky===0||env.fraction<.0008&&!this.cache.has(p))continue;
            p.climate=env;p.distance=sqrt(dist);
            const facing=min(1,abs(z)/p.distance);
            const axis=max(.02,-q.dot(this.direction)/max(.001,q.length()));
            p.score=axis*(.25+.75*facing)*min(1,w*h*1.8)/(.08+dist);
            list.push(p);
        }
        return list.sort((a,b)=>b.score-a.score);
    }
    prepare(){
        const R=this.R,t=R.time,grade=R.grade;
        const rate=max(0,R.weather?.rain??(R.mode==='rain'?9:0));
        const air=R.u.localAir?.value||fallbackAir,wet=R.u.wet?.value??(rate?1:0);
        if(rate>0){this.lastRain=t;this.before=rate;}
        const age=max(0,t-this.lastRain);
        this.active.length=0;this.total=0;
        if(age>178){
            if(this.cache.size){this.cache.clear();this.slots.length=0;}
            if(this.target.width>1)this.target.setSize(1,1);
            return 0;
        }
        if(!grade)return 0;
        const found=this.find(air),limit=min(found.length,grade===1?3:grade===2?5:SLOTS);
        for(let i=0;i<limit;i++){
            const p=found[i],env=p.climate;
            const flux=rate*env.fraction;
            let memo=this.cache.get(p);
            if(!memo){
                if(age>86||env.fraction<=.0001)continue;
                const capacity=min(paneBudget(grade),max(300,ceil((660+615*grade)*p.w*p.h)));
                const field=new PaneField(p.w*SCALE,p.h*SCALE,p.seed,capacity);
                field.setClimate(env);
                field.prime(this.before*env.fraction,8.6);
                if(age>.05)field.age(age,0,wet,env.side);
                memo={p,field,time:t-1/60};
                this.cache.set(p,memo);
            }
            const field=memo.field;
            field.advance(max(0,t-memo.time),flux,env.side,wet,-p.d.z);
            memo.time=t;memo.flux=flux;
            if(!field.drops.length&&!field.films.length&&!(field.coat.total>0))continue;
            this.active.push(memo);
        }
        if(this.cache.size>13){
            const expired=Array.from(this.cache.values()).sort((a,b)=>a.time-b.time);
            for(let i=0;i<expired.length-13;i++)this.cache.delete(expired[i].p);
        }
        return this.active.length;
    }

    encode(){
        this.layer??=surface(this.R);
        const {g,u}=this.layer,{cap,axis}=g.attributes;
        // Distant panes first. The sliding panel keeps its own local coordinates
        // even when two real rows overlap on the inside and outside tracks.
        this.active.sort((a,b)=>b.p.distance-a.p.distance);
        let at=0;
        for(let j=0;j<this.active.length;j++){
            const {p,field}=this.active[j];
            const {u:right,d,n,w,h,center:o,depth}=p;
            const c=this.delta.copy(o).addScaledVector(right,-w*.5).addScaledVector(d,-h*.5).addScaledVector(n,.5*depth+.0001);
            const grade=this.R.grade;
            const fade=1-stress(p.distance,1.42,effectiveRange(grade));
            u.panelO.value[j].set(c.x,c.y,c.z,fade);
            u.panelU.value[j].set(right.x,right.y,right.z,w*SCALE);
            u.panelD.value[j].set(d.x,d.y,d.z,h*SCALE);
            u.panelN.value[j].set(n.x,n.y,n.z,0);
            const {x0,x1,y0,y1,small}=crop(this.R,p,c,this.bounds)||this.bounds;
            const coat=field.coat;
            if(coat.peak>.0022&&p.distance<(grade===1?1.36:2.37)&&(grade>1||j===this.active.length-1)){
                const slot=this.slots[j]??={};
                if(slot.field!==field||slot.stamp!==coat.stamp){
                    packFilm(u.glaze.value,j,coat);
                    slot.field=field;slot.stamp=coat.stamp;
                }
                cap.setXYZW(at,.5*w*SCALE,.5*h*SCALE,.5*w*SCALE,.5*h*SCALE);
                axis.setXYZW(at++,0,1,-1,j);
            }
            for(const f of field.films){
                if(f.x0<x0||f.x0>x1||f.y0<y0||f.y0>y1||f.w<small)continue;
                const dx=f.x1-f.x0,dy=f.y1-f.y0,len=sqrt(dx*dx+dy*dy);
                const fullness=min(1,f.v/(.0064*f.area));
                if(len<.04||fullness<.036)continue;
                cap.setXYZW(at,(f.x0+f.x1)*.5,(f.y0+f.y1)*.5,f.w*(.73+.27*fullness),-.5*len);
                axis.setXYZW(at++,dx/len,dy/len,fullness,j);
            }
            for(const q of field.drops){
                if(q.x<x0||q.x>x1||q.y<y0||q.y>y1||q.r<small)continue;
                const speed=sqrt(q.ux*q.ux+q.vy*q.vy);
                const stretch=1+min(.78,(.00088+.00089*q.shape)*speed),size=q.r/sqrt(stretch);
                cap.setXYZW(at,q.x,q.y,size,size*stretch);
                if(speed>1.4)axis.setXYZW(at++,q.ux/speed,q.vy/speed,q.shape,j);
                else axis.setXYZW(at++,0,1,q.shape,j);
            }
        }
        this.total=g.instanceCount=at;
        for(const attr of [cap,axis]){
            attr.clearUpdateRanges();attr.addUpdateRange(0,4*at);attr.needsUpdate=true;
        }
        return at;
    }
    draw(){
        if(!this.prepare()||!this.encode())return false;
        const {R,target}=this,{main,r,camera:C}=R,{u,scene}=this.layer;
        const scale=R.grade===1?min(1,1000/max(main.width,main.height)):1;
        target.setSize(ceil(main.width*scale),ceil(main.height*scale));
        u.frame.value=main.texture;u.distances.value=main.depthTexture;
        u.clipN.value=C.near;u.clipF.value=C.far;
        u.res.value.set(target.width,target.height);
        u.focal.value.set(C.projectionMatrix.elements[0]*.5,C.projectionMatrix.elements[5]*.5);
        r.getClearColor(this.clear);
        const alpha=r.getClearAlpha(),auto=r.autoClear;
        r.setRenderTarget(target);
        try{
            r.autoClear=true;r.setClearColor(0,0);
            r.render(scene,C);
        }finally{
            r.setClearColor(this.clear,alpha);r.autoClear=auto;
        }
        return true;
    }
}
