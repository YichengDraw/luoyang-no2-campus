// World dimensions in metres. Heights and yaw are local to the table's foot.
const {min,max,hypot,cos,sin,abs,PI}=Math;
const clip=(v,a,b)=>max(a,min(b,v));
const X=.342,Y=.267,dx=.0036,dy=.003608108108108108,nx=190,ny=148,stride=nx+1;
export const grid={X,Y,dx,dy,nx,ny,stride};
export function relief(x,y){
    const u=.043*sin(10*y-.291)+.022*cos(y*21+.71);
    const w=.039+.007*cos(y*17+.377);
    const a=.011*Math.exp(-((x+.213)**2+(y-.107)**2)/.017)+.009*Math.exp(-((x-.208)**2+(y-.023)**2)/.009);
    const grain=.0012*sin(x*96+y*31)+.0007*cos(83*y-x*131)+.0004*sin(x*170-y*70);
    return .699+clip((abs(x-u)-w)/.036,0,1)*(.022+a+grain);
}
// Half-width, half-depth and height in mm. Rounded pieces use a disc.
const forms={
 House0:['红顶房子',33,28,64],House1:['绿顶房子',33,28,53],House2:['小塔',28,28,73,1],
 House3:['三层亭',36,36,128],Tree0:['青松',26,26,92,1],Tree1:['小松树',26,26,92,1],
 Tree2:['绿叶树',27,27,86,1],Tree3:['金叶树',27,27,86,1],Car0:['小汽车',33,18,37],
 Car1:['帆船',33,14,69],Car2:['客车',38,18,39],Pet0:['小白马',43,14,69],
 Pet1:['小马',43,14,69],Fig0:['蓝衣人偶',15,15,63,1],Fig1:['黄衣人偶',15,15,63,1],
 Fig2:['青衣人偶',15,15,63,1],Bridge:['木桥',79,27,58]
};
function axes(p,a){
    p.a=a;p.c=cos(a);p.s=sin(a);
    p.ex=p.disc?p.w:abs(p.c)*p.w+abs(p.s)*p.d;
    p.ey=p.disc?p.w:abs(p.s)*p.w+abs(p.c)*p.d;
}
function contact(p,b){
    const x=p.x-b.x,y=p.y-b.y,r=p.rad+b.rad+.001;
    if(x*x+y*y>=r*r)return null;
    if(p.disc&&b.disc){
        const h=hypot(x,y);
        return {dx:h?x/h:1,dy:h?y/h:0,d:r-h};
    }
    if(p.disc||b.disc){
        const u=p.disc?p:b,v=p.disc?b:p,f=p.disc?1:-1;
        const l=f*(x*v.c+y*v.s),m=f*(y*v.c-x*v.s);
        let a=l-clip(l,-v.w,v.w),c=m-clip(m,-v.d,v.d),s=hypot(a,c);
        if(s>=u.w+.001)return null;
        if(s<1e-10){
            const t=v.w-abs(l),k=v.d-abs(m);
            a=t<k?(l<0?-1:1):0;c=t<k?0:(m<0?-1:1);s=-min(t,k);
        }else{a/=s;c/=s;}
        return {dx:f*(a*v.c-c*v.s),dy:f*(a*v.s+c*v.c),d:u.w+.001-s};
    }
    let d=9,dx,dy;
    for(const u of [p,b]){
        const v=u===p?b:p;
        for(let j=0;j<2;j++){
            const l=j?-u.s:u.c,m=j?u.c:u.s,t=x*l+y*m;
            const overlap=(j?u.d:u.w)+v.w*abs(v.c*l+v.s*m)+v.d*abs(v.c*m-v.s*l)+.001-abs(t);
            if(overlap<=0)return null;
            if(overlap<d){d=overlap;dx=t<0?-l:l;dy=t<0?-m:m;}
        }
    }
    return {dx,dy,d};
}
function snapshot(p){return [p.x,p.y,p.z,p.a,p.rx,p.ry];}
function restore(p,s){
    [p.x,p.y,p.z,p.a,p.rx,p.ry]=s;axes(p,p.a);p.v=0;p.bounce=false;
}
export class Sandbox {
    constructor(origin,items){
        this.items=items.map((a,index)=>{
            const [label,w,d,h,disc]=forms[a.proto.slice(2)];
            const f=(a.scale||1)*.001;
            const p={index,label,w:w*f,d:d*f,h:h*f,disc:!!disc,rad:f*(disc?w:hypot(w,d)),
                x:a.p[0]-origin[0],y:a.p[1]-origin[1],z:a.p[2]-origin[2],rx:0,ry:0,v:0};
            axes(p,a.rz);p.initial=snapshot(p);return p;
        });
        this.base=new Float32Array(stride*(ny+1));
        for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++)this.base[j*stride+i]=relief(i*dx-X,j*dy-Y);
        this.h=this.base.slice();this.history=[];this.dirty=true;
        this.held=null;this.falling=null;this.scratch=false;this.modifications=0;
    }
    sample(x,y){
        const u=clip((x+X)/dx,0,nx-.0001),v=clip((y+Y)/dy,0,ny-.0001);
        const i=u|0,j=v|0,k=i+stride*j,h=this.h,a=u-i,b=v-j;
        return (h[k]*(1-a)+a*h[k+1])*(1-b)+(h[k+stride]*(1-a)+a*h[k+stride+1])*b;
    }
    support(p){
        // The boat floats at the exposed blue patch. On the banks the rigid
        // base spans several samples so models tilt gently with the sand.
        const z=(u,v)=>max(.70145,this.sample(p.x+u*p.c-v*p.s,p.y+v*p.c+u*p.s));
        const r=p.w*.593,l=p.d*.638;
        const a=z(-r,0),b=z(r,0),c=z(0,-l),d=z(0,l);
        p.rx=clip((d-c)/(2*l),-.117,.117);p.ry=clip((a-b)/(2*r),-.117,.117);
        const peak=max(a-p.ry*r,b+p.ry*r,c+p.rx*l,d-p.rx*l,z(0,0));
        return max(.701,peak-.0024);
    }
    overlaps(p){
        for(const b of this.items)if(p.index!==b.index&&contact(p,b))return true;
        return false;
    }
    constrain(q){
        q.x=clip(q.x,-X+q.ex+.003,X-q.ex-.003);
        q.y=clip(q.y,-Y+q.ey+.003,Y-q.ey-.003);
    }
    place(p,x,y,a=p.a){
        // Resolve the shortest separating motion on the four oriented axes
        // or the nearest rounded edge. Other toys stay planted in the sand.
        const q={...p,x,y};axes(q,a);
        let ok=false;
        for(let k=0;k<12;k++){
            this.constrain(q);let moved=false;
            for(const b of this.items){
                if(q.index===b.index)continue;
                const t=contact(q,b);if(!t)continue;
                q.x+=t.dx*(t.d+.00012);q.y+=t.dy*(t.d+.00012);moved=true;
            }
            if(!moved){ok=true;break;}
        }
        // A tight gap near the edge may have no direct valid projection.
        if(!ok)for(let k=1;k<=12&&!ok;k++)for(let j=0;j<16;j++){
            q.x=x+.009*k*cos(j*PI/8);q.y=y+.009*k*sin(j*PI/8);this.constrain(q);
            if(!this.overlaps(q)){ok=true;break;}
        }
        if(!ok)return false;
        p.x=q.x;p.y=q.y;axes(p,a);p.floor=this.support(p);
        p.z=p.floor+.041;return true;
    }
    save(state){
        this.history.push(state);if(this.history.length>18)this.history.shift();
        this.modifications++;
    }
    settle(){
        const p=this.falling;if(!p)return;
        p.z=p.floor;p.v=0;this.falling=null;
    }
    lift(p){
        this.end();this.settle();this.save({p,start:snapshot(p)});
        this.held=p;p.floor=p.z;p.z+=.041;
    }
    end(){
        if(this.held){this.falling=this.held;this.held=null;this.falling.v=0;this.falling.bounce=false;}
        this.scratch=false;this.prev=null;this.backup=null;
    }
    step(dt){
        const p=this.falling;if(!p)return false;
        for(let t=min(.16,dt);t>0;t-=1/240){
            const u=min(1/240,t);
            p.z+=p.v*u-.5*9.80665*u*u;p.v-=9.80665*u;
            if(p.z<=p.floor){
                p.z=p.floor;
                if(!p.bounce&&p.v<-.17){p.v*=-.077;p.bounce=true;}
                else{this.settle();return true;}
            }
        }
        return false;
    }
    undo(){
        this.end();this.settle();const s=this.history.pop();if(!s)return false;
        if(s.p)restore(s.p,s.start);
        if(s.all)this.items.forEach((p,i)=>restore(p,s.all[i]));
        if(s.h){this.h.set(s.h);this.dirty=true;}
        this.modifications++;return true;
    }
    reset(){
        this.end();this.settle();
        this.save({all:this.items.map(snapshot),h:this.h.slice()});
        this.items.forEach(p=>restore(p,p.initial));this.h.set(this.base);this.dirty=true;
    }
    startStroke(){
        this.end();this.settle();this.scratch=true;this.backup=this.h.slice();
    }
    stroke(x,y,smooth=false){
        if(!this.scratch)return;
        if(abs(x)>=X||abs(y)>=Y){this.prev=null;return;}
        const [a,b]=this.prev||[x,y],n=max(1,Math.ceil(hypot(x-a,y-b)/.0038));
        for(let k=1;k<=n;k++)this.stamp(a+(x-a)*k/n,b+(y-b)*k/n,smooth);
        this.prev=[x,y];
    }
    stamp(x,y,smooth){
        const w=smooth?.024:.0114,r=smooth?w:.0196;
        const candidates=this.items.filter(p=>abs(p.x-x)<p.ex+r&&abs(p.y-y)<p.ey+r);
        const ring=[];let cut=0,weights=0,changed=false;
        for(let j=max(1,Math.ceil((y-r+Y)/dy));j<=min(ny-1,(y+r+Y)/dy);j++){
            const v=j*dy-Y;
            for(let i=max(1,Math.ceil((x-r+X)/dx));i<=min(nx-1,(x+r+X)/dx);i++){
                const u=i*dx-X,k=i+j*stride,o=this.base[k],a=u-x,b=v-y,d=a*a+b*b;
                if(d>r*r||o<.711)continue;
                let blocked=false;
                for(const p of candidates){
                    const l=u-p.x,t=v-p.y;
                    if(abs(l*p.c+t*p.s)<p.w+.002&&abs(t*p.c-l*p.s)<p.d+.002){blocked=true;break;}
                }
                if(blocked)continue;
                const p=this.h[k];
                if(smooth){
                    const f=clip(2.1*(1-d/(w*w)),0,1);
                    this.h[k]=p+(o-p)*f;changed=changed||p!==this.h[k];
                }else if(d<w*w){
                    const goal=o-.0064*(1-d/(w*w))**2;
                    if(p>goal){this.h[k]=goal;cut+=p-goal;changed=true;}
                }else if(p>=o-.00014&&p<o+.0032){
                    const t=(Math.sqrt(d)-w)/(r-w),g=4*t*(1-t);
                    if(g>0){ring.push(k,g);weights+=g;}
                }
            }
        }
        // Redistribute displaced grains onto the two shallow shoulders.
        if(cut&&weights)for(let j=0;j<ring.length;j+=2){
            const k=ring[j];this.h[k]=min(this.base[k]+.0032,this.h[k]+cut*ring[j+1]/weights);
        }
        if(changed){
            if(this.backup){this.save({h:this.backup});this.backup=null;}
            this.dirty=true;
        }
    }
}

