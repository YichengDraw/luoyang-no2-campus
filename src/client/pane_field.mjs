// Per-pane Lagrangian model. Units are mm, s, uL (=mm^3), m/s for air.
// A spherical cap of footprint radius a and cap height a*tan(theta/2).
// Contact angles and dissipation are design parameters, not surveyed site data.
// Furmidge contact-line force, see https://pmc.ncbi.nlm.nih.gov/articles/PMC12080332/
import {Glaze,CX,CY} from './pane_storm.mjs';
const {min,max,cos,sin,PI,atan2,sqrt,ceil,abs,hypot,exp,cbrt,floor}=Math;
const rad=PI/180,T=Math.tan(54*rad*.5);
export const CAP=PI*T*(3+T*T)/6;
const sigma=.072, hysteresis=cos(43*rad)-cos(68*rad), k=.74;
export const CONTACT=2000*k*sigma*hysteresis;  // uN/mm of footprint radius
export const GRAVITY=9.80665*.9982;             // uN/uL
const cell=13,STEP=1/60;
export const pinRadius=Math.sqrt(CONTACT/(GRAVITY*CAP));
export function catchRatio(normalSpeed,along,vertical=0,up=0){
    // Project the rain flux onto a vertical or tilted plane. Include a weak
    // wind-independent splash term attenuated on the lee side, and turbulence.
    const fall=max(1.2,5.1-vertical*.45),inward=normalSpeed+up*fall;
    const scatter=(.105+.012*min(7,abs(along)))/(1+.60*max(0,-inward));
    return min(3.4,scatter+.80*max(0,inward)/fall);
}
export function paneBudget(grade){
    return grade===1?1450:grade===2?2450:3150;
}
export class PaneField{
    constructor(width,height,seed=25,limit=2600){
        this.w=width;this.h=height;this.seed=(seed>>>0)||25;
        this.limit=limit;this.area=width*height*1e-6;
        this.drops=[];this.films=[];this.time=0;this.left=0;this.budget=0;this.needed=0;
        this.deposit=0;this.dried=0;this.runoff=0;this.joins=0;this.splits=0;
        this.hx=ceil(width/cell);this.hy=ceil(height/cell);
        this.grid=new Int32Array(this.hx*this.hy);
        this.fall=1;
    }
    setClimate(env){
        this.sky=env;
        this.coat??=new Glaze(this.w,this.h);
    }
    rand(){
        // Independent repeatable storms per piece of glass.
        let x=this.seed|0;x^=x<<13;x^=x>>>17;x^=x<<5;
        this.seed=x>>>0;return this.seed/4294967296;
    }
    add(x,y,r,ux=0,vy=0){
        const v=CAP*r*r*r;
        this.deposit+=v;
        return this.make(x,y,v,ux,vy);
    }
    make(x,y,v,ux=0,vy=0){
        const r=cbrt(v/CAP);
        const q={x,y,ux,vy,v,r,drag:.76+.47*this.rand(),shape:this.rand(),
            fresh:true,runs:0,gap:12+this.rand()*49,wobble:this.rand()*6.28,next:-1};
        this.drops.push(q);return q;
    }
    // Flux in mm/hr per square metre converts to 1e6 uL / h. Overwhelming
    // rain is accumulated into nearby drops to keep a bounded particle count.
    feed(amount,initial=false){
        if(amount<=0)return;
        this.deposit+=amount;
        if(this.coat){
            const intensity=this.sky.rate*this.sky.fraction;
            const mist=amount*(.055+.31*intensity/(intensity+17));
            this.coat.rain(mist,this.sky);
            amount-=mist;
        }
        this.budget+=amount;
        const b=this.drops,n=b.length,space=this.limit-n;
        const spread=initial?max(1,cbrt(amount/(max(1,space)*2.46))):1;
        while(space>0&&b.length<this.limit){
            if(!this.needed){
                const r=(.245+2.128*this.rand()**2.31)*min(2.1,spread);
                this.needed=CAP*r*r*r;
            }
            if(this.needed>this.budget)break;
            const r=cbrt(this.needed/CAP);
            let x,y;
            if(this.sky){
                const bin=this.sky.select(this.rand());
                x=r+(bin%CX+this.rand())*(this.w-2*r)/CX;
                y=r+(floor(bin/CX)+this.rand())*(this.h-2*r)/CY;
            }else{
                x=r+this.rand()*(this.w-2*r);y=r+this.rand()*(this.h-2*r);
            }
            const q=this.make(x,y,this.needed);
            // A preset opens mid-shower. Large beads are already in motion.
            if(initial&&q.r>pinRadius*sqrt(q.drag))q.vy=55+113*this.rand();
            this.budget-=this.needed;this.needed=0;
        }
        if(b.length>=this.limit&&this.budget>.02){
            const portions=min(ceil(this.budget/1.47),min(90,b.length));
            const share=this.budget/portions;
            // Beyond the visible particle budget, feed the wetted glass
            // instead of enlarging a few isolated drops to centimetres.
            let overflow=0;
            for(let i=0;i<portions;i++){
                const q=b[floor(this.rand()*b.length)];
                const load=this.coat?min(share*.58,6.3,max(0,82-q.v))*min(1,this.sky.at(q.x/this.w,q.y/this.h)):share;
                overflow+=share-load;
                if(load){q.v+=load;q.r=cbrt(q.v/CAP);q.fresh=true;}
            }
            if(overflow>0)this.coat.rain(overflow,this.sky);
            this.budget=0;
        }
    }
    prime(flux,seconds=5.2){
        // Only used for a newly visible pane in an ongoing shower.
        this.feed(flux*this.area*(1e6/3600)*seconds,true);
    }
    advance(seconds,flux,wind=0,wet=1,down=1){
        if(seconds<=0)return;
        // Avoid replaying old frames after a long walk or a suspended tab.
        if(seconds>.28){
            const gap=seconds-.14;
            this.age(gap,flux,wet,wind);
            if(flux>0)this.prime(flux,min(4.2,gap));
            seconds=.14;
        }
        this.fall=down;
        this.left+=seconds;
        while(this.left+1e-11>=STEP){
            this.left-=STEP;
            this.step(STEP,flux,wind,wet);
        }
    }
    agingRate(flux,wet,wind){
        // Reduced evaporation during rainfall. The global wetness field is
        // only a humidity proxy, never a switch for deleting surface water.
        return (flux>0?.00073:.0105-.0061*wet)*(1+.048*min(15,abs(wind)));
    }
    age(dt,flux,wet,wind){
        const rate=this.agingRate(flux,wet,wind),b=this.drops;
        this.time+=dt;
        let n=0;
        for(const q of b){
            if(q.vy>20&&q.y+q.vy*dt>this.h){this.runoff+=q.v;continue;}
            const r=max(0,q.r-rate*PI*dt/(3*CAP));
            const v=r<.124?0:CAP*r*r*r;
            this.dried+=q.v-v;
            if(!v)continue;
            q.r=r;q.v=v;q.fresh=true;b[n++]=q;
        }
        b.length=n;
        this.fadeStrips(dt,rate);
        this.coat?.flow(dt,wind,this.fall,flux>0?.000008:.00088+.00028*(1-wet),this);
    }
    fadeStrips(dt,rate){
        const films=this.films;
        let n=0;
        for(let i=0;i<films.length;i++){
            const f=films[i];
            const loss=min(f.v,dt*(.0019+rate)*f.area);
            f.v-=loss;this.dried+=loss;
            if(f.v>1e-7)films[n++]=f;
            else if(f.v>0)this.dried+=f.v;
        }
        films.length=n;
    }
    leaveFilm(q,x0,y0,len,wind){
        const w=q.r*(.43+.09*sin(q.shape*4.3+q.y*.043)+.033*cos(q.y*.118)),size=len*2*w;
        let v=min(q.v*.22,size*(.0052+.0027*q.shape));
        if(v<1e-6)return;
        q.v-=v;
        // Split a small satellite bead from an unstable, necking tail.
        q.runs+=len;
        if(q.runs>q.gap&&q.r>1.6&&this.drops.length<this.limit){
            q.runs=0;q.gap=14+this.rand()*65;
            const vol=CAP*(.42+.40*this.rand())**3;
            q.v-=vol;this.splits++;
            this.make(x0+(this.rand()-.5)*w,y0-q.r*1.92,vol);
        }
        q.r=cbrt(q.v/CAP);
        const films=this.films,prev=q.tail;
        if(this.coat){
            // A trail can fill an older wet patch. Unresolved trails are
            // entirely transferred to the thin layer, never discarded.
            const bleed=films.length>=this.limit*1.19?v:.17*v;
            this.coat.add(.5*(q.x+x0),.5*(q.y+y0),bleed);
            v-=bleed;if(v<=0)return;
        }
        if(prev&&prev.v>1e-6&&prev.length+len<9.5&&abs(prev.x1-x0)+abs(prev.y1-y0)<.022){
            prev.v+=v;prev.area+=size;prev.x1=q.x;prev.y1=q.y;prev.length+=len;prev.w=.7*prev.w+.3*w;
        }else{
            const f={x0,y0,x1:q.x,y1:q.y,length:len,w,v,area:size};
            films.push(f);q.tail=f;
        }
    }

    step(dt,flux,wind,wet){
        const b=this.drops,h=this.h,w=this.w;
        this.time+=dt;
        this.feed(flux*this.area*dt*(1e6/3600));
        const rate=this.agingRate(flux,wet,wind);
        this.fadeStrips(dt,rate);
        this.coat?.flow(dt,wind,this.fall,flux>0?.000008:.00088+.00028*(1-wet),this);
        if(!b.length)return;
        const grid=this.grid,cols=this.hx,rows=this.hy;
        grid.fill(-1);
        const fall=this.fall*GRAVITY,dr=rate*PI*dt/(3*CAP),air=.0414*wind*abs(wind);
        const count=b.length;
        let largest=0;
        for(let i=0;i<count;i++){
            const q=b[i];
            // dV/dt = -rate * wetted area. A fixed-angle cap shrinks linearly.
            const r=q.r-dr,v=r<.124?0:CAP*r*r*r;
            this.dried+=q.v-v;q.v=v;q.r=r;
            if(!v)continue;
            largest=max(largest,r);
            const c=min(cols-1,max(0,floor(q.x/cell)))+cols*min(rows-1,max(0,floor(q.y/cell)));
            q.next=grid[c];grid[c]=i;
        }
        for(let i=0;i<count;i++){
            const q=b[i];
            if(!q.v)continue;
            const x=q.x,y=q.y,r=q.r;
            // Static hysteresis breaks under gravity and tangential air drag.
            // Once in motion the receding angle relaxes. Viscous line drag
            // gives a terminal velocity rather than a free-fall trajectory.
            const sliding=abs(q.ux)+abs(q.vy)>1.6,fx=air*r*r,fy=q.v*fall;
            const lube=this.coat?min(1,this.coat.depth(x,y)/.025):0;
            const net2=fx*fx+fy*fy,pin=CONTACT*r*q.drag*(sliding?.73:1)*(1-.32*lube);
            if(net2>pin*pin||sliding){
                const net=sqrt(net2),gain=max(0,1-pin/max(.0001,net));
                const tau=.038+.019*min(2,r*.36),relax=1-exp(-dt/tau);
                const mag=1000*tau*gain/(.9982*q.v);
                const wobble=(.067*sin(q.y*.069+q.wobble)+.054*sin(q.y*.025+q.shape*7.1));
                q.ux+=(mag*(fx+wobble*fy)-q.ux)*relax;
                q.vy+=(mag*fy-q.vy)*relax;
                q.x+=q.ux*dt;q.y+=q.vy*dt;
                const len=hypot(q.x-x,q.y-y);
                if(len>.07&&(this.coat||this.films.length<this.limit*1.19)){
                    if(this.coat)q.v+=this.coat.collect(.5*(x+q.x),.5*(y+q.y),.57*r*len);
                    this.leaveFilm(q,x,y,len,wind);
                }
                if(q.x<0||q.x>w||q.y<0||q.y>h){this.runoff+=q.v;q.v=0;continue;}
            }else{
                q.ux=0;q.vy=0;
                if(!q.fresh)continue;
            }
            q.fresh=false;
            // Swept contact against a spatial hash. A fast bead still collects
            // tiny pinned caps between the two time samples. Recompute volume
            // and momentum on contact instead of lerping the two radii.
            const reach=r+largest,dx=q.x-x,dy=q.y-y,span=dx*dx+dy*dy;
            const left=max(0,floor((min(x,q.x)-reach)/cell)),right=min(cols-1,floor((max(x,q.x)+reach)/cell));
            const top=max(0,floor((min(y,q.y)-reach)/cell)),bottom=min(rows-1,floor((max(y,q.y)+reach)/cell));
            for(let cy=top;cy<=bottom;cy++)for(let cx=left;cx<=right;cx++){
                for(let j=grid[cy*cols+cx];j>=0;j=b[j].next){
                    if(i===j)continue;
                    const a=b[j];
                    if(!a.v)continue;
                    const t=span>.003?min(1,max(0,((a.x-x)*dx+(a.y-y)*dy)/span)):1;
                    const X=a.x-(x+dx*t),Y=a.y-(y+dy*t);
                    const touch=(a.r+q.r)*.985;
                    if(X*X+Y*Y>touch*touch)continue;
                    const joint=a.v+q.v,ratio=a.v/joint;
                    q.x+=(a.x-q.x)*ratio;q.y+=(a.y-q.y)*ratio;
                    q.ux+=(a.ux-q.ux)*ratio;q.vy+=(a.vy-q.vy)*ratio;
                    q.drag+=(a.drag-q.drag)*ratio;
                    q.v=joint;q.r=cbrt(joint/CAP);a.v=0;this.joins++;q.fresh=true;
                }
            }
        }
        let n=0;
        for(let i=0;i<b.length;i++)if(b[i].v)b[n++]=b[i];
        b.length=n;
    }
    stats(){
        let liquid=0,running=0,film=0;
        for(const q of this.drops){liquid+=q.v;if(abs(q.vy)+abs(q.ux)>1.6)running++;}
        for(const f of this.films)film+=f.v;
        const {deposit,dried,runoff,budget,joins,splits}=this;
        const glaze=this.coat?.total||0;
        return {count:this.drops.length,running,film,glaze,strips:this.films.length,deposit,dried,runoff,
            budget,liquid,joins,splits,error:deposit-dried-runoff-film-budget-liquid-glaze};
    }
}
