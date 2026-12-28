// Classroom windows, in the local coordinates of teaching.py / te-room-window.
// +Y faces the classroom. From inside, +X is the observer's left. The photo
// establishes the divisions; which sash runs on the inside track is inferred.
import {Vector3 as V,Quaternion as Q} from 'three';
import R from '@dimforge/rapier3d-compat';

const {abs,min,max,cos,sin,hypot}=Math;
const HUMAN=0x0002ffff,DOOR=0x0008ffff;
const WIDTH=7.42,STEP=WIDTH/3,HALF=STEP/6;
const STILE=HALF+.045,GLASS=HALF+.022,CLEAR=HALF-.025;
const TRAVEL=.718,DEPTH=.037,LOW=1.0645,HIGH=2.6315,MID=(LOW+HIGH)/2;
const smooth=u=>u*u*(3-2*u);
const near=(x,y)=>abs(x-y)<.001;
const mm=x=>Math.round(1000*Math.fround(x));
const key=(id,x,y,z)=>id+':'+mm(x)+':'+mm(y)+':'+mm(z);
function point(b,x,y,z){
    return new V(b.x+x*b.c-y*b.s,b.y+x*b.s+y*b.c,b.z+z);
}

// Split the original pane only behind existing mullions. The short upper
// lights and outer stiles stay fixed. Two narrow moving rails are recessed
// completely into the existing channels with the sash shut.
function splitGlass(parts){
    const at=parts.findIndex(p=>p[1]==='te-lightglass'&&near(p[5],WIDTH));
    if(at<0)return;
    const sheet=parts[at],bottom=sheet[4]-sheet[7]/2,top=sheet[4]+sheet[7]/2;
    const pane=(left,right,low,high)=>{
        const p=sheet.slice();p[2]=(left+right)/2;p[4]=(low+high)/2;
        p[5]=right-left;p[7]=high-low;return p;
    };
    const additions=[pane(-WIDTH/2,WIDTH/2,2.708,top)],templates=[];
    for(let j=-1;j<=1;j++){
        const x=j*STEP,center=pane(x-GLASS,x+GLASS,bottom,2.708);
        additions.push(pane(x-STEP/2,x-GLASS,bottom,2.708),center,pane(x+GLASS,x+STEP/2,bottom,2.708));
        const stiles=parts.filter(p=>abs(x-p[2])<.46&&(
            (p[1]==='te-grille'&&near(p[5],.036))||p[1]==='te-bead'||p[1]==='te-gasket'));
        const rails=parts.filter(p=>p[1]==='te-grille'&&near(p[2],x)&&p[5]>2)
            .map(p=>{const a=p.slice();a[3]=.030;a[5]=2*STILE;a[6]=.034;a[7]=.026;return a;});
        if(stiles.length!==6||rails.length!==2)return;
        additions.push(...rails);templates.push([center,...stiles,...rails]);
    }
    parts.splice(at,1,...additions);
    return templates;
}

export class SlidingWindows {
    constructor(S){
        this.bays=[];this.moving=new Set();this.open=new Set();
        this.templates=splitGlass(S.protos['te-room-window']||[]);
        if(!this.templates)return;
        for(const list of Object.values(S.parts)){
            for(let i=2;i<list.length;i++){
                const a=list[i];if(a[1]!=='te-room-window'||a[0]!=='i')continue;
                // _room_perimeter places the hidden solid, skirting and window
                // consecutively. Retain that solid until the first actual use.
                const wall=list[i-2];
                if(wall[1]!=='collision'||!near(wall[5],9.195)||!near(wall[6],.214)||!wall[12])continue;
                const b={x:a[2],y:a[3],z:a[4],c:cos(a[8]),s:sin(a[8]),wall,rotation:new Q(0,0,sin(a[8]/2),cos(a[8]/2))};
                b.offset=(wall[2]-b.x)*b.c+(wall[3]-b.y)*b.s;
                b.leaves=this.templates.map((_,i)=>({bay:b,x:(i-1)*STEP,rows:[],t:0,goal:0,side:1}));
                this.bays.push(b);
            }
        }
    }

    bind(renderer,sim){
        this.renderer=renderer;this.sim=sim;
        // Bind each material and centre to a row in geometry.js' existing
        // instanced batches. Other classrooms keep their original transforms.
        const ids=renderer.table.index,wanted=new Map(),materials=new Set();
        for(const b of this.bays)for(const [i,leaf] of b.leaves.entries()){
            for(const p of this.templates[i]){
                const u=point(b,p[2],p[3],p[4]),id=ids[p[1]];
                materials.add(id);wanted.set(key(id,u.x,u.y,u.z),leaf);
            }
        }
        for(const mesh of renderer.statics.children){
            const g=mesh.geometry,data=g.attributes.it?.data;
            if(!data||g.index?.count!==36||data.stride!==16)continue;
            const values=data.array;
            for(let k=12;k<values.length;k+=16){
                const id=values[k-9];if(!materials.has(id))continue;
                const x=values[k],y=values[k+1],leaf=wanted.get(key(id,x,y,values[k+2]));
                if(leaf)leaf.rows.push({data,k,x,y});
            }
        }
        this.bays=this.bays.filter(b=>b.leaves.every(l=>l.rows.length===9));
        this.templates=null;
        this.guard=new R.Cuboid(STILE-.003,.032,(HIGH-LOW)/2-.004);
        return this;
    }

    // Change a single classroom's invisible wall into sill, head, jambs, fixed
    // lights and three moving panes. Other rooms need no extra rigid bodies.
    activate(b){
        if(b.active)return true;
        const s=this.sim,w=s.world,p=b.wall;
        const ray=new R.Ray(point(b,b.offset,.24,p[7]/2),new V(b.s,-b.c,0));
        const hit=w.castRay(ray,.45,true,R.QueryFilterFlags.ONLY_FIXED,HUMAN,s.col,s.body,
            c=>s.solids.get(c.handle)?.m==='collision');
        if(!hit)return false;
        const c=hit.collider,target=c.translation();
        if(hypot(p[2]-target.x,p[3]-target.y,p[4]-target.z)>.003)return false;
        const left=b.offset-p[5]/2,right=b.offset+p[5]/2;
        const fixed=(x0,x1,z0,z1,glass=false)=>{
            s.fixed({k:'b',m:glass?'te-lightglass':'collision',q:b.rotation,
                pos:point(b,(x0+x1)/2,0,(z0+z1)/2),scale:new V(x1-x0,glass?.066:p[6],z1-z0)});
        };
        fixed(left,right,0,LOW);fixed(left,right,HIGH,p[7]);
        fixed(left,-WIDTH/2,LOW,HIGH);fixed(WIDTH/2,right,LOW,HIGH);
        let start=-WIDTH/2;
        for(const leaf of b.leaves){
            fixed(start,leaf.x-CLEAR,LOW,HIGH,true);start=leaf.x+CLEAR;
            leaf.center=point(b,leaf.x,.029,MID);
            const desc=R.RigidBodyDesc.kinematicPositionBased().setTranslation(...leaf.center.toArray()).setRotation(b.rotation);
            leaf.body=w.createRigidBody(desc);
            const shape=R.ColliderDesc.cuboid(STILE,.031,(HIGH-LOW)/2)
                .setCollisionGroups(DOOR).setFriction(.29).setRestitution(.13);
            leaf.col=w.createCollider(shape,leaf.body);
        }
        fixed(start,WIDTH/2,LOW,HIGH,true);
        s.solids.delete(c.handle);w.removeCollider(c,true);b.active=true;
        return true;
    }

    pick(){
        const s=this.sim;
        if(!s||s.holding||s.riding||s.seated||s.flying||s.inspecting||s.selection)return;
        const p=s.eye,d=s.forward;
        for(const b of this.bays){
            const z=p.z-b.z;if(z<.3||z>3.65)continue;
            const dx=p.x-b.x,dy=p.y-b.y,n=dy*b.c-dx*b.s;
            if(n<.14||n>1.95||abs(dx*b.c+dy*b.s-b.offset)>4.58)continue;
            const facing=d.x*b.s-d.y*b.c;if(facing<.22)continue;
            const dist=(n-.054)/facing,h=z+d.z*dist;
            if(dist>1.89||h<LOW||h>HIGH)continue;
            const hitX=(dx+d.x*dist)*b.c+(dy+d.y*dist)*b.s;
            for(const leaf of b.leaves){
                const u=hitX-leaf.x;
                // When the sash slides away the same opening remains a target,
                // so a second tap or E closes it without chasing the pull.
                if(abs(u)>STILE+.016&&abs(u-leaf.t*TRAVEL)>STILE+.016)continue;
                if(s.world.castRay(new R.Ray(p,d),(n-.12)/facing,true,undefined,HUMAN,s.col,s.body))return;
                return {leaf,side:leaf.t?Math.sign(leaf.t):u>0?-1:1};
            }
        }
    }

    prompt(){
        const hit=this.pick();
        return !hit?'':hit.leaf.goal?'合上窗扇':hit.side===1?'向左推窗':'向右推窗';
    }

    use(){
        const hit=this.pick();if(!hit)return false;
        const {leaf:l,side}=hit;
        if(!this.activate(l.bay))return false;
        l.start=l.t;l.goal=l.goal?0:side;l.time=0;
        l.duration=max(.18,.76*abs(l.goal-l.t));
        this.moving.add(l);this.open.add(l);
        this.sim.play('slide',l.center,.37);
        return true;
    }

    update(dt){
        for(const l of this.moving){
            const b=l.bay,s=this.sim;
            const u=min(1,(l.time+min(dt,.14))/l.duration);
            const t=l.start+(l.goal-l.start)*smooth(u);
            // The centre glass first seats on the inner runner, clearing the
            // adjacent fixed pane and its stile as it moves across them.
            const x=TRAVEL*t,y=DEPTH*smooth(min(1,abs(t)*9));
            const center=point(b,l.x+x,.029+y,MID);
            // A held or loose object can occupy a real opening. Pause the
            // runner until it clears rather than injecting an impulse into it.
            const jam=s.world.intersectionWithShape(center,b.rotation,this.guard,
                R.QueryFilterFlags.ONLY_DYNAMIC,DOOR,s.col,s.body);
            if(jam){
                if(!l.warning){s.notify('挪开窗边的物件，窗扇会继续滑动');l.warning=true;}
                continue;
            }
            l.warning=false;l.time=u*l.duration;l.t=t;l.center.copy(center);
            l.body.setNextKinematicTranslation(center);
            const dx=x*b.c-y*b.s,dy=x*b.s+y*b.c;
            for(const row of l.rows){
                const {data,k}=row;data.array[k]=row.x+dx;data.array[k+1]=row.y+dy;
                data.addUpdateRange(k,2);data.needsUpdate=true;
            }
            if(u===1){
                this.moving.delete(l);l.t=l.goal;
                if(!l.goal)this.open.delete(l);
                s.play('switch',l.center,l.goal?.16:.27);
                this.renderer.invalidate();
            }
        }
    }

    // For the outdoor sound mix, measure distance to the actual exposed gap.
    // Adjacent floors and classrooms never share a window's acoustic boost.
    openFactor(eye){
        let gain=0;
        for(const l of this.open){
            const width=max(0,TRAVEL*abs(l.t)-(STILE-CLEAR));
            if(!width)continue;
            const b=l.bay,z=(eye.z??eye[2])-b.z;
            if(z<0||z>b.wall[7])continue;
            const dx=(eye.x??eye[0])-b.x,dy=(eye.y??eye[1])-b.y;
            const x=dx*b.c+dy*b.s,n=dy*b.c-dx*b.s;
            if(n<0||n>=3.4||abs(x-b.offset)>b.wall[5]/2)continue;
            const center=l.x-Math.sign(l.t)*(CLEAR-width/2);
            const d=hypot(max(0,abs(x-center)-width/2),n,max(0,LOW-z,z-HIGH));
            const proximity=smooth(min(1,max(0,(3.4-d)/2.6)));
            gain=max(gain,proximity*width/(TRAVEL-(STILE-CLEAR)));
        }
        return min(1,gain);
    }
}
