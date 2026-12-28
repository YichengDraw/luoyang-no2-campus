import * as T from 'three';
import Rapier from '@dimforge/rapier3d-compat';

// Local millimetres, as in model/microscope.py. A +90° turn seats the
// blue objective at the former yellow socket on the 25° inclined axis.
const HALF=Math.PI/2, Z=new T.Vector3(0,0,1);
const objectives=[4,10,40], aperture=[.10,.25,.65], SPACING=5.4;
const {clamp,damp,lerp,smoothstep}=T.MathUtils;
const vert=`precision highp float;
in vec3 position;in vec2 uv;out vec2 f;
void main(){f=uv;gl_Position=vec4(position.xy,0.,1.);}`;
const common=`precision highp float;
in vec2 f;out vec4 pixel;
float hash(vec2 p){
    vec3 a=fract(p.xyx*vec3(.1031,.1030,.0973));
    a+=dot(a,a.yzx+33.33);
    return fract((a.x+a.y)*a.z);
}
float noise(vec2 p){
    vec2 i=floor(p),t=fract(p);t=t*t*(3.-2.*t);
    return mix(mix(hash(i),hash(i+vec2(1,0)),t.x),
               mix(hash(i+vec2(0,1)),hash(i+vec2(1)),t.x),t.y);
}
const vec2 span=vec2(12.,6.);
`;

// Both passes evaluate the same yarn centre lines. At high magnification
// the eyepiece resolves the individual filaments smaller than a slide texel.
const weave=`
vec4 yarn(vec2 p,bool horizontal){
    vec2 w=horizontal?p.yx:p;
    vec2 q=w/.31;
    float idx=floor(q.x+.5);
    float phase=hash(vec2(idx,83.1))*6.283;
    float shift=.022*sin(q.y*1.75+phase)+.061*(noise(vec2(idx*1.7,q.y*.83))-.5);
    float radius=.416+.047*(hash(vec2(idx,1.71))-.5)+.035*(noise(vec2(idx*3.,q.y))-.5);
    float d=(q.x-idx+shift)/radius;
    float rim=abs(d);
    float over=cos(3.141593*q.y)*cos(3.141593*idx)*(horizontal?-1.:1.);
    float roundness=sqrt(max(0.,1.-d*d));
    float spin=1.72*sin(q.y*.90+phase)+.37*sin(q.y*3.4+idx)+q.y*.54;
    float wave=noise(vec2(q.y*1.12+phase,d*4.7+idx));
    float strand=d*8.21+spin+.72*(wave-.5)+.090*noise(vec2(q.y*7.,idx*7.+d*3.));
    float dye=hash(vec2(floor(strand+.5)+idx*37.,1.31));
    float fuzz=.5+.5*cos(6.283*strand);
    float fine=.5+.5*cos(12.566*strand+phase+.85*sin(7.1*q.y+2.4*d));
    float colour=noise(vec2(12.*d+spin*1.5,q.y*1.9));
    float light=.451+.29*roundness+.12*over-.094*d+.232*fuzz+.108*fine+.182*(colour-.5);
    light+=.169*(dye-.5)+.104*(noise(vec2(strand*3.21,q.y*10.9))-.5);
    float sheen=pow(max(0.,roundness*.931-.263*d),8.)*(.049+pow(fuzz,6.)*.242);
    float body=1.-smoothstep(.87,1.015,rim+.098*(noise(q*19.)-.5));
    float fray=(1.-smoothstep(.021,.151,abs(fract(strand+.18)-.5)))*(1.-smoothstep(.93,1.16,rim));
    float coverage=max(body,fray*.82);
    vec3 col=horizontal?vec3(.856,.638,.371):vec3(.099,.383,.455);
    col=mix(col,col*vec3(1.16,1.12,1.08),hash(vec2(idx,8.)));
    col*=light+.106*(noise(vec2(strand*4.,q.y*2.))-.5);
    col+=vec3(1.,.97,.82)*sheen;
    // Fine, stray strands peel away from the main twist, then cross it again.
    float t=d*3.85+phase+.51*cos(q.y*3.28+2.11*d+idx)+.37*noise(q*3.7)+.052*noise(q*17.);
    float loose=(1.-smoothstep(.005,.036,abs(fract(t)-.5)))*noise(vec2(t*1.11,q.y));
    col=mix(col,vec3(.995,.956,.783),loose*.53);
    float z=.408+.163*over+.218*roundness+.020*fuzz;
    return vec4(col,coverage==0.?0.:z*coverage);
}
vec4 cloth(vec2 p){
    vec2 q=p+vec2(p.y,-p.x)*.024+vec2(noise(p*1.3),noise(p*1.3+4.2))*.027;
    vec4 warp=yarn(q,false),weft=yarn(q,true);
    vec4 top=warp.a>weft.a?warp:weft;
    vec4 low=warp.a>weft.a?weft:warp;
    float rem=max(abs(p.x),abs(p.y))-2.34;
    float fibre=noise(vec2(p.x*170.,p.y*64.));
    vec3 under=mix(vec3(.87,.812,.644),low.rgb*.62,smoothstep(.01,.23,low.a));
    vec3 c=mix(under,top.rgb,smoothstep(.013,.19,top.a));
    c*=.939+.098*fibre;
    float edge=1.-smoothstep(-.015,.012,rem+.062*(fibre-.5));
    return mix(vec4(.987,.971,.902,.5),vec4(c,top.a),edge);
}
`;

// Draw the physical slide once, in linear dimensions. Alpha holds the
// surface relief, so focusing on raised threads changes which edges resolve.
const printLayer=`
uniform sampler2D typeMask;
float line(float d,float r){return 1.-smoothstep(r-.002,r+.002,abs(d));}
float dots(vec2 p, float angle,float rad){
    float c=cos(angle),s=sin(angle);
    vec2 q=mat2(c,s,-s,c)*p/.029;
    float r=rad+.052*(hash(floor(q))-.5);
    return 1.-smoothstep(r-.058,r+.058,length(fract(q)-.5));
}
vec4 paper(vec2 p){
    float fine=.72*noise(p*362.)+.28*noise(p*877.);
    float pad=noise(p*4.2)*.046+noise(p*31.)*.034+fine*.068;
    float fibres=noise(p*vec2(8.,176.)+noise(p*17.)*.51)
                +noise(p.yx*vec2(11.,158.)+noise(p*9.)*.45);
    vec3 col=vec3(.935,.898,.775)+(pad-.055)+.080*(fibres-1.);
    // Individually oriented filaments scattered through the paper.
    for(int i=0;i<4;i++){
        vec2 q=p*(5.+float(i)*1.2)+float(i)*.371;
        vec2 cell=floor(q);float a=hash(cell+18.)*6.283;
        float c=cos(a),s=sin(a);
        vec2 t=mat2(c,s,-s,c)*(fract(q)-.5);
        float ink=line((t.y-.023*sin(t.x*8.+a))*.105,.0018)*(1.-smoothstep(.11,.43,abs(t.x)));
        col*=1.+ink*(hash(cell+.9)-.52)*.24;
    }
    vec2 offset=vec2(noise(p*122.),noise(p*78.+6.))-.5;
    vec2 t=p+offset*.010;
    float shape=texture(typeMask,(t+vec2(.092,0.))/vec2(1.60,.80)+.5).r;
    float cyan=texture(typeMask,(t+vec2(.099,-.004))/vec2(1.60,.80)+.5).r;
    vec2 g=abs(t)-vec2(1.512,1.138);
    float rule=max(line(g.y,.014)*step(g.x,0.),line(g.x,.006)*step(g.y,0.));
    vec2 h=abs(t)-vec2(1.68,1.30);
    rule=max(rule,max(line(h.y,.008)*step(abs(h.x),.073),line(h.x,.008)*step(abs(h.y),.073)));
    // Separate dots of coloured and dark ink emerge at high magnification.
    float k=dots(t,.77,.491),y=dots(t,-.10,.312),b=dots(t,.27,.440);
    float dropout=smoothstep(.115,.255,fine+pad);
    col*=mix(vec3(1),vec3(.12,.49,.67),cyan*(.27+.65*b));
    col*=mix(vec3(1),vec3(.114,.155,.216),shape*(.59+.37*k)*(.84+.16*dropout));
    col*=mix(vec3(1),vec3(.79,.184,.092),rule*(.56+.43*y));
    float edge=max(abs(p.x)-2.58,abs(p.y)-2.04);
    vec4 substrate=vec4(col,.5+.026*shape+.024*(fibres-1.));
    return mix(substrate,vec4(.987,.971,.902,.5),smoothstep(-.006,.006,edge+.021*(fine-.5)));
}
`;
const surface=common+weave+printLayer+`
void main(){
    vec2 p=(f-.5)*span+vec2(2.7,0.);
    pixel=p.x<2.7?paper(p):cloth(p-vec2(5.4,0.));
}`;

// A finite, inverted field. Defocus grows with pupil angle. Mip filtering
// integrates small features before taking samples across the blur disk.
const ocular=common+weave+printLayer+`
uniform sampler2D specimen;
uniform vec2 displacement;
uniform float field,focus,pupil,pixels,gate,lodLimit;
vec4 sampleSlide(vec2 pt,float lod){
    vec2 uv=(pt-vec2(2.7,0.))/span+.5;
    if(any(lessThan(uv,vec2(0)))||any(greaterThan(uv,vec2(1))))return vec4(.98,.965,.914,.5);
    return textureLod(specimen,uv,max(lod,0.));
}
void main(){
    vec2 d=2.*f-1.;
    float rr=dot(d,d);
    if(rr>1.){pixel=vec4(.023,.039,.041,1.);return;}
    // The real image inverts both transverse axes. Moving the slide to the
    // viewer's right leaves a fixed print feature farther to the left.
    vec2 p=-d*.5*field*(1.+.012*rr)-displacement;
    float lod=max(0.,log2(field*pixels/lodLimit));
    vec4 mainSample=sampleSlide(p,lod);
    // Both mounted samples sit just below the cover glass. Focus near the
    // raised blue thread at the centre, with the lower cross threads behind it.
    float z=focus+(p.x<2.7?(mainSample.a-.518)*.056:(mainSample.a-.769)*.063);
    float radius=abs(z)*pupil;
    float footprint=max(lod,log2(max(.0001,radius*pixels*.52)));
    vec3 c=sampleSlide(p,footprint).rgb;
    float norm=1.;
    if(radius*pixels>.45){
        for(int i=0;i<14;i++){
            float t=float(i)+.5;
            float a=2.39996323*t;
            vec2 q=p+radius*sqrt(t/14.)*vec2(cos(a),sin(a));
            vec4 s=sampleSlide(q,footprint);
            float w=.64+.36*(1.-t/14.);
            c+=s.rgb*w;norm+=w;
        }
    }
    c/=norm;
    if(field<.5&&radius<.008){
        vec4 sharp=p.x>2.7?cloth(p-vec2(5.4,0.)):paper(p);
        c=mix(c,sharp.rgb,.93*(1.-smoothstep(.0007,.008,radius)));
    }
    vec2 fringe=d*rr*field*.00114;
    c.r=mix(c.r,sampleSlide(p+fringe,footprint).r,.34*rr);
    c.b=mix(c.b,sampleSlide(p-fringe,footprint).b,.41*rr);
    c*=vec3(1.013,1.019,1.045)*(.994+.015*d.y-.057*rr-.107*rr*rr);
    c+=.009*(hash(gl_FragCoord.xy)-.5);
    c=mix(c,vec3(.032,.049,.047),smoothstep(.939,1.,rr));
    pixel=vec4(mix(vec3(.032,.049,.047),c,gate),1.);
}`;

// Original two-character type specimen. All strokes are vector paths;
// the slide looks identical on systems without a Chinese typeface.
function typeMask(){
    const a=document.createElement('canvas');a.width=1024;a.height=512;
    const g=a.getContext('2d');
    g.fillStyle='#000';g.fillRect(0,0,1024,512);
    g.scale(6.4,6.4);g.fillStyle='#fff';
    const shape=p=>g.fill(new Path2D(p),'evenodd');
    shape('M14 22 L58 22 L63 16 L71 23 L69 25 L15 25 Z M9 57 L62 57 L68 50 L77 58 L75 60 L10 60 Z');
    shape('M112 7 Q126 11 119 17 L116 17 Q115 11 112 7 M86 17 H138 L143 11 L151 18 L149 20 H87 Z');
    shape('M99 22 L105 25 H131 L134 22 L140 27 L137 29 V40 L132 42 V39 H105 V41 L99 42 Z M105 28 V36 H132 V28 Z');
    shape('M88 42 L94 45 H142 L145 42 L151 47 L148 49 V67 Q148 72 140 73 Q140 70 134 68 V67 H141 Q142 67 142 65 V48 H94 V71 L88 72 Z');
    shape('M104 50 L110 53 H127 L130 50 L136 55 L133 57 V66 L128 67 V64 H110 V67 L104 68 Z M110 56 V61 H128 V56 Z');
    const tex=new T.CanvasTexture(a);tex.generateMipmaps=true;return tex;
}
function material(code,uniforms){
    return new T.RawShaderMaterial({vertexShader:vert,fragmentShader:code,uniforms,glslVersion:T.GLSL3,
        depthTest:false,depthWrite:false,transparent:false,blending:T.NoBlending});
}
function pass(shader){
    const scene=new T.Scene(),quad=new T.Mesh(new T.PlaneGeometry(2,2),shader);
    quad.frustumCulled=false;scene.add(quad);
    return {scene,quad,dispose(){quad.geometry.dispose();shader.dispose();}};
}
class Optics{
    constructor(R,coarse){
        this.R=R;
        const r=R.r;
        const w=Math.min(R.deviceMax,coarse||R.grade===0?2048:3072);
        this.target=new T.WebGLRenderTarget(w,w>>1,{depthBuffer:false,stencilBuffer:false,
            generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,magFilter:T.LinearFilter});
        this.eye=new T.OrthographicCamera(-1,1,1,-1,0,1);
        const mask=typeMask(),p=pass(material(surface,{typeMask:{value:mask}}));
        const prev=r.getRenderTarget();r.setRenderTarget(this.target);r.render(p.scene,this.eye);
        r.setRenderTarget(prev);p.dispose();
        this.u={specimen:{value:this.target.texture},typeMask:{value:mask},displacement:{value:new T.Vector2()},
            field:{value:1.8},focus:{value:0},pupil:{value:.25},pixels:{value:w/12},gate:{value:1},lodLimit:{value:640}};
        this.lens=pass(material(ocular,this.u));this.viewport=new T.Vector4();
    }
    align(scope,width){
        const u=this.u;
        u.displacement.value.set(scope.shiftX,scope.shiftY);
        u.focus.value=scope.focusMM;u.field.value=scope.field;
        const a=aperture[scope.index];u.pupil.value=a/Math.sqrt(1-a*a);
        u.lodLimit.value=Math.max(1,width);u.gate.value=scope.gate;
    }
    draw(scope){
        const {R}=this,r=R.r,b=scope.circle;
        const w=R.canvas.width/innerWidth,h=R.canvas.height/innerHeight;
        const x=Math.round(w*b.left),y=Math.round(h*(innerHeight-b.bottom));
        const width=Math.round(w*b.width),height=Math.round(h*b.height);
        this.align(scope,width);
        const clear=r.autoClear;r.autoClear=false;r.getViewport(this.viewport);
        r.setViewport(x,y,width,height);
        r.render(this.lens.scene,this.eye);r.setViewport(this.viewport);
        r.autoClear=clear;
    }
    photograph(scope,side){
        // Render the optical field at export resolution even on a small screen.
        const r=this.R.r,prev=r.getRenderTarget();
        const target=new T.WebGLRenderTarget(side,side,{depthBuffer:false,stencilBuffer:false});
        const data=new Uint8Array(side*side*4);
        try{
            this.align(scope,side);
            r.setRenderTarget(target);r.render(this.lens.scene,this.eye);
            r.readRenderTargetPixels(target,0,0,side,side,data);
        }finally{r.setRenderTarget(prev);target.dispose();}
        const stride=4*side,line=new Uint8Array(stride);
        for(let y=0;y<side/2;y++){
            const a=stride*y,b=stride*(side-y-1);
            line.set(data.subarray(a,a+stride));data.copyWithin(a,b,b+stride);data.set(line,b);
        }
        return new ImageData(new Uint8ClampedArray(data.buffer),side,side);
    }
    dispose(){this.target.dispose();this.u.typeMask.value.dispose();this.lens.dispose();}
}

function panel(coarse){
    const node=document.createElement('div');
    node.className='scope-work';node.hidden=true;node.setAttribute('role','dialog');
    node.setAttribute('aria-label','显微观察');node.setAttribute('aria-modal','true');
    const photo='<svg aria-hidden="true"><use href="#ic-camera"/></svg>';
    node.innerHTML=`
      <section class="scope-instrument">
        <header><div><small>生物实验室</small><h2>显微观察</h2></div>
          <button data-scope="exit" title="结束观察 · E / Esc"><svg aria-hidden="true"><use href="#ic-close"/></svg>完成</button>
        </header>
        <div class="scope-stage" aria-label="操作显微镜" title="点物镜切换倍率，拖动玻片移动样本"></div>
        <div class="scope-slips" aria-label="选择样本">
          <button data-scope="paper"><span class="scope-paper">二高</span>印刷字</button>
          <button data-scope="cloth"><span class="scope-cloth"></span>织物纤维</button>
        </div>
      </section>
      <section class="scope-panel">
        <div class="scope-head"><div><small>模拟视野　·　目镜 10×</small><strong aria-live="polite"></strong></div>
          <button data-scope="photo" title="保存目镜视野 · K" aria-label="保存目镜视野">${photo}</button>
        </div>
        <div class="scope-fit"><div class="scope-lens" aria-label="拖动载玻片"></div></div>
        <div class="scope-caption" aria-live="polite">拖动载玻片，观察图像反向移动</div>
        <div class="scope-controls">
          <div class="scope-row"><span>物镜</span><div class="scope-objectives">
            <button data-scope="4" style="--stripe:#ec6370" title="红圈 · 1">4×</button>
            <button data-scope="10" style="--stripe:#f7c940" title="黄圈 · 2">10×</button>
            <button data-scope="40" style="--stripe:#60a6fa" title="蓝圈 · 3">40×</button>
          </div><button data-scope="reset" title="玻片居中，恢复初始焦面 · R">复位</button></div>
          <div class="scope-row scope-wheel"><label for="scope-focus">调焦</label>
            <button data-scope="minus" aria-label="向下调焦">−</button>
            <input type="range" id="scope-focus" min="-100" max="100" step="1" value="0" aria-label="调焦" />
            <button data-scope="plus" aria-label="向上调焦">+</button></div>
        </div>
        <p class="scope-keys">${coarse?'轻触物镜切换倍率，拖动滑块调焦':'方向键移动玻片　·　滚轮调焦　·　1 / 2 / 3 换镜'}</p>
      </section>`;
    document.getElementById('world').appendChild(node);
    return node;
}

const message='拖动载玻片，观察图像反向移动';
export class Scope{
    constructor(renderer,sim,{coarse=false}={}){
        this.R=renderer;this.sim=sim;this.coarse=coarse;this.active=false;this.ready=false;
        this.parts={};
        for(const a of sim.byType.scope||[]){
            this.parts[a.member]={obj:a.obj,pivot:new T.Vector3(...a.pivot),axis:new T.Vector3(...a.axis)};
        }
        const stand=sim.byType.scope?.find(a=>a.member==='stand');
        if(!stand)return;
        this.origin=stand.origin;this.rotation=new T.Quaternion().setFromAxisAngle(Z,stand.rz);
        this.center=this.local(0,-.027,.165);
        this.q=new T.Quaternion();this.delta=new T.Vector3();
        this.sample=0;this.index=1;this.focus=0;this.x=this.y=0;
        this.angle=this.shiftX=this.shiftY=this.focusMM=0;
        this.motion=0;this.gate=1;
    }
    local(x,y,z){return new T.Vector3(x,y,z).applyQuaternion(this.rotation).add(this.origin);}
    get field(){return 18/objectives[this.index];}
    aim(){
        const s=this.sim;
        if(!this.center||this.active||s.flying||s.seated||s.riding||s.holding||s.inspecting||!s.ground||s.charging)return false;
        if(s.selection&&s.selection.kind!=='seat')return false;
        if(s.eye.distanceToSquared(this.center)>2.20*2.20||s.eye.z<this.origin.z+.21)return false;
        if(s.eye.y<this.origin.y+.06)return false;
        const d=this.delta.copy(this.center).sub(s.eye),t=d.dot(s.forward);
        if(t<.13||d.lengthSq()-t*t>(.121+.037*t)**2)return false;
        return !s.world.castRay(new Rapier.Ray(s.eye,s.forward),Math.max(t-.115,.01),true,
                                undefined,0x0002ffff,s.col,s.body);
    }
    prompt(){return this.aim()?'使用显微镜':'';}
    build(){
        const el=this.el=panel(this.coarse),one=x=>el.querySelector(x);
        this.buttons=Object.fromEntries([...el.querySelectorAll('button')].map(b=>[b.dataset.scope,b]));
        this.fit=one('.scope-fit');this.lens=one('.scope-lens');this.stage=one('.scope-stage');
        this.caption=one('.scope-caption');this.magnification=one('.scope-head strong');
        this.slider=one('input');
        this.slider.oninput=()=>this.adjust(+this.slider.value/100);
        el.oncontextmenu=e=>e.preventDefault();
        el.onclick=e=>{
            const b=e.target.closest('button');if(!b)return;
            e.preventDefault();e.stopPropagation();this.action(b.dataset.scope);
        };
        el.onwheel=e=>{
            e.preventDefault();
            if(e.deltaY)this.adjust(this.focus-clamp(e.deltaY*.0012,-.09,.09)*(this.index===2?.14:1));
        };
        for(const target of [this.lens,this.stage]){
            target.onpointerdown=e=>{
                if(this.pointer||e.button!==0)return;
                target.setPointerCapture(e.pointerId);
                e.preventDefault();
                this.pointer={id:e.pointerId,a:e.clientX,b:e.clientY,x:this.x,y:this.y,moved:false};
            };
            target.onpointermove=e=>{
                const p=this.pointer;if(!p||p.id!==e.pointerId)return;
                const dx=e.clientX-p.a,dy=e.clientY-p.b;
                if(Math.abs(dx)+Math.abs(dy)<2&&!p.moved)return;
                p.moved=true;
                const factor=this.field/this.circle.width;
                this.move(p.x+dx*factor,p.y-dy*factor);
            };
            target.onpointerup=e=>{
                if(!this.pointer||e.pointerId!==this.pointer.id)return;
                if(!this.pointer.moved&&target===this.stage){
                    const r=this.R.camera,pt=this.local(0,-.017,.165).project(r);
                    if(Math.hypot(e.clientX-(pt.x+1)*innerWidth*.5,e.clientY-(1-pt.y)*innerHeight*.5)<
                         Math.max(31,this.stage.clientHeight*.14))this.choose((this.index+1)%3);
                }
                this.pointer=null;
            };
            target.onpointercancel=target.onlostpointercapture=e=>{if(e.pointerId===this.pointer?.id)this.pointer=null;};
        }
    }
    enter(){
        if(!this.aim())return false;
        if(!this.el)this.build();
        this.optics=new Optics(this.R,this.coarse);
        const C=this.R.camera;
        this.active=true;this.spawn=this.sim.spawn;this.age=0;this.ready=false;
        this.from={pos:C.position.clone(),q:C.quaternion.clone(),fov:this.R.fov};
        this.duration=matchMedia('(prefers-reduced-motion: reduce)').matches?0:.42;
        this.restoreLock=document.pointerLockElement===this.R.canvas;
        if(this.restoreLock)document.exitPointerLock();
        this.sim.quietInput();this.sim.velocity.setScalar(0);
        this.el.hidden=false;document.documentElement.classList.add('scope-active');
        this.events=new AbortController();
        const opt={capture:true,signal:this.events.signal};
        window.addEventListener('keydown',e=>this.key(e),opt);
        window.addEventListener('resize',()=>{this.pointer=null;this.layout();},opt);
        window.addEventListener('blur',()=>{this.pointer=null;},opt);
        this.layout();this.sync();this.note(message,0);
        this.buttons.exit.focus({preventScroll:true});
        this.update(0);return true;
    }
    exit(restore=true){
        if(!this.active)return;
        this.events.abort();this.pointer=null;this.active=this.ready=false;
        this.el.hidden=true;document.documentElement.classList.remove('scope-active');
        this.optics.dispose();this.optics=null;
        this.motion=0;this.angle=(this.index-1)*HALF;
        this.shiftX=this.x-this.sample*SPACING;this.shiftY=this.y;this.focusMM=this.focus*.29;this.gate=1;
        this.animate();this.R.camera.clearViewOffset();
        this.sim.quietInput();this.sim.cameraFov=this.sim.nativeFov;
        this.R.setFov(this.sim.nativeFov);this.sim.updateCamera(0,true);
        this.R.camera.updateMatrixWorld(true);
        if(restore){
            this.R.canvas.focus({preventScroll:true});
            if(this.restoreLock&&this.R.canvas.requestPointerLock){
                try{this.R.canvas.requestPointerLock()?.catch(()=>{});}catch{}
            }
        }
    }
    layout(){
        const m=this.fit.getBoundingClientRect(),size=Math.floor(Math.min(m.width,m.height));
        this.lens.style.width=this.lens.style.height=size+'px';
        this.circle=this.lens.getBoundingClientRect();
        const b=this.stage.getBoundingClientRect(),W=innerWidth,H=innerHeight;
        this.offX=W*.5-b.x-b.width*.5;
        this.offY=H*.5-b.y-b.height*.5;
        this.goal=this.local(.273,-.416,.279);
        const target=this.local(0,-.012,.158);
        this.gaze=new T.Quaternion().setFromRotationMatrix(new T.Matrix4().lookAt(this.goal,target,Z));
        const tan=Math.max(.212*H/b.height,.165*H/b.width)/target.distanceTo(this.goal);
        this.fov=2*Math.atan(tan*Math.max(1.21,W/H))*180/Math.PI;
    }
    action(key){
        if(key==='exit'){this.exit();return;}
        if(key==='photo'){this.photo();return;}
        if(key==='reset'){this.adjust(0);this.move(0,0);this.note('玻片已居中，调焦轮回到中位');return;}
        if(key==='minus'||key==='plus'){this.adjust(this.focus+(key==='plus'?1:-1)*(this.index===2?.01:.04));return;}
        if(key==='paper'||key==='cloth'){
            const id=+(key==='cloth');
            if(id===this.sample)return;
            this.sample=id;this.move(0,0);this.sim.play('switch',this.center,.14);this.sync();
            this.note(id?'微调焦距，观察交错的经线和纬线':'试着在玻片上找出倒转的“二高”');
            return;
        }
        this.choose(objectives.indexOf(+key));
    }
    move(x,y){
        this.x=clamp(x,-2.01,2.01);this.y=clamp(y,-1.86,1.86);
        if(this.x!==x||this.y!==y)this.note('玻片已到边缘，可用“复位”回到中央');
    }
    adjust(f){
        this.focus=clamp(f,-1,1);this.slider.value=Math.round(this.focus*100);
    }
    choose(index){
        if(index<0||this.index===index)return;
        this.index=index;this.motion=1;this.pointer=null;
        this.sync();this.note(index===2?'高倍镜视野较小，可微调焦距':'转动转换器，观察视野大小的变化');
    }
    sync(){
        for(const [i,x] of objectives.entries())this.buttons[x].setAttribute('aria-pressed',String(this.index===i));
        this.buttons.paper.setAttribute('aria-pressed',String(this.sample===0));
        this.buttons.cloth.setAttribute('aria-pressed',String(this.sample===1));
        this.slider.value=Math.round(100*this.focus);
        this.magnification.textContent='总倍率 '+(10*objectives[this.index])+'×';
    }
    note(str,time=2250){
        this.caption.textContent=str;this.until=time?performance.now()+time:0;
    }
    key(e){
        if(e.altKey||e.ctrlKey||e.metaKey)return;
        e.stopImmediatePropagation();e.preventDefault();
        const k=e.code;
        if(k==='Tab'){
            const fields=[...this.el.querySelectorAll('button,input')],i=fields.indexOf(document.activeElement);
            fields[(i+(e.shiftKey?-1:1)+fields.length)%fields.length].focus({preventScroll:true});return;
        }
        if(k==='Space'||k==='Enter'){
            if(!e.repeat&&document.activeElement?.tagName==='BUTTON')document.activeElement.click();
            return;
        }
        if(k==='ArrowLeft'||k==='ArrowRight'||k==='ArrowUp'||k==='ArrowDown'){
            if(document.activeElement===this.slider){this.adjust(this.focus+(['ArrowRight','ArrowUp'].includes(k)?.02:-.02));return;}
            const step=this.field*.036;
            this.move(this.x+step*((k==='ArrowRight')-(k==='ArrowLeft')),
                      this.y+step*((k==='ArrowUp')-(k==='ArrowDown')));return;
        }
        if(k==='Minus'||k==='Equal'){this.adjust(this.focus+(k==='Equal'?1:-1)*(this.index===2?.01:.03));return;}
        if(e.repeat)return;
        if(k==='Escape'||k==='KeyE'){this.exit();return;}
        if(/^Digit[123]$/.test(k)){this.choose(+k.slice(-1)-1);return;}
        if(k==='KeyK')this.photo();
        if(k==='KeyR')this.action('reset');
        if(k==='KeyQ')this.action(this.sample?'paper':'cloth');
    }
    pose(name,angle,dx=0,dy=0,dz=0){
        const {obj,pivot,axis}=this.parts[name];
        const q=this.q.setFromAxisAngle(axis,angle);
        obj.quaternion.copy(this.rotation).multiply(q);
        obj.position.copy(pivot).applyQuaternion(q).negate().add(pivot)
            .add(this.delta.set(dx*.001,dy*.001,dz*.001)).applyQuaternion(this.rotation).add(this.origin);
    }
    animate(){
        this.pose('turret',this.angle);
        this.pose('coarse',this.focusMM*1.66);
        this.pose('fine',this.focusMM*9.31);
        this.pose('stage',0,0,0,this.focusMM);
        this.pose('slide',0,this.shiftX,this.shiftY,this.focusMM);
        this.R.moved=true;
    }
    update(dt){
        if(!this.active)return;
        if(this.spawn!==this.sim.spawn){this.exit(false);return;}
        if(this.until&&performance.now()>this.until)this.note(message,0);
        this.age+=dt;
        this.ready=this.age>=this.duration;
        const t=this.ready?1:smoothstep(this.age,0,this.duration);
        const C=this.R.camera;
        C.position.lerpVectors(this.from.pos,this.goal,t);
        C.quaternion.slerpQuaternions(this.from.q,this.gaze,t);
        this.R.setFov(lerp(this.from.fov,this.fov,t));
        C.setViewOffset(innerWidth,innerHeight,t*this.offX,t*this.offY,innerWidth,innerHeight);
        C.updateMatrixWorld(true);
        const target=(this.index-1)*HALF,old=this.angle,oldX=this.shiftX,oldY=this.shiftY,oldZ=this.focusMM;
        this.angle+=clamp(target-old,-dt*5.52,dt*5.52);
        const d=Math.abs(target-this.angle);
        if(this.motion&&d<.00001){
            this.motion=0;this.sim.play('switch',this.center,.39);
        }
        this.gate=1-smoothstep(d,0,.315);
        const snap=(a,b,k)=>Math.abs(a-b)<.0008?b:damp(a,b,k,dt);
        this.shiftX=snap(oldX,this.x-this.sample*SPACING,Math.abs(oldX-this.x+this.sample*SPACING)>2?10:30);
        this.shiftY=snap(oldY,this.y,30);
        this.focusMM=snap(oldZ,this.focus*.29-.46*(1-this.gate),25);
        if(this.angle!==old||oldX!==this.shiftX||oldY!==this.shiftY||oldZ!==this.focusMM)this.animate();
    }
    draw(){if(this.active)this.optics.draw(this);}
    photo(){
        if(!this.active||this.gate<.9)return;
        const c=document.createElement('canvas');
        const side=Math.min(this.R.deviceMax,1280),footer=Math.round(side*.088);
        c.width=side;c.height=side+footer;
        const g=c.getContext('2d');g.fillStyle='#0d2020';g.fillRect(0,0,c.width,c.height);
        g.putImageData(this.optics.photograph(this,side),0,0);
        const title=this.sample?'织物纤维':'印刷字「二高」';
        g.textAlign='center';g.font=Math.round(side*.03)+'px sans-serif';g.fillStyle='#efe5cb';
        g.fillText('模拟观察　·　'+title+'　·　'+(10*objectives[this.index])+'×',side*.5,side+footer*.6);
        c.toBlob(file=>{
            if(!file)return;
            const a=document.createElement('a');a.href=URL.createObjectURL(file);
            a.download='洛阳二高 · 模拟观察 · '+title+'.png';a.click();
            setTimeout(()=>URL.revokeObjectURL(a.href),20000);
        },'image/png');
        this.note('已保存模拟目镜图像');
    }
}
