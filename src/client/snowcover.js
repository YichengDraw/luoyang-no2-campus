import * as T from 'three';
import {WaterBalance,Tracks,LOCALE,N,CELL,RANGE} from './snowpack.mjs';

// One extra 2D texture. Far BA contains rainfall interception and drainage,
// close RG holds shoe and tyre relief. The sun visibility value is reused
// from the existing shadow pass. No second plane, new camera or draw call.
const uniforms=/* glsl */`
uniform sampler2D snowMap;
uniform vec4 windRef;
uniform vec4 surfaceWater; // mode, SWE, ambient losses, sunlit losses (mm)
uniform vec4 snowWindow;   // x, y, metres per window, texel side in metres
uniform vec4 catchment;    // x, y, inverse span, neutral relief code
float wetFilm(float cover,float low,float direct){
    float water=(.074+.232*low)*(1.-.72*cover)-.032-surfaceWater.z-surfaceWater.w*direct;
    return smoothstep(-.021,.103,water);
}
vec2 readGround(vec2 p){
    vec2 st=(p-catchment.xy)*catchment.z;
    if(any(lessThan(st,vec2(.001)))||any(greaterThan(st,vec2(.999))))return vec2(0.,.5);
    return textureLod(snowMap,st,0.).ba;
}
// Relief only affects the surface that was actually stepped on. Signed
// heights include weak pushed-up shoulders and compressed tread grooves.
float printNormal(vec3 p,vec3 view,float depth,inout vec3 N){
    if(snowWindow.z<.001||abs(p.z)>.337)return 0.;
    vec2 st=(p.xy-snowWindow.xy)/snowWindow.z;
    float box=max(abs(st.x-.5),abs(st.y-.5));
    if(box>.495)return 0.;
    vec2 rg=textureLod(snowMap,st,0.).rg;
    float zero=catchment.w;
    float pressure=(rg.r-zero)/(1.-zero);
    if(abs(pressure)<.0008)return 0.;
    float floorZ=(rg.g*255.-128.)/240.;
    float weight=(1.-smoothstep(.021,.054,abs(floorZ-p.z)))*(1.-smoothstep(.389,.495,box));
    if(weight<.001)return 0.;
    // A shallow relief ray, bracketed from the original snow surface.
    // Only pixels inside the compressed patch pay for this search.
    float sink=min(.027,.008*depth);
    if(pressure>.047 && view.z>.15 && grade>.5){
        vec2 slide=-(view.xy/max(.37,view.z))*(sink/snowWindow.z);
        float a=0.,b=1.;
        for(int k=0;k<4;k++){
            float t=(a+b)*.5;
            float z=textureLod(snowMap,st+slide*t,0.).r;
            if(z>zero+t*(1.-zero))a=t;
            else b=t;
        }
        st+=slide*(a+b)*.5;
        pressure=(textureLod(snowMap,st,0.).r-zero)/(1.-zero);
    }
    vec2 delta=vec2(snowWindow.w/snowWindow.z,0.);
    float sx=textureLod(snowMap,st+delta.xy,0.).r-textureLod(snowMap,st-delta.xy,0.).r;
    float sy=textureLod(snowMap,st+delta.yx,0.).r-textureLod(snowMap,st-delta.yx,0.).r;
    N=normalize(N+vec3(vec2(sx,sy)*(weight*sink/(2.*snowWindow.w*(1.-zero))),0.));
    return pressure*weight;
}
`;
const surface=/* glsl */`
    if(surfaceWater.x>.5 && N.z>.18 && sky>.31 && !finished && tag!=1 && tag!=4 &&
       !(vP.z<.148 && abs(vP.x)<3.036 && abs(vP.y-12.76)<2.216)){
        float cover=0.;
        vec2 soil=readGround(vP.xy);
        if(d<16.){
            float top=vP.z+.10;
            vec2 u=(vP.xy-rainBase)/40.;
            float center=step(top,textureLod(rainHeight,u,0.).r);
            cover=center;
            if(surfaceWater.x<1.5 && vP.z<2.6 && grade>.5){
                // Under a canopy the edge is neither a straight line nor
                // equally sheltered on both sides. Keep the rough margin
                // world-locked, with shorter drift in still air.
                vec2 upwind=windRef.xy*min(.42,.037*windRef.z);
                float r=.081+.12*soil.y+.094*smoothNoise(vP.xy*5.62);
                vec2 e=vec2(r,.28*r),f=vec2(-e.y,e.x);
                vec2 q=u-upwind/56.;
                center=step(top,textureLod(rainHeight,q,0.).r);
                float a=step(top,textureLod(rainHeight,q+e/40.,0.).r);
                float b=step(top,textureLod(rainHeight,q-e/40.,0.).r);
                float c=step(top,textureLod(rainHeight,q+f/40.,0.).r);
                float z=step(top,textureLod(rainHeight,q-f/40.,0.).r);
                vec2 axis=(a-b)*e+(c-z)*f;
                cover=center;
                if(dot(axis,axis)>.0001){
                    // Estimate distance to the overhang edge. This avoids
                    // quantised bands from counting covered samples.
                    vec2 probe=axis*((1.-2.*center)/40.);
                    float lo=0.,hi=1.;
                    for(int j=0;j<4;j++){
                        float mid=(lo+hi)*.5;
                        if(step(top,textureLod(rainHeight,q+probe*mid,0.).r)==center)lo=mid;
                        else hi=mid;
                    }
                    float edge=(lo+hi)*(center-.5);
                    edge+=(smoothNoise(vP.xy*13.1)-.5)*.32;
                    cover=smoothstep(-1.,1.,edge);
                }
            }
            cover*=1.-smoothstep(12.,16.,d);
        }
        float canopy=soil.x*(1.-smoothstep(1.3,3.5,vP.z));
        if(surfaceWater.x>1.5){
            float film=wetFilm(canopy,soil.y,sh*(1.-.54*canopy));
            wetness*=film*(1.-.925*cover);
        }else{
            float exposed=(1.-cover)*smoothstep(.38,.79,sky);
            float upward=smoothstep(.31,.89,N.z+min(.105,.035*surfaceWater.y));
            if(exposed*upward>.016){
                float patchy=smoothNoise(vP.xy*.93);
                float bumps=smoothNoise(vP.xy*4.89);
                float grain=mix(smoothNoise(vP.xy*21.8),.5,smoothstep(7.,27.,d));
                float fall=surfaceWater.y*(1.-.89*canopy);
                bool soft=tag==12||tag==13;
                float roof=smoothstep(2.,4.8,vP.z);
                float hot=soft?.24:mix(.81,1.39,roof);
                float heat=(surfaceWater.z+surfaceWater.w*sh*(1.-canopy*.54))*hot;
                // Snow first persists on colder lawn and in surface lows.
                // The fractional cover avoids a sharp white cutoff at melt.
                float melt=hot*(.46+.33*(soil.y-.5))+.26*roof*(1.-patchy);
                float depth=fall-heat-melt+.71*(patchy-.5)+.37*(bumps-.5)+.27*(grain-.5);
                float white=exposed*upward*smoothstep(-.136,.906,depth);
                if(white>.002){
                    vec3 ice=vec3(.797,.838,.885)*(.959+.072*(grain-.5)+.035*patchy+.021*bumps);
                    float compact=0.;
                    if(d<7. && N.z>.75)compact=printNormal(vP,V,max(0.,depth),N);
                    float crush=max(0.,compact);
                    if(d<5.5 && grade>.5){
                        float detail=1.-smoothstep(1.6,5.5,d);
                        float crystal=textureLod(snowMap,fract(vP.xy*.4617),0.).a;
                        float clump=textureLod(snowMap,fract(vP.xy*.0876),0.).a;
                        float sparkle=smoothstep(.89,.992,crystal)*(.08+.09*sh);
                        float grit=detail*(.159*(crystal-.5)+.071*(clump-.5)+sparkle);
                        ice+=vec3(grit)*(1.+.41*crush);
                    }
                    ice*=1.-vec3(.511,.457,.393)*crush;
                    ice+=max(0.,-compact)*.49;
                    // Compacted slush can expose patches of the substrate
                    // through a thin layer. The deep pack remains brighter.
                    white*=1.-crush*mix(.79,.28,smoothstep(.39,2.89,depth));
                    base=mix(base,ice,white);
                    rough=mix(rough,.81-.331*crush,white);
                    metal*=1.-white;
                    fresnel*=1.-.62*white;
                    wetness*=1.-white;
                }
            }
        }
    }
`;

export function withSnow(src){
    const start=src.indexOf('#ifndef BASIN\n    if(groundIce>');
    const end=src.indexOf('    if(tag==3||tag==8)wetness',start);
    const shadow='    float sh=1.;\n    if((ndl>.001||tag==3) && daylight>.039)sh=campusShadow(vP,sunPlane);';
    if(start<0||end<0||!src.includes(shadow))throw Error('Unrecognized weather shader');
    const head=src.slice(0,start).replace('void main(){',uniforms+'\nvoid main(){');
    return head+shadow.trimStart().replace('ndl>.001','dot(N,sunDir)>.001')+surface+
        src.slice(end).replace(shadow,'');
}

export class SnowCover {
    constructor(R,flora){
        this.R=R;this.flora=flora;this.balance=new WaterBalance();
        this.u={snowMap:{value:null},snowWindow:{value:new T.Vector4(0,0,0,CELL)},
            catchment:{value:new T.Vector4(...LOCALE)},surfaceWater:{value:new T.Vector4(0,0,0,0)}};
    }
    prepare(){
        this.tracks=new Tracks(this.flora);this.flora=null;
        const tex=new T.DataTexture(this.tracks.data,N,N,T.RGBAFormat,T.UnsignedByteType);
        tex.minFilter=tex.magFilter=T.LinearFilter;
        tex.needsUpdate=true;this.u.snowMap.value=tex;
    }
    update(pos){
        const R=this.R,w=R.weather,b=this.balance;
        if(!w||(!b.mode&&w.snow<=0&&w.id!=='after'))return false;
        const reset=b.advance(w,R.u.sunDir.value.z,R.u.daylight.value);
        if(b.mode&&!this.tracks)this.prepare();
        if(reset)this.tracks?.reset();
        this.active=b.mode===1;this.after=b.mode===2;
        this.u.surfaceWater.value.set(b.mode,b.depth,b.ambient,b.sun);
        if(this.active)this.tracks.move(pos.x,pos.y,b.storm);
        else this.u.snowWindow.value.z=0;
        return reset;
    }
    upload(){
        const t=this.tracks;
        this.u.snowWindow.value.set(t.x,t.y,t.touched.length?RANGE:0,CELL);
        if(t.dirty){
            this.u.snowMap.value.needsUpdate=true;
            t.dirty=false;
        }
    }
    film(x,y,direct){
        const t=this.tracks,canopy=t.sample(x,y,2);
        return this.balance.film(canopy,t.sample(x,y,3),direct*(1-.54*canopy));
    }
    exposed(x,y,z){
        if(z<.148&&Math.abs(x)<3.036&&Math.abs(y-12.76)<2.216)return false;
        const u=this.R.u,origin=u.rainBase.value,image=u.rainHeight.value.image;
        const i=Math.floor((x-origin.x)*image.width/40),j=Math.floor((y-origin.y)*image.height/40);
        if(i<0||j<0||i>=image.width||j>=image.height)return false;
        return image.data[i+image.width*j]<=z+.10;
    }
    contact(kind,x,y,z,yaw,dx,dy,part){
        const t=this.tracks,b=this.balance;
        const depth=b.depth*(1-.89*t.sample(x,y,2));
        if(kind==='step')t.foot(x,y,z,yaw,part,b.storm,depth);
        else t.wheel(x,y,z,dx,dy,part,b.storm,depth);
    }
    dispose(){this.u.snowMap.value?.dispose();}
}
