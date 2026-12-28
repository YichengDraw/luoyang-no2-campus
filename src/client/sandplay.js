import * as T from 'three';
import {Sandbox,grid} from './sand_field.mjs';
const V=T.Vector3,{min,max,PI,hypot}=Math;
const {nx,ny,dx,dy,X,Y,stride}=grid;
const modes=['place','draw','erase'];
export class SandPlay{
    constructor(R,sim,ui){
        this.R=R;this.sim=sim;this.ui=ui;this.active=false;
        this.bed=sim.byType.sandbed?.[0];if(!this.bed?.obj)return;
        this.origin=this.bed.origin;this.aim=this.origin.clone();this.aim.z+=.733;
        this.actors=sim.byType.sandpiece||[];
        this.ray=new T.Raycaster();this.mode='place';this.selected=null;this.pointerId=null;
    }
    prompt(){
        const s=this.sim;
        if(!this.aim||this.active||s.riding||s.flying||s.seated||s.holding||s.inspecting||s.eye.distanceToSquared(this.aim)>4.86)return '';
        const d=this.aim.clone().sub(s.eye);
        return d.z<-.31&&d.z> -1.43&&d.normalize().dot(s.forward)>.906?'摆沙盘':'';
    }
    init(){
        const f=this.state=new Sandbox(this.bed.p,this.actors);
        this.obj=this.bed.obj.children[0];this.low=this.obj.geometry;
        const id=this.low.getAttribute('attr').getX(0);
        const g=this.high=new T.BufferGeometry(),n=f.h.length;
        const pos=new Float32Array(n*3),uv=new Float32Array(n*2),attr=new Float32Array(n*2);
        const ix=new Uint16Array(nx*ny*6);let t=0;
        for(let j=0,k=0;j<=ny;j++)for(let i=0;i<=nx;i++,k++){
            pos[3*k]=i*dx-X;pos[3*k+1]=j*dy-Y;attr[2*k]=id;
            if(i<nx&&j<ny){
                ix[t++]=k;ix[t++]=k+1;ix[t++]=k+stride;
                ix[t++]=k+stride;ix[t++]=k+1;ix[t++]=k+stride+1;
            }
        }
        g.setAttribute('position',new T.BufferAttribute(pos,3).setUsage(T.DynamicDrawUsage));
        g.setAttribute('normal',new T.BufferAttribute(new Float32Array(n*3),3).setUsage(T.DynamicDrawUsage));
        g.setAttribute('attr',new T.BufferAttribute(attr,2));g.setAttribute('uv',new T.BufferAttribute(uv,2));
        g.setIndex(new T.BufferAttribute(ix,1));this.refresh();g.computeBoundingSphere();
        this.pickList=[];this.links=new Map();
        this.actors.forEach((a,i)=>{
            for(const o of a.obj.children){this.pickList.push(o);this.links.set(o,f.items[i]);}
        });
    }
    refresh(){
        const f=this.state,h=f.h,{normal:N,position:P}=this.high.attributes;
        for(let j=0,k=0;j<=ny;j++)for(let i=0;i<=nx;i++,k++){
            P.array[k*3+2]=h[k];
            const a=(h[i?k-1:k]-h[i<nx?k+1:k])/((i&&i<nx?2:1)*dx);
            const b=(h[j?k-stride:k]-h[j<ny?k+stride:k])/((j&&j<ny?2:1)*dy);
            const r=1/Math.sqrt(1+a*a+b*b);N.setXYZ(k,a*r,b*r,r);
        }
        P.needsUpdate=N.needsUpdate=true;f.dirty=false;this.R.moved=true;
    }
    sync(){
        this.state.items.forEach((p,i)=>{
            const o=this.actors[i].obj;
            o.position.set(p.x,p.y,p.z).add(this.origin);
            o.rotation.set(p.rx,p.ry,p.a,'ZYX');o.updateMatrixWorld();
        });this.R.moved=true;
    }
    enter(){
        if(!this.prompt())return false;
        if(!this.state)this.init();
        if(!this.panel)this.build();
        const s=this.sim;s.quietInput();
        if(document.pointerLockElement)document.exitPointerLock();
        this.active=true;this.spawn=s.spawn;this.obj.geometry=this.high;this.sync();
        document.body.classList.add('atSandbox');
        this.panel.showModal();this.panel.focus({preventScroll:true});
        this.mode='place';this.selected=null;this.nodes.pointer.hidden=true;
        this.camera();this.controls();this.R.invalidate();this.ui.wake();return true;
    }
    exit(focus=true){
        if(!this.active)return;
        this.release();this.state.settle();this.sync();this.active=false;
        document.body.classList.remove('atSandbox');this.panel.close();
        const s=this.sim;s.quietInput();s.updateCamera(0,true);
        this.R.setFov(s.cameraFov);this.R.invalidate();
        if(focus)document.getElementById('view').focus({preventScroll:true});
        this.ui.wake();
    }
    camera(){
        const C=this.R.camera,t=.291,depth=.98;
        this.w=innerWidth;this.h=innerHeight;this.aspect=C.aspect;
        const headroom=min(.20,(innerHeight<568?58:84)/innerHeight);
        const h=max(.426/C.aspect,.314/(1-2*headroom));
        this.fov=360/PI*Math.atan(h*max(C.aspect,1.21)/depth);
        this.position=new V(0,-.018-depth*Math.sin(t),.723+depth*Math.cos(t)).add(this.origin);
        this.viewAngle=t;this.pose();
    }
    pose(){
        const C=this.R.camera;
        if(this.R.fov!==this.fov)this.R.setFov(this.fov);
        C.position.copy(this.position);C.rotation.set(this.viewAngle,0,0,'ZXY');C.updateMatrixWorld();
    }
    screen(x,y,z){
        const v=new V(x,y,z).add(this.origin).project(this.R.camera);
        return [(1+v.x)*.5*this.w,(1-v.y)*.5*this.h];
    }
    rayAt(x,y){
        this.ray.setFromCamera({x:2*x/this.w-1,y:1-2*y/this.h},this.R.camera);
        return this.ray.ray;
    }
    point(x,y,surface=false){
        const r=this.rayAt(x,y),p=r.origin.clone().sub(this.origin),d=r.direction;
        let z=.725,u,v;
        for(let i=0;i<(surface?3:1);i++){
            const t=(z-p.z)/d.z;u=p.x+d.x*t;v=p.y+d.y*t;
            if(surface)z=this.state.sample(u,v);
        }
        return [u,v];
    }
    pick(x,y,touch=false){
        this.rayAt(x,y);
        const h=this.ray.intersectObjects(this.pickList,false)[0];
        if(h)return this.links.get(h.object);
        let best=touch?22:11,found=null;
        for(const p of this.state.items){
            const [u,v]=this.screen(p.x,p.y,p.z+p.h*.36),d=hypot(x-u,y-v);
            if(d<best){best=d;found=p;}
        }
        return found;
    }
    update(dt){
        if(!this.state)return;
        if(!this.active){
            const geometry=this.sim.eye.distanceToSquared(this.aim)<24?this.high:this.low;
            if(this.obj.geometry!==geometry){this.obj.geometry=geometry;this.R.moved=true;}
            return;
        }
        if(this.spawn!==this.sim.spawn){this.exit(false);return;}
        if(this.w!==innerWidth||this.h!==innerHeight||this.aspect!==this.R.camera.aspect){
            this.release();this.camera();
        }else this.pose();
        const f=this.state;if(f.dirty)this.refresh();
        if(f.falling){const landed=f.step(dt);this.sync();if(landed)this.sim.play?.('book',this.aim,.18);}
        this.marker();
    }
    release(){
        this.pointerId=null;this.start=null;this.state.end();
        if(this.nodes){this.nodes.pointer.hidden=true;this.nodes.surface.style.cursor='';this.controls();}
    }
    action(id){
        this.ui.wake();const f=this.state;
        if(id==='back'){this.exit();return;}
        if(id==='ccw'||id==='cw'){this.turn(id==='ccw'?1:-1);return;}
        this.release();
        if(modes.includes(id)){this.mode=id;this.selected=null;}
        if(id==='undo'||id==='reset'){
            if(id==='undo')f.undo();else f.reset();
            this.selected=null;this.sync();if(f.dirty)this.refresh();
        }
        this.controls();
    }
    turn(sign){
        const p=this.selected,f=this.state;
        if(!p||this.mode!=='place')return;
        const single=f.held!==p;if(single)f.lift(p);
        if(f.place(p,p.x,p.y,p.a+sign*PI/12)&&single)p.z=p.floor+.011;
        if(single)f.end();this.sync();this.controls();
    }

    pointer(e){
        if(!this.active)return;
        const x=e.clientX,y=e.clientY,n=this.nodes,f=this.state,touch=e.pointerType!=='mouse';
        if(e.type==='pointerdown'){
            if(this.pointerId!==null||e.button!==0)return;
            e.preventDefault();this.ui.wake();this.pointerId=e.pointerId;n.surface.setPointerCapture(e.pointerId);
            if(this.mode==='place'){
                const p=this.selected=this.pick(x,y,touch),[u,v]=this.point(x,y);
                this.start=p?{x,y,ox:p.x-u,oy:p.y-v}:null;
                n.surface.style.cursor=p?'grabbing':'default';
            }else f.startStroke();
            this.controls();
        }else if(e.type!=='pointermove'){
            if(e.pointerId===this.pointerId)this.release();
            return;
        }
        if(this.pointerId!==null&&this.pointerId!==e.pointerId)return;
        const down=this.pointerId===e.pointerId;
        if(this.mode==='place'){
            if(!down){if(!touch)n.surface.style.cursor=this.pick(x,y)?'grab':'default';return;}
            const s=this.start,p=this.selected;
            if(!s||!p||(!f.held&&hypot(x-s.x,y-s.y)<3))return;
            if(!f.held)f.lift(p);
            const [u,v]=this.point(x,y);f.place(p,u+s.ox,v+s.oy);this.sync();
        }else{
            const [u,v]=this.point(x,y,true);
            n.pointer.hidden=Math.abs(u)>=X||Math.abs(v)>=Y||(!down&&touch);
            n.pointer.style.left=x+'px';n.pointer.style.top=y+'px';n.surface.style.cursor='crosshair';
            if(down)f.stroke(u,v,this.mode==='erase');
        }
        if(down)this.ui.wake();
    }
    key(e){
        if(!this.active||e.ctrlKey||e.metaKey||e.altKey)return;
        e.stopImmediatePropagation();
        const code=e.code;
        if(code==='Tab'||code==='Enter'||code==='Space')return;
        e.preventDefault();if(e.type!=='keydown')return;
        const act={Escape:'back',KeyE:'back',KeyZ:'undo',Digit1:'place',Digit2:'draw',Digit3:'erase',
            KeyQ:'ccw',KeyR:'cw',ArrowLeft:'ccw',ArrowRight:'cw'}[code];
        if(act&&(!e.repeat||act==='ccw'||act==='cw'))this.action(act);
    }
    marker(){
        const p=this.selected,node=this.nodes.selection;
        node.hidden=!p||this.mode!=='place';if(node.hidden)return;
        const [x,y]=this.screen(p.x,p.y,p.z+p.h*.42);
        const [u]=this.screen(p.x+max(p.ex,p.ey*.95),p.y,p.z+p.h*.42);
        const size=max(32,Math.abs(u-x)*2+12);
        node.style.cssText='left:'+x+'px;top:'+y+'px;width:'+size+'px;height:'+size+'px;';
    }
    controls(){
        const n=this.nodes;
        for(const id of modes)n[id].setAttribute('aria-pressed',String(id===this.mode));
        n.ccw.disabled=n.cw.disabled=!this.selected;n.undo.disabled=!this.state.history.length;
        n.label.textContent=this.selected?.label||({place:'沙盘室',draw:'划沙',erase:'抹平'})[this.mode];
        n.help.textContent=this.mode==='place'?(this.ui.coarse?'拖动摆件，点箭头旋转':'拖动摆件，滚轮或左右键旋转'):(this.mode==='draw'?'按住拖动，划出浅沟':'轻扫沙面，抹去痕迹');
        this.marker();
    }
    build(){
        const p=this.panel=document.createElement('dialog');
        p.id='sandPlay';p.setAttribute('aria-label','沙盘室');p.innerHTML=markup;
        document.body.append(p);
        const n=this.nodes=Object.fromEntries(Array.from(p.querySelectorAll('[data-sp]'),o=>[o.dataset.sp,o]));
        for(const id of ['back','undo','reset','ccw','cw',...modes])n[id].onclick=()=>this.action(id);
        for(const t of ['pointerdown','pointermove','pointerup','pointercancel','lostpointercapture'])
            n.surface.addEventListener(t,e=>this.pointer(e));
        n.surface.addEventListener('wheel',e=>{
            e.preventDefault();e.stopPropagation();const now=performance.now();
            if(!this.selected)this.selected=this.pick(e.clientX,e.clientY);
            if(!this.selected||!e.deltaY||now-(this.lastTurn||0)<56)return;
            this.turn(-Math.sign(e.deltaY));this.lastTurn=now;this.ui.wake();
        },{passive:false});
        for(const type of ['keydown','keyup'])window.addEventListener(type,e=>this.key(e),true);
        window.addEventListener('blur',()=>{if(this.active)this.release();});
        p.oncancel=e=>{e.preventDefault();this.exit();};p.oncontextmenu=e=>e.preventDefault();
    }
}
const markup=`
<style>
body.atSandbox #hud{display:none!important}
#sandPlay{--edge:clamp(10px,2.4vh,30px);position:fixed;inset:0;width:100%;height:100%;margin:0;max-width:none;max-height:none;overflow:hidden;padding:0;border:0;outline:none;color:#fffbf2;background:none;touch-action:none;user-select:none}
#sandPlay::backdrop{background:none}
#sandPlay [data-sp=surface]{position:absolute;inset:0;touch-action:none;background:linear-gradient(#06151c68,transparent 17%,transparent 79%,#06151c72)}
#sandPlay .spBar,#sandPlay .spKit{position:absolute;display:flex;align-items:center;gap:8px}
#sandPlay .spBar{top:max(var(--edge),env(safe-area-inset-top));left:max(var(--edge),env(safe-area-inset-left));right:max(var(--edge),env(safe-area-inset-right));justify-content:space-between;pointer-events:none}
#sandPlay .spKit{bottom:max(var(--edge),env(safe-area-inset-bottom));left:50%;transform:translateX(-50%);gap:10px}
#sandPlay .spSet,#sandPlay .spTitle{background:#122c28ec;border:1px solid #fff4;box-shadow:0 5px 22px #0a28252b;pointer-events:auto;display:flex;align-items:center;gap:2px;border-radius:30px;padding:4px}
#sandPlay .spTitle{position:absolute;left:50%;transform:translateX(-50%);gap:14px;padding:10px 18px;font-size:16px;letter-spacing:1px;pointer-events:none}
#sandPlay .spTitle span{font-size:13px;letter-spacing:0;color:#e8f0dcbd}
#sandPlay button{border-radius:24px;min-width:42px;min-height:40px;padding:0 15px;gap:8px;color:#fff;white-space:nowrap;touch-action:manipulation}
#sandPlay button:hover{background:#ffffff19}
#sandPlay button:disabled{opacity:.38;cursor:default}
#sandPlay button[aria-pressed=true]{background:#f5dcab;color:#14342f}
#sandPlay small{opacity:.62}#sandPlay .spArrow{font:500 24px/1 system-ui}
#sandPlay .spMark{position:absolute;transform:translate(-50%,-50%);pointer-events:none;border-radius:100%;border:2px solid #fff9e3;box-shadow:0 0 0 1px #67563f7d,0 0 9px #061b1640}
#sandPlay [data-sp=pointer]{width:26px;height:26px;border:1.5px dashed #fff8d5}
@media(max-width:810px),(max-height:540px){
 #sandPlay .spKit{gap:5px}#sandPlay .spSet{padding:2px;gap:0}#sandPlay button{min-height:38px;min-width:36px;padding:0 10px;font-size:13px}
 #sandPlay .spTitle{font-size:14px;padding:9px 15px}#sandPlay small,#sandPlay [data-sp=help]{display:none}
 #sandPlay button.spArrow{padding:0 11px;font-size:21px}
}
@media(max-width:400px){#sandPlay .spTitle{left:46%;font-size:13px;padding:8px 10px}#sandPlay button{padding:0 8px}}
</style>
<div data-sp="surface"><span class="spMark" data-sp="selection" hidden></span><span class="spMark" data-sp="pointer" hidden></span></div>
<div class="spBar"><div class="spSet"><button data-sp="back">退出 <small>Esc</small></button></div>
<div class="spTitle"><b data-sp="label"></b><span data-sp="help"></span></div>
<div class="spSet"><button data-sp="undo">撤销</button><button data-sp="reset">复原</button></div></div>
<div class="spKit"><div class="spSet"><button data-sp="place">摆放</button><button data-sp="draw">划沙</button><button data-sp="erase">抹平</button></div><div class="spSet">
<button class="spArrow" data-sp="ccw" aria-label="逆时针旋转">↶</button>
<button class="spArrow" data-sp="cw" aria-label="顺时针旋转">↷</button></div></div>`;
