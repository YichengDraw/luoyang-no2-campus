// Local two-phase drop library. One instanced radial patch per sampled impact.
// Heights are metres; slope is minus the outward radial derivative of height.
// The depth-averaged grid carries gravity waves beyond each local calculation.
import * as T from 'three';
import {centre,radiusX,radiusY} from './waves.mjs';
const {abs,max,min,sqrt,exp}=Math;
const capacity=384;
const vertex=/*glsl*/`
attribute vec4 eventXY;
attribute vec4 profile;
varying vec2 offset;
varying vec4 lift;
void main(){
    offset=position.xy;
    lift=profile;
    gl_Position=vec4((eventXY.xy+offset*eventXY.z)/vec2(3.035,2.215),0.,1.);
}`;
const frag=/*glsl*/`
uniform sampler2D profileData;
varying vec2 offset;
varying vec4 lift;
void main(){
    float radius=length(offset);
    if(radius>=1.)discard;
    vec2 resolution=vec2(textureSize(profileData,0));
    float s=radius*(resolution.x-1.);
    vec4 p=texture2D(profileData,vec2((s+.5)/resolution.x,lift.x));
    float height=(dot(p.rg,vec2(256.,1.))*255.-32768.)*(.02/32768.);
    float theta=(p.b*255.-128.)/80.;
    float taper=1.-smoothstep(.75,1.,radius);
    float strength=lift.w*taper;
    // Match the resolved wave normal without aliasing a sub-pixel rim.
    float footprint=max(length(dFdx(offset)),length(dFdy(offset)));
    float amplitude=strength*inversesqrt(1.+41.*footprint*footprint);
    vec2 slope=offset*(amplitude*lift.z*tan(clamp(theta,-1.23,1.23))/max(.012,radius));
    gl_FragColor=vec4(slope,height*lift.y*strength,p.a*amplitude);
}`;
export class Impacts {
    constructor(R,data){
        this.R=R;this.elapsed=0;this.next=0;this.counts=[0,0];this.count=0;this.visible=0;this.seed=65241931;
        const [magic,n,nr,nt]=new Uint32Array(data.buffer,data.byteOffset,4);
        if(magic!==0x43524f31||data.byteLength!==16+24*n+4*n*nr*nt)throw new Error('水滴剖面尺寸与索引不一致');
        this.groups=n;this.nt=nt;this.active=[];
        for(let j=0;j<n;j++)this.active.push(new Float32Array(data.buffer,data.byteOffset+16+j*24,6));
        const field=new T.DataTexture(data.subarray(16+24*n),nr,n*nt,T.RGBAFormat,T.UnsignedByteType);
        field.generateMipmaps=false;field.magFilter=field.minFilter=T.LinearFilter;field.needsUpdate=true;
        const g=this.g=new T.InstancedBufferGeometry();
        g.setAttribute('position',new T.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));g.setIndex([0,1,2,0,2,3]);
        for(const s of ['eventXY','profile'])g.setAttribute(s,new T.InstancedBufferAttribute(new Float32Array(4*capacity),4).setUsage(T.DynamicDrawUsage));
        this.nodes=Array.from({length:capacity},()=>({until:-1}));
        this.mat=new T.ShaderMaterial({vertexShader:vertex,fragmentShader:frag,
            transparent:true,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,
            blendEquation:T.AddEquation,depthTest:false,depthWrite:false,toneMapped:false,
            uniforms:{profileData:{value:field}}});
        const patch=new T.Mesh(g,this.mat);patch.frustumCulled=false;
        this.scene=new T.Scene();this.scene.add(patch);
    }
    random(){return ((this.seed=Math.imul(1664525,this.seed)+1013904223>>>0)+.5)/4294967296;}
    reset(){
        for(const q of this.nodes)q.until=-1;
        this.count=0;this.elapsed=0;this.visible=0;
    }
    release(){this.target?.dispose();this.target=null;this.reset();}
    add(x,y,age,d,v,rain){
        if(abs(x)>radiusX||abs(y-centre)>radiusY||!this.enabled)return;
        // Select a nearby Weber and Froude regime rather than stretching a
        // single shape over all sizes. Interpolate only the residual in energy.
        let best=Infinity,i=0;
        for(let j=0;j<this.groups;j++){
            const e=this.active[j];if(e[4]!==+rain)continue;
            const u=Math.log(d/e[0]),w=Math.log(v/e[1]);
            const diff=(u+2*w)**2*.62+(w-.5*u)**2*1.45+.7*u*u;
            if(diff<best){i=j;best=diff;}
        }
        const a=this.active[i],size=min(1.27,max(.58,(d/a[0])**.83)),velocity=min(1.18,max(.51,v/a[1]));
        const duration=a[3]*sqrt(size)/sqrt(velocity),tail=min(.060,.031*sqrt(size));
        const t=age+this.lag;
        if(t>duration+tail)return;
        const q=this.nodes[this.next++%capacity];
        q.start=this.elapsed-t;q.until=q.start+duration+tail;
        q.x=x;q.y=y-centre;q.i=i;q.r=a[2]*size;q.depth=size*velocity;q.slope=velocity;
        q.duration=duration;q.tail=tail;q.rain=rain;
        this.counts[+rain]++;this.count++;
    }
    rain(x,y,d,v,rate){
        // Sample extra droplets independently so the shallow-wave impulses
        // remain invariant when changing visual quality.
        this.add(x,y,this.random()/60,d,v,true);
        const n=min(13,2+Math.round(rate**.41));
        for(let k=1;k<n;k++){
            const scale=.51+.65*this.random();
            this.add((2*this.random()-1)*radiusX,centre+(2*this.random()-1)*radiusY,
                this.random()/60,d*scale,v*sqrt(scale),true);
        }
    }
    draw(){
        const {R,g,nt}=this,{r,grade,u}=R;
        if(!this.enabled||grade<2)return;
        let k=0;
        const A=g.attributes.eventXY,B=g.attributes.profile;
        for(let q of this.nodes){
            if(q.until<this.elapsed)continue;
            const t=this.elapsed-q.start,f=max(0,min(1,t/q.duration));
            const dt=max(0,t-q.duration),z=dt/q.tail;
            // Continue with a dissipating capillary ring, its group speed
            // evaluated at the local radius. Fade it into the shallow grid.
            const K=2*Math.PI/(q.r*.45),alpha=.00007293;
            const c=(9.80665+3*alpha*K*K)*.5/sqrt(9.80665*K+alpha*K*K*K);
            const r=q.r+dt*c,atten=(1.-z*z*(3.-2.*z))*sqrt(q.r/r);
            A.setXYZW(k,q.x,q.y,r,0);
            B.setXYZW(k,(q.i*nt+f*(nt-1)+.5)/(nt*this.groups),
                q.depth,q.slope*q.r/r,atten);
            k++;
        }
        this.visible=k;if(!k)return;
        g.instanceCount=k;A.needsUpdate=B.needsUpdate=true;
        const w=grade>2?3072:1792,h=Math.round(w*radiusY/radiusX);
        if(!this.target)this.target=new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,
            minFilter:T.LinearFilter,magFilter:T.LinearFilter,depthBuffer:false,stencilBuffer:false});
        this.target.setSize(w,h);
        const prev=r.autoClear,keep=r.getClearAlpha(),bg=r.getClearColor(this.bg??=new T.Color());
        r.setRenderTarget(this.target);r.autoClear=false;
        r.setClearColor(0,0);r.clear(true,false,false);r.render(this.scene,R.quadCamera);
        r.setClearColor(bg,keep);r.autoClear=prev;
        u.poolImpact.value=this.target.texture;u.poolDetail.value=1;
    }
}
