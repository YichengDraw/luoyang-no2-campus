// Orthographic, local height mask for diffuse shadows under furniture. The
// screen-space pass cannot see the desk canopy above a chair from eye level.
// Four bands are convolved at increasing penumbra radii using the mip chain.
import * as T from 'three';
const {abs,min,max,round}=Math, side=24;
const vertexShader=/*glsl*/`
#ifdef BATCH
attribute vec4 ix,iy,iz,it;
#endif
uniform vec4 floorTile;
varying float height;
void main(){
    vec3 p=position;
#ifdef BATCH
    if(iy.w!=0.)p.xy*=mix(1.,abs(iy.w),sign(iy.w)*p.z+.5);
    p=mat3(ix.xyz,iy.xyz,iz.xyz)*p+it.xyz;
#endif
    vec3 pos=(modelMatrix*vec4(p,1.)).xyz;
    height=pos.z-floorTile.z;
    gl_Position=vec4((pos.xy-floorTile.xy)*floorTile.w*2.,height-1.,1.);
}`;
const fragmentShader=/*glsl*/`
varying float height;
void main(){
    if(height<.026)discard;
    vec4 dz=(height-vec4(.043,.201,.622,1.187))/vec4(.081,.253,.422,.695);
    gl_FragColor=clamp(1.36-abs(dz),0.,1.);
}`;
function stencil(batch){
    return new T.ShaderMaterial({vertexShader,fragmentShader,defines:batch?{BATCH:1}:{},
        side:T.DoubleSide,forceSinglePass:true,transparent:true,depthTest:false,depthWrite:false,
        blending:T.CustomBlending,blendEquation:T.MaxEquation,blendSrc:T.OneFactor,blendDst:T.OneFactor});
}
function floors(solids){
    const list=[];
    for(let {k,scale:s,pos:p,q} of solids){
        if(k!=='b'||s.x*s.y<3.6||min(s.x,s.y)<.83||s.z>1.32||abs(q.x)+abs(q.y)>.001)continue;
        const a=abs(1.-2.*q.z*q.z),b=abs(2.*q.z*q.w);
        list.push([p.x,p.y,p.z+.5*s.z,.5*(s.x*a+s.y*b),.5*(s.x*b+s.y*a)]);
    }
    return list;
}
function level(rows,p){
    let best=-1e4,err=2.1;
    for(const a of rows){
        let h=p.z-a[2];
        if(h<.53||h>3.42)continue;
        let delta=abs(h-1.635)+max(0,abs(a[0]-p.x)-a[3])*.55+max(0,abs(a[1]-p.y)-a[4])*.55;
        if(delta<err){best=a[2];err=delta;}
    }
    return best;
}
export class ContactLight{
    constructor(engine){
        this.engine=engine;
        this.maps=[stencil(false),stencil(true)];
        this.tile=new T.Vector4(0,0,-1e4,0);
        engine.u.floorTile={value:this.tile};engine.u.floorMask={value:null};
        for(let m of this.maps)m.uniforms={floorTile:engine.u.floorTile};
        this.cam=new T.OrthographicCamera(-side/2,side/2,side/2,-side/2,.001,2.1);
        this.saved=new T.Color();
    }
    clear(){
        this.tile.w=0;this.engine.u.floorMask.value=null;
        this.target?.dispose();this.target=null;
    }
    draw(reset){
        const {r,scene,grade,statics,moving,sky,effects,camera,u,time,moved}=this.engine;
        if(grade<2)return;
        const p=camera.position,t=this.tile;
        if(p.z>27){t.w=0;return;}
        const changed=!t.w||abs(t.x-p.x)>2.53||abs(t.y-p.y)>2.53;
        if(reset||changed||abs(p.z-this.eyeZ)>.195){
            this.rows??=floors(this.engine.campus.solids);
            const z=level(this.rows,p);
            this.eyeZ=p.z;
            if(z< -500){t.w=0;return;}
            if(abs(z-t.z)>.024){t.z=z;reset=true;}
        }
        this.dirty=this.dirty||moved;
        if(!reset&&!changed&&!(this.dirty&&time-this.last>.134))return;
        this.last=time;this.dirty=false;
        const n=grade===3?1536:1024;
        const snap=side*32/n;
        t.set(round(p.x/snap)*snap,round(p.y/snap)*snap,t.z,1/side);
        if(!this.target){
            this.target=new T.WebGLRenderTarget(n,n,{depthBuffer:false,stencilBuffer:false,
                minFilter:T.LinearMipmapLinearFilter,generateMipmaps:true});
            this.target.texture.generateMipmaps=true;
        }
        this.cam.position.set(t.x,t.y,t.z+2.05);
        sky.visible=effects.visible=false;
        const excluded=[],swap=[];
        for(let mesh of statics.children){
            if(!mesh.visible)continue;
            let d=mesh.userData;
            if(d.alpha||d.tree||d.branches){mesh.visible=false;excluded.push(mesh);continue;}
            const g=mesh.geometry;
            swap.push(mesh);mesh.material=this.maps[g.attributes.it?1:0];
        }
        for(let o of moving.children)if(o.visible)for(let mesh of o.children)if(mesh.visible){
            if(mesh.userData.alpha||!mesh.userData.face){mesh.visible=false;excluded.push(mesh);continue;}
            swap.push(mesh);mesh.material=this.maps[0];
        }
        const alpha=r.getClearAlpha();r.getClearColor(this.saved);
        r.setClearColor(0,0);
        r.setRenderTarget(this.target);r.render(scene,this.cam);r.setRenderTarget(null);
        r.setClearColor(this.saved,alpha);
        sky.visible=effects.visible=true;
        for(let m of swap)m.material=m.userData.face;
        for(let m of excluded)m.visible=true;
        u.floorMask.value=this.target.texture;
    }
}
