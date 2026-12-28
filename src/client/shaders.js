import {fieldGLSL} from './fieldlamps.js';
export const vertex = /* glsl */`
precision highp float;
uniform highp sampler2D materials;
#ifdef TRANSPORT
    uniform highp usampler2D facePages;
    uniform float firstPage;
    varying highp vec3 lightUV;
#endif
#ifdef BASIN
uniform highp sampler2D poolField;
uniform float poolReady;
#endif
uniform float uTime;
uniform float wind;
uniform float branchDistance;
uniform highp sampler3D uFlow;
uniform vec4 flowOrigin,windRef;
vec4 airAt(vec3 xyz){
    float h=max(0.,xyz.z),f=h<1.8?(h-.6)/1.2:h<3.6?1.+(h-1.8)/1.8:h<6.?2.+(h-3.6)/2.4:
        h<9.6?3.+(h-6.)/3.6:h<14.4?4.+(h-9.6)/4.8:h<20.4?5.+(h-14.4)/6.:
        h<28.8?6.+(h-20.4)/8.4:7.+(h-28.8)/16.8;
    vec3 sz=vec3(textureSize(uFlow,0));
    vec3 co=(vec3((xyz.xy-flowOrigin.xy)/flowOrigin.z,max(f,0.))+.5)/sz;
    vec4 a=texture(uFlow,co)*255.-128.;
    a*=vec4(vec3(flowOrigin.w),1./192.);
    if(h<.6)a*=log(1.+max(.04,h)/.026)/3.181;
    float beyond=max(max(-co.x,co.x-1.),max(-co.y,co.y-1.));
    a.xyz=mix(a.xyz,vec3(windRef.xy,0.)*log(1.+h/.12)/4.4348,smoothstep(-.01,.05,beyond));
    return a;
}
uniform float sunPass;
varying float sunFlex;
uniform vec3 sunDir;
uniform vec3 netAnchor;
uniform vec4 netPush;
uniform vec3 player;
varying vec2 plantFade;
#ifdef SPRITE
  attribute vec4 sprBase;
#endif
#ifdef BATCH
    attribute vec4 ix;
    attribute vec4 iy;
    attribute vec4 iz;
    attribute vec4 it;
#else
    attribute vec2 attr;
#endif
varying vec3 vP, vN;
varying vec2 vUV;
varying vec4 vColor;
varying vec4 vSurface;
varying vec2 vExtra;
#ifdef BATCH
    varying vec4 edgeDist,edgeAxis;
#endif
vec4 getMat(int ix,int row){
    return texelFetch(materials,ivec2(ix,row),0);
}
void main(){
    vec3 p=position;
    vec3 n=normal;
    vec2 prop;
    #ifdef BATCH
        prop=vec2(ix.w,iy.w);
        #ifdef TRANSPORT
        lightUV=vec3(0.,0.,-1.);
        if(iz.w>.5){
            int axis=abs(normal.x)>.5?0:abs(normal.y)>.5?1:2;
            int j=(int(iz.w)-1)*6+2*axis+(normal[axis]>.0?1:0);
            uvec2 page=texelFetch(facePages,ivec2(j&1023,j>>10),0).rg;
            if(page.x>0u){
                uvec2 span=uvec2(page.x>>16u,page.y>>9u);
                vec2 bp=(axis==0?p.yz:axis==1?p.xz:p.xy)+.5;
                // Coordinates are centred on texels. Limit the UVs at the
                // first and last sample; adjacent trims occupy other charts.
                vec2 lookup=vec2(page&uvec2(511u))+.5+bp*vec2(span);
                lightUV=vec3(lookup/512.,firstPage+float((page.x>>9u)&127u));
            }
        }
        #endif
        mat3 m=mat3(ix.xyz,iy.xyz,iz.xyz);
        if(iy.w!=0.)p.xy*=mix(1.,abs(iy.w),sign(iy.w)*p.z+.5);
        n=m*(n/max(vec3(dot(m[0],m[0]),dot(m[1],m[1]),dot(m[2],m[2])),vec3(0.00000001)));
        // Last instance component holds the authored bevel radius on boxes.
        edgeAxis=vec4(0.);edgeDist=vec4(0.);
        if(it.w>0.){
            vec3 X=abs(normal.x)>.5?vec3(0.,1.,0.):vec3(1.,0.,0.);
            vec3 Y=cross(normal,X);
            vec2 span=vec2(length(m*X),length(m*Y));
            edgeAxis=vec4(normalize(m*X),it.w);
            edgeDist=vec4(vec2(dot(p,X),dot(p,Y))*span,span*.5);
        }
        p=m*p+it.xyz;
    #else
        prop=attr;
    #endif
    #ifdef BASIN
    if(poolReady>.5){
        vec2 uvB=(p.xy-vec2(0.,12.76))/vec2(6.07,4.43)+.5;
        vec2 centre=(uvB*(vec2(textureSize(poolField,0))-1.)+.5)/vec2(textureSize(poolField,0));
        p.z+=clamp((textureLod(poolField,centre,0.).b*255.-128.)/7980.,-.014,.016);
    }
    #endif
    plantFade=vec2(1.,1.);
    #ifdef BRANCHES
        float d=distance(player,instanceMatrix[3].xyz);
        float radius=branchDistance*BAND;
        float weight=1.-smoothstep(.72*radius,radius,d);
        plantFade.x=weight;
        if(weight<.0001){gl_Position=vec4(2.,2.,2.,1.);return;}
        mat3 stem=mat3(instanceMatrix);
        p=(instanceMatrix*vec4(p,1.)).xyz;
        // Correct the inverse scale on plants whose horizontal spread differs from height.
        vec3 axis2=vec3(dot(stem[0],stem[0]),dot(stem[1],stem[1]),dot(stem[2],stem[2]));
        n=normalize(stem*(n/max(vec3(.0000001),axis2)));
    #endif
    #ifdef SPRITE
        float d=distance(player,sprBase.xyz);
        float radius=branchDistance*sprBase.w;
        float weight=smoothstep(.72*radius,radius,d);
        // The far pass has no branch meshes. Its tree masks must survive even when
        // the first view is close to the trunk, or the sun is above the viewer.
        if(sunPass>.5){
            if(sunPass>1.5)weight=1.;
            weight*=smoothstep(.035,.19,abs(dot(n,sunDir)));
        }else if(abs(n.z)>.78)weight*=smoothstep(.13,.56,abs(player.z-sprBase.z)/max(d,.02));
        else weight*=smoothstep(.004,.124,abs(dot(n,normalize(player-sprBase.xyz))));
        plantFade=vec2(weight,0.);
        if(weight<.0001){gl_Position=vec4(2.,2.,2.,1.);return;}
    #endif
    vUV=uv;
    vec4 wp=modelMatrix*vec4(p,1.);
    int id=int(prop.x+.5);
    vColor=getMat(id,0);
    vSurface=getMat(id,1);
    vExtra=getMat(id,2).xy;
    sunFlex=0.;
    #ifdef BATCH
        // 17 = large vertical glass. Preserve the original look of glassware.
        if(vExtra.x==1.&&abs(iz.z)>.34&&max(dot(ix.xy,ix.xy),dot(iy.xy,iy.xy))>.1568&&
           min(dot(ix.xy,ix.xy),dot(iy.xy,iy.xy))<.059&&abs(n.z)<.025){
            vExtra.x=17.;
            vec2 axis=abs(normalize(n.xy));
            // Give every pane a stable local coordinate, including moving sashes.
            vUV=vec2(dot(p.xy-it.xy,axis.yx)+mod(float(gl_InstanceID)*.777,120.),dot(it.xy,axis));
        }
    #endif
    vN=normalize(mat3(modelMatrix)*n);
    #ifdef BRANCHES
    // Stems must bend with the leaves attached to them. Their own material
    // remains bark, without the thin-sheet scattering used on blades.
    {
    #else
    if((vExtra.x>2.5 && vExtra.x<3.5)||vExtra.x==8.){
    #endif
        float bend=clamp(prop.y,0.,1.);
        sunFlex=bend*bend;
        vec4 air=airAt(wp.xyz);
        float m=length(air.xy);
        float v=m*windRef.z;
        vec2 down=air.xy/max(.007,m);
        float group=uTime*(.70+.026*windRef.z);
        float p=.071*dot(wp.xy,windRef.xy)-.477*group;
        float q=dot(wp.xyz,vec3(.147,-.109,.23))+.913*group;
        float gust=.51*sin(p)+.27*sin(q+1.78)+.18*sin(q*1.64+group*2.65)+.08*cos(5.18*group+p);
        float wave=uTime*1.8+wp.y*.54+wp.x*.39;
        float flex=1.-exp(-.073*v);
        float push=flex*(.34+min(2.,max(.0,wp.z))*.088)*(.94+windRef.w*gust);
        vec2 offset=down*push+vec2(-down.y,down.x)*(.057+.21*air.a)*flex*sin(1.51*group+q);
        offset+=vec2(sin(wave)+.44*sin(wave*1.864),cos(wave*.43))*.15*flex;
        wp.xy+=offset*sunFlex;
        wp.z-=sunFlex*dot(offset,offset)*.115;
        #ifdef BRANCHES
        if(vExtra.x==8.){
            float node=sin(dot(wp.xyz,vec3(3.11,2.83,.71)));
            float local=sin(dot(instanceMatrix[3].xy,vec2(32.771,21.39)));
            float curl=sin(5.17*uTime+6.5*wp.y+3.8*wp.x)+.54*sin(3.13*uTime+3.9*wp.z+local);
            float tip=uv.y*uv.y;
            wp.z+=curl*.042*flex*prop.y*tip;
            wp.xy+=vec2(-down.y,down.x)*curl*.017*flex*prop.y*tip;
            vColor.rgb*=vec3(1.+.099*node)+vec3(.105,.078,.068)*local;
        }
        #endif
    }
    if(vExtra.x==9. && netPush.w>.5){
        vec3 dv=wp.xyz-netAnchor;
        if(netPush.w<1.5){
            float w=exp(-dot(dv,dv)*1.422)*smoothstep(0.,.39,wp.z)*(1.-smoothstep(2.,2.49,wp.z));
            wp.xyz+=netPush.xyz*w;
        }else if(dot(dv,dv)<.46){
            float w=smoothstep(.0,.39,-dv.z);
            wp.xyz+=netPush.xyz*w;
            wp.xy+=dv.xy*w*max(0.,-netPush.z)*.79;
        }
    }
    vP=wp.xyz;
    gl_Position=projectionMatrix*viewMatrix*wp;
}
`;
const coverPlant=/*glsl*/`
varying vec2 plantFade;
void plantMask(){
    #if defined(BRANCHES) || defined(SPRITE)
        float t=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.005838))));
        if(plantFade.x<(plantFade.y>.5?t:1.-t))discard;
    #endif
}`;
export const depthFrag=/* glsl */`
precision highp float;
varying vec2 vExtra,vUV;
varying float sunFlex;
varying vec4 vColor;
uniform sampler2D foliage;
${coverPlant}
void main(){
    plantMask();
    if(vColor.a<.72||vExtra.x==2.)discard;
    if(vExtra.x==3.&&texture2D(foliage,vUV).a<.445)discard;
    float n=floor((1.-gl_FragCoord.z)*65535.+.5);
    gl_FragColor=vec4(floor(n/256.)/255.,mod(n,256.)/255.,sunFlex,1.);
}`;
const common=/* glsl */`
uniform sampler2D skyMap,skyGold;
uniform float solarArc,solarMix,solarGain;
uniform vec3 sunDir,sunColor,fogColor;
uniform float daylight, lampFactor, azimuth, skyScale;
uniform float overcast,obscure,visibilityM,cloudShade,stormLevel,snowRate,groundIce,skyGlare,rainRate;
uniform vec2 cloudUV,skyTexShift;
uniform vec4 timeDrift;
const float PI=3.14159265;
// Longitude goes from one to zero at the texture seam. Leave the lookup
// wrapped as authored and take the shortest difference for its mip level.
vec3 skySample(sampler2D atlas,vec2 uv){
    vec2 dx=dFdx(uv),dy=dFdy(uv);
    dx.x-=floor(dx.x+.5);dy.x-=floor(dy.x+.5);
    return textureGrad(atlas,uv,dx,dy).rgb;
}
vec3 env(vec3 dir){
    vec2 uv=vec2(.5-(atan(dir.y,dir.x)+azimuth)/6.2831853,.5+asin(clamp(dir.z,-1.,1.))/PI);
    vec3 sky;
    if(solarArc>=0.&&overcast<.001){
        // Match the measured peaks in the clear-sky panoramas (41 and 21 deg)
        // to the solar elevation while leaving the horizon fixed.
        float h=max(.0,uv.y-.5),cut=max(.009,solarArc/PI);
        vec2 hot=vec2(41.,21.)/180.;
        vec2 h2=h<cut?h*hot/cut:hot+(h-cut)*(.5-hot)/(.5-cut);
        vec3 noon=skySample(skyMap,vec2(uv.x+.00278,.5+h2.x));
        vec3 gold=skySample(skyGold,vec2(uv.x,.5+h2.y));
        sky=mix(gold,noon,solarMix);
    }else sky=skySample(skyMap,uv);
    float mu=max(dot(dir,sunDir),0.);
    vec3 light=sky*sky*skyScale;
    // Hold the blue gradient above the skyline without tinting twilight.
    light*=mix(vec3(1.),vec3(.81,1.01,1.224),smoothstep(.56,.91,daylight)*smoothstep(.0,.44,dir.z));
    if(overcast>.001){
        // The upper cloud layer advects faster than the surface layer. Project
        // angular UVs after translation, preserving horizon and dome continuity.
        vec3 cloudRay=normalize(dir-vec3(skyTexShift*max(dir.z,.0),.0));
        vec2 cp=vec2(.5-atan(cloudRay.y,cloudRay.x)/6.2831853,.5+asin(clamp(cloudRay.z,-1.,1.))/PI);
        vec3 cloud=skySample(skyGold,cp);
        vec3 low=skySample(skyGold,cp*vec2(2.,.76)+vec2(-.30*skyTexShift.x,.11+.47*skyTexShift.y));
        cloud=mix(cloud,low,.176*overcast*smoothstep(.06,.47,dir.z));
        vec3 lum=cloud*cloud*(.74-.31*stormLevel)*timeDrift.w;
        float bloom=pow(mu,10.)*.12*(1.-overcast*.82)*timeDrift.w;
        light=mix(light,lum+bloom,overcast);
        light=mix(light,fogColor,obscure*(1.-smoothstep(.09,.56,dir.z))+.08*stormLevel);
    }
    light+=skyGlare*vec3(1.,.864,.701)*(pow(mu,88.)*.33+pow(mu,2350.)*.32+pow(mu,27000.)*3.2)*daylight;
    return mix(fogColor,light,smoothstep(-.048,.16,dir.z));
}
// The exposure ramp is also the smooth indoor/outdoor transition.
float clearAir(float interior){
    return smoothstep(.52,.65,daylight)*(1.-smoothstep(.02,.36,interior));
}
// Simpson quadrature for a layer with exponentially falling density.
float airDensity(vec2 heights,float halfHeight){
    vec2 rho=exp2(-max(heights,vec2(0.))/halfHeight);
    return (rho.x+rho.y+4.*sqrt(rho.x*rho.y))/6.;
}
vec3 exposure(vec3 x){
    // Soft toe and a long highlight shoulder for white plaster in direct sun.
    x=max(vec3(0.),x);
    return clamp((x*(2.18*x+.11))/(x*(1.93*x+.75)+.21),0.,1.);
}
vec3 outcol(vec3 x){
    vec3 c=exposure(x);
    float l=dot(c,vec3(.2126,.7152,.0722));
    return pow(max(vec3(.000002),mix(vec3(l),c,1.036)),vec3(1./2.2));
}
`;
export const frag=/* glsl */`
precision highp float;
precision highp sampler2DArray;
precision highp sampler3D;
varying vec3 vP,vN;
varying vec2 vUV;
varying vec4 vColor,vSurface;
varying vec2 vExtra;
#ifdef BATCH
    varying vec4 edgeDist,edgeAxis;
#endif
uniform sampler2DArray patterns;
${fieldGLSL}
#ifdef TRANSPORT
    varying highp vec3 lightUV;
    uniform float luxMix;
#endif
#if !defined(BASIN) && !defined(BRANCHES) && !defined(SPRITE)
uniform sampler2D rainHeight;
uniform vec2 rainBase;
#endif
uniform sampler2D labels, foliage;
uniform vec4 floorTile;
#ifdef BASIN
float furniture(vec3 p,float nz){return 1.;}
#else
uniform sampler2D floorMask;
float furniture(vec3 p,float nz){
    if(floorTile.w<=0.||nz<.48||abs(p.z-floorTile.z)>.073)return 1.;
    vec2 q=(p.xy-floorTile.xy)*floorTile.w;
    float fade=(1.-smoothstep(.325,.483,max(abs(q.x),abs(q.y))))*(1.-smoothstep(.022,.073,abs(p.z-floorTile.z)));
    if(fade<.001)return 1.;
    q+=.5;
    float l=log2(float(textureSize(floorMask,0).x)*floorTile.w);
    float near=textureLod(floorMask,q,max(.0,l-4.95)).r;
    vec4 low=textureLod(floorMask,q,l-3.35);
    vec4 middle=textureLod(floorMask,q,l-1.48);
    vec4 high=textureLod(floorMask,q,l-.44);
    float s=near*.825+low.r*.75+low.g*.485+middle.g*.285+middle.b*.586+high.a*.395;
    return exp(-s*fade);
}
#endif
#ifdef BASIN
uniform sampler2D poolScene;
uniform highp sampler2D poolImpact;
uniform float poolDetail;
uniform highp sampler2D poolField;
uniform mat4 projectionMatrix;
uniform float poolReady;
uniform vec3 basinAir;
// Unresolved ripples use finite-depth capillary–gravity dispersion; the
// resolved height field below supplies slopes from impacts and their echoes.
vec2 capillary(vec2 p,float dist,float time) {
    float u=length(basinAir.xy);
    float strength=min(.076,.0096*max(0.,u-.19));
    vec2 forward=basinAir.xy/max(.001,u),across=vec2(-forward.y,forward.x);
    vec2 total=vec2(0.);
    float k=26.33;
    for(int i=0;i<12;i++){
        float phase=5.1717*float(i)+1.33;
        vec2 axis=normalize(forward+across*.8267*sin(phase*2.17)+vec2(1.e-6));
        float omega=sqrt((9.80665+.00007294*k*k)*k*tanh(.0165*k));
        float fade=1.-smoothstep(440.,1790.,dist*k);
        total+=fade*axis*cos(k*dot(axis,p)-time*omega+phase*phase);
        k*=1.265;
    }
    return total*strength*.38;
}
uniform vec2 poolPixel;
#endif
uniform sampler2D paneMap;
uniform vec4 panePlane;
uniform mat4 paneCoords;
uniform vec3 paneShift;
uniform sampler2D mirrorTex;
uniform mat4 mirrorMat;
uniform float hasMirror,mirrorX;
uniform sampler3D probes,bounceField;
#if !defined(BASIN) && !defined(SPRITE) && !defined(BRANCHES)
#define LOCAL_GLOSS
uniform samplerCube roomMap;
uniform vec4 roomOrigin;
// Approximate the inverse of the exposure shoulder used by this renderer.
vec3 unmap(vec3 c){
    vec3 y=pow(max(c,vec3(.0)),vec3(2.2));
    vec3 a=vec3(2.18)-y*1.93,b=.75*y-.11;
    return (b+sqrt(b*b+.84*a*y))/(2.*a*max(.3,roomOrigin.w));
}
vec3 room(vec3 viewRay,vec3 P,float rough){
    vec3 v=P-roomOrigin.xyz;
    float lod=clamp(log2(float(textureSize(roomMap,0).x)/192.)+rough*9.6+.20,.64,6.);
    vec4 a=textureLod(roomMap,viewRay,lod);
    // Estimate where a ray from this surface meets the captured structure.
    // Parallax is strongest near a wall and vanishes for the sky.
    float radius=min(60.,5.*a.a/max(.004,1.-a.a));
    float b=dot(v,viewRay);
    float det=radius*radius-dot(v,v)+b*b;
    float t=max(.24,-b+sqrt(max(.0001,det)));
    vec3 q=v+t*viewRay;
    vec4 corrected=textureLod(roomMap,q,lod);
    float good=smoothstep(.05,.48,t)*smoothstep(.04,.9,det);
    return unmap(mix(a.rgb,corrected.rgb,.94*good));
}
#endif
uniform float hasBounce,sunLow,insideEV;
uniform vec3 corner,extent;
uniform vec3 player;
uniform highp sampler2DShadow nearDepth,farDepth,objectDepth;
uniform mat4 nearShadow,farShadow,objectShadow;
uniform vec3 depthStep;
uniform float uTime, wet, sea, haze, grade;
uniform vec4 clk;
uniform vec4 localLamp[6];
uniform vec3 carried;
${common}
float hash(vec2 p){
    vec3 q=fract(vec3(p.xyx)*.1031);
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
float smoothNoise(vec2 p){
    vec2 f=fract(p);p=floor(p);f=f*f*(3.-2.*f);
    return mix(mix(hash(p),hash(p+vec2(1,0)),f.x),mix(hash(p+vec2(0,1)),hash(p+vec2(1,1)),f.x),f.y);
}
// One lookup compares the four closest texels before interpolation. For a sloped
// surface compare each pair at its shallow corner, using the actual triangle plane.
float sunSample(sampler2DShadow sm,vec3 q,float pixel,vec2 slope,float meters,float span,float taps){
    vec2 uv=.5*q.xy+.5;
    float unit=pixel*meters/span;
    vec2 gradient=unit*slope;
    vec2 p=uv/pixel-.5,frac=fract(p);
    float z=q.z*.5+.5-.00082/span-unit*.084-dot(gradient,frac)+dot(min(gradient,vec2(0.)),vec2(1.));
    if(taps<1.5)return texture(sm,vec3(uv,z));
    vec2 base=(floor(p)+.5)*pixel;
    if(taps<5.){
        // A [1 3 1] filter, including its fractional offset, folds into 2x2 bilinear lookups.
        vec2 wa=4.-3.*frac,wb=1.+3.*frac;
        vec2 a=base+pixel*((frac-1.)/wa),b=base+pixel*(1.+frac/wb);
        vec2 neg=vec2(-1.,1.);
        float za=z-gradient.x-gradient.y,zb=z+gradient.x+gradient.y;
        float ab=z+dot(gradient,neg);
        float ba=z-dot(gradient,neg);
        return (wa.y*(wa.x*texture(sm,vec3(a,za))+wb.x*texture(sm,vec3(b.x,a.y,ba)))+
                wb.y*(wa.x*texture(sm,vec3(a.x,b.y,ab))+wb.x*texture(sm,vec3(b,zb))))*.04;
    }
    // [1 3 5 3 1] for the finest near map. The six effective taps per axis
    // are sampled in three pairs. Total kernel weight is 13*13.
    vec2 wa=4.-3.*frac,wc=1.+3.*frac;
    vec2 a=base+pixel*((frac-1.)/wa-1.),b=base+pixel*(3.+2.*frac)*.125,c=base+pixel*(2.+frac/wc);
    vec2 d=2.*gradient;
    return (wa.y*(wa.x*texture(sm,vec3(a,z-d.x-d.y))+8.*texture(sm,vec3(b.x,a.y,z-d.y))+wc.x*texture(sm,vec3(c.x,a.y,z+d.x-d.y)))+
            8.*(wa.x*texture(sm,vec3(a.x,b.y,z-d.x))+8.*texture(sm,vec3(b,z))+wc.x*texture(sm,vec3(c.x,b.y,z+d.x)))+
            wc.y*(wa.x*texture(sm,vec3(a.x,c.y,z-d.x+d.y))+8.*texture(sm,vec3(b.x,c.y,z+d.y))+wc.x*texture(sm,vec3(c,z+d.x+d.y))))/169.;
}
// The nearest static light target already owns RGBA8. Its RG channels store
// reversed caster depth (16 bits) and B is the canopy's local bending weight.
uniform sampler2D nearCaster;
uniform float sunRadius,sunPhase,wind;
vec2 penumbraProbe(vec2 uv,float z,vec2 tangent,vec2 off){
    vec3 packedZ=textureLod(nearCaster,uv+off*depthStep.x,0.).rgb;
    float dz=dot(packedZ.rg,vec2(256./257.,1./257.))+z-1.;
    float gap=max(0.,dz*263.9+dot(off,tangent)-.012);
    return vec2(gap,packedZ.b*smoothstep(.08,.86,gap));
}
vec2 breeze(float clockAt,float phase){
    float a=1.8*clockAt+phase;
    return vec2(sin(a)+.44*sin(1.864*a),cos(.43*a));
}
// p is the receiver's light-map coordinate in texels. Hardware filtering compares
// four depths at once. Anchor the reference depth at that group's shallow corner.
float diskTap(vec2 p,vec2 offset,float z,vec2 g){
    vec2 t=p+offset;
    float cmp=z+dot(g,offset-fract(t-.5));
    return texture(nearDepth,vec3(t*depthStep.x,cmp));
}
float diskPair(vec2 p,vec2 o,float z,vec2 g){
    return diskTap(p,o,z,g)+diskTap(p,-o,z,g);
}
float softSun(vec3 P,vec3 q,vec2 slope){
    float px=depthStep.x,cell=55.*px;
    vec2 uv=.5*q.xy+.5,tangent=cell*slope;
    float z=.5*q.z+.5;
    float reach=grade>2.5?4.21:3.26;
    vec2 c=penumbraProbe(uv,z,tangent,vec2(0.));
    vec2 a=penumbraProbe(uv,z,tangent,vec2(-reach,-reach));
    vec2 b=penumbraProbe(uv,z,tangent,vec2( reach,-reach));
    vec2 d=penumbraProbe(uv,z,tangent,vec2(-reach, reach));
    vec2 e=penumbraProbe(uv,z,tangent,vec2( reach, reach));
    vec4 gaps=vec4(a.x,b.x,d.x,e.x);
    // Weight depth estimates by separation so samples on the receiver itself
    // do not artificially shrink a distant building's penumbra.
    float dist=(2.*c.x*c.x+dot(gaps,gaps))/(2.*c.x+dot(gaps,vec4(1.))+.002);
    float radius=dist*sunRadius/cell;
    float bend=(a.y+b.y+d.y+e.y+2.*c.y)/6.;
    if(bend>.015){
        vec3 center=P+sunDir*dist;
        float phase=dot(center.xy,vec2(.39,.54));
        vec2 delta=(breeze(uTime,phase)-breeze(sunPhase,phase))*(.061*wind*bend);
        vec2 advect=-(mat3(nearShadow)*vec3(delta,0.)).xy*.5;
        // Keep leaf displacement local at silhouettes and partial canopy pixels.
        advect/=1.+length(advect)/(.0001+px*3.5);
        uv+=advect;
        z+=dot(advect,slope)*(55./263.9);
    }
    float contact=0.;
    if(radius<1.64){
        contact=sunSample(nearDepth,vec3(uv,z)*2.-1.,px,slope,55.,263.9,4.);
        if(radius<=.96)return contact;
    }
    // Thirteen symmetric directions have equal X/Y second moments (R^2/4),
    // matching a uniform circular emitter. Clamp the very longest shadows.
    radius=min(radius,grade>2.5?5.45:4.32);
    vec2 p=uv/px,g=tangent/263.9;
    z-=(.00082+cell*.084)/263.9-dot(min(g,vec2(0.)),vec2(1.));
    float amount=diskTap(p,vec2(0.),z,g);
    amount+=diskPair(p,radius*vec2(.473833,.079069),z,g);
    amount+=diskPair(p,radius*vec2(-.079069,.473833),z,g);
    amount+=diskPair(p,radius*vec2(.708268,.442123),z,g);
    amount+=diskPair(p,radius*vec2(.188193,.813449),z,g);
    amount+=diskPair(p,radius*vec2(-.442123,.708268),z,g);
    amount+=diskPair(p,radius*vec2(-.813449,.188193),z,g);
    return mix(contact,amount/13.,smoothstep(.96,1.64,radius));
}
float sunEdge(vec3 p){return max(abs(p.z),max(abs(p.x),abs(p.y)));}
float campusShadow(vec3 P,vec3 plane){
    float incidence=dot(plane,sunDir);
    vec2 slope=(mat3(nearShadow)*plane).xy*27.5;
    slope*=sign(incidence)/max(max(abs(incidence),.000000000001),.114*length(slope));
    // Use distances from the viewer so the transition does not jump on each map
    // recenter. 27.5 - sqrt(58) and 15.5 - sqrt(21) leave enough guard band.
    vec2 xy=abs((mat3(nearShadow)*(P-player)).xy)*27.5;
    float range=max(xy.x,xy.y);
    vec3 a=(nearShadow*vec4(P,1.)).xyz;
    float ramp=max(smoothstep(15.25,19.72,range),smoothstep(.955,.994,sunEdge(a)));
    float light=1.;
    if(ramp>0.){
        vec3 b=(farShadow*vec4(P,1.)).xyz;
        float edge=sunEdge(b);
        if(edge<.997)light=mix(sunSample(farDepth,b,depthStep.y,slope,495.,829.9,grade>1.5?4.:1.),1.,smoothstep(.977,.997,edge));
    }
    if(ramp<1.){
        float local;
        if(grade>1.5 && daylight>.54 && sunRadius>0.)local=softSun(P,a,slope);
        else local=sunSample(nearDepth,a,depthStep.x,slope,55.,263.9,grade>1.5?9.:grade>.5?4.:1.);
        light=mix(local,light,ramp);
    }
    if(range<10.8 && light>.001){
        vec3 o=(objectShadow*vec4(P,1.)).xyz;
        float fade=max(smoothstep(8.45,10.8,range),smoothstep(.955,.992,sunEdge(o)));
        if(fade<1.){
            float obj=sunSample(objectDepth,o,depthStep.z,slope,31.,181.9,grade>1.5?4.:1.);
            light=mix(min(light,obj),light,fade);
        }
    }
    return light;
}
${coverPlant}
vec3 facingNormal(vec3 n,vec3 v){return dot(n,v)<0.?-n:n;}
void main(){
    // Differentiate before alpha rejection. The geometric plane stays independent
    // of normal maps, glossy water ripples and wind-bent shading normals.
    vec3 sunPlane=cross(dFdx(vP),dFdy(vP));
    // Draw one fully formed crown while the other takes over. Suppress
    // stippling on both surfaces; the depth-only pass keeps its own mask.
    float leafCoverage=1.;
    #if defined(BROADLEAF) && BROADLEAF == 1
        vec2 leafPixel=max(fwidth(vUV),vec2(.002));
    #endif
    #if defined(BRANCHES) || defined(SPRITE)
        leafCoverage=smoothstep(.008,.56,plantFade.x);
        if(leafCoverage<.05)discard;
    #endif
    if(hasMirror<-.5 && (hasMirror< -1.5 ? vP.x<mirrorX+.002 : vP.z<.112))discard;
    int tag=int(vExtra.x+.5);
    vec3 V=normalize(cameraPosition-vP);
    vec3 N=facingNormal(normalize(vN),V);
    vec3 base=vColor.rgb;
    float alpha=vColor.a;
    float rough=vSurface.x;
    float metal=vSurface.y;
    float emit=vExtra.y;
    float d=length(cameraPosition-vP);
    if (tag==2) {
        vec4 decal=texture2D(labels,vUV);
        if (decal.a<.059) discard;
        alpha=smoothstep(.046,.58,decal.a);
        base=pow(decal.rgb,vec3(2.2));
    }
    #ifdef SPRITE
    if(tag==3){
        vec4 leaf=texture2D(foliage,vUV);
        if(leaf.a<.245)discard;
        leafCoverage*=smoothstep(.245,.694,leaf.a);
        // The atlas was baked under two broad sources. A separate low-specular
        // response prevents its cutout edges catching a second sky reflection.
        base=pow(leaf.rgb*mix(.76,1.,leaf.a),vec3(2.2))*.883;
        float field=smoothNoise(vP.xy*.217+vP.z*.231)-.5;
        base*=vec3(.98,1.075,1.015)+vec3(.432,.275,.187)*field;
        vec2 loc=fract(vUV*6.)-.5;
        vec3 across=cross(vec3(0.,0.,1.),vN);
        N=abs(vN.z)>.78 ? vec3(0.,0.,1.) :
            normalize(.76*N+across*(loc.x*3.36)+vec3(0.,0.,.48+loc.y*.93));
        alpha=1.;
    }
    #endif
    #if defined(BROADLEAF) && BROADLEAF == 1
        if(tag==8 && grade>.5 && d<13. && leafPixel.x<.34){
            // Round the two acute side corners. Resolve veins only while the
            // projected blade is large enough to cover multiple samples.
            float u=abs(vUV.x),v=vUV.y;
            float h=(v-.427)/(v<.427?.427:.573);
            float feather=min(.26,.47*leafPixel.x+.79*leafPixel.y);
            float detail=(1.-smoothstep(.095,.34,leafPixel.x))*(1.-smoothstep(8.,13.,d));
            float edge=.619*pow(max(0.,1.-h*h),.878);
            float leafletEdge=edge*(1.+.028*sin(v*49.87+sign(vUV.x)))-u;
            leafCoverage*=mix(1.,smoothstep(-feather,feather,leafletEdge),detail);
            float rib=1.-smoothstep(.014,.035+leafPixel.x*.42,u);
            float branch=v*6.2-.99*u-.21*u*u;
            float vein=1.-smoothstep(.023,.076+leafPixel.y*.81,abs(fract(branch)-.5));
            float thread=1.-smoothstep(.008,.093,leafPixel.x+leafPixel.y*2.);
            float key=.736+.358*v+.086*u+.023*sign(vUV.x);
            float stipple=smoothNoise(vUV*vec2(17.,27.))-.5;
            vec3 pigment=vec3(key)+vec3(.37,.337,.13)*(rib+.615*vein)*thread+.15*stipple;
            base*=mix(vec3(1.),pigment,detail);
        }
    #elif defined(BRANCHES)
        if(tag==8){
            float root=clamp(vUV.y,0.,1.);
            float u=abs(vUV.x);
            float striation=.036*sin(vUV.x*53.+root*.32)+.058*sin(vUV.x*12.);
            float sunburn=smoothstep(.68,.98,root);
            base*=vec3(.412+.801*sqrt(root)+striation)+sunburn*vec3(.234,.02,-.085);
            float width=.904-.493*root*root;
            float cut=1.-smoothstep(.27,1.,d);
            leafCoverage*=mix(1.,1.-smoothstep(width-.093,width+.061,u),cut);
        }
    #endif
    #if defined(BRANCHES) || defined(SPRITE)
        if(grade<.5 || hasMirror<-.5){
            if(leafCoverage<.46)discard;
        }else{
            if(leafCoverage<.065)discard;
            alpha=leafCoverage;
        }
    #endif
    bool glazing=tag==1;
    vec2 tiling=vec2(0.);
    float mask=step(.72,N.z);
    float noise=0.;
    if(vSurface.z>=0.){
        vec3 an=abs(normalize(vN));
        vec3 U=an.x>an.y&&an.x>an.z?vec3(0.,1.,0.):vec3(1.,0.,0.);
        vec3 B=an.z>max(an.x,an.y)?vec3(0.,1.,0.):vec3(0.,0.,1.);
        tiling=vec2(dot(vP,U),dot(vP,B))/max(.045,vSurface.w);
        vec4 p=texture(patterns,vec3(tiling,vSurface.z));
        vec2 n=(p.gb-.5)*2.;
        vec3 tn=U*n.x+B*n.y;
        N=normalize(N+(tn-dot(tn,N)*N)*.54);
        float vj=smoothNoise(tiling*.55);
        noise=smoothNoise(tiling*2.228);
        base*=clamp((p.r-.838)*1.98+1.+(vj-.5)*.071+(noise-.5)*.024,.39,1.38);
        rough=clamp(rough*(p.a*.74+.626),.051,1.);
        if(tag==10||tag==11||tag==13){
            float mottling=smoothNoise(vP.xy*.48)+smoothNoise(vP.xy*1.98)*.46-.73;
            base*=1.+(tag==10?.525:tag==11?.235:.441)*mottling;
        }
        if(tag==14){
            vec2 fleck=vP.xy*525.+vP.z*vec2(339.,352.);
            float k=smoothNoise(fleck);
            base*=max(.22,1.+(k-.5)*.972*(1.-smoothstep(.3,1.5,length(fwidth(fleck)))));
        }
        if(tag==5 || tag==12){ // athletics surfaces
            rough=max(.84,rough);
            base*=.94+.11*noise;
        }
        if(tag==6){ // brushed metal screen
            vec2 z=fract(tiling*38.)-.5;
            if(d<7.&&dot(z,z)<.079)discard;
        }
    }
    #ifdef BRANCHES
        if(tag!=8&&d<16.){
            // Long fissures on the stem, interrupted by lighter lateral scars.
            vec2 a=vP.xy*48.;
            float bark=smoothNoise(vec2(a.x+.71*a.y+.395*sin(12.*vP.z),vP.z*8.91));
            float vein=smoothNoise(vec2(a.y-.44*a.x+1.9*bark,vP.z*8.43));
            float grooves=smoothstep(.308,.664,.45*bark+.55*vein);
            float dust=smoothNoise(vec2(a.x+a.y,vP.z*99.));
            vec3 tint=mix(vec3(.34,.365,.398),vec3(1.191,1.245,1.288),grooves);
            base*=mix(vec3(1.),tint*(.897+.219*dust),1.-smoothstep(9.,16.,d));
            N=normalize(N+vec3(.111*(bark-.51),.094*(vein-.5),.082*(dust-.5)));
        }
    #endif
    bool finished=tag>=18&&tag<=22&&vN.z>.972;
    float polish=0.;
    if(finished&&d<36.){
        polish=tag==18?.74:tag==19?.475:tag==20?.48:tag==22?.26:.89;
        if(tag==21)base*=vec3(1.012,.967,.851);
        if(tag==18||tag==21){
            vec2 units=tiling*3.,cell=floor(units);
            float tint=hash(cell+12.)-.5;
            base*=vec3(1.006,.988,.962)+tint*vec3(.067,.06,.039);
            if(grade>.5&&d<21.){
                // Match the baked 3 x 3 tile grid. Reflections break up
                // across recessed mortar and the worn rim of each slab.
                vec2 span=vec2(.5)-abs(fract(units)-.5);
                vec2 fw=max(fwidth(units),vec2(.00001));
                vec2 line=clamp((.0042-span)/fw+.5,0.,1.)*min(vec2(1.),.0084/fw);
                float seam=max(line.x,line.y);
                polish*=1.-.93*seam;
                float dirt=smoothNoise(vP.xy*2.35)*.48+smoothNoise(vP.xy*8.1)*.29+smoothNoise(vP.xy*37.)*.23;
                base*=1.-.34*seam+(.5-dirt)*.112;
                polish*=clamp(1.-.56*(dirt-.5)+.14*tint,.68,1.14);
                rough*=clamp(1.+.72*(dirt-.5)+seam+.076*tint,.62,1.49);
            }
        }
    }
    #ifdef BATCH
    if(edgeAxis.w>0.&&grade>.5&&d<19.){
        vec2 dist=edgeDist.zw-abs(edgeDist.xy);
        float width=edgeAxis.w;
        vec2 aa=max(fwidth(edgeDist.xy),vec2(.00001));
        vec2 k=clamp((width-dist+aa*.12)/(vec2(width)+aa*.17),0.,1.)*min(vec2(1.),width*1.7/aa);
        vec3 A=edgeAxis.xyz,B=cross(normalize(vN),A);
        N=normalize(N+(.97*sign(edgeDist.x)*k.x*A+.97*sign(edgeDist.y)*k.y*B)*(1.-smoothstep(12.,19.,d)));
    }
    #endif
    float fresnel=pow(max(0.,1.-dot(N,V)),5.)*(.24+.76*(1.-rough));
    #ifdef BASIN
    // Only the exposed top is a visible air-to-water interface. Use the
    // simulated slopes for both the view ray and reflected sun.
    if(vN.z<.85)discard;
    vec2 poolUV=(vP.xy-vec2(0.,12.76))/vec2(6.07,4.43)+.5;
    vec2 gridSize=vec2(textureSize(poolField,0));
    poolUV=(poolUV*(gridSize-1.)+.5)/max(gridSize,vec2(1.));
    vec4 wave=poolReady>.5?texture2D(poolField,poolUV):vec4(vec3(128./255.),0.);
    vec2 slope=(wave.xy*255.-128.)/378.;
    float level=(wave.z*255.-128.)/7980.;
    float bubbles=wave.a;
    if(poolDetail>.5){
        vec2 uvFine=(vP.xy-vec2(0.,12.76))/vec2(6.07,4.43)+.5;
        vec4 rim=texture2D(poolImpact,uvFine);
        float displace=1.-smoothstep(5.33,11.1,d);
        slope+=clamp(rim.xy,vec2(-1.62),vec2(1.62))*displace;
        level=clamp(level+rim.z*displace,-.0159,.022);
        bubbles=min(1.,bubbles+.264*rim.w*displace);
    }
    vec2 ripples=capillary(vP.xy-vec2(0.,12.76),d,uTime);
    N=normalize(vec3(slope+ripples,1.));
    float face=clamp(dot(N,V),0.,1.);
    float waterF=.02037+.97963*pow(1.-face,5.);
    rough=.064+.112*bubbles;
    fresnel=waterF;
    #endif
    vec3 probePos=(vP+N*vec3(.381,.381,.254)-corner)/extent;
    vec4 gi=texture(probes,clamp(probePos,vec3(.001),vec3(.999)));
    if(any(lessThan(probePos,vec3(0.)))||any(greaterThan(probePos,vec3(1.))))gi=vec4(1.,0.,0.,0.);
    float sky=gi.r;
    float ambientOcc=clamp(1.-.772*gi.g,.28,1.);
    float illumination=(.119+.99*pow(sky,1.24))*ambientOcc;
    float light=(gi.b*gi.b+gi.a*gi.a*lampFactor)*2.38;
    float boost=0.,lampMask=1.;
    for(int i=0;i<6;i++){
        vec4 l=localLamp[i];vec3 dp=vP-l.xyz;
        float li=abs(l.w);
        if(li>.01 && abs(dp.z)<2.84){
            float weight=(1.-smoothstep(.73*li,li,length(dp.xy)))*(1.-smoothstep(2.32,2.84,abs(dp.z)));
            if(l.w>0.)boost+=weight*.681;
            else {light*=1.-weight*.965;lampMask*=1.-weight*.988;}
        }
    }
    // Tall gym skylight probes measure indirect light, not rainfall. Use
    // the actual enclosed court and cantilevered studio from gym.py.
    bool coveredHall=vP.z<13.5 && (
        (vP.z>.136 && abs(vP.x-47.)<21.96 && abs(vP.y-226.59)<24.05) ||
        (vP.z>5.65 && abs(vP.x-47.)<21.725 && abs(vP.y-197.17)<5.86));
    float precipitationSky=coveredHall?0.:sky;
    float wetness=wet*mask*smoothstep(.32,.78,precipitationSky)*smoothstep(0.,.45,rough);
    #ifndef BASIN
    if(groundIce>.001&&!(vP.z<.148&&abs(vP.x)<3.036&&abs(vP.y-12.76)<2.216)){
        // Start at exposed, upward-facing facets. Small-scale variation follows
        // the world triangles so accumulation stays put when the camera moves.
        float exposed=smoothstep(.40,.84,precipitationSky);
        float upward=smoothstep(.16,.79,N.z+groundIce*.23);
        #if !defined(BRANCHES) && !defined(SPRITE)
        if(d<15.&&vP.z+.09<textureLod(rainHeight,(vP.xy-rainBase)/40.,0.).r)
            exposed*=smoothstep(10.,15.,d);
        #else
        if(tag==3||tag==8)upward=mix(upward,.63,.62);
        #endif
        if(exposed>0.&&upward>.01){
            float grain=smoothNoise(vP.xy*14.87);
            float depth=groundIce+.35*(smoothNoise(vP.xy*.97)-.5)+.24*(smoothNoise(vP.xy*4.7)-.5)+.16*(grain-.5);
            float white=exposed*upward*smoothstep(.06,.64,depth);
            vec3 ice=vec3(.788,.846,.919)*(.927+.091*grain);
            base=mix(base,ice,white);rough=mix(rough,.786,white);
            wetness*=1.-white;
        }
    }
    #endif
    if(tag==3||tag==8)wetness*=.14;
    base*=1.-wetness*.265;
    rough=mix(rough,.17+.04*noise,wetness);
    vec3 R=reflect(-V,N);
    vec3 H=normalize(sunDir+V);
    float ndl=max(dot(N,sunDir),.0);
    float sh=1.;
    if((ndl>.001||tag==3) && daylight>.039)sh=campusShadow(vP,sunPlane);
    float lightFactor=ndl*sh;
    if(cloudShade>0.){
        vec2 co=(vP.xy+sunDir.xy*((730.-vP.z)/max(.15,sunDir.z))-cloudUV);
        float shadow=smoothNoise(co*.0093)*.67+smoothNoise(co*.0174)*.33;
        lightFactor*=1.-cloudShade*smoothstep(.29,.78,shadow);
    }
    vec3 ambColor=mix(vec3(.412,.400,.39),vec3(.456,.597,.805),.62+N.z*.38)*(.075+.803*daylight);
    float neutral=smoothstep(.32,.85,daylight);
    vec3 lampColor=mix(vec3(.797,.692,.593),vec3(.668,.674,.692),neutral);
    // Separate floor-directed ceiling panels from skylight and wall bounce.
    float pool=light/(1.+.32*light);
    vec3 indoorLight=(pool+boost)*lampColor*(.66+.26*N.z);
    indoorLight+=lampColor*(pool+boost)*.051;
    vec3 daylightFill=ambColor*illumination;
    if(hasBounce>.5 && grade>.5 && all(greaterThan(probePos,vec3(.0))) && all(lessThan(probePos,vec3(1.)))){
        vec3 lookup=vec3(probePos.xy,clamp(probePos.z*.5,.007,.493));
        vec4 field=texture(bounceField,lookup)*(255./248.);
        vec4 first=texture(bounceField,lookup+vec3(0.,0.,.5))*(255./248.);
        vec3 moment=(field.gba-.5)/.846;
        // Hemispheric cosine integral, first-order approximation for the
        // visible sky and separate measured sun transport at two elevations.
        float direct=max(0.,field.r*field.r*.5+dot(moment,N));
        float solar=mix(first.r,first.g,sunLow);
        float angle=dot((first.ba-.5)/1.58,N.xy);
        float lift=max(0.,solar*solar*.704+.77*angle);
        float skyLight=clamp(direct,0.,1.);
        float interior=1.-smoothstep(.24,.94,sky);
        vec3 open=vec3(.48,.605,.796)*(.074+.843*daylight)*skyLight;
        vec3 bounce=vec3(.925,.875,.826)*sunColor*lift*solarGain;
        daylightFill*=.64+.085*interior;
        daylightFill+=open*(.34+interior*.94)+bounce*(.45+.286*interior);
        daylightFill+=ambColor*.05*interior;
        indoorLight*=1.-.124*neutral;
    }
    #ifdef TRANSPORT
    if(lightUV.z>=0. && grade>.5){
        vec4 t=textureLod(patterns,lightUV,0.)*(255./254.);
        vec4 rad=t*t*vec4(1.,.61,1.,1.)/max(vec4(.02),1.-t*t);
        float room=1.-smoothstep(.25,.89,sky);
        vec3 ambient=vec3(.576,.683,.859)*(.064+.84*daylight);
        vec3 lampTone=mix(vec3(.962,.863,.755),vec3(.933,.899,.842),neutral);
        vec3 localSky=rad.r*ambient;
        vec3 bounced=rad.g*sunColor*vec3(1.,.946,.905)*solarGain;
        vec3 indoors=lampTone*(rad.b*.89+rad.a*lampFactor*.86)*lampMask;
        float weight=luxMix*mix(.715,.813,room);
        vec3 mapped=localSky+bounced+ambient*(.067+.037*room);
        daylightFill=mix(daylightFill,mapped,weight);
        indoorLight=mix(indoorLight,indoors+.82*lampColor*boost,weight);
    }
    #endif
    if(pitchLayer>=0. && lampFactor>.002){
        // Box charts already contain direct and reflected evening light.
        // Use the projected layer as a floor, avoiding a second contribution.
        indoorLight=max(indoorLight,fieldRadiance(vP,N)*lampFactor*lampMask);
    }
    // Correct the cool bias of the indirect sky under a covered walkway.
    // Keep daylight white on the open roof, and preserve dusk and lamp warmth.
    float shadeLift=neutral*(1.-smoothstep(.40,.88,sky));
    daylightFill*=mix(vec3(1.),vec3(1.105,1.016,.944),shadeLift);
    // A white floor and the upper walls return some of the lamp light
    // and diffuse sky to the underside of slabs and suspended ceilings.
    float underside=shadeLift*(1.-smoothstep(-.92,-.271,N.z));
    daylightFill+=underside*(.143*daylightFill+.0195*ambientOcc*vec3(1.,.98,.929));
    indoorLight*=1.+.103*underside;
    vec3 diffuse=daylightFill + indoorLight;
    float foot=furniture(vP,N.z);
    diffuse*=foot;
    vec3 directTint=mix(vec3(1.),vec3(.981,1.001,1.053),smoothstep(.47,.726,sunDir.z)*neutral);
    diffuse+=sunColor*lightFactor*directTint;
    if(tag==8){
        float thin=clamp(dot(-N,sunDir),.0,1.);
        float throwLight=pow(max(dot(-V,sunDir),0.),4.);
        diffuse+=vec3(.945,1.034,.646)*thin*daylight*(.401+.67*sh)*(.729+.67*throwLight);
        diffuse+=vec3(.039,.064,.035)*daylight;
    }
    if(tag==3){
        float trans=abs(dot(N,sunDir));
        diffuse+=sunColor*(.204+.258*trans-.83*ndl)*sh;
        diffuse+=vec3(.039,.067,.031)*daylight;
    }
    vec3 radiance=diffuse*base*(1.-metal*.712);
    if(tag==12)fresnel*=.075;
    float gloss=clamp(1.-rough,.02,.998);
    float highlight=pow(max(dot(H,N),0.),min(1282.,max(2.,2./(rough*rough+.00161)-2.)));
    vec3 F=mix(vec3(.032),base,metal);
    vec3 refl=mix(F,vec3(1.),fresnel);
    if(tag==12)refl*=.152;
    if(tag==3)refl=vec3(.0016);
    if(tag==8)refl*=.46;
    vec3 reflEnv=env(R);
    vec3 envLit=mix(vec3(.115,.128,.142)*daylight,reflEnv,smoothstep(-.09,.095,R.z));
    envLit=mix(ambColor,envLit,gloss)*(.172+sky*.82)+lampColor*(pool+boost)*.215;
    vec3 roomLight=envLit*mix(.53,1.,foot)*(.12+gloss*gloss*.80);
    #ifdef LOCAL_GLOSS
    if(roomOrigin.w>.01&&hasMirror>=0.&&d<9.&&tag!=16&&tag!=1&&tag!=17&&tag!=2&&tag!=3&&
       !finished&&emit<.005&&vColor.a>.98&&(metal>.18||rough<.23)){
        float k=(1.-smoothstep(.33,.58,rough))*(1.-smoothstep(5.1,9.,d))*(1.-.28*smoothstep(.42,.87,sky));
        if(k>.001){
            vec3 captured=room(R,vP,rough);
            if(metal>.09&&rough<.18)refl*=1.+.41*k;
            roomLight=mix(roomLight,captured*(1.045-.31*rough),k*.91);
        }
    }
    #endif
    radiance+=refl*(roomLight+sunColor*highlight*sh*.66/(rough*rough+.09));
    if(glazing){
        float f=.13+.84*pow(1.-abs(dot(N,V)),3.3);
        vec3 tint=mix(base,vec3(.22,.365,.46),.24);
        vec3 result=envLit*(.47+.60*f)+diffuse*tint*.24;
        radiance=mix(radiance,result,.48+.46*f);
        alpha=mix(alpha,.917,f*.82);
        radiance+=vec3(.121,.127,.144)*f;
    }
    if(emit>.0){
        float value=(tag==7?lampFactor:(emit>=1.9?lampMask:1.));
        radiance+=base*emit*value*(emit>=1.1?.83:.51);
    }
    float fog=1.-exp(-max(0.,d-14.)*haze*(.68+.34*max(0.,1.-vP.z*.027)));
    if(tag==3)fog=min(.98,fog*1.07);
    float above=clamp((cameraPosition.z-30.)/260.,.0,1.);
    fog*=1.-above*.37*(1.-wet);
    vec3 airColor=fogColor;
    float clear=clearAir(insideEV);
    if(clear>0. && d>14. && wet<.5){
        // Average aerosol density along the eye ray. The high-altitude
        // component remains even for downward views from above the layer.
        float density=.28+.72*airDensity(vec2(cameraPosition.z,vP.z),88.);
        float range=smoothstep(260.,1310.,d);
        float tau=(d-14.)*haze*density*(.61+.91*range);
        float mu=dot(-V,sunDir);
        float forward=smoothstep(-.79,1.,mu);
        float noon=smoothstep(.28,.66,sunDir.z);
        vec3 source=mix(vec3(.292,.181,.152),vec3(.076,.209,.361),noon);
        source+=vec3(.115,.116,.108)*forward*forward;
        source*=1.-.51*smoothstep(.04,.73,V.z);
        source+=vec3(.011,.038,.016)*(range*noon);
        // Sparse variations in cover on the compressed relief. Project in
        // azimuth and height so slopes seen edge-on do not form thin stripes.
        float radius=length(vP.xy);
        if(grade>.5 && radius>965.){
            vec2 hill=vP.xy*(.022+(1260.+1.36*vP.z)/radius);
            float cover=(smoothNoise(hill*.041)-.5)*.178
                       +(smoothNoise(mat2(.107,.082,-.082,.107)*hill)-.5)*.251
                       +(smoothNoise(hill*.29)-.5)*.362;
            radiance*=1.+clear*cover*smoothstep(965.,1110.,radius);
        }
        // The terrain shells compress several km of distance near the horizon.
        source=mix(source,fogColor,.62*smoothstep(1230.,3060.,d));
        airColor=mix(fogColor,source,clear);
        fog=mix(fog,1.-exp(-tau),clear);
    }else if(wet>.5 && (player.z>32. || d>205.)){
        // Keep the street-level rain. Above the buildings, look through
        // the shallow mist layer and a thinner column of rain above it.
        float outdoor=1.-smoothstep(.02,.36,insideEV);
        float high=smoothstep(32.,82.,player.z)*outdoor;
        float density=.07+.93*airDensity(vec2(player.z,vP.z),34.);
        float tau=max(d-14.,0.)*haze*density;
        fog=mix(fog,1.-exp(-tau),high);
        airColor*=1.-.53*high*smoothstep(.06,.62,abs(V.z));
        // Sky uses panorama exposure, surfaces use sea. Align the two
        // where precipitation hides the distant terrain completely.
        float horizon=smoothstep(205.,472.,d)*(1.-smoothstep(.046,.30,abs(V.z)));
        if(horizon*outdoor>0.)airColor=mix(airColor,env(-V)/max(1.,sea),horizon*outdoor);
    }
    if(obscure>0.||haze>.008){
        float air=airDensity(vec2(cameraPosition.z,vP.z),mix(63.,21.,obscure));
        float cloudRange=smoothstep(.08,.64,sky);
        float insidePath=(1.-smoothstep(.02,.61,insideEV))+.04;
        float travelled=max(0.,d-mix(3.,.35,min(1.,insidePath)));
        float mass=travelled*haze*(.25+.75*air)*clamp(mix(insidePath,1.,cloudRange),.018,1.);
        fog=1.-exp(-mass);
        airColor=mix(fogColor,env(-V),smoothstep(.06,.46,abs(V.z))*.42);
        airColor*=mix(1.,1./max(.8,sea),smoothstep(.36,.97,fog));
    }
    radiance=mix(radiance,airColor,fog);
    float exterior=1.-.18*insideEV*smoothstep(.46,.88,sky)*neutral;
    vec3 film=radiance*sea*exterior;
    // Shared luminance shoulder preserves the hue of sunlit facades.
    float top=max(film.r,max(film.g,film.b));
    float peak=max(0.,top-1.046);
    film*=1.-.98*peak/max(.04,top)*(1.-1./(1.+.57*peak));
    vec3 outColor=outcol(film);
    #ifndef BASIN
    if(tag==17){
        // Box panes are drawn on both sides. Schlick's approximation per
        // interface is followed by a display-space coating correction. Nearby
        // indoor/outdoor probes preserve transmission in a lit classroom.
        float nv=clamp(abs(dot(N,V)),0.,1.);
        float edge=pow(1.-nv,5.);
        float sealed=step(.985,vColor.a);
        float openSky=smoothstep(.16,.70,sky);
        vec3 viewCell=(cameraPosition-corner)/extent;
        float here=textureLod(probes,clamp(viewCell,vec3(.001),vec3(.999)),0.).r;
        float outdoor=smoothstep(.35,.73,.76*here+.24*sky);
        float bright=outdoor*smoothstep(.11,.67,daylight);
        float f0=mix(.039+.023*metal+.087*bright,.205+.125*bright,sealed);
        float interfaceF=mix(f0,.97,edge);
        float absorb=mix(.165,.61,bright)*vColor.a+.009+.049*bright;
        absorb=clamp(absorb*(1.+.25*(1.-nv)),0.,.92);
        alpha=mix(interfaceF+(1.-interfaceF)*absorb,1.,sealed);
        vec3 body=(vec3(.008,.019,.030)+vColor.rgb*.016)*(.23+.82*daylight);
        vec3 paneBody=outcol(mix(body,airColor,fog)*sea);
        // A bright opening picks up the broad skylight on its outer face.
        // This adds a small diffuse sheen only when seen from a darker room.
        if(outdoor<.92&&daylight>.48&&vColor.a<.48){
            float outside=textureLod(probes,clamp((vP-N*1.87-corner)/extent,vec3(.001),vec3(.999)),0.).r;
            float sheen=(1.-outdoor)*smoothstep(.39,.72,outside)*smoothstep(.48,.85,daylight);
            paneBody=mix(paneBody,vec3(.92,.964,1.),.76*sheen*(1.-smoothstep(.14,.48,vColor.a)));
        }
        vec3 farView=mix(envLit,reflEnv,(.12+.45*openSky)*smoothstep(-.05,.22,R.z));
        vec3 echo=outcol(mix(farView,airColor,fog)*sea);
        float across=dot(vP.xy,abs(N.yx));
        if(grade>1.5&&panePlane.w>.001&&abs(dot(N.xy,panePlane.xy))>.999&&
           abs(dot(vP.xy,panePlane.xy)-panePlane.z)<.118){
            vec4 clip=paneCoords*vec4(vP+paneShift,1.);
            vec2 uv=clip.xy/max(clip.w,.00001)*.5+.5;
            float rim=min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y));
            if(clip.w>.01&&rim>0.){
                vec2 waviness=sin(vec2(across*2.72+vP.z*1.7,vP.z*3.1-across*.36));
                uv+=waviness*.00045;
                vec3 local=textureLod(paneMap,uv,clamp(rough*7.3-.22,.12,2.3)).rgb;
                echo=mix(echo,local,panePlane.w*smoothstep(0.,.034,rim)*.965);
            }
        }
        float bounce=clamp(interfaceF/max(.009,alpha),0.,1.);
        outColor=mix(paneBody,echo*vec3(.908,.965,1.),bounce);
    }
    #endif
    // Local wetness is derived from the open-sky grid. Below roof slabs,
    // window recesses and covered halls there is no continuous water layer.
    if(hasMirror>2.5&&finished&&abs(vP.z-mirrorX)<.039&&polish>.001){
        vec4 clip=mirrorMat*vec4(vP.xy,mirrorX,1.);
        vec2 uv=clip.xy/max(.0001,clip.w)*.5+.5;
        float rim=min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y));
        if(rim>.0){
            float nv=clamp(dot(V,N),.0,1.);
            vec3 maskNormal=mat3(viewMatrix)*vec3(N.xy,0.);
            vec2 offset=maskNormal.xy*(.019+.064*nv);
            float lod=clamp(log2(float(textureSize(mirrorTex,0).x)/820.)+1.38+rough*5.9+nv*.65,1.,5.75);
            vec3 reflected=textureLod(mirrorTex,clamp(uv+offset,.0,1.),lod).rgb;
            float glaze=polish*(.085+.65*pow(1.-nv,3.2))*smoothstep(0.,.051,rim)*(1.-smoothstep(21.,36.,d));
            // The reflection buffer holds display-referred pixels. Approximate
            // the brighter linear radiance of fluorescent strips and windows.
            reflected*=1.+.86*smoothstep(.761,.994,dot(reflected,vec3(.21,.71,.08)));
            outColor=sqrt(mix(outColor*outColor,reflected*reflected,clamp(glaze,.0,.58)));
        }
    }
    if(hasMirror>1.5 && hasMirror<2.5 && tag==16 && abs(vP.x-mirrorX)<.0015 && abs(vN.x)>.96){
        vec4 proj=mirrorMat*vec4(vP,1.);
        vec2 sampleAt=proj.xy/proj.w*.5+.5;
        vec3 image=textureLod(mirrorTex,clamp(sampleAt,.0,1.),.05).rgb;
        outColor=mix(outColor,image*vec3(.975,.997,.992),.963);
    }
    if(hasMirror>.5 && hasMirror<1.5 && ((wetness>.08 && mask>.5 && abs(vP.z)<.265 && tag!=12 && tag!=13) || tag==4)){
        vec4 pr=mirrorMat*vec4(vP.xy,tag==4?.087:.011,1.);
        vec2 uv=pr.xy/pr.w*.5+.5;
        float nv=clamp(dot(V,N),0.,1.);
        float amount=tag==4?.49:wetness*.36;
        float ripple=0.;
        if(rainRate>.04 && d<23.){
            vec2 cell=vP.xy*4.5;
            vec2 co=floor(cell);
            float dt=fract(uTime*2.24+smoothNoise(co*3.44));
            vec2 dx=fract(cell)-(.245+.51*vec2(smoothNoise(co),smoothNoise(co+vec2(23.82,16.453))));
            float ring=length(dx)-dt*.44;
            ripple=sin(ring*51.4)*exp(-abs(ring)*39.)*(1.-dt)*clamp(sqrt(rainRate*.1),.05,1.42);
            #if !defined(BASIN) && !defined(BRANCHES) && !defined(SPRITE)
            // Sheltered paving can be damp but receives no direct impacts.
            if(d<16.&&tag!=4){
                float roof=textureLod(rainHeight,(vP.xy-rainBase)/40.,0.).r;
                ripple*=1.-step(vP.z+.18,roof)*(1.-smoothstep(13.,16.,d));
            }
            #endif
            uv+=dx*.206*ripple;
        }
        float glaze=tag==4?.69:smoothstep(.28,.81,noise*.41+.62*smoothNoise(vP.xy*.83));
        float lod=clamp(2.5+rough*3.4-glaze*2.06-.5*nv,0.,5.);
        vec2 disturb=N.xy*(tag==4?.131:.055*(1.-glaze*.77))*(.48+.52*nv);
        vec3 mirror=textureLod(mirrorTex,clamp(uv+disturb,.0,1.),lod).rgb;
        float b=clamp(min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y))*23.,0.,1.);
        b*=step(.0,pr.w);
        amount=amount*(.13+.68*glaze+1.23*pow(1.-nv,3.1));
        // The planar rain reflection stops rendering at 38 m.
        amount*=1.-wet*smoothstep(32.,38.,player.z);
        outColor=mix(outColor,mirror,clamp(amount*b,.0,.87))+.151*ripple;
        if(tag==4)alpha=max(alpha,.765);
    }
    #ifdef BASIN
    // 1.333 refractive index, shallow stone bed and a reflected environment
    // when the planar image clips. Refraction offsets are measured in metres.
    vec3 transmitted=refract(-V,N,1./1.333);
    vec3 bed=vP+transmitted*((.0165+level)/max(.52,-transmitted.z));
    vec2 grid=(bed.xy-vec2(0.,12.76))/vec2(.47833,.47111);
    vec2 waveGrad=vec2(dFdx(N.x),dFdy(N.y));
    vec2 gridPx=max(vec2(.001),fwidth(grid));
    float focusChange=clamp(dot(waveGrad,1./gridPx)*.25,-.3,.44)*daylight*lightFactor;
    vec3 reflected=outColor;
    if(hasMirror>.5 && hasMirror<1.5){
        vec4 proj=mirrorMat*vec4(vP.xy,.0865+level,1.);
        vec2 uv=proj.xy/proj.w*.5+.5;
        float valid=smoothstep(.0,.053,min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y)));
        vec3 dn=mat3(viewMatrix)*vec3(slope+ripples,0.);
        vec2 sampleAt=clamp(uv+dn.xy*(.376-.158*face),.0,1.);
        vec3 surface=textureLod(mirrorTex,sampleAt,.42+bubbles*2.5).rgb;
        reflected=mix(outcol(env(R)*sea),surface,valid);
        reflected=mix(reflected,outColor,wet*smoothstep(32.,38.,player.z));
    }
    float spec=pow(max(0.,dot(N,H)),892.)*sh;
    float sheen=clamp(waterF+.12+.085*(1.-face)+min(.16,length(slope)*1.25),0.,.97);
    float glint=bubbles*(.39+.57*smoothNoise(vP.xy*205.+uTime*4.57));
    if(poolPixel.x>0.){
        vec4 through=projectionMatrix*viewMatrix*vec4(bed,1.);
        vec2 ratio=clamp(through.xy/through.w*.5+.5,vec2(.001),vec2(.999));
        vec2 lookup=mix(gl_FragCoord.xy*poolPixel,ratio,smoothstep(.065,.28,face));
        vec3 ground=texture2D(poolScene,lookup).rgb;
        vec3 attenuation=exp(-vec3(2.61,.87,.44)*max(.003,.0165+level)/max(.5,-transmitted.z));
        vec3 clear=ground*attenuation*vec3(.927,1.012,1.04)*(1.+focusChange);
        float blend=smoothstep(13.,16.78,length(cameraPosition-vec3(0.,12.76,.087)));
        outColor=mix(mix(clear,reflected,sheen),mix(outColor*vec3(.83,.963,1.),reflected,.73),blend);
        alpha=mix(1.,clamp(.21+sheen+.27*glint,.19,.98),blend);
    }else{
        outColor=mix(outColor*vec3(.83,.963,1.),reflected,.73);
        alpha=clamp(.21+sheen+.27*glint,.19,.98);
    }
    outColor=mix(outColor,vec3(.85,.933,.987)*(.61+.39*daylight),glint);
    // Limited whitewater and light concentration at the crests.
    float ridge=smoothstep(.003,.014,abs(level))*.25+smoothstep(.04,.19,length(slope))*.21;
    outColor+=vec3(.68,.779,.85)*ridge*(.3+.58*daylight)+sunColor*spec*.76;
    #endif
    #ifdef LOCAL_GLOSS
    if(roomOrigin.w<-.5&&alpha>.98&&tag!=17)alpha=d/(5.+d);
    #endif
    gl_FragColor=vec4(outColor,alpha);
}
`;
export const skyVert=/* glsl */`
varying vec3 pointer;
void main(){
    pointer=position;
    vec4 pos=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);
    gl_Position=pos.xyww;
}
`;
export const skyFrag=/* glsl */`
varying vec3 pointer;
uniform float insideEV;
${common}
void main(){
    vec3 dir=normalize(pointer);
    vec3 light=env(dir);
    // The base panorama, moving solar disk and material reflections are kept.
    float noon=smoothstep(.28,.66,sunDir.z)*clearAir(insideEV)*(1.-overcast);
    float forward=smoothstep(-.78,.56,dot(dir,sunDir));
    vec3 tint=mix(vec3(.882,1.51,2.22),vec3(1.68,2.12,2.4),forward);
    light*=mix(vec3(1.),tint,noon*(1.-smoothstep(.058,.495,dir.z))*(1.-.68*smoothstep(.78,1.33,light.r)));
    gl_FragColor=vec4(outcol(light*(1.+insideEV*daylight*.432)),1.);
}`;
export const quadVert=/* glsl */`
varying vec2 coord;
void main(){coord=uv;gl_Position=vec4(position.xy,0.,1.);}
`;
export const composite=/* glsl */`
precision highp float;
varying vec2 coord;
uniform sampler2D frame,distances;
uniform vec2 res;
uniform float clipN,clipF,scale,quality,blink;
uniform vec2 focus;
float depth(vec2 q) {
    float z=texture2D(distances,q).x;
    return (clipN*clipF)/(clipF+(clipN-clipF)*z);
}
float occlusion(float z,vec2 v){
    float a=depth(coord+v);
    float b=depth(coord-v);
    float ax=z-a,bx=z-b;
    float t=length(v*res)*z*scale+.0005;
    float ang=atan(ax/t)+atan(bx/t);
    float range=1.-smoothstep(.33,1.1,max(abs(ax),abs(bx)));
    return clamp(ang*.522-.038,0.,1.)*range;
}
void main(){
    vec2 q=coord,ip=1./res;
    vec3 a=texture2D(frame,q).rgb;
    vec3 l=texture2D(frame,q-vec2(ip.x,0.)).rgb;
    vec3 r=texture2D(frame,q+vec2(ip.x,0.)).rgb;
    vec3 t=texture2D(frame,q+vec2(0.,ip.y)).rgb;
    vec3 b=texture2D(frame,q-vec2(0.,ip.y)).rgb;
    float z=depth(q);
    if(quality>.5 && z<85.){
        float d=clamp(1./(z*scale)*.179,2.,33.);
        float g=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.005838))))*6.2831;
        vec2 off=vec2(cos(g),sin(g)); float ao=0.;
        for(int i=0;i<7;i++){
            float k=(float(i)+.33)/7.;
            vec2 v=off*(1.+d*k*k)*ip;
            ao+=occlusion(z,v);
            off=mat2(-.737,.676,-.676,-.737)*off;
        }
        a*=1.-min(.46,ao*.087);
    }
    // A modest contrast-aware edge filter keeps slender pickets stable.
    vec3 m=(l+r+t+b)*.25;
    float diff=max(length(l-r),length(t-b));
    vec3 rgb=mix(a+(a-m)*.172,(a+m)*.5,smoothstep(.15,.74,diff)*.72);
    rgb+=max(vec3(0.),m-.88)*.106;
    vec2 pos=q-.5;
    rgb*=1.-.217*dot(pos,pos);
    rgb=mix(rgb,vec3(.012,.023,.032),blink);
    gl_FragColor=vec4(rgb,1.);
}`;
