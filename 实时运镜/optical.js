// Mount on the temporary in-browser camera only. All scene geometry stays intact.
(() => {
const G=window.game, R=G.R, L=R.lens, u=L.u;
const replace=(material,needle,text)=>{
    if(!material.fragmentShader.includes(needle))throw Error('Missing shader anchor '+needle);
    material.fragmentShader=material.fragmentShader.replace(needle,text);
    material.needsUpdate=true;
};
const begin=window.beginFilm;
const draw=R.contact.draw.bind(R.contact),original=R.camera.position.clone();
let tile,cut;
R.contact.draw=function(reset){
    if(!tile)return draw(reset);
    if(tile==='off'){this.tile.w=0;return}
    // A single 24 m orthographic projector covers the full dolly path.
    const p=R.camera.position;
    original.copy(p);
    p.fromArray(tile);
    try{draw(reset||cut)}finally{p.copy(original);cut=false}
};
window.beginFilm=(game,c)=>{
    begin(game,c);
    if(window.filmDetail&&c.name==='director'){
        // Refresh both in-room camera feeds with sufficient resolution
        // for the two displays to fill the frame without stair-stepped edges.
        R.studio.draw(true);
        if(!R.studio.live)throw Error('Missing observation-room screens');
        for(const {target} of R.studio.live.pairs){
            target.setSize(3072,1728);
            target.samples=4;
            target.texture.anisotropy=8;
        }
        R.studio.draw(true);
    }
    cut=true;
    tile=c.name==='track'?'off':(['gym_high','teach_corridor'].includes(c.name)?c.frames[Math.floor(c.frames.length/2)]:null);
};
if(!window.filmOptics)return;
u.filmGain={value:0};
u.filmFocus={value:1};
u.filmGlass={value:0};
for(const target of L.buffers){
    target.dispose();
    target.texture.generateMipmaps=true;
    target.texture.minFilter=L.halo.texture.minFilter;
}
replace(L.resolve,'uniform float showWindow;', 'uniform float showWindow,filmGlass;');
replace(L.resolve,'if(showWindow>.5){','if(showWindow>.5&&filmGlass<.5){');
const decl=`
uniform sampler2D previous,halo,wetWindow;
uniform float filmGain,filmFocus,filmGlass,showWindow;
float signedCircle(float z){return filmGain*(1.-filmFocus/max(.012,z));}
// Fit a deterministic circular pupil with depth-aware visibility. Far defocus
// cannot sample across the silhouette of a nearer focused subject.
vec3 filmBokeh(vec2 q,vec3 c){
    float z=linearZ(q);
    float r0=signedCircle(z);
    float r=min(abs(r0),res.x*.042);
    if(r<.41)return c;
    float count=r<2.2?12.:r<6.?24.:r<13.?39.:66.;
    float lod=max(0.,log2(max(.01,r*1.12/sqrt(count))));
    float spacing=1./count;
    vec2 rotation=vec2(.872865,.487961);
    vec3 sum=c*c*.84;
    float amount=.84;
    for(int i=0;i<66;i++){
        float idx=float(i)+.5;
        if(idx>=count)break;
        float dx=r*sqrt(idx*spacing);
        vec2 uv=clamp(q+rotation*(dx/res),vec2(.00001),vec2(.99999));
        float t=linearZ(uv),other=signedCircle(t);
        float w=1.-smoothstep(.18,1.,(dx-abs(other))/max(1.,r*.095));
        // Outside the near silhouette, integrate the revealed background.
        if(t>z&&r0<0.)w=1.;
        if(t<z&&r0>0.&&other<r0*.47)w*=smoothstep(.12,1.,abs(other)/max(1.,r));
        vec3 v=textureLod(previous,uv,lod).rgb;
        sum+=v*v*w;amount+=w;
        rotation=mat2(-.737368879,.675490294,-.675490294,-.737368879)*rotation;
    }
    return mix(c,sqrt(max(vec3(0.),sum/amount)),smoothstep(.41,1.42,r));
}
`;
replace(L.finish,'uniform sampler2D previous,halo;',decl);
const insert=`
    if(filmGain>0.)c=filmBokeh(q,c);
    if(filmGlass>.5&&showWindow>.5){
        vec4 drops=texture2D(wetWindow,q);
        c=c*(1.-drops.a)+drops.rgb;
    }
    c*=1.-.132*dot(q-.5,q-.5);
`;
replace(L.finish,'c*=1.-.132*dot(q-.5,q-.5);',insert);
window.aimFilm=(game,c,j,frame)=>{
    const f=.018/Math.tan(frame[6]*Math.PI/360);
    let d=frame[7];
    if(window.filmKeys&&c.name==='piano'){
        // Follow the nearest key on the keyboard as the camera crosses the stage.
        const p=game.sim.piano;
        const target=p.origin.clone().fromArray(frame,3);
        const local=Math.min(.56,Math.max(-.56,target.sub(p.origin).dot(p.X)));
        const mark=p.point(local,-.059,.773);
        d=mark.sub(R.camera.position).dot(R.camera.getWorldDirection(target));
    }
    u.filmFocus.value=d;
    u.filmGlass.value=c.name==='glassfall'?1:0;
    u.filmGain.value=c.f&&d?R.main.width*f*f/(.072*c.f*d):0;
    if(c.name==='lab_taps'){
        for(const b of c.station.ports)if(b.shape)b.shape.mesh.material.depthWrite=true;
    }
};
})();
