// One active spout, its depth field, in-flight beads and surface bubbles share
// one indexed draw call. The scene's local cubemap supplies both sides of the jet.
import * as T from 'three';
import {surfaceJets,footprint,finishBed} from './bedwaves.mjs';
import {slices} from './tapflow.js';
const {PI,abs,sin,cos,sqrt,cbrt,max,min,hypot,exp,floor,ceil}=Math;
const TAU=PI*2,sat=x=>min(1,max(0,x)),fract=x=>x-floor(x);
const joint=28,span=97,segments=10,rings=7,ballCount=118;
const beamSize=(slices+1)*joint,sheetSize=span*span,beadSize=segments*rings;
const VS=/* glsl */`
attribute vec3 water;
varying vec3 wet,Nw,P;
void main(){
    vec4 world=modelMatrix*vec4(position,1.);
    Nw=mat3(modelMatrix)*normal;
    P=world.xyz;wet=water;
    gl_Position=projectionMatrix*viewMatrix*world;
}`;
const FS=/* glsl */`
uniform samplerCube roomMap;
uniform vec4 roomOrigin;
uniform float exposure,seconds;
uniform vec3 outlet;
float hash(vec2 p){
    vec3 x=fract(p.xyx*vec3(.1031,.1027,.0973));
    x+=dot(x,x.yzx+33.33);
    return fract((x.x+x.y)*x.z);
}
float noise(vec2 p){
    vec2 q=floor(p),f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(hash(q),hash(q+vec2(1.,0.)),f.x),
        mix(hash(q+vec2(0.,1.)),hash(q+1.),f.x),f.y);
}
varying vec3 wet,Nw,P;
vec3 lightAt(vec3 d,float lod){
    if(roomOrigin.w>.01){
        vec4 c=textureLod(roomMap,d,lod);
        vec3 shift=P-roomOrigin.xyz;
        float radius=min(50.,5.*c.a/max(.004,1.-c.a));
        float b=dot(d,shift),delta=radius*radius-dot(shift,shift)+b*b;
        vec3 ray=shift+max(.14,-b+sqrt(max(.0001,delta)))*d;
        vec3 corrected=textureLod(roomMap,ray,lod).rgb;
        return mix(c.rgb,corrected,smoothstep(.016,.27,delta));
    }
    // The low presets skip cubemap capture. Approximate the luminous ceiling,
    // pale ceramic and sky opening with the same exposure as the rest of the room.
    vec3 under=vec3(.773,.752,.707)-.24*exp(-54.*dot(d.xy,d.xy));
    vec3 wall=mix(vec3(.135,.176,.203),vec3(.75,.779,.791),smoothstep(-.25,.60,d.z));
    float light=smoothstep(.36,.61,d.z)*(.42*pow(max(0.,1.-abs(d.x-.16)),12.)+.18);
    return exposure*(mix(under,wall,smoothstep(-.93,-.29,d.z))+light);
}
void main(){
    if(wet.x<.003)discard;
    vec3 V=normalize(cameraPosition-P),N=normalize(Nw);
    float grains=.0;
    if(wet.z<.5){
        // Aeration and sub-filament roughness advect with the same ballistic
        // travel time as water parcels. Look up positions in metres.
        float drop=max(0.,outlet.z-P.z);
        float age=(sqrt(1.1664+19.6133*drop)-1.08)/9.80665;
        vec2 uv=vec2(atan(N.y,N.x)*3.81972,(seconds-age)*73.);
        float broad=noise(uv),fine=noise(uv*vec2(1.78,3.16));
        grains=clamp(.64*broad+.46*fine,.0,1.);
        vec3 around=vec3(-N.y,N.x,0.);
        N=normalize(N+(around*(broad-.5)+vec3(0.,0.,fine-.5))*(.15+.51*age));
    }else if(wet.z<1.5){
        // Small impact waves attenuate as the free surface drains away.
        vec2 q=(P.xy-outlet.xy)*1e3;
        float r=length(q);
        float a=.016*sin(r*.72-64.*seconds+1.01*sin(q.y*.37));
        float b=.024*sin(q.x*.41+q.y*.191-28.*seconds);
        N=normalize(N+vec3(a+b,a-b,0.)*(.32+wet.y));
    }
    N=faceforward(N,-V,N);
    float nv=clamp(dot(N,V),0.,1.);
    float fresnel=.02037+.97963*pow(1.-nv,5.);
    float rim=pow(1.-nv,2.);
    vec3 reflected=reflect(-V,N);
    vec3 light=lightAt(reflected,wet.z>.5&&wet.z<1.5?2.74:1.18);
    float strip=pow(max(0.,1.-abs(reflected.x-.16)),19.)*smoothstep(.16,.90,reflected.z);
    float window=pow(max(.0,.92*reflected.y+.38*reflected.z),11.);
    vec3 glint=vec3(.88,.955,1.)*(.29*strip+.16*window+.074*rim);
    float air=clamp(wet.y,.0,1.);
    if(wet.z>.5&&wet.z<1.5){
        // Thin film. The ceramic remains visible through its smooth centre.
        // A transverse crest compresses the refracted light, a hollow
        // spreads it. The cubemap carries the room and window reflections.
        float gain=clamp((wet.z-1.)*3.125,-1.,1.);
        float focus=max(0.,gain);
        float shade=max(0.,-gain);
        float rimWet=4.*wet.x*(1.-wet.x);
        vec3 bright=vec3(.957,.988,1.)*exposure;
        float slope=clamp(length(N.xy)*2.7,0.,1.);
        float edge=.29*strip+.083*window+.11*rimWet;
        vec3 film=light*vec3(.889,.936,.958)*(1.-.57*shade);
        film=mix(film,bright,min(.83,.68*air+.58*focus));
        float alpha=clamp(wet.x*(.108+.57*fresnel+.53*air+.3*abs(gain)+
            .125*slope+.154*strip)+.056*rimWet,0.,.925);
        gl_FragColor=vec4(film+bright*(edge+.36*focus+.115*air),alpha);return;
    }
    vec3 ray=refract(-V,N,.75019);
    // Intersect the far side of the cylinder or spherical bead. The
    // refracted ray is then passed through the second water/air boundary.
    vec3 rear;
    if(wet.z<.5){
        vec2 A=normalize(N.xy+vec2(.00001,.0));
        vec2 B=A-2.*dot(ray.xy,A)*ray.xy/max(.00001,dot(ray.xy,ray.xy));
        rear=normalize(vec3(-B,.16*N.z));
    }else rear=-normalize(N-2.*dot(ray,N)*ray);
    vec3 through=refract(ray,rear,1.333);
    float totalReflection=1.-step(.0001,dot(through,through));
    vec3 image=lightAt(mix(through,reflected,totalReflection),1.47);
    // Include the second Fresnel interface. Entrained air whitens the core.
    float f=1.-(1.-fresnel)*(1.-fresnel);
    vec3 glass=mix(image*vec3(.857,.925,.955),light,max(f,totalReflection));
    // Alternating compressed dark and bright lines are the grazing
    // reflections of walls and long ceiling luminaires around the cylinder.
    float arc=abs(dot(normalize(vec2(-V.y,V.x)+.0001),N.xy));
    float core=1.-smoothstep(.26,.91,arc);
    if(wet.z<.5){
        glass*=mix(.51,1.01,core);
        float ribbon=pow(max(0.,1.-abs(arc-.58)),16.);
        glint+=vec3(.413,.439,.461)*ribbon*(.22+grains);
        air=clamp(air+core*(.079+.51*grains),.0,1.);
    }
    float bubble=step(2.5,wet.z);
    vec3 colour=mix(glass,vec3(.95,.978,.997)*exposure,air*(.71+.18*bubble))+glint;
    colour*=1.-.38*rim;
    float alpha=wet.x*(.77+.17*rim)+.09*max(strip,window)*min(1.,wet.x*4.);
    gl_FragColor=vec4(min(vec3(1.),colour),min(.98,alpha));
}`;

function sheetBounds(lab){
    return lab?[-.065,-.221,.004075]:[-.132,-.097,.00275];
}
export class WetBed{
    constructor(lab){
        [this.x0,this.y0,this.dx]=sheetBounds(lab);
        this.height=new Float32Array(sheetSize);
        this.weight=new Float32Array(sheetSize);
        this.gas=new Float32Array(sheetSize);
        this.light=new Float32Array(sheetSize);
        this.support=new Float32Array(sheetSize);
        this.coverage=new Float32Array(sheetSize);
    }
    // Reconstruct the free surface from positive-volume parcels with a
    // compact poly6 kernel, then apply small capillary waves from impacts.
    step(f,flows=[f]){
        // Three sources share one surface. Combine volume and gas before
        // computing depth and normals so the runnels meet continuously.
        const {x0,y0,dx,height:z,weight:h,gas,coverage}=this;
        h.fill(0);gas.fill(0);
        for(const jet of flows)for(const q of jet.sheet.particles){
            const cx=(q.x-x0)/dx,cy=(q.y-y0)/dx;
            const radius=.0142+.0096*sat(q.age/.12);
            const width=radius/dx,gain=4e-6*q.vol/(PI*radius*radius),inv=1/(width*width);
            const white=min(1,q.gas)*exp(-q.age*29.);
            const l=max(0,ceil(cx-width)),r=min(span-1,floor(cx+width));
            const a=max(0,ceil(cy-width)),b=min(span-1,floor(cy+width));
            for(let y=a;y<=b;y++){
                const v=1-(y-cy)*(y-cy)*inv;
                for(let x=l;x<=r;x++){
                    const w=v-(x-cx)*(x-cx)*inv;
                    if(w<=0)continue;
                    const i=x+span*y,d=gain*w*w*w;
                    h[i]+=d;gas[i]+=white*d;
                }
            }
        }
        const jets=surfaceJets(flows,slices);
        let volume=0;
        for(let i=0;i<sheetSize;i++){
            const x=x0+(i%span)*dx,y=y0+floor(i/span)*dx;
            if(f.lab&&(x<-.135||x>.315||y<-.220||y>.140)){
                z[i]=.0177;coverage[i]=0;gas[i]=0;continue;
            }
            const drain=hypot(x,y),plate=f.lab?.00136:.00198;
            const base=max(f.sheet.floor(x,y),plate*sat((f.sheet.radius+.010-drain)/.006));
            this.support[i]=base;
            if(h[i]<.000002){z[i]=base;coverage[i]=0;gas[i]=0;continue;}
            z[i]=base+footprint(this,jets,i,x,y,h[i]);
            volume+=h[i];
            coverage[i]=sat(h[i]/.000135);
        }
        // Wave packets disperse after spray and final drops hit the water.
        for(const jet of flows)for(const p of jet.sheet.pulses){
            const radius=.002+.201*p.age,amp=.00055*p.energy*exp(-8*p.age);
            const cx=(p.x-x0)/dx,cy=(p.y-y0)/dx,reach=(radius+.012)/dx;
            for(let y=max(0,ceil(cy-reach));y<=min(span-1,cy+reach);y++){
                for(let x=max(0,ceil(cx-reach));x<=min(span-1,cx+reach);x++){
                    const i=y*span+x;
                    if(!coverage[i])continue;
                    const d=(sqrt((x-cx)**2+(y-cy)**2)*dx-radius)*152;
                    z[i]+=amp*exp(-d*d)*coverage[i];
                }
            }
        }
        let relief=0;
        for(let i=0;i<sheetSize;i++)if(coverage[i])relief+=z[i]-this.support[i];
        finishBed(this,span,volume,relief);
    }
    sample(x,y){
        const s=max(0,min(span-1.00001,(x-this.x0)/this.dx)),t=max(0,min(span-1.00001,(y-this.y0)/this.dx));
        const i=floor(s)+span*floor(t),u=fract(s),v=fract(t),z=this.height;
        return (1-v)*((1-u)*z[i]+u*z[i+1])+v*((1-u)*z[i+span]+u*z[i+span+1]);
    }
}


export class StreamMesh{
    constructor(R,a,shared=null){
        const geom=this.geo=new T.BufferGeometry(),tri=[];
        const cells=shared?0:sheetSize,size=beamSize+cells+ballCount*beadSize;
        for(const k of ['position','normal','water'])
            geom.setAttribute(k,new T.BufferAttribute(new Float32Array(size*3),3).setUsage(T.DynamicDrawUsage));
        const loop=(off,rows,n)=>{
            for(let y=0;y<rows-1;y++)for(let i=0;i<n;i++){
                const a=off+y*n+i,b=off+y*n+(i+1)%n;
                tri.push(a,a+n,b,b,a+n,b+n);
            }
        };
        loop(0,slices+1,joint);
        if(!shared)for(let y=0;y<span-1;y++)for(let x=0;x<span-1;x++){
            const k=beamSize+y*span+x;
            tri.push(k,k+1,k+span,k+1,k+1+span,k+span);
        }
        this.base=tri.length;
        for(let i=0;i<ballCount;i++)loop(beamSize+cells+i*beadSize,rings,segments);
        this.per=(tri.length-this.base)/ballCount;
        geom.setIndex(tri);
        geom.boundingSphere=new T.Sphere(new T.Vector3(a.lab?.112:0,a.lab?-.04:.038,a.lab?.235:.122),a.lab?.355:.246);
        this.bed=shared||new WetBed(a.lab);this.owner=!shared;
        this.exposure={value:1};
        this.seconds={value:0};
        const outlet={value:new T.Vector3(a.spout[0],a.spout[1],a.spout[2]).applyAxisAngle(
            new T.Vector3(0,0,1),a.rz).add(new T.Vector3(...a.p))};
        const mat=new T.ShaderMaterial({
            vertexShader:VS,fragmentShader:FS,transparent:true,depthWrite:false,
            uniforms:{outlet,seconds:this.seconds,exposure:this.exposure,roomMap:R.u.roomMap,roomOrigin:R.u.roomOrigin}
        });
        const mesh=this.mesh=new T.Mesh(geom,mat);
        const c=cos(a.rz),s=sin(a.rz),[x,y,z]=a.sink;
        mesh.position.set(a.p[0]+x*c-y*s,a.p[1]+x*s+y*c,a.p[2]+z);
        mesh.rotation.z=a.rz;mesh.renderOrder=12;mesh.name=a.lab?'实验水槽 · 水流':'洗手盆 · 水流';
        R.effects.add(mesh);
        this.x=new Float32Array(slices+1);this.y=new Float32Array(slices+1);
        this.radius=new Float32Array(slices+1);
    }
    update(f,R,flows){
        this.mesh.visible=true;this.seconds.value=f.elapsed+f.remainder;
        this.exposure.value=.72+.28*(R.u?.daylight?.value??1);
        const {position:p,normal:n,water:w}=this.geo.attributes,bed=this.bed;
        const t=f.elapsed,phase=f.remainder/f.tick;
        // Interpolation gives a travelling impact front at high refresh rates.
        // Perturbations are transported from the lip with the release packet.
        for(let j=0;j<=slices;j++){
            const a=f.stream[j],time=t-j*f.tick;
            const q=f.water[j]+phase*((j?f.water[j-1]:f.water[j])-f.water[j]);
            const ratio=j/slices,disturb=.0010+ratio*.00196;
            this.x[j]=a.x+ratio*(.00024*sin(55.*time)+.00015*cos(124.*time));
            this.y[j]=a.y+ratio*(.00029*sin(72.*time)+.00012*cos(98.*time));
            this.radius[j]=a.radius*sqrt(max(0,q))*(1+disturb*(sin(139.*time)*9+cos(194.*time)*4));
        }
        let at=0;
        for(let j=0;j<=slices;j++){
            const a=f.stream[j],time=t-j*f.tick,r=this.radius[j];
            const e=max(0,j-1),b=min(slices,j+1),dv=1/(f.stream[e].z-f.stream[b].z);
            const slope=(this.radius[b]-this.radius[e])*dv;
            const sx=(this.x[b]-this.x[e])*dv,sy=(this.y[b]-this.y[e])*dv;
            for(let l=0;l<joint;l++,at++){
                const ang=TAU*l/joint;
                const ca=cos(ang),sa=sin(ang),fibre=cos(7*ang+13*time),helix=sin(3*ang+68*time);
                const r0=r*(1+.021*helix+.012*fibre);
                const normal=.027*helix+.008*fibre;
                const air=.138+.087*fibre+.049*sin(4*ang-138*time)+.15*j/slices;
                p.setXYZ(at,this.x[j]+ca*r0,this.y[j]+sa*r0,a.z);
                n.setXYZ(at,ca-sa*normal,sa+ca*normal,ca*sx+sa*sy+slope+.043*helix);
                w.setXYZ(at,sat(r*1960),air,0);
            }
        }
        if(this.owner){
            bed.step(f,flows);
            const {height:z,x0,y0,dx}=bed;
            for(let i=0;i<sheetSize;i++,at++){
                const x=i%span,y=floor(i/span);
                const l=x>0?i-1:i,r=x<span-1?i+1:i,a=y>0?i-span:i,b=y<span-1?i+span:i;
                p.setXYZ(at,x0+x*dx,y0+y*dx,z[i]);
                n.setXYZ(at,z[l]-z[r],z[a]-z[b],2*dx);
                // The heightfield's refraction gain fits in the unused part
                // of this type interval, without a new vertex buffer.
                w.setXYZ(at,bed.coverage[i],bed.gas[i],1+.32*bed.light[i]);
            }
        }
        let balls=0;
        const sphere=(x,y,z,rad,ratio,air,type,alpha)=>{
            if(balls>=ballCount||rad<.00009)return;
            const width=rad/sqrt(ratio),height=rad*ratio;
            for(let j=0;j<rings;j++){
                const lat=PI*j/(rings-1),sz=cos(lat),xy=sin(lat);
                for(let i=0;i<segments;i++,at++){
                    const a=TAU*i/segments,nx=xy*cos(a),ny=xy*sin(a);
                    p.setXYZ(at,x+width*nx,y+width*ny,z+height*sz);
                    n.setXYZ(at,nx,ny,sz*width/height);
                    w.setXYZ(at,alpha,air,type);
                }
            }
            balls++;
        };
        if(f.pendant>.00001){
            const r=cbrt(f.pendant*.75e-6/PI);
            sphere(f.x,f.y,f.z-r*.81,r,1.28,.08,2,1);
        }
        for(const d of f.drops){
            const ratio=1+.23*exp(-11*d.age)*sin(116*d.age)+min(.27,.073*abs(d.vz));
            sphere(d.x,d.y,d.z,d.r,ratio,d.last?.04:d.fragment?.25:.21,2,1);
        }
        // Microbubbles follow entrained air in the young surface parcels
        // and pop as the sheet loses its froth. Their volume is gaseous.
        for(const q of f.sheet.particles){
            if(q.age>.076||q.gas<.32||q.vol<.009)continue;
            const life=1-q.age/.076;
            const r=(.00036+.00087*fract(q.vol*37+q.vx*2.1+q.vy*.54))*sqrt(life);
            sphere(q.x,q.y,bed.sample(q.x,q.y)+r*.06,r,.75,.54+.36*life,3,.56+.37*life);
        }
        this.geo.setDrawRange(0,this.base+balls*this.per);
        for(const attr of [p,n,w]){
            attr.clearUpdateRanges();attr.addUpdateRange(0,at*3);attr.needsUpdate=true;
        }
    }
    dispose(){this.mesh.removeFromParent();this.geo.dispose();this.mesh.material.dispose();}
}
