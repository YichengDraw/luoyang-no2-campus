// A single reusable virtual camera for the most visible vertical window bank.
// Geometry comes from the same instanced boxes used for drawing and sliding.
import * as T from 'three';
const {min,max,abs}=Math, V=T.Vector3;
const panes=new Set(['glass','tint','blueglass','shadowglass','gateGlass','te-lightglass',
    'gm_glass','dinerGlass','dinerTint','d_window_glass','d_gallery_glass','bc_glass']);

// Coarse visibility is evaluated only on camera changes. The first axis-aligned
// wall or slab hides panes behind it. Frames and other thin trim do not vote.
function facadeIndex(R){
    const items=[],planes=new Map(),ids=Object.entries(R.table.index);
    const paneIds=new Set(ids.filter(([name])=>panes.has(name)).map(([,i])=>i));
    for(const obj of R.statics.children){
        const g=obj.geometry,inst=g.attributes.it?.data;
        if(obj.userData.d>1||!inst||g.index?.count!==36||inst.stride!==16)continue;
        const a=inst.array;
        for(let k=0;k<a.length;k+=16){
            const x=a[k+12],y=a[k+13],z=a[k+14];
            if(z>38||x< -143||x>175||y< -12||y>370)continue;
            if(abs(a[k+2])+abs(a[k+6])+abs(a[k+8])+abs(a[k+9])>.001||min(abs(a[k]),abs(a[k+1]))>.001)continue;
            const w=abs(a[k])+abs(a[k+4]),l=abs(a[k+1])+abs(a[k+5]),h=abs(a[k+10]);
            const small=min(w,l),large=max(w,l);
            let panel=null;
            if(paneIds.has(a[k+3])){
                if(small>.242||large<.396||h<.34)continue;
                const axis=w<l?'x':'y',coord=w<l?x:y,key=axis+Math.round(coord*10);
                panel=planes.get(key);
                if(!panel){panel={axis,coord,score:0,id:planes.size+1};planes.set(key,panel);}
            }else if(obj.userData.alpha||large<1.18||max(small,h)<.87||min(small,h)<.052)continue;
            items.push([x-w/2,y-l/2,z-h/2,x+w/2,y+l/2,z+h/2,panel?.id||0]);
        }
    }
    // Bounds, first child and a skip offset are laid out in depth-first
    // order. Every failed test jumps over the entire subtree.
    const bounds=new Float32Array(items.length*16);
    let next=0;
    function build(boxes){
        const off=next;
        next+=8;
        if(boxes.length===1){
            bounds.set(boxes[0],off);
        }else{
            const b=[Infinity,Infinity,Infinity,-Infinity,-Infinity,-Infinity,-1];
            for(const q of boxes)for(let i=0;i<3;i++){
                b[i]=min(b[i],q[i]);b[i+3]=max(b[i+3],q[i+3]);
            }
            bounds.set(b,off);
            let a=0;
            for(let j=1;j<3;j++)if(b[j+3]-b[j]>b[a+3]-b[a])a=j;
            const pivot=b[a]+b[a+3],left=[],right=[];
            for(const q of boxes)(q[a]+q[a+3]<pivot?left:right).push(q);
            if(left.length&&right.length){
                build(left);build(right);
            }else{
                const m=boxes.length>>1;
                build(boxes.slice(0,m));build(boxes.slice(m));
            }
        }
        bounds[off+7]=next;
    }
    if(items.length)build(items);
    return {bounds,next,planes:[...planes.values()]};
}

function pick(index,C,preferred){
    const e=C.matrixWorld.elements,f=C.projectionMatrix.elements;
    const {x,y,z}=C.position;
    const {bounds:b,next}=index;
    if(!next)return null;
    for(const p of index.planes){p.score=0;p.l=p.b=1;p.r=p.t=-1;}
    // Small staggered sampling grid. Cover centre and edges in both orientations.
    const cols=C.aspect>=1?22:13,rows=C.aspect>=1?13:22;
    for(let j=0;j<rows;j++)for(let i=0;i<cols;i++){
        const u=(i+.28+.44*(j&1))*2/cols-1,v=(j+.34+.32*(i&1))*2/rows-1;
        const s=u/f[0],r=v/f[5];
        const dx=1/((s*e[0]+r*e[4]-e[8])||1e-10);
        const dy=1/((s*e[1]+r*e[5]-e[9])||1e-10);
        const dz=1/((s*e[2]+r*e[6]-e[10])||1e-10);
        let t=86,which=0;
        for(let k=0;k<next;){
            const x0=(b[k]-x)*dx,x1=(b[k+3]-x)*dx;
            const y0=(b[k+1]-y)*dy,y1=(b[k+4]-y)*dy;
            const z0=(b[k+2]-z)*dz,z1=(b[k+5]-z)*dz;
            const near=max(min(x0,x1),min(y0,y1),min(z0,z1),.08);
            if(near>t||near>min(max(x0,x1),max(y0,y1),max(z0,z1))){
                k=b[k+7];continue;
            }
            if(b[k+6]>=0){t=near;which=b[k+6];}
            k+=8;
        }
        const hit=which?index.planes[which-1]:null;
        if(hit&&abs(C.position[hit.axis]-hit.coord)>.17){
            hit.score+=(1.15-.32*(u*u+v*v))*(1-.62*T.MathUtils.smoothstep(t,38,86));
            hit.l=min(hit.l,-u);hit.r=max(hit.r,-u);hit.b=min(hit.b,v);hit.t=max(hit.t,v);
        }
    }
    let score=6.3,best=null;
    for(const p of index.planes){
        const s=p.score*(p===preferred?1.32:1);
        if(s>score){score=s;best=p;}
    }
    return best;
}

// The near clip plane coincides with the viewer-facing side of the glass.
// This keeps the wall behind it, the pane itself, and its own sash out of the
// reflection. Other buildings keep their windows and the regular sky fallback.
export function reflect(C,M,n,d,bounds,pad=.126){
    const dir=C.getWorldDirection(new V()).reflect(n);
    M.position.copy(C.position).addScaledVector(n,2*(d-n.dot(C.position)));
    M.up.set(0,1,0).applyQuaternion(C.quaternion).reflect(n);
    M.lookAt(dir.add(M.position));M.updateMatrixWorld();
    const plane=new T.Plane(n.clone(),-d-pad).applyMatrix4(M.matrixWorldInverse);
    const p=new T.Vector4(...plane.normal.toArray(),plane.constant);
    const f=M.projectionMatrix.copy(C.projectionMatrix).elements;
    // Overscan allows a short turn without a redraw or clipped image edges.
    // Mirroring reverses horizontal screen coordinates. Only draw the
    // portion of the world falling on this window, plus an overscan border.
    if(bounds){
        const l=max(-1.11,bounds.l-.30),r=min(1.11,bounds.r+.30);
        const b=max(-1.11,bounds.b-.37),t=min(1.11,bounds.t+.37);
        f[0]*=2/(r-l);f[5]*=2/(t-b);
        f[8]=(l+r)/(r-l);f[9]=(b+t)/(t-b);
    }else{f[0]*=.90;f[5]*=.90;}
    const q=new T.Vector4((Math.sign(p.x)+f[8])/f[0],(Math.sign(p.y)+f[9])/f[5],-1,(1+f[10])/f[14]);
    const denom=p.dot(q);
    if(denom<.001)return false;
    p.multiplyScalar(2/denom);
    f[2]=p.x;f[6]=p.y;f[10]=p.z+1;f[14]=p.w;
    M.projectionMatrixInverse.copy(M.projectionMatrix).invert();
    return true;
}

export class GlassReflection {
    constructor(R){
        this.R=R;
        this.camera=new T.PerspectiveCamera();
        this.eye=new V();this.rotation=new T.Quaternion();
        this.pickEye=new V();this.pickRotation=new T.Quaternion();
        this.normal=new V();
        this.refresh=this.scan=-1;
        this.renders=0;
    }
    clear(){
        const u=this.R.u;
        u.panePlane.value.w=0;u.paneMap.value=null;
    }
    dispose(){
        this.clear();
        this.target?.dispose();this.target=null;this.chosen=null;this.last=null;this.scan=-1;
    }
    draw(instant){
        const {R}=this,{grade,u,camera:C,time,r}=R;
        if(grade<2||u.hasMirror.value===2||R.studio?.live||C.position.z>51)return;
        this.index??=facadeIndex(R);
        const dot=q=>abs(q.dot(C.quaternion));
        const p=C.position,move=this.pickEye.distanceToSquared(p),turn=dot(this.pickRotation);
        if(instant||this.scan<0||move>2.25||turn<.996||this.pickFov!==C.fov||this.aspect!==C.aspect||
           (time-this.scan>.123&&(move>.0016||turn<.99998))){
            C.updateMatrixWorld();
            this.chosen=pick(this.index,C,instant?null:this.chosen);
            this.pickEye.copy(p);this.pickRotation.copy(C.quaternion);this.pickFov=C.fov;this.aspect=C.aspect;this.scan=time;
        }
        const panel=this.chosen;
        if(!panel)return;
        const {axis,coord}=panel,delta=p[axis]-coord,sign=Math.sign(delta);
        if(abs(delta)<.13)return;
        const n=this.normal.setScalar(0);n[axis]=sign;
        const d=coord*sign;
        const side=grade===3?.58:.46,cap=grade===3?1536:1024;
        const s=min(side,cap/max(R.main.width,R.main.height));
        const w=max(8,Math.round(s*R.main.width)),h=max(8,Math.round(s*R.main.height));
        const target=this.target??=new T.WebGLRenderTarget(w,h,{minFilter:T.LinearMipmapLinearFilter,generateMipmaps:true});
        const resized=target.width!==w||target.height!==h;
        if(resized)target.setSize(w,h);
        const age=time-this.refresh,dist=this.eye.distanceToSquared(p);
        const changed=dist>.0009||dot(this.rotation)<.99966;
        if(instant||resized||this.last!==panel||this.sign!==sign||this.fov!==C.fov||
            dist>.34||dot(this.rotation)<.9989||age>.345||(R.moved&&age>.090)||
            (changed&&age>(grade===3?.038:.061))){
            const M=this.camera;
            if(!reflect(C,M,n,d,panel))return;
            u.paneCoords.value.multiplyMatrices(M.projectionMatrix,M.matrixWorldInverse);
            const mirror=u.hasMirror.value,hidden=[];
            u.hasMirror.value=0;R.effects.visible=false;
            // The reflected viewport is smaller and contributes only part of
            // the glass colour. Keep nearby activity and structural outlines,
            // omitting small fixtures and separate door draws in distant blocks.
            const range=grade===3?1.56:1;
            for(const mesh of R.statics.children){
                const {d,branches,tree}=mesh.userData;
                if(!mesh.visible||!d||branches||tree)continue;
                const s=mesh.geometry.boundingSphere;
                if(d===1&&s.center.distanceToSquared(p)<(s.radius+23*range)**2)continue;
                hidden.push(mesh);mesh.visible=false;
            }
            if(R.moving)for(const o of R.moving.children){
                if(!o.visible)continue;
                const k=o.userData.kind;
                const limit=k==='slide'?105:k==='door'?35:k==='bicycle'?28:14;
                if(o.position.distanceToSquared(p)>(limit*range)**2){
                    hidden.push(o);o.visible=false;
                }
            }
            r.setRenderTarget(target);r.render(R.scene,M);r.setRenderTarget(null);
            for(const obj of hidden)obj.visible=true;
            R.effects.visible=true;u.hasMirror.value=mirror;
            this.eye.copy(p);this.rotation.copy(C.quaternion);
            this.refresh=time;this.last=panel;this.sign=sign;this.fov=C.fov;this.renders++;
        }
        // Translate cached rays toward the reflected eye as the user walks.
        // The next capture resolves parallax for irregular distances.
        const depth=R.indoor>.65?4:17;
        u.paneShift.value.copy(this.eye).sub(p).reflect(n).multiplyScalar(depth/(depth+abs(delta)));
        u.panePlane.value.set(n.x,n.y,d,T.MathUtils.smoothstep(panel.score,4,12));
        u.paneMap.value=target.texture;
    }
}
