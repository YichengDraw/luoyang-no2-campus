/*
 * The mesh carries metre UVs per panel. Evaluate fine skin relief there, so
 * even a slowly rotating ball keeps its grain, valve and seams registered.
 * Only the two detailed dynamic prototypes use this shader variant.
 */
import * as T from 'three';
const detail=/* glsl */`
    if(vSurface.w<.5) {
        // sp_hide panels have scale .169, sp_chalk and sp_navy have .317.
        bool hide=vSurface.w<.24;
        float pitch=hide?.00238:.00138;
        vec2 cellUV=mat2(.97030,.24192,-.24192,.97030)*vUV/pitch;
        vec2 footprint=fwidth(cellUV);
        float fade=1.-smoothstep(.28,.93,max(footprint.x,footprint.y));
        vec2 span=vec2(1.,1.7320508);
        vec2 A=mod(cellUV+.5*span,span)-.5*span;
        vec2 B=mod(cellUV,span)-.5*span;
        vec2 atKnot=dot(A,A)<dot(B,B)?A:B;
        vec2 tile=floor(2.*(cellUV-atKnot)+.5);
        vec2 grainRand=vec2(hash(tile),hash(tile+vec2(.719,43.2)))-.5;
        float r=length(atKnot+grainRand*(hide?.087:.20));
        float pebble=(1.-smoothstep(.068,.503,r))*(1.+.173*grainRand.y);
        float fine=smoothNoise(vUV*643.);
        float mottle=smoothNoise(vUV*31.2)*.49+smoothNoise(vUV*73.4)*.35+smoothNoise(vUV*178.)*.16;
        float grain=mix(.32,pebble,fade);
        float height=(hide?.000255:.000072)*fade*(pebble+.064*fine);
        // Surface-gradient bump mapping in world space, using the local height.
        vec3 dx=dFdx(vP),dy=dFdy(vP);
        vec3 sx=cross(dy,N),sy=cross(N,dx);
        float det=dot(dx,sx);
        vec3 bump=sign(det)*(dFdx(height)*sx+dFdy(height)*sy)/max(abs(det),1.e-10);
        N=normalize(N-bump);
        base*=(hide?.81:.874)+(hide?.18:.089)*grain+(hide?.219:.172)*mottle;
        rough=clamp(rough+.073*(.42-grain)+.059*(mottle-.5),.37,.91);
    }
`;

// Reuse the lighting, shadows, wetness, haze and output transform from the
// active campus material. The depth-only pass still uses the shared shader.
export function fitBallSurfaces(balls){
    let skin;
    const anchor=/float\s+emit\s*=\s*vExtra\.y\s*;/;
    for(const a of balls){
        if(a.proto!=='sp_basketball'&&a.proto!=='sp_football')continue;
        for(const mesh of a.obj.children){
            const base=mesh.userData.face;
            if(!base?.fragmentShader||!anchor.test(base.fragmentShader))continue;
            if(!skin){
                skin=new T.ShaderMaterial({name:'Panel grain',vertexShader:base.vertexShader,
                    fragmentShader:base.fragmentShader.replace(anchor,line=>line+detail),
                    uniforms:base.uniforms,defines:base.defines,side:base.side});
                skin.forceSinglePass=true;
            }
            mesh.material=mesh.userData.face=skin;
        }
    }
}
