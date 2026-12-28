// Single scattering along the first metres of the camera ray. The longer
// atmosphere is integrated separately by the terrain/surface shader.
import * as T from 'three';
export const volume=/*glsl*/`
uniform mat4 viewSun,viewBlocker;
uniform highp sampler2DShadow nearDepth,objectDepth;
uniform vec2 principal;
uniform vec3 raySun;
uniform float shaftGain,insideEV;
float sunlightAlongRay(vec2 uv,float z,float jitter) {
    if(quality<1.5 || shaftGain<.002) return 0.;
    vec3 beam=vec3(((uv-.5)*res+principal)*scale,-1.);
    float r=length(beam);
    float reach=min(16.,z*r);
    beam/=r;
    // Henyey-Greenstein lobe. The relative phase function is normalised
    // here to unit mean over all directions and has no singularity at mu=1.
    float mu=dot(beam,raySun),g=.565;
    float s=1.+g*g-2.*g*mu;
    float phaseFn=(1.-g*g)*inversesqrt(s*s*s);
    float forward=min(3.2,.23+.75*phaseFn);
    vec3 a=viewSun[3].xyz*.5+.5,da=(mat3(viewSun)*beam)*.5;
    vec3 b=viewBlocker[3].xyz*.5+.5,db=(mat3(viewBlocker)*beam)*.5;
    int samples=quality>2.5?26:14;
    float dt=reach/float(samples),watts=0.;
    float first=.5+(jitter-.5)*.97;
    for(int j=0;j<26;j++){
        if(j>=samples)break;
        float t=(float(j)+first)*dt;
        vec3 u=a+da*t,v=b+db*t;
        float lit=texture(nearDepth,u);
        if(t<11. && lit>.002)lit*=texture(objectDepth,v);
        // Fade the local medium into the homogeneous distance model.
        float part=(1.-smoothstep(11.,16.,t))*(1.-t*.0034);
        watts+=part*lit;
    }
    return min(1.,watts*dt*forward*(.025+.028*insideEV)*shaftGain);
}
`;
export function addAir(engine,u){
    for(const key of ['insideEV','sunColor','nearDepth','objectDepth'])u[key]=engine.u[key];
    u.viewSun={value:new T.Matrix4()};
    u.viewBlocker={value:new T.Matrix4()};
    u.principal={value:new T.Vector2()};
    u.raySun={value:new T.Vector3()};
    u.shaftGain={value:0};
}
export function traceAir(engine,u,w,h){
    const C=engine.camera,p=C.projectionMatrix.elements,m=engine.u;
    const power=m.sunColor.value.y;
    const limit=1-T.MathUtils.smoothstep(C.position.z,24,32);
    u.shaftGain.value=engine.grade>1 ? limit*T.MathUtils.smoothstep(power,.12,.91)*
        (.67+.53*m.sunLow.value+.34*m.wet.value) : 0;
    if(u.shaftGain.value<=.002)return;
    u.principal.value.set(p[8]*w*.5,p[9]*h*.5);
    u.viewSun.value.multiplyMatrices(m.nearShadow.value,C.matrixWorld);
    u.viewBlocker.value.multiplyMatrices(m.objectShadow.value,C.matrixWorld);
    u.raySun.value.copy(m.sunDir.value).transformDirection(C.matrixWorldInverse);
}
