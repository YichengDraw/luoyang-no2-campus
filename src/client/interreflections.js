import * as T from 'three';
const {sin,cos,abs}=Math;
// Filtered local radiance and radial distance in a single RGBA cube. It is
// static between lighting changes or moving away from the capture point.
export class RoomProbe{
    constructor(R){
        this.R=R;this.enabled=true;
        this.last=new T.Vector3(0,0,1e5);
        this.dim=0;this.renders=0;this.lastStamp=-20;
        this.refreshAfter=0;
        const types=new Set(['tap','piano','solar','magnet','hypocycloid','pendulum','scope','circuit','globe','artifact','exhibitPiece']);
        this.sites=[];
        // Attach probes to physical objects so a walk around an instrument
        // changes the viewing rays, but does not drag its reflected room along.
        for(const a of R.data.S.actions){
            if(!types.has(a.kind))continue;
            if(a.kind==='pendulum'&&a.index!==2||a.kind==='scope'&&a.member!=='stand')continue;
            const p=new T.Vector3().fromArray(a.p);
            let shift=.25,up=.20;
            if(a.kind==='piano'){shift=.415;up=.96;}
            if(a.kind==='tap'){shift=.279;up=.13;}
            if(a.kind==='pendulum'){shift=.071;up=-.198;}
            if(a.kind==='scope'){shift=.265;up=.345;}
            p.x+=sin(a.rz||0)*shift;p.y-=cos(a.rz||0)*shift;p.z+=up;
            this.sites.push(p);
        }
    }
    clear(){
        const u=this.R.u;u.roomOrigin.value.w=0;u.roomMap.value=null;
        if(this.target){this.target.dispose();this.target=null;this.dim=0;}
    }
    draw(reset){
        const {R}=this,{camera:C,grade,time,u,r}=R,p=C.position;
        let score=5.3*5.3,anchor=null;
        if(grade>1&&p.z<27){
            for(const q of this.sites){
                const v=q.distanceToSquared(p)*(this.attached===q?.81:1.);
                if(v<score){score=v;anchor=q;}
            }
        }
        if(!this.enabled||grade<2||p.z>27||R.indoor<.245&&!anchor){
            u.roomOrigin.value.w=0;
            if(this.target&&(grade<2||time-this.lastStamp>15))this.clear();
            return;
        }
        this.lastStamp=time;
        const size=grade===3?320:192;
        if(size!==this.dim){
            this.clear();this.dim=size;
            this.target=new T.WebGLCubeRenderTarget(size,{minFilter:T.LinearMipmapLinearFilter,generateMipmaps:true});
            this.capture=new T.CubeCamera(.108,140,this.target);
            reset=true;
        }
        if(this.attached!==anchor){reset=true;this.attached=anchor;}
        const point=anchor||p;
        const d=this.last.distanceToSquared(point);
        if(reset||d>6.76||abs(point.z-this.last.z)>.96||
           d>2.85&&time-this.refreshAfter>.72||this.preset!==R.preset){
            this.refreshAfter=time;
            this.last.copy(point);this.preset=R.preset;
            this.exposure=u.sea.value;
            this.capture.position.copy(point);this.capture.updateMatrixWorld();
            const hidden=[],old=u.hasMirror.value;
            u.hasMirror.value=0;u.roomMap.value=null;u.roomOrigin.value.w=-1;
            R.effects.visible=false;
            for(const mesh of R.statics.children){
                if(!mesh.visible)continue;
                const {d,branches,tree}=mesh.userData;
                if(!d&&!branches&&!tree)continue;
                if(d<3&&!branches&&!tree){
                    const s=mesh.geometry.boundingSphere;
                    const reach=s.radius+(d===1?23:6);
                    if(s.center.distanceToSquared(point)<reach*reach)continue;
                }
                mesh.visible=false;hidden.push(mesh);
            }
            for(const o of R.moving.children){
                if(o.visible&&o.position.distanceToSquared(point)>14*14){o.visible=false;hidden.push(o);}
            }
            this.capture.update(r,R.scene);
            for(const mesh of hidden)mesh.visible=true;
            R.effects.visible=true;u.hasMirror.value=old;
            this.renders++;
        }
        u.roomMap.value=this.target.texture;
        u.roomOrigin.value.set(this.last.x,this.last.y,this.last.z,this.exposure);
    }
}
