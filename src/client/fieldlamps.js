import * as T from 'three';

// The last texel sits outside the feathered edge. It lets older archives
// with only architectural charts keep their last layer and original shader.
export function pitchLayer(patterns){
    const {data:a,depth}=patterns.image,i=a.length-4;
    return a[i]===70&&a[i+1]===76&&a[i+2]===68&&a[i+3]===49?depth-1:-1;
}

export const fieldGLSL=/* glsl */`
uniform float pitchLayer;
vec3 fieldRadiance(vec3 p,vec3 n){
    // The two semicircles, two straights and the extension of the home straight.
    if(p.x<73. || p.x>183. || p.y<99. || p.y>301. || p.z<-.24 || p.z>4.5)return vec3(0.);
    float r=length(vec2(p.x-126.,max(0.,abs(p.y-200.)-42.195)));
    float apron=1.-smoothstep(47.2,56.5,r);
    float sprint=(1.-smoothstep(6.3,10.5,abs(p.x-83.8)))*(1.-smoothstep(65.,71.,abs(p.y-204.4)));
    float mask=max(apron,sprint)*smoothstep(73.,77.,p.x)*(1.-smoothstep(2.63,4.5,p.z));
    if(mask<=0.)return vec3(0.);
    vec2 st=(p.xy-vec2(68.,72.))/vec2(128.,256.);
    vec4 v=textureLod(patterns,vec3(st,pitchLayer),0.);
    float total=v.a*v.a*36.;
    vec3 moment=vec3((v.gb*2.-1.)*total,v.r*v.r*12.);
    // The vertical field is accurate at the playing surface. A diffuse lobe
    // fills in curved posts when opposing banks cancel in the first moment.
    float side=.25*total*(1.-abs(n.z));
    float irradiance=max(0.,dot(moment,n)*mix(.55,1.,abs(n.z)))+side;
    return vec3(.921,.946,1.)*(.103*mask*irradiance);
}
`;

// One indexed draw for the entire bank. Lenses remain real opaque surfaces.
// The additive aureole is depth tested at the fixture, in front of its glass.
export function attachFloodHalos(R,lights){
    const positions=[],uv=[],axes=[],power=[],indices=[];
    for(const [x,y,z,q,,,,when,rz] of lights){
        if(!when.startsWith('field:'))continue;
        const [,tilt,spread]=when.split(':').map(Number),el=tilt*Math.PI/180;
        const cone=Math.cos(spread*Math.PI/360),i=positions.length/3;
        for(const [s,t] of [[-1,-1],[1,-1],[1,1],[-1,1]]){
            positions.push(x,y,z);uv.push(s,t);
            axes.push(Math.sin(rz)*Math.cos(el),-Math.cos(rz)*Math.cos(el),-Math.sin(el),cone);
            power.push(Math.sqrt(q/1300));
        }
        indices.push(i,i+1,i+2,i,i+2,i+3);
    }
    if(!indices.length)return null;
    const g=new T.BufferGeometry();
    for(const [key,array,size] of [['position',positions,3],['uv',uv,2],['axis',axes,4],['strength',power,1]]){
        g.setAttribute(key,new T.Float32BufferAttribute(array,size));
    }
    g.setIndex(indices);
    const m=new T.ShaderMaterial({
        uniforms:{lampFactor:R.u.lampFactor,haze:R.u.haze,daylight:R.u.daylight},
        transparent:true,blending:T.AdditiveBlending,depthTest:true,depthWrite:false,
        vertexShader:`
            attribute vec4 axis;attribute float strength;
            uniform float lampFactor,haze,daylight;
            varying vec2 offset;varying float light;
            void main(){
                vec3 v=cameraPosition-position;
                float d=max(.001,length(v));
                float cosine=dot(v/d,axis.xyz);
                float beam=smoothstep(axis.w-.055,1.,cosine)+.086*smoothstep(.38,.97,cosine);
                float range=smoothstep(.12,1.6,d)*(1.-smoothstep(114.,157.,d));
                vec3 edge=smoothstep(vec3(0.),vec3(8.,11.,5.),
                    vec3(78.-abs(cameraPosition.x-129.),133.5-abs(cameraPosition.y-192.5),30.-cameraPosition.z));
                range*=edge.x*edge.y*edge.z;
                float gain=lampFactor*(1.-smoothstep(.15,.82,daylight)*.8);
                light=gain*beam*strength*range*exp(-haze*d)/(1.+d*d/3721.);
                vec4 p=modelViewMatrix*vec4(position,1.);
                p.xy+=uv*min(.58+min(d*.029,2.35),d*.25);
                p.z+=min(d*.04,.092);
                gl_Position=projectionMatrix*p;
                offset=uv;
            }`,
        fragmentShader:`
            varying vec2 offset;varying float light;
            void main(){
                vec2 t=offset*offset;
                float r=t.x+t.y;
                float halo=.68*exp(-20.*r)+.216*exp(-5.75*r);
                float streak=.129*exp(-6.*t.x-1830.*t.y);
                gl_FragColor=vec4(vec3(.856,.926,1.)*(halo+streak)*light,1.);
            }`
    });
    const mesh=new T.Mesh(g,m);mesh.renderOrder=203;mesh.name='田径场 · 投光灯';
    R.effects.add(mesh);
    return mesh;
}
