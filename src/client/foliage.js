import * as T from 'three';
const V=T.Vector3;
function heightBand(spec){
    if(['grassd','grassfield'].includes(spec))return .30;
    if(['tuft','sedge','border'].includes(spec))return .368;
    if(['hedge','red','boxwood'].includes(spec))return .516;
    return 1;
}
export function treePalette(S,records){
    for(let [name,[,,,,colors]] of Object.entries(records))for(let j=0;j<colors.length;j++)
        S.mats['_'+name+'_'+(j+1)]=['#'+colors[j],.71,0,'branch',1,0,1];
}
export {heightBand};
function indexedBranches(name,descriptor,bytes,table){
    let [start,n,f,scale]=descriptor;
    const vertices=new Int16Array(bytes.buffer,bytes.byteOffset+start,n*4);
    const positions=new Float32Array(n*3),attr=new Float32Array(n*2),uv=new Float32Array(n*2);
    const colors=Array.from({length:5},(_,i)=>i===0?table.index.bark:table.index['_'+name+'_'+i]);
    // The branch pack stores contiguous five-vertex blades after the wood.
    // Coordinates run from the petiole to the tip; U crosses the central rib.
    const broad=heightBand(name)>.5;
    const leafUV=descriptor[5]|| (broad?[0,0,1,.427,0,1,-1,.427,0,.427]:[-1,0,1,0,.81,.61,0,1,-.81,.61]);
    let leafIndex=0;
    for(let i=0;i<n;i++){
        for(let k=0;k<3;k++)positions[i*3+k]=vertices[i*4+k]/scale;
        const slot=vertices[i*4+3];
        if(slot>0){
            uv[2*i]=leafUV[leafIndex];uv[2*i+1]=leafUV[leafIndex+1];
            leafIndex=(leafIndex+2)%leafUV.length;
        }
        attr[i*2]=colors[slot];attr[i*2+1]=Math.max(0,positions[i*3+2])*heightBand(name);
    }
    const mesh=new T.BufferGeometry();
    mesh.setAttribute('position',new T.BufferAttribute(positions,3));
    mesh.setAttribute('attr',new T.BufferAttribute(attr,2));
    mesh.setAttribute('uv',new T.BufferAttribute(uv,2));
    const Index=n>65535?Uint32Array:Uint16Array;
    mesh.setIndex(new T.BufferAttribute(new Index(bytes.buffer,bytes.byteOffset+start+8*n,f*3),1));
    mesh.computeVertexNormals();mesh.computeBoundingSphere();
    return mesh;
}
export class Foliage{
    constructor(data,renderer){
        this.renderer=renderer;this.all=[];this.last=new V(-999,-999,999);
        const places={};
        for(let [species,x,y,z,h,rz,tilt,spread,detail,spreadY] of data.S.flora){
            let q=new T.Quaternion().setFromEuler(new T.Euler(.63*tilt,-tilt,rz,'ZYX'));
            const origin=new V(x,y,z);
            const model=new T.Matrix4().compose(origin,q,new V(h*spread,h*(spreadY||spread),h));
            // Match the close gate crowns in the film, using the same plants
            // and placements even when wider horizontal scaling is present.
            const local=species==='crown'&&x>-32&&x<-25&&y>-11&&y<.5&&data.branches.meta.locust;
            (places[local?'locust':species]??=[]).push({origin,model});
        }
        for(let [spec,rows] of Object.entries(places)){
            const record=data.branches.meta[spec];if(!record)continue;
            const geometry=indexedBranches(spec,record,data.branches.raw,renderer.table);
            const mode=renderer.shaded(geometry,false,false,{BRANCHES:1,BROADLEAF:heightBand(spec)>.5?1:0,BAND:heightBand(spec).toFixed(4)});
            const mesh=new T.InstancedMesh(geometry,mode.material,rows.length);
            Object.assign(mesh.userData,mode.userData,{d:0,tree:true,branches:true});
            mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);mesh.name=spec;
            mesh.count=0;mesh.visible=false;mesh.frustumCulled=false;
            this.all.push({mesh,rows,band:heightBand(spec)});
            renderer.statics.add(mesh);
        }
    }
    update(eye,force=false){
        if(!force&&eye.distanceToSquared(this.last)<1.42)return;
        this.last.copy(eye);
        const r=this.renderer,u=r.u;
        for(let {rows,mesh,band} of this.all){
            const limit=u.branchDistance.value*band+2.31;
            let i=0;
            for(let p of rows)if(p.origin.distanceToSquared(eye)<limit*limit)mesh.setMatrixAt(i++,p.model);
            mesh.count=i;mesh.visible=i>0;
            if(i)mesh.instanceMatrix.needsUpdate=true;
        }
    }
}
