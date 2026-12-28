import * as T from 'three';
const {abs,min,max}=Math;
const capacity=.56;
// Only static, sealed faces from the permanent layer may block a ray.
// Perforated panels, nets, foliage, labels, doors and windows never do.
// Each plane lies strictly inside a static opaque box. Other draw passes
// retain the unmodified objects and draw order.
function walls(R){
    const planes=[],tags=R.table.tex.image.data,row=tags.length/3;
    for(const o of R.statics.children){
        if(o.userData.d||o.userData.alpha||o.userData.tree||o.userData.pool)continue;
        const g=o.geometry,data=g.attributes.it?.data;
        if(g.index?.count!==36||!data||data.stride!==16)continue;
        const a=data.array;
        for(let i=0;i<a.length;i+=16){
            const j=a[i+3]*4;
            const tag=tags[j+2*row];
            if(tags[j+3]<.999||(tag!==0&&(tag<18||tag>22)))continue;
            if(abs(a[i+2])+abs(a[i+6])+abs(a[i+8])+abs(a[i+9])>.0001||min(abs(a[i])+abs(a[i+5]),abs(a[i+1])+abs(a[i+4]))>.0001)continue;
            const w=abs(a[i])+abs(a[i+4]),d=abs(a[i+1])+abs(a[i+5]),h=abs(a[i+10]);
            if(min(w,d,h)<.045||max(w*d,w*h,d*h)<2.)continue;
            const s=[w,d,h],p=[a[i+12],a[i+13],a[i+14]];
            const axis=w<=min(d,h)?0:d<=h?1:2,u=(axis+1)%3,v=(axis+2)%3;
            if(min(s[u],s[v])<.55)continue;
            planes.push({o,axis,u,v,mid:p[axis],half:s[axis]*.5,du:p[u],dv:p[v],ru:s[u]*.5-.009,rv:s[v]*.5-.009,score:0,sign:0});
        }
    }
    return planes;
}
function bounds(g){
    if(!g.boundingBox)g.computeBoundingBox();
    const a=g.boundingBox.min,b=g.boundingBox.max;
    return new Float64Array([(b.x+a.x)*.5,(b.y+a.y)*.5,(b.z+a.z)*.5,(b.x-a.x)*.5+.036,(b.y-a.y)*.5+.036,(b.z-a.z)*.5+.036]);
}
function movable(o){
    const ball=new T.Sphere(),part=new T.Sphere();
    for(const m of o.children){
        if(!m.geometry||m.userData.spin)return null;
        if(!m.geometry.boundingSphere)m.geometry.computeBoundingSphere();
        m.updateMatrix();
        ball.union(part.copy(m.geometry.boundingSphere).applyMatrix4(m.matrix));
    }
    return {o,ball,children:o.children.length};
}
// Keep the authored order of instances. Consecutive groups occupy a fairly
// small area because the model emits benches and classrooms in sequence.
function ranges(g,table){
    const data=g.attributes.it.data,a=data.array,box=g.index.count===36,sphere=g.index.count>=360;
    const stride=(box?32:16)*16,parts=[];
    const tags=table.image.data,base=tags.length/3*2;
    const r=box?.5:1,h=sphere?1:.5;
    for(let j=0;j<a.length;j+=stride){
        let x=1e8,y=1e8,z=1e8,X=-1e8,Y=-1e8,Z=-1e8;
        const end=min(a.length,j+stride);
        for(let i=j;i<end;i+=16){
            const tag=tags[base+a[i+3]*4];
            // Glass uses gl_InstanceID to choose its normal perturbation.
            if(tag===1)return null;
            const dx=(abs(a[i])+abs(a[i+4]))*r+abs(a[i+8])*h;
            const dy=(abs(a[i+1])+abs(a[i+5]))*r+abs(a[i+9])*h;
            const dz=(abs(a[i+2])+abs(a[i+6]))*r+abs(a[i+10])*h;
            x=min(x,a[i+12]-dx);X=max(X,a[i+12]+dx);
            y=min(y,a[i+13]-dy);Y=max(Y,a[i+13]+dy);
            z=min(z,a[i+14]-dz);Z=max(Z,a[i+14]+dz);
        }
        parts.push(new Float64Array([(X+x)*.5,(Y+y)*.5,(Z+z)*.5,(X-x)*.5+.048,(Y-y)*.5+.048,(Z-z)*.5+.048,j,end]));
    }
    return {parts,mask:new Uint8Array(parts.length),source:a};
}
function copyOf(g){
    const out=new T.InstancedBufferGeometry();
    for(const key of ['position','normal','uv'])out.setAttribute(key,g.attributes[key]);
    out.setIndex(g.index);
    const data=new T.InstancedInterleavedBuffer(new Float32Array(Math.ceil(g.instanceCount*capacity)*16),16);
    data.setUsage(T.DynamicDrawUsage);
    for(const [i,k] of ['ix','iy','iz','it'].entries())out.setAttribute(k,new T.InterleavedBufferAttribute(data,4,i*4));
    out.boundingSphere=g.boundingSphere;out.boundingBox=g.boundingBox;
    return out;
}
// Reuse the visibility test through a small translation and rotation.
// Both bounds include slack for the subpixel projection jitter in Lens.
const margin=.18,turn=.042;
export class ViewVisibility {
    constructor(R){
        this.R=R;this.enabled=true;
        this.planes=walls(R);this.candidates=[];
        this.eye=[0,0,0];this.tmp=new Float64Array(6);
        this.frustum=new T.Frustum();this.vp=new T.Matrix4();
        this.hidden=[];this.static=[];this.dynamic=[];this.off=[];this.swapped=[];this.replaced=[];
        this.center=new T.Vector3();this.pos=new T.Vector3(-1e6,0,0);this.rot=new T.Quaternion();this.lastCull=new T.Vector3();
        this.branches=R.foliage.all.map(({mesh})=>({mesh,src:mesh.instanceMatrix,dst:new T.InstancedBufferAttribute(new Float32Array(mesh.instanceMatrix.array.length),16).setUsage(T.DynamicDrawUsage)}));
        this.planesCount=12;
        for(const o of R.statics.children){
            if(o.userData.tree||o.userData.pool||o.userData.alpha)continue;
            const g=o.geometry;
            if(!g.attributes.it||g.attributes.it.data.stride!==16)continue;
            const data=g.attributes.it.data.array,tags=R.table.tex.image.data,base=tags.length/3*2;
            let moving=false;
            for(let i=3;i<data.length;i+=16){
                const tag=tags[base+data[i]*4];
                if(tag===9||tag===8||tag===3){moving=true;break;}
            }
            if(moving)continue;
            const chunks=g.instanceCount>=(g.index.count===36?512:192)?ranges(g,R.table.tex):null;
            this.static.push({o,g,b:bounds(g),chunks});
        }
        for(const o of R.moving.children){
            const entry=movable(o);
            if(entry)this.dynamic.push(entry);
        }
    }
    select(C){
        const e=C.position.toArray(this.eye),p=this.candidates;
        p.length=0;
        this.vp.copy(C.projectionMatrix);
        this.vp.elements[0]*=.994;this.vp.elements[5]*=.994;
        this.frustum.setFromProjectionMatrix(this.vp.multiply(C.matrixWorldInverse));
        const f=C.projectionMatrix.elements;
        const near=margin+.055+C.near*Math.hypot(1,1/f[0],1/f[5]);
        for(const a of this.planes){
            const d=a.mid-e[a.axis];
            if(abs(d)<a.half+near||abs(d)>14||!a.o.visible||a.o.geometry.attributes.it.data.version)continue;
            const u=a.du-e[a.u],v=a.dv-e[a.v],du=max(0,abs(u)-a.ru),dv=max(0,abs(v)-a.rv);
            if(du>12||dv>12)continue;
            const dist=d*d+du*du+dv*dv;
            const score=min(a.ru*a.rv,dist)*abs(d)/(dist*dist);
            if(score<.007)continue;
            a.score=score;a.d=abs(d);a.sign=Math.sign(d);
            a.left=(u-a.ru)/a.d;a.right=(u+a.ru)/a.d;a.bottom=(v-a.rv)/a.d;a.top=(v+a.rv)/a.d;
            // Projected intercept on the wall can move by at most delta
            // times (1 + absolute ray slope) as the eye moves by delta.
            const pad=margin*(1+max(abs(a.left),abs(a.right),abs(a.bottom),abs(a.top)))/a.d;
            a.left+=pad;a.right-=pad;a.bottom+=pad;a.top-=pad;
            if(a.left<a.right&&a.bottom<a.top)p.push(a);
        }
        p.sort((a,b)=>b.score-a.score);
        if(p.length>this.planesCount)p.length=this.planesCount;
    }
    // A box is hidden only when *all* its corners are outside one
    // frustum plane, or behind and strictly within the same wall cone.
    blocked(b){
        const x=b[0],y=b[1],z=b[2],ex=b[3],ey=b[4],ez=b[5];
        const pe=this.eye;
        const slack=margin+.022+turn*(abs(x-pe[0])+abs(y-pe[1])+abs(z-pe[2])+ex+ey+ez);
        for(const f of this.frustum.planes){
            const n=f.normal;
            if(n.x*x+n.y*y+n.z*z+f.constant+abs(n.x)*ex+abs(n.y)*ey+abs(n.z)*ez< -slack)return true;
        }
        const eye=this.eye;
        for(const a of this.candidates){
            const k=a.axis,u=a.u,v=a.v,dx=(b[k]-eye[k])*a.sign,r=b[k+3];
            if(dx-r<=a.d+.04)continue;
            const y=b[u]-eye[u],dy=b[u+3];
            if(y-dy<=a.left*dx+abs(a.left)*r||y+dy>=a.right*dx-abs(a.right)*r)continue;
            const z=b[v]-eye[v],dz=b[v+3];
            if(z-dz>a.bottom*dx+abs(a.bottom)*r&&z+dz<a.top*dx-abs(a.top)*r)return true;
        }
        return false;
    }
    // Apply the compacted buffer to this draw only. Source instance rows
    // remain authoritative for sliding sashes, reflections and shadows.
    reduce(item){
        const {g,chunks:c}=item,{parts,mask,source}=c;
        let size=0,changed=false;
        for(let j=0;j<parts.length;j++){
            const b=parts[j],show=+!this.blocked(b);
            if(mask[j]!==show){mask[j]=show;changed=true;}
            if(show)size+=b[7]-b[6];
        }
        if(!size){this.off.push(item);return;}
        if(size>source.length*capacity)return;
        const geom=item.alt??=copyOf(g);
        if(changed){
            const buffer=geom.attributes.it.data;
            let offset=0;
            for(let j=0;j<parts.length;j++)if(mask[j]){
                const b=parts[j];buffer.array.set(source.subarray(b[6],b[7]),offset);offset+=b[7]-b[6];
            }
            geom.instanceCount=size/16;
            buffer.clearUpdateRanges();buffer.addUpdateRange(0,size);buffer.needsUpdate=true;
        }
        this.swapped.push(item);
    }
    // Main camera only. The extra 39 cm covers wind deformation of leaves.
    // The shadow camera still gets every tree in its surrounding region.
    plants(entry,refresh){
        const {mesh,src,dst}=entry,s=mesh.geometry.boundingSphere;
        if(!mesh.visible||!mesh.count)return;
        if(refresh||entry.stamp!==src.version){
            entry.stamp=src.version;
            const a=src.array,out=dst.array,b=this.tmp;
            const scale=k=>a[k]**2+a[k+1]**2+a[k+2]**2;
            let n=0;
            for(let i=0;i<mesh.count*16;i+=16){
                const x=s.center.x,y=s.center.y,z=s.center.z;
                b[0]=x*a[i]+y*a[i+4]+z*a[i+8]+a[i+12];
                b[1]=x*a[i+1]+y*a[i+5]+z*a[i+9]+a[i+13];
                b[2]=x*a[i+2]+y*a[i+6]+z*a[i+10]+a[i+14];
                b[3]=b[4]=b[5]=.39+s.radius*Math.sqrt(max(scale(i),scale(i+4),scale(i+8)));
                if(!this.blocked(b)){out.set(a.subarray(i,i+16),n*16);n++;}
            }
            entry.n=n;dst.clearUpdateRanges();dst.addUpdateRange(0,n*16);dst.needsUpdate=true;
        }
        if(entry.n===mesh.count)return;
        if(entry.n===0){this.hidden.push(mesh);mesh.visible=false;return;}
        entry.oldCount=mesh.count;mesh.instanceMatrix=dst;mesh.count=entry.n;this.replaced.push(entry);
    }
    draw(cut){
        const R=this.R;
        const projection=R.camera.projectionMatrix.elements;
        if(!this.enabled||R.camera.position.z>52||projection[8]||projection[9]){
            this.last=this.swaps=0;
            return R.lens.render(cut);
        }
        this.begin();
        try{R.lens.render(cut);}
        finally{this.end();}
    }
    begin(){
        const R=this.R,C=R.camera,P=C.projectionMatrix.elements;
        const refresh=this.pos.distanceToSquared(C.position)>margin*margin||abs(C.quaternion.dot(this.rot))<.99983||
            this.sizeX!==P[0]||this.sizeY!==P[5]||this.grade!==R.grade||
            this.lastCull.distanceToSquared(R.lastCull)>.00001;
        if(refresh){
            this.pos.copy(C.position);this.rot.copy(C.quaternion);
            this.lastCull.copy(R.lastCull);this.sizeX=P[0];this.sizeY=P[5];this.grade=R.grade;
            C.updateMatrixWorld();this.select(C);
            this.off.length=this.swapped.length=0;
            for(const item of this.static){
                const {o,g,b,chunks}=item;
                if(!o.visible||g.attributes.it.data.version)continue;
                if(this.blocked(b)){this.off.push(item);continue;}
                if(chunks)this.reduce(item);
            }
        }
        const h=this.hidden,b=this.tmp;
        for(const {o,g} of this.off)if(o.visible&&!g.attributes.it.data.version){o.visible=false;h.push(o);}
        for(const {o,alt,g} of this.swapped)if(o.visible&&!g.attributes.it.data.version)o.geometry=alt;
        for(const {o,ball,children} of this.dynamic)if(o.visible&&o.children.length===children){
            this.center.copy(ball.center).multiply(o.scale).applyQuaternion(o.quaternion).add(o.position).toArray(b);
            b[3]=b[4]=b[5]=ball.radius*max(abs(o.scale.x),abs(o.scale.y),abs(o.scale.z))+.082;
            if(this.blocked(b)){o.visible=false;h.push(o);}
        }
        for(const entry of this.branches)this.plants(entry,refresh);
    }
    end(){
        this.last=this.hidden.length;this.swaps=this.swapped.length;
        for(const m of this.hidden)m.visible=true;
        for(const {o,g} of this.swapped)o.geometry=g;
        for(const {mesh,src,oldCount} of this.replaced){
            mesh.instanceMatrix=src;mesh.count=oldCount;
        }
        this.hidden.length=this.replaced.length=0;
    }
}
