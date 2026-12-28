// Pairs of entirely virtual fixed cameras. Each feed shares the same scene,
// lights, writing, projection and props as the viewer.
import * as T from 'three';

const aspect=16/9, degrees=180/Math.PI, v=new T.Vector3();
const caption=['讲台近景','全班广角'];
export class Studio {
    constructor(renderer,sim){
        this.R=renderer;this.sim=sim;this.live=null;
        for(const a of sim.byType.studio||[])a.channel=0;
    }
    toggle(a){
        a.channel=1-a.channel;
        if(this.live?.a===a)this.setPreview();
        this.sim.play('switch',a.center,.53);
        this.sim.notify('预览 · '+caption[a.channel]);
    }
    setPreview(){
        const {a,pairs,panels}=this.live;
        panels[2].material.map=pairs[a.channel].target.texture;
        this.live.next=a.channel;this.live.due=0;
    }
    enter(a){
        const width=[512,768,1024,1280][this.R.grade],group=new T.Group();
        const pairs=a.cameras.map(([pos,look,fov])=>{
            const cam=new T.PerspectiveCamera(2*degrees*Math.atan(Math.tan(fov*.5/degrees)/aspect),aspect,.048,550);
            cam.position.fromArray(pos);cam.up.set(0,0,1);cam.lookAt(...look);
            const target=new T.WebGLRenderTarget(width,width/aspect,{minFilter:T.LinearMipmapLinearFilter,generateMipmaps:true});
            return {cam,target,frames:0};
        });
        const panels=a.screens.map(([pos,w],i)=>{
            const mat=new T.MeshBasicMaterial({map:pairs[i===2?a.channel:i].target.texture,fog:false,toneMapped:false});
            const mesh=new T.Mesh(new T.PlaneGeometry(w,w/aspect),mat);
            mesh.name='录播 · '+(caption[i]||'预览');
            mesh.position.fromArray(pos);
            mesh.rotation.set(Math.PI/2,0,a.rz||0,'ZXY');mesh.updateMatrix();mesh.matrixAutoUpdate=false;
            group.add(mesh);
            return mesh;
        });
        this.R.effects.add(group);this.live={a,group,pairs,panels,next:0,due:0,grade:this.R.grade};
    }
    release(){
        if(!this.live)return;
        const {pairs,panels,group}=this.live;
        this.R.effects.remove(group);
        for(const p of pairs)p.target.dispose();
        for(const m of panels){m.material.dispose();m.geometry.dispose();}
        this.live=null;
    }
    draw(instant){
        const {r,camera,u,scene,grade,time}=this.R,eye=camera.position;
        const room=(this.sim.byType.studio||[]).find(a=>{
            if(Math.abs(eye.z-a.center.z)>2.46||eye.distanceToSquared(a.center)>39)return false;
            v.subVectors(eye,a.center);
            return v.x*Math.sin(a.rz)-v.y*Math.cos(a.rz)>-.58;
        });
        if(this.live&&(this.live.a!==room||this.live.grade!==grade))this.release();
        if(!room)return;
        if(!this.live){this.enter(room);instant=true;}
        const L=this.live;
        if(!instant&&time<L.due)return;
        // Limit the cost of the two small pictures. Alternate their refresh,
        // except on room entry and when lighting is changed.
        const reflected=u.hasMirror.value;
        u.hasMirror.value=0;L.group.visible=false;
        for(let j=0;j<(instant?2:1);j++){
            const pair=L.pairs[L.next];
            r.setRenderTarget(pair.target);r.render(scene,pair.cam);
            pair.frames++;L.next=1-L.next;
        }
        u.hasMirror.value=reflected;L.group.visible=true;
        L.due=time+(grade===0?.098:.046);
    }
}
