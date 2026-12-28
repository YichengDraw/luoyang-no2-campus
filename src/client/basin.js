import * as T from 'three';
import {Impacts} from './micro.js';
import {fallSpeed} from './airfield.mjs';
import {quadVert} from './shaders.js';
import {RippleField,centre,radiusX,radiusY} from './waves.mjs';
const {sin,cos,max,min,abs,sqrt,hypot}=Math;
const within=(x,y,extra=0)=>abs(x)<radiusX+extra&&abs(y-centre)<radiusY+extra;
const layer=6;
const image=/*glsl*/`
uniform sampler2D backgroundScene;
varying vec2 coord;
void main(){gl_FragColor=texture2D(backgroundScene,coord);}
`;
export class Basin{
    constructor(R,fx){
        this.R=R;this.fx=fx;this.sim=fx.sim;
        this.nozzles=fx.sim.byType.jet||[];
        this.pool=R.statics.children.find(m=>m.userData.pool);
        this.clock=0;this.prev=new T.Vector3();this.step=0;this.which=1;
        this.counts={jet:0,foot:0,ball:0,wheel:0,rain:0};
        this.balls=this.sim.things.filter(b=>b.kind==='football'||b.kind==='basketball').map(b=>({b,vz:0,last:new T.Vector3()}));
        this.corners=new T.Box3(new T.Vector3(-3.2,centre-2.4,.04),new T.Vector3(3.2,centre+2.4,1.73));
        this.frustum=new T.Frustum();this.proj=new T.Matrix4();
        const u=R.u;
        u.poolImpact={value:null};u.poolDetail={value:0};
        if(R.data.crownData&&R.r.extensions.has('EXT_color_buffer_float')){
            this.micro=new Impacts(R,R.data.crownData);delete R.data.crownData;
        }
        u.poolField={value:null};u.poolReady={value:0};
        u.poolScene??={value:null};u.poolPixel??={value:new T.Vector2()};
        this.pass=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
            uniforms:{backgroundScene:{value:null}},vertexShader:quadVert,fragmentShader:image,depthWrite:false,depthTest:false}));
        this.pass.frustumCulled=false;
        this.blit=new T.Scene();this.blit.add(this.pass);
        this.level=-1;
    }
    init(){
        const g=this.R.grade;this.level=g;
        this.tex?.dispose();
        this.field=new RippleField([92,152,240,312][g]);
        const field=this.field;
        const tex=this.tex=new T.DataTexture(field.texels,field.nx,field.ny,T.RGBAFormat,T.UnsignedByteType);
        tex.generateMipmaps=true;tex.minFilter=T.LinearMipmapLinearFilter;tex.magFilter=T.LinearFilter;
        this.R.u.poolField.value=tex;
        if(g<2&&this.back){this.back.dispose();this.back=null;}
    }
    pulse(kind,x,y,r,v,air=0){
        if(this.field.impact(x,y,r,v,air))this.counts[kind]++;
    }
    impacts(dt,jump){
        const s=this.sim,q=this.prev,p=s.position;
        if(!jump&&s.ground&&!s.flying&&!s.seated&&p.z<1.32&&within(p.x,p.y,1.2)){
            const d=hypot(p.x-q.x,p.y-q.y),speed=d/max(dt,.001);
            if(d>.0003&&speed<13){
                this.step+=d;
                if(s.riding){
                    const a=s.riding.angle;
                    while(this.step>.115){
                        this.step-=.115;
                        const x=p.x-(p.x-q.x)*min(1,this.step/d),y=p.y-(p.y-q.y)*min(1,this.step/d);
                        for(const axle of [-.543,.543]){
                            this.pulse('wheel',x-sin(a)*axle,y+cos(a)*axle,.064,.032+min(8,speed)*.006,.12);
                        }
                    }
                }else if(this.step>.514+min(.24,speed*.05)||!this.wasGround){
                    this.step=0;this.which*=-1;
                    const x=p.x+cos(s.yaw)*this.which*.135+(p.x-q.x)*.122/d;
                    const y=p.y+sin(s.yaw)*this.which*.135+(p.y-q.y)*.122/d;
                    this.pulse('foot',x,y,.114,.092+min(speed,6)*.015,.174);
                }
            }else if(!this.wasGround)this.pulse('foot',p.x,p.y,.167,.164,.25);
        }else this.step=0;
        this.prev.copy(p);this.wasGround=s.ground;
        for(const item of this.balls){
            const {b,vz,last}=item,pt=b.center,vel=b.body.linvel();
            if(!jump&&s.holding!==b&&within(pt.x,pt.y,.6)&&pt.distanceToSquared(last)<6){
                const low=b.radius+.087;
                if(!item.wet&&vz<-.37&&last.z>=low-.03&&(pt.z<low||vel.z>0&&last.z+vz*dt<low+.071)){
                    item.wet=true;const f=min(1,max(0,(last.z-low)/max(.001,-vz*dt)));
                    this.pulse('ball',last.x+(pt.x-last.x)*f,last.y+(pt.y-last.y)*f,.12,min(.156,.036-.027*vz),.54);
                }else if(pt.z<low+.01&&abs(vel.z)<.35&&pt.distanceToSquared(last)>.0016){
                    this.pulse('ball',pt.x,pt.y,.084,.034,.048);
                }
            }
            if(pt.z>b.radius+.125||jump||s.holding===b)item.wet=false;
            item.vz=s.holding===b?0:vel.z;last.copy(pt);
        }
    }
    advance(lag=0){
        const f=this.field,jet=this.fx.jet,scale=max(.036,f.dx*1.21);
        if(this.micro)this.micro.lag=lag;
        if(!jet.hydro?.impacts(this,lag))for(let i=0;i<this.nozzles.length;i++){
            const flux=jet.impacts?jet.impacts[i]:this.fx.press.value;
            if(flux<.005)continue;
            const a=this.nozzles[i],t=f.random()*6.2831853;
            const r=(.068+.125*sqrt(f.random()))*sqrt(a.height/.8);
            const k=max(.4,min(1,.036/scale));
            const wind=this.R.u.jetAir.value;
            const speed=hypot(wind.x,wind.y),flight=.94*sqrt(8*a.height/9.80665);
            const x=.000418*speed*flight/(.0034+.0082*f.random()**2);
            const tau=flight*(x<.025?x*(.5-x/3+x*x*.25):1-Math.log1p(x)/x);
            this.pulse('jet',a.p[0]+wind.x*tau+r*cos(t),a.p[1]+wind.y*tau+r*sin(t),scale*1.34,(f.random()*.082+.054)*flux*k,.71*flux);
        }
        const sky=this.R.weather;
        if(sky?.rain>0){
            // Bundle unresolved drops at this grid spacing. Importance-sample
            // by volume flux. The impact rate and impulse depend on rainfall.
            const n=4.8*(sky.rain/10)**.71;
            this.rainCount=(this.rainCount||0)+n;
            while(this.rainCount>=1){
                this.rainCount-=1;
                const mm=sky.dropLaw.sample(f.random(),true);
                const b=min(1.0,.016*mm*mm);
                const x=(2*f.random()-1)*radiusX,y=centre+(2*f.random()-1)*radiusY;
                if(this.micro?.enabled)this.micro.rain(x,y,mm*.001,fallSpeed(mm),sky.rain);
                this.pulse('rain',x,y,scale,
                    min(.087,.0058+.0078*mm**1.65)*min(1,.037/scale),b);
            }
        }
        f.advance();
    }
    update(dt){
        const {R,sim:s}=this;
        const eye=s.eye;
        if(!this.pool||eye.distanceToSquared(R.pond)>32*32){
            if(this.active)this.micro?.release();
            this.active=false;R.u.poolReady.value=0;
            if(this.back){this.back.dispose();this.back=null;}
            return;
        }
        if(this.level!==R.grade)this.init();
        const jump=!this.active||this.prev.distanceToSquared(s.position)>9;
        if(this.micro){
            const use=R.grade>=2&&eye.distanceToSquared(R.pond)<11.5**2;
            if(!use&&this.micro.enabled)this.micro.release();
            this.micro.enabled=use;
            if(jump)this.micro.reset();
            this.micro.elapsed+=min(.165,dt);
        }
        if(jump){
            this.field.clear();this.clock=0;
            if(s.fountain)for(let i=R.grade<2?12:25;i>0;i--)this.advance(i*this.field.dt);
        }
        if(this.wasOn!==s.fountain){
            R.lens.reset();this.wasOn=s.fountain;
        }
        this.impacts(dt,jump);
        this.active=true;R.u.poolReady.value=1;
        this.clock+=min(.165,dt);
        let changes=jump;
        while(this.clock>=this.field.dt){
            this.clock-=this.field.dt;this.advance(this.clock);changes=true;
        }
        if(changes){this.field.encode();this.tex.needsUpdate=true;}
    }
    inView(C){
        C.updateMatrixWorld();
        this.frustum.setFromProjectionMatrix(this.proj.multiplyMatrices(C.projectionMatrix,C.matrixWorldInverse));
        return this.frustum.intersectsBox(this.corners);
    }
    render(){
        const R=this.R,{camera:C,main,r,scene,u,grade}=R;
        u.poolPixel.value.set(0,0);
        if(!this.active||grade<2||C.position.distanceToSquared(R.pond)>17*17)return false;
        if(!this.inView(C))return false;
        const {width:w,height:h}=main;
        if(!this.back)this.back=new T.WebGLRenderTarget(w,h,{depthBuffer:false,stencilBuffer:false});
        this.back.setSize(w,h);
        // First draw all non-water geometry once. Copy resolved colour only;
        // the second pass reuses the main buffer's multisample depth.
        const mask=C.layers.mask,saved=this.pool.layers.mask,prev=r.autoClear;
        this.micro?.draw();
        this.pool.layers.set(layer);
        this.fx.jet.traverse(m=>m.layers.set(layer));
        r.setRenderTarget(main);r.render(scene,C);
        this.pass.material.uniforms.backgroundScene.value=main.texture;
        r.setRenderTarget(this.back);r.render(this.blit,R.quadCamera);
        u.poolScene.value=this.back.texture;u.poolPixel.value.set(1/w,1/h);
        r.setRenderTarget(main);C.layers.set(layer);r.autoClear=false;
        const jets=this.fx.jet,hydro=jets.hydro;
        const dense=!!hydro?.ready(C);
        if(dense)jets.visible=false;
        r.render(scene,C);
        if(dense){
            jets.visible=true;
            // Composite the liquid against the actual refracted stone and
            // reflected sky, then apply the background depth to its spray.
            r.setRenderTarget(this.back);r.render(this.blit,R.quadCamera);
            C.layers.mask=mask;
            hydro.draw(C);
        }
        r.autoClear=prev;C.layers.mask=mask;this.pool.layers.mask=saved;
        this.fx.jet.traverse(m=>m.layers.set(0));
        u.poolPixel.value.set(0,0);u.poolScene.value=null;
        u.poolImpact.value=null;u.poolDetail.value=0;
        return true;
    }
}
