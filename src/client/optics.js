// The game renders to a display-referred RGBA buffer, including glass, mirrors,
// rain and signage. Preserve that convention, and keep the low preset single-pass.
import * as T from 'three';
import {quadVert} from './shaders.js';
import {WindowRain} from './window_rain.js';
import {volume,addAir,traceAir} from './shaft.js';
const shared=/*glsl*/`
precision highp float;
varying vec2 coord;
uniform sampler2D frame,distances;
uniform vec2 res;
uniform float clipN,clipF,scale,quality,blink;
uniform vec2 offset;
float linearZ(vec2 uv){
    float raw=texture2D(distances,uv).r;
    return clipN/(1.-raw+raw*(clipN/clipF));
}
float lensLuma(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
`;
const shadow=shared+volume+/*glsl*/`
uniform float phase;
// Select the side of each difference least likely to straddle a depth edge.
vec3 tangentAt(vec2 q,vec3 axis,vec2 direction,float z,vec3 ray){
    float left=linearZ(q-direction),right=linearZ(q+direction);
    return abs(left-z)<abs(right-z)?axis*left+(z-left)*ray:axis*right+(right-z)*ray;
}
void main(){
    vec2 q=coord;
    float z=linearZ(q);
    float dither=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+phase*.159155);
    float volumeSample=sunlightAlongRay(q,z,dither);
    if(z>102.){gl_FragColor=vec4(0.,volumeSample,0.,1.);return;}
    vec2 invRes=1./res;
    vec3 ray=vec3(((q-.5)*res+offset)*scale,-1.);
    vec3 X=tangentAt(q,vec3(scale,0.,0.),vec2(invRes.x,0.),z,ray);
    vec3 Y=tangentAt(q,vec3(0.,scale,0.),vec2(0.,invRes.y),z,ray);
    vec3 normal=normalize(cross(X,Y));
    if(dot(normal,ray)>0.)normal=-normal;
    float px=scale*z;
    float radius=clamp(.26+z*.046,.30,1.58);
    float span=clamp(radius/px,3.,quality>1.5?122.:70.);
    float noise=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
    float rot=noise*6.2831853+phase;
    vec2 dir=vec2(cos(rot),sin(rot));
    float contribution=0.;
    float count=quality>2.5?28.:quality>1.5?20.:12.;
    for(int i=0;i<28;i++){
        if(float(i)>=count)break;
        float t=(float(i)+.3+.55*fract(noise*7.31))/count;
        vec2 delta=round(dir*(1.36+span*t*t));
        vec2 tap=q+delta*invRes;
        float tz=linearZ(tap);
        vec3 l=ray*(tz-z)+vec3(delta*scale*tz,0.);
        float l2=dot(l,l);
        float cosA=(dot(l,normal)-max(.00046,.062*px))*inversesqrt(max(.00000001,l2));
        float range=clamp(1.-l2/(radius*radius),0.,1.);
        if(all(greaterThan(tap,vec2(0.)))&&all(lessThan(tap,vec2(1.))))
            contribution+=max(0.,cosA-.045)*range*range;
        dir=mat2(-.73736888,.67549029,-.67549029,-.73736888)*dir;
    }
    float response=contribution/count*(1.-smoothstep(36.,102.,z));
    gl_FragColor=vec4(min(1.,3.6*response),volumeSample,0.,1.);
}`;
const resolve=shared+/*glsl*/`
uniform sampler2D horizon,previous,wetWindow;
uniform float showWindow;
uniform vec3 sunColor;
uniform float shaftGain,insideEV;
uniform mat4 reproject;
uniform float historyWeight;
vec3 temporal(vec3 c,vec2 q,vec3 atten,float z){
    if(historyWeight<.01)return c;
    vec4 oldClip=reproject*vec4(2.*q-1.,texture2D(distances,q).r*2.-1.,1.);
    vec2 old=oldClip.xy/oldClip.w*.5+.5;
    if(oldClip.w<=.0||min(min(old.x,old.y),min(1.-old.x,1.-old.y))<.001)return c;
    vec4 h=texture2D(previous,old);
    float motion=length((old-q)*res);
    float oldDepth=log2(1.+z*oldClip.w)*.082;
    float gap=abs(oldDepth-h.a);
    // Disocclusions, swinging doors and airborne balls can move independently
    // of the camera. Use the surrounding colours and depth to reject old light.
    float still=1.-smoothstep(.02,.55,motion);
    float keep=1.-smoothstep(.003,.017+.046*still,gap);
    vec2 ip=1./res;
    vec3 lo=c,hi=c;
    vec3 a=texture2D(frame,q+vec2(ip.x,0.)).rgb*atten;
    vec3 b=texture2D(frame,q-vec2(ip.x,0.)).rgb*atten;
    vec3 d=texture2D(frame,q+vec2(0.,ip.y)).rgb*atten;
    vec3 e=texture2D(frame,q-vec2(0.,ip.y)).rgb*atten;
    lo=min(lo,min(min(a,b),min(d,e)));hi=max(hi,max(max(a,b),max(d,e)));
    vec3 span=hi-lo;
    vec3 low=lo-.033,high=hi+.033;
    vec3 orig=h.rgb;
    h.rgb=clamp(h.rgb,low,high);
    float change=length(orig-h.rgb);
    float contrast=clamp(lensLuma(span)*3.,0.,1.);
    float moving=(1.-still)*(.24-.12*contrast);
    float weight=(historyWeight-moving)*keep*(1.-smoothstep(.065,.29,change));
    return mix(c,h.rgb,clamp(weight,0.,.895));
}
vec2 filterOcclusion(float z){
    vec2 s=vec2(0.);
    float w=0.;
    float distTol=max(.009,z*scale*3.7);
    for(int y=-1;y<=1;y++){
        for(int x=-1;x<=1;x++){
            vec2 delta=vec2(float(x),float(y));
            vec2 tap=coord+delta*1.42/res;
            float f=abs(linearZ(tap)-z)/distTol;
            float k=1./((1.+f*f)*(1.+dot(delta,delta)*.65));
            s+=texture2D(horizon,tap).rg*k;w+=k;
        }
    }
    return s/max(.001,w);
}
void main(){
    vec2 q=coord,ip=1./res;
    vec3 c=texture2D(frame,q).rgb;
    float z=linearZ(q);
    vec3 atten=vec3(1.);
    if(quality>.5&&(z<102.||shaftGain>.002)){
        vec2 light=filterOcclusion(z);
        atten=exp2(-light.x*vec3(1.03,1.085,1.13)*(1.-smoothstep(.73,1.,lensLuma(c))*.76));
        if(light.y>0.){
            vec3 source=(.016+.069*insideEV)*light.y*sunColor;
            c=sqrt(c*c+source*(1.-c*c));
        }
    }
    vec2 pos=q-.5;
    c=temporal(c*atten,q,atten,z);
    // Compose post-temporal. Screen-space motion behind wet glass differs
    // from the surface velocities, especially for a sliding sash.
    if(showWindow>.5){
        vec4 drops=texture2D(wetWindow,q);
        c=c*(1.-drops.a)+drops.rgb;
    }
    gl_FragColor=vec4(c,log2(1.+z)*.082);
}
`;
const soft=shared+/*glsl*/`
uniform sampler2D previous;
void main(){
    vec2 i=1.26/res;
    vec3 v=texture2D(previous,coord+i).rgb+texture2D(previous,coord-i).rgb
          +texture2D(previous,coord+vec2(i.x,-i.y)).rgb+texture2D(previous,coord+vec2(-i.x,i.y)).rgb;
    v*=.25;
    gl_FragColor=vec4(v*smoothstep(.732,.997,lensLuma(v)),1.);
}`;
const finish=shared+/*glsl*/`
uniform sampler2D previous,halo;
uniform float lampFactor;
void main(){
    vec2 ip=1./res,q=coord;
    vec3 c=texture2D(previous,q).rgb;
    vec3 a=texture2D(previous,q+vec2(ip.x,0.)).rgb,b=texture2D(previous,q-vec2(ip.x,0.)).rgb;
    vec3 d=texture2D(previous,q+vec2(0.,ip.y)).rgb,e=texture2D(previous,q-vec2(0.,ip.y)).rgb;
    vec3 mn=min(min(a,b),min(d,e)),mx=max(max(a,b),max(d,e));
    vec3 lap=c-.25*(a+b+d+e);
    float contrast=lensLuma(mx-mn);
    float sharp=(quality>1.5?.357:.183)*(1.-.7*smoothstep(.14,.77,contrast));
    c+=clamp(lap*sharp,-.037,.037);
    vec3 bloom=textureLod(halo,q,.82).rgb*.56+textureLod(halo,q,2.46).rgb*.32+textureLod(halo,q,4.12).rgb*.12;
    c+=bloom*(.137+.22*lampFactor)*(1.-c*.914);
    c*=1.-.132*dot(q-.5,q-.5);
    gl_FragColor=vec4(mix(c,vec3(.012,.023,.032),blink),1.);
}`;
// Centred eight-sample sequence. Halve amplitudes for the MSAA target.
const taps=[[1,3],[-1,-3],[5,-5],[-5,5],[7,1],[-7,-1],[3,-7],[-3,7]];
function shader(fragmentShader,uniforms){
    return new T.ShaderMaterial({vertexShader:quadVert,fragmentShader,uniforms,depthTest:false,depthWrite:false});
}
const target=()=>new T.WebGLRenderTarget(1,1,{depthBuffer:false,stencilBuffer:false});
export class Lens{
    constructor(engine){
        this.engine=engine;
        this.ao=target();this.ao.texture.format=T.RGFormat;
        const u=this.u=engine.post;
        addAir(engine,u);
        u.horizon={value:this.ao.texture};u.phase={value:0};u.offset={value:new T.Vector2()};
        this.windowRain=new WindowRain(engine);
        u.wetWindow={value:this.windowRain.target.texture};u.showWindow={value:0};
        this.compute=shader(shadow,u);
        this.halo=target();
        this.halo.texture.generateMipmaps=true;this.halo.texture.minFilter=T.LinearMipmapLinearFilter;
        this.buffers=[target(),target()];
        this.lastVP=new T.Matrix4();this.history=0;this.current=0;
        u.previous={value:null};u.historyWeight={value:0};u.reproject={value:new T.Matrix4()};
        u.lampFactor=engine.u.lampFactor;u.halo={value:this.halo.texture};
        this.resolve=shader(resolve,u);this.glow=shader(soft,u);this.finish=shader(finish,u);
        this.pass=engine.screen.children[0];this.simple=this.pass.material;
    }
    reset(){
        this.history=0;
        if(this.engine.grade===0){
            for(let target of [this.halo,this.ao,...this.buffers])target.setSize(1,1);
        }
    }
    render(cut,output=null,sample=0){
        const {r,grade,scene,camera,screen,quadCamera,main,mode}=this.engine;
        const {width:w,height:h}=main,u=this.u,mat=camera.projectionMatrix.elements;
        const ox=mat[8],oy=mat[9],hi=grade>1;
        if(cut||this.buffers[0].width!==w||this.buffers[0].height!==h)this.reset();
        const n=this.history;
        if(grade){
            this.ao.setSize(w,h);
            this.halo.setSize(Math.max(4,Math.floor(w/4)),Math.max(4,Math.floor(h/4)));
            for(let t of this.buffers)t.setSize(w,h);
            camera.updateMatrixWorld();
            u.reproject.value.copy(this.lastVP).multiply(camera.matrixWorld).multiply(camera.projectionMatrixInverse);
            this.lastVP.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);
            u.historyWeight.value=!hi||!n?0:Math.min(n/(n+1),mode==='rain'?.58:.846);
            if(hi&&n){
                const [x,y]=taps[(n-1)%8];
                mat[8]+=x*.103/w;mat[9]+=y*.103/h;
            }
            u.offset.value.set((mat[8]-ox)*w*.5,(mat[9]-oy)*h*.5);
            u.phase.value=output?sample*2.39996323:hi?(n%8)*2.39996323:0;
            traceAir(this.engine,u,w,h);
        }
        if(!this.engine.basin?.render()){r.setRenderTarget(main);r.render(scene,camera);}
        u.showWindow.value=grade&&this.windowRain.draw()?1:0;
        mat[8]=ox;mat[9]=oy;
        if(grade){
            const prev=this.buffers[this.current];
            this.current^=1;
            const next=this.buffers[this.current];
            this.pass.material=this.compute;
            r.setRenderTarget(this.ao);r.render(screen,quadCamera);
            u.previous.value=prev.texture;this.pass.material=this.resolve;
            r.setRenderTarget(next);r.render(screen,quadCamera);
            u.previous.value=next.texture;this.pass.material=this.glow;
            r.setRenderTarget(this.halo);r.render(screen,quadCamera);
            this.history++;
        }
        this.pass.material=grade?this.finish:this.simple;
        r.setRenderTarget(output);r.render(screen,quadCamera);
    }
}
