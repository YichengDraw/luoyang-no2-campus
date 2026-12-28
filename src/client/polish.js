// Rough planar reflections on the actual floor slabs in the building model.
// Reuse the rain / mirror target. An oblique near clip excludes slabs below
// the floor and a vertical crop keeps the unused sky out of the mip chain.
import * as T from 'three';
import {reflect} from './glazing.js';
const {abs,max,min,sqrt}=Math;
const UP=new T.Vector3(0,0,1);
export class FloorReflection{
    constructor(R){
        this.R=R;this.age=-100;this.position=new T.Vector3();this.dir=new T.Vector3();
        this.rotation=new T.Quaternion();this.transform=new T.Matrix4();this.offset=new T.Matrix4();
        this.count=0;this.enabled=true;
    }
    select(){
        const {camera:C,contact,campus,grade,studio}=this.R;
        const p=C.position,t=contact.tile;
        if(grade<2||!this.enabled||!t.w||studio?.live||p.z>27)return null;
        const v=C.getWorldDirection(this.dir);
        const slope=sqrt(max(.00001,1-v.z*v.z));
        this.top=min(1.08,-v.z/slope*C.projectionMatrix.elements[5]+.11);
        if(this.top<-.86)return null;
        let best=13,z=null;
        for(const a of campus.floorPlanes){
            if(abs(a[2]-t.z)>.145)continue;
            const dx=max(0,abs(p.x-a[0])-a[3]),dy=max(0,abs(p.y-a[1])-a[4]);
            const score=dx*dx+dy*dy+abs(a[2]-t.z)*4;
            if(score>=best)continue;
            best=score;z=a[2];
        }
        return z;
    }
    draw(z,reset){
        const R=this.R,{camera:C,proxy:M,r,u,time,grade,reflectedImage:target}=R;
        const p=C.position,old=this.position,dist=p.distanceToSquared(old),age=time-this.age;
        const turn=abs(this.rotation.dot(C.quaternion));
        const moved=dist>.0016||turn<.99974;
        if(reset||!R.reflected||u.hasMirror.value!==3||abs(z-this.z)>.005||this.fov!==C.fov||
           turn<.99846||dist>.168||age>.62||(age>.12&&R.moved)||
           (moved&&age>(grade===3?.035:.060))){
            const crop={l:-1,r:1,b:-1,t:this.top-.18};
            if(!reflect(C,M,UP,z,crop,.005))return false;
            this.transform.multiplyMatrices(M.projectionMatrix,M.matrixWorldInverse);
            const skip=[];
            // The sharpest features in these blurred reflections are the
            // luminaires, bright panes and nearby frames of desks/chairs.
            for(const mesh of R.statics.children){
                if(!mesh.visible)continue;
                const {d,branches,tree}=mesh.userData;
                if(!d&&!tree&&!branches)continue;
                if(d<3&&!tree&&!branches){
                    const s=mesh.geometry.boundingSphere;
                    const limit=(d<=1?25:8)*(grade===3?1.38:1)+s.radius;
                    if(s.center.distanceToSquared(p)<limit*limit)continue;
                }
                mesh.visible=false;skip.push(mesh);
            }
            for(const o of R.moving.children){
                if(o.visible&&o.position.distanceToSquared(p)>676){o.visible=false;skip.push(o);}
            }
            R.effects.visible=false;u.hasMirror.value=0;u.mirrorTex.value=null;
            r.setRenderTarget(target);r.render(R.scene,M);r.setRenderTarget(null);
            R.effects.visible=true;
            for(const o of skip)o.visible=true;
            old.copy(p);this.rotation.copy(C.quaternion);this.z=z;this.fov=C.fov;this.age=time;this.count++;
        }
        // Reproject cached rays toward the moved eye at a typical height.
        const shift=1.68/(1.68+p.z-z);
        this.offset.makeTranslation((old.x-p.x)*shift,(old.y-p.y)*shift,(p.z-old.z)*shift);
        u.mirrorMat.value.multiplyMatrices(this.transform,this.offset);
        u.mirrorX.value=z;u.hasMirror.value=3;u.mirrorTex.value=target.texture;R.reflected=true;
        return true;
    }
}
