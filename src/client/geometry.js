import * as T from 'three';
import {prepareNetting} from './ballnets.js';
import {heightBand} from './foliage.js';

const sin=Math.sin, cos=Math.cos, PI=Math.PI;
const box=new T.BoxGeometry(), prim={b:box};
function primitive(t,n=8){
    const k=t==='b'?'b':t+n;
    if(!prim[k])prim[k]=t==='s'?new T.SphereGeometry(1,n,Math.ceil(n*.62)):
        new T.CylinderGeometry(1,1,1,n,1,false).rotateX(PI*.5);
    return prim[k];
}
class Numbers {
    constructor(Type=Float32Array,size=256){this.len=0;this.data=new Type(size);}
    ensure(n){
        if(this.data.length>=n+this.len)return;
        let a=new this.data.constructor(Math.max(this.data.length*2,n+this.len));a.set(this.data);this.data=a;
    }
    push(...ns){this.ensure(ns.length);for(let a of ns)this.data[this.len++]=a;}
    finish(){
        const a=this.data.slice(0,this.len);this.data=null;return a;
    }
}
// Column-major affine transform. Child orientations are relative to the prototype.
const eye=[1,0,0,0,1,0,0,0,1,0,0,0], tmp=new Float64Array(12);
function matrix(p,parent,m){
    const z=p[8],y=p[9],x=p[10],a=cos(z),b=sin(z),c=cos(y),d=sin(y),e=cos(x),f=sin(x);
    const u=p[0]==='c'?Math.max(p[5],p[6]):p[5],v=p[0]==='c'?u:p[6],w=p[7];
    m[0]=a*c*u;m[1]=b*c*u;m[2]=-d*u;m[3]=(a*d*f-b*e)*v;m[4]=(b*d*f+a*e)*v;m[5]=c*f*v;
    m[6]=(a*d*e+b*f)*w;m[7]=(b*d*e-a*f)*w;m[8]=c*e*w;
    m[9]=p[2];m[10]=p[3];m[11]=p[4];
    if(parent!==eye){
        for(let i=0;i<12;i+=3){
            const U=m[i],V=m[i+1],W=m[i+2];
            m[i]=parent[0]*U+parent[3]*V+parent[6]*W;
            m[i+1]=parent[1]*U+parent[4]*V+parent[7]*W;
            m[i+2]=parent[2]*U+parent[5]*V+parent[8]*W;
        }
        m[9]+=parent[9];m[10]+=parent[10];m[11]+=parent[11];
    }
    return m;
}
function flatten(scene,ls,visit,parent=eye,detail=0){
    for(let p of ls){
        const d=Math.max(detail,p[11]);
        if(p[0]==='i'){
            const pt=matrix(p,parent,new Float64Array(12));
            flatten(scene,scene.protos[p[1]],visit,pt,d);
        }else visit(p,matrix(p,parent,tmp),d);
    }
}
function normal(m,a,b,c){
    let x=m[0]*a+m[3]*b+m[6]*c,y=m[1]*a+m[4]*b+m[7]*c,z=m[2]*a+m[5]*b+m[8]*c;
    let q=1/(Math.sqrt(x*x+y*y+z*z)||1);return [x*q,y*q,z*q];
}
function facenorm(v,f){
    const [u,w,t]=f,a=v[u],b=v[w],c=v[t],
      dx=b[0]-a[0],dy=b[1]-a[1],dz=b[2]-a[2],ex=c[0]-a[0],ey=c[1]-a[1],ez=c[2]-a[2];
    const x=dy*ez-dz*ey,y=dz*ex-dx*ez,z=dx*ey-dy*ex;
    const t0=1/(Math.sqrt(x*x+y*y+z*z)||1);
    return [x*t0,y*t0,z*t0];
}
const noUV=[0,0];
class Surface {
    constructor(){this.buf=new Numbers();this.index=new Numbers(Uint32Array);this.batch=false;}
    add(p,m,i){
        if(p[0]==='m'){
            const v=p[14],faces=p[15],soft=p[16],map=p[17];let k=this.buf.len/10;
            let ns;
            if(soft){
                ns=Array.from(v,()=>[0,0,0]);
                for(const f of faces){
                    let [nx,ny,nz]=facenorm(v,f);
                    for(let j of f){ns[j][0]+=nx;ns[j][1]+=ny;ns[j][2]+=nz;}
                }
                for(let j=0;j<v.length;j++)this.vertex(m,v[j],normal(m,...ns[j]),map?map[j]:noUV,i,0);
            }
            for(const f of faces){
                if(!soft){
                    const n=normal(m,...facenorm(v,f));
                    for(let j of f)this.vertex(m,v[j],n,map?map[j]:noUV,i,0);
                }
                for(let j=1;j+1<f.length;j++){
                    if(soft)this.index.push(k+f[0],k+f[j],k+f[j+1]);
                    else this.index.push(k,k+j,k+j+1);
                }
                if(!soft)k+=f.length;
            }
        }else{
            const g=primitive(p[0],Math.min(p[14]||8,32)),a=g.attributes.position.array,b=g.attributes.normal.array;
            const scale=[0,3,6].map(k=>1/(m[k]*m[k]+m[k+1]*m[k+1]+m[k+2]*m[k+2]||1));
            const k=this.buf.len/10;
            for(let j=0;j<a.length;j+=3){
                let w=p[0]==='c'?(a[j+2]<0?p[5]:p[6])/Math.max(p[5],p[6]):1;
                let n=normal(m,b[j]*scale[0],b[j+1]*scale[1],b[j+2]*scale[2]);
                this.vertex(m,[a[j]*w,a[j+1]*w,a[j+2]],n,noUV,i,0);
            }
            for(let j of g.index.array)this.index.push(j+k);
        }
    }
    vertex(m,v,n,uv,i,bend){
        const x=v[0],y=v[1],z=v[2];
        this.buf.push(m[0]*x+m[3]*y+m[6]*z+m[9],m[1]*x+m[4]*y+m[7]*z+m[10],m[2]*x+m[5]*y+m[8]*z+m[11],
          n[0],n[1],n[2],uv[0],uv[1],i,bend);
    }
    sprite(m,w,h,k,i,dir,x0p,y0p,z0p,band){
        this.stems??=new Numbers();
        for(let k0=0;k0<4;k0++)this.stems.push(x0p,y0p,z0p,band);
        let j=this.buf.len/10,x0=((k%6)+.002)/6,y0=(5-Math.floor(k/6)+.002)/6;
        const n=normal(m,...(dir===0?[0,-1,0]:dir===1?[1,0,0]:[0,0,1]));
        for(let a=0;a<4;a++){
            const u=a===1||a===2?1:0,v=a>=2?1:0;
            const x=(u-.5)*w,z=(v-.5)*h;
            this.vertex(m,dir===0?[x,0,z]:dir===1?[0,x,z]:[x,(v-.5)*w,0],n,
                [x0+u*.996/6,y0+v*.996/6],i,(dir===2?.45:v)*Math.min(1,h*.6));
        }
        this.index.push(j,j+1,j+2,j+2,j+3,j);
    }
    finish(){
        const g=new T.BufferGeometry(),a=new T.InterleavedBuffer(this.buf.finish(),10);
        for(let [k,n,o] of [['position',3,0],['normal',3,3],['uv',2,6],['attr',2,8]])
            g.setAttribute(k,new T.InterleavedBufferAttribute(a,n,o));
        if(this.stems)g.setAttribute('sprBase',new T.BufferAttribute(this.stems.finish(),4));
        const index=this.index.finish();
        g.setIndex(new T.BufferAttribute(a.count<65535?new Uint16Array(index):index,1));
        g.computeBoundingSphere();return g;
    }
}
class Instances {
    constructor(k,n){this.g=primitive(k,n);this.buf=new Numbers();this.batch=true;this.aabb=[1e8,1e8,1e8,-1e8,-1e8,-1e8];}
    add(p,m,i,lux=0){
        // Signed radius ratio encodes which end of the frustum is narrower.
        const ratio=p[0]==='c'&&p[5]!==p[6]?(p[5]>p[6]?p[6]/p[5]:-p[5]/p[6]):0;
        this.buf.push(m[0],m[1],m[2],i,m[3],m[4],m[5],ratio,m[6],m[7],m[8],lux,m[9],m[10],m[11],p[0]==='b'?Math.min(.29*Math.min(p[5],p[6],p[7]),p[13]||0):0);
        let b=this.aabb,r=p[0]==='b'?.5:1;
        for(let j=0;j<3;j++){
            let h=r*(Math.abs(m[j])+Math.abs(m[j+3]))+(p[0]==='s'?1:.5)*Math.abs(m[j+6]);
            b[j]=Math.min(b[j],m[j+9]-h);b[j+3]=Math.max(b[j+3],m[j+9]+h);
        }
    }
    finish(){
        let g=new T.InstancedBufferGeometry();
        for(let key of ['position','normal','uv'])g.setAttribute(key,this.g.attributes[key]);
        g.setIndex(this.g.index);
        const a=new T.InstancedInterleavedBuffer(this.buf.finish(),16);
        for(let [i,j] of ['ix','iy','iz','it'].entries())g.setAttribute(j,new T.InterleavedBufferAttribute(a,4,i*4));
        g.instanceCount=a.count;
        g.boundingBox=new T.Box3(new T.Vector3().fromArray(this.aabb),new T.Vector3().fromArray(this.aabb,3));
        g.boundingSphere=g.boundingBox.getBoundingSphere(new T.Sphere());return g;
    }
}
function finish(key,kind){
    return key==='dinerFloor'?21:kind==='tile'&&key!=='poolbasin'?18:
        key==='terrazzo'||key==='pcFloor'?19:(key==='gm_parquet'||key.startsWith('pn_floor'))?20:
        key==='te-pvc-rubber'?22:0;
}
export function makeMaterialTable(S,patterns){
    S.mats.foliage=['#ffffff',.86,0,'leaf',1,0,1];
    const names=Object.keys(S.mats),row=names.length*4,table=new Float32Array(3*row),index={},trans={};
    for(let [i,key] of names.entries()){
        let [color,r,m,kind,scale,em,a]=S.mats[key],c=new T.Color(color);
        index[key]=i;trans[key]=a<.985||key==='labels';
        const tag=key==='dr_clearMirror'||key==='mirror'?16:key==='poolwater'?4:kind==='leaf'?3:kind==='branch'?8:kind==='labels'?2:
            key==='dinerMesh'?6:/^(ath_net|gm_net)$/.test(key)?9:
            kind==='asphalt'?10:(kind==='paving'||key.startsWith('hdPave'))?11:key.startsWith('ath_turf_')?12:
            kind==='grass'?13:kind==='granite'?14:/^(roadLight|gateLed|gateOpal|ath_flood_glass|ctx_room[0-3])$/.test(key)?7:kind==='glass'?1:key.startsWith('ath_')?5:finish(key,kind);
        table.set([c.r,c.g,c.b,a],i*4);
        table.set([r,m,patterns.indexOf(kind),scale],row+i*4);
        table.set([tag,em,0,0],row*2+i*4);
    }
    const tex=new T.DataTexture(table,names.length,3,T.RGBAFormat,T.FloatType);
    tex.needsUpdate=true;
    return {tex,index,trans};
}
function solidData(p,m){
    let mat=new T.Matrix4().set(m[0],m[3],m[6],m[9],m[1],m[4],m[7],m[10],m[2],m[5],m[8],m[11],0,0,0,1);
    let pos=new T.Vector3(),q=new T.Quaternion(),scale=new T.Vector3();
    mat.decompose(pos,q,scale);
    return {k:p[0],m:p[1],pos,q,scale};
}
export function makeCampus(S,table,plants,renderer){
    const netting=prepareNetting(S,table.index);
    const {index,trans}=table,statics=new T.Group(),moving=new T.Group(),mirrors=[],floorPlanes=[],solids=[];
    const buckets=new Map(),actors={},radii=[66,30,16,9];
    const stats={primitives:0,actors:0,solids:0,drawGroups:0,bytes:0};
    function bucket(kind,n,d,m,alpha,pool=false){
        let r=radii[d],x=Math.floor(m[9]/r),y=Math.floor(m[10]/r),z=d>=2?Math.floor(m[11]/6):0;
        const key=[kind,n,d,alpha?1:0,x,y,z,pool?1:0].join('_');
        let b=buckets.get(key);
        if(!b){
            b=kind==='m'||kind==='f'?new Surface():new Instances(kind,n);
            if(pool){
                // Tessellate only the exposed surface. The stone pan hides the
                // submerged back and sides. Keep the existing instance matrix.
                b.g=new T.PlaneGeometry(1,1,264,192).translate(0,0,.5);
            }
            b.alpha=alpha;b.pool=pool;b.d=d;b.tree=kind==='f';
            buckets.set(key,b);
        }
        return b;
    }
    const indirect=renderer?.data?.indirect;
    let mapped=0;
    function visit(p,m,d){
        const info=indirect?.binding?.get(p);
        const chart=info?.list[info.i++]||0;
        if(chart)mapped++;
        if(p[12]){
            const shape=solidData(p,m);
            if(p[1]==='collision'&&netting.panels.has(p))shape.softNet=true;
            solids.push(shape);
        }
        if((p[1]==='ath_net'||p[1]==='gm_net')&&netting.replace(p,m))return;
        // The washroom glass and both rows of studio panels have a +X face.
        if(p[0]==='b'&&(p[1]==='dr_clearMirror'||p[1]==='mirror')){
            const x=m[9]+(Math.abs(m[0])+Math.abs(m[3]))*.5,w=(Math.abs(m[1])+Math.abs(m[4]))*.5,h=m[8]*.5;
            mirrors.push(new T.Box3(new T.Vector3(x,m[10]-w,m[11]-h),new T.Vector3(x,m[10]+w,m[11]+h)));
        }
        if(p[1]==='collision'||d>3)return;
        if(p[0]==='b'&&Math.abs(m[2])+Math.abs(m[5])<.0001&&m[8]>.0005&&m[8]<1.31&&
           Math.abs(m[0]*m[4]-m[1]*m[3])>1.9&&(p[1]==='pn_oak'||finish(p[1],S.mats[p[1]][3]))){
            floorPlanes.push([m[9],m[10],m[11]+m[8]*.5+(p[1]==='pn_oak'?.004:0),(Math.abs(m[0])+Math.abs(m[3]))*.5,
                (Math.abs(m[1])+Math.abs(m[4]))*.5]);
        }
        let k=p[0],n=0;
        if(k==='c')n=p[5]>.2&&p[14]>=14?24:d>=2?10:14;
        if(k==='s')n=d>=2?10:p[5]>.21?25:16;
        const slot=bucket(k,n,d,m,trans[p[1]],p[1]==='poolwater');
        if(chart)slot.charts=true;
        slot.add(p,m,index[p[1]],chart);stats.primitives++;
    }
    for(let group of Object.values(S.parts))flatten(S,group,visit);
    if(indirect){
        indirect.mapped=mapped;
        delete indirect.binding;
    }
    let keys=Object.keys(plants);
    for(let [spec,x,y,z,h,angle,tilt,spread,d] of S.flora){
        if(!(spec in plants)||d>3)continue;
        let [rh,dim]=plants[spec],i=keys.indexOf(spec),w=dim*h/rh;
        // Match the real mesh's ZYX rotation about the root. Centering the
        // replacement on an upright tree would visibly displace tilted trunks.
        const lean=tilt||0;
        matrix([null,0,x,y,z,1,1,1,angle,-lean,.63*lean],eye,tmp);
        tmp[9]=x+tmp[6]*h*.5;tmp[10]=y+tmp[7]*h*.5;tmp[11]=z+tmp[8]*h*.5;
        const b=bucket('f',0,i<6?0:i<9?1:2,tmp,false);
        for(let j=0;j<3;j++){
            if(j===2){
                const high=h*(i<6?.67:.57);
                tmp[9]=x+tmp[6]*high;tmp[10]=y+tmp[7]*high;tmp[11]=z+tmp[8]*high;
            }
            b.sprite(tmp,w*spread,w,i*3+j,index.foliage,j,x,y,z,heightBand(spec));
        }
    }
    for(let b of buckets.values()){
        const g=b.finish(),mesh=renderer.shaded(g,b.batch,b.alpha,b.tree?{SPRITE:1}:b.pool?{BASIN:1}:b.charts?{TRANSPORT:1}:{});
        mesh.name=b.tree?'树冠':b.batch?'构件':'网格';
        mesh.userData.pool=b.pool;mesh.userData.d=b.d;mesh.userData.tree=b.tree;
        mesh.matrixAutoUpdate=false;mesh.matrixWorldAutoUpdate=false;
        statics.add(mesh);stats.drawGroups++;
    }
    buckets.clear();
    for(const a of S.actions){
        if(!a.proto)continue;
        const o=new T.Group();
        const addGroup=(name,offset,spin)=>{
            if(!actors[name]){
                const opaque=new Surface(),transparent=new Surface();
                const ls=S.protos[name].filter(p=>p[0]!=='i'||!p[1].startsWith('rim_'));
                flatten(S,ls,(p,m,d)=>{
                    if(p[1]!=='collision'&&d<4)(trans[p[1]]?transparent:opaque).add(p,m,index[p[1]]);
                });
                actors[name]=[opaque,transparent].map((b,i)=>b.buf.len?[b.finish(),!!i]:null).filter(Boolean);
            }
            for(const [g,alpha] of actors[name]){
                const model=renderer.shaded(g,false,alpha);
                if(offset){
                    model.position.fromArray(offset);model.userData.spin=spin;
                    model.rotation.order='ZXY';
                }
                o.add(model);
            }
        };
        addGroup(a.proto);
        if(a.kind==='bicycle')for(let p of S.protos[a.proto])if(p[0]==='i'&&p[1].startsWith('rim_'))addGroup(p[1],p.slice(2,5),p[1]);
        o.name=a.area+' '+a.kind;o.position.fromArray(a.p);o.rotation.z=a.rz;
        if(a.scale)o.scale.setScalar(a.scale);
        o.userData.kind=a.kind;moving.add(o);a.obj=o;stats.actors++;
    }
    stats.solids=solids.length;
    console.info('Built campus',JSON.stringify(stats));
    renderer.addCampus(statics,moving);
    return {solids,statics,moving,mirrors,floorPlanes,stats,netting};
}
