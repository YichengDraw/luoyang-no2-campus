// Thin-lens camera. Every sample rasterizes the original 3D scene from a
// point on the entrance pupil. The asymmetric frustum keeps the focus plane
// registered. No mask segmentation or depth-dependent image blur is used.
import * as T from 'three';
import {quadVert} from './shaders.js';
const {PI,min,max,sqrt,sin,cos,round,atan}=Math;
const shared='varying vec2 coord;uniform sampler2D image;\n';
const mixPixel=shared+`
uniform float weight;
void main(){
    vec3 c=texture2D(image,coord).rgb;
    gl_FragColor=vec4(pow(max(vec3(0.),c),vec3(2.2)),weight);
}`;
const output=shared+`
void main(){
    vec3 c=texture2D(image,coord).rgb;
    gl_FragColor=vec4(pow(max(vec3(0.),c),vec3(1./2.2)),1.);
}`;
const measure=shared+`
uniform vec2 focusAt,nearFar;
void main(){
    // Reverse the normalized perspective depth projection to axial metres.
    float q=texture2D(image,focusAt).r;
    float z=nearFar.x/(1.-q*(1.-nearFar.x/nearFar.y));
    float comb=floor(min(z,4000.)*2048.+.5);
    vec3 bytes=mod(floor(comb/vec3(65536.,256.,1.)),256.);
    gl_FragColor=vec4(bytes/255.,1.);
}`;
function material(shader,uniforms,opts){
    return new T.ShaderMaterial({uniforms,vertexShader:quadVert,fragmentShader:shader,depthTest:false,depthWrite:false,...opts});
}
const target=(w=1,h=1,type=T.UnsignedByteType)=>new T.WebGLRenderTarget(w,h,{depthBuffer:false,stencilBuffer:false,type});
function radical(n,b){
    let j=1,u=0;
    while(n){j/=b;u+=j*(n%b);n=Math.floor(n/b);}
    return u;
}
export function sensor(aspect){
    return [36*min(1,aspect),36/max(1,aspect)];
}
export function resolution(long,aspect){
    return aspect>=1?[long,round(long/aspect)]:[round(long*aspect),long];
}
export class Aperture{
    constructor(R){
        this.R=R;
        const {camera:C,r}=R;
        this.old={pos:C.position.clone(),rotation:C.quaternion.clone(),fov:R.fov,
            ev:R.sea,samples:R.main.samples};
        this.forward=C.quaternion.clone();
        this.right=new T.Vector3();this.up=new T.Vector3();
        this.matrix=new T.Matrix4();
        this.quad=new T.Scene();
        this.u={image:{value:null},weight:{value:1},focusAt:{value:new T.Vector2(.5,.5)},nearFar:{value:new T.Vector2(C.near,C.far)}};
        this.add=material(mixPixel,this.u,{transparent:true,blending:T.CustomBlending,
            blendEquation:T.AddEquation,blendSrc:T.SrcAlphaFactor,blendDst:T.OneMinusSrcAlphaFactor});
        this.finish=material(output,this.u);
        this.depth=material(measure,this.u);
        this.plane=new T.Mesh(new T.PlaneGeometry(2,2),this.finish);
        this.plane.frustumCulled=false;this.quad.add(this.plane);
        this.output=target();this.distance=target();
        const gl=r.getContext();
        this.precise=!!(gl.getExtension('EXT_color_buffer_float')||gl.getExtension('EXT_color_buffer_half_float'));
        this.stack=target(1,1,this.precise?T.HalfFloatType:T.UnsignedByteType);
        this.px=new Uint8Array(4);
        
        R.captureOpen=true;
    }
    // Screen resolution and photo resolution are independent. High-resolution
    // passes accumulate shifted pixel samples instead of allocating 4x MSAA.
    setup(settings,longEdge,isExport){
        const R=this.R,{r,camera:C,main,post}=R;
        const {mm,aspect,ev}=settings;
        const [w,h]=resolution(min(longEdge,R.deviceMax),aspect);
        const samples=isExport?0:min(2,this.old.samples);
        if(main.samples!==samples){main.dispose();main.samples=samples;}
        if(R.canvas.width!==w||R.canvas.height!==h)r.setSize(w,h,false);
        main.setSize(w,h);post.res.value.set(w,h);
        this.output.setSize(w,h);this.stack.setSize(w,h);
        const mirrorSize=min(1,1900/max(w,h))*[.37,.52,.66,.79][R.grade];
        R.reflectedImage.setSize(round(w*mirrorSize),round(h*mirrorSize));R.reflected=false;
        C.position.copy(this.old.pos);C.quaternion.copy(this.forward);
        C.aspect=aspect;C.fov=atan(sensor(aspect)[1]/(2*mm))*360/PI;C.updateProjectionMatrix();
        post.scale.value=2/(C.projectionMatrix.elements[5]*h);
        this.matrix.copy(C.projectionMatrix);
        this.right.set(1,0,0).applyQuaternion(this.forward);
        this.up.set(0,1,0).applyQuaternion(this.forward);
        R.captureExposure=Math.pow(2,ev);
        R.display(0,true);
        
        return [w,h];
    }
    pass(mat,tex,dest,clear=true){
        const {r,quadCamera}=this.R;
        this.u.image.value=tex;this.plane.material=mat;
        const prev=r.autoClear;r.autoClear=clear;
        r.setRenderTarget(dest);r.render(this.quad,quadCamera);
        r.autoClear=prev;
    }
    meter(x,y){
        const R=this.R,u=this.u,px=this.px;
        u.focusAt.value.set(x,1-y);
        this.pass(this.depth,R.main.depthTexture,this.distance);
        R.r.readRenderTargetPixels(this.distance,0,0,1,1,px);
        R.r.setRenderTarget(null);
        return ((px[0]*256+px[1])*256+px[2])/2048;
    }
    sample(s,n,N){
        const R=this.R,{camera:C,main,lens}=R;
        const base=this.matrix.elements,pm=C.projectionMatrix.elements;
        const pupil=s.mm*.0005/s.stop;
        const distance=max(s.focus,s.mm*.001+.011);
        const angle=(n+.5)*2.39996322973;
        const radius=sqrt((n+.5)/N)*pupil;
        const dx=cos(angle)*radius,dy=sin(angle)*radius;
        C.position.copy(this.old.pos).addScaledVector(this.right,dx).addScaledVector(this.up,dy);
        pm[8]=base[8]-base[0]*dx/distance+(2*radical(n+1,2)-1)/main.width;
        pm[9]=base[9]-base[5]*dy/distance+(2*radical(n+1,3)-1)/main.height;
        C.projectionMatrixInverse.copy(C.projectionMatrix).invert();
        C.updateMatrixWorld();
        lens.render(true,this.output,n);
        this.u.weight.value=1/(n+1);
        this.pass(this.add,this.output.texture,this.stack,false);

        this.center();
    }
    center(){
        const C=this.R.camera;
        C.position.copy(this.old.pos);C.projectionMatrix.copy(this.matrix);
        C.projectionMatrixInverse.copy(C.projectionMatrix).invert();
        C.updateMatrixWorld();
    }
    present(){
        this.pass(this.finish,this.stack.texture,null);
    }
    close(){
        const {R,old}=this;
        R.captureExposure=1;R.captureOpen=false;
        this.u.image.value=null;R.r.setRenderTarget(null);
        for(const t of [this.output,this.stack,this.distance,this.add,this.finish,this.depth,this.plane.geometry])t.dispose();
        if(R.main.samples!==old.samples){R.main.dispose();R.main.samples=old.samples;}
        R.camera.position.copy(old.pos);R.camera.quaternion.copy(old.rotation);R.sea=old.ev;R.fov=old.fov;
        R.resize();R.lens.reset();R.display(0,true);
    }
}
