// Ground hydrology and snow prints. One real-time second is one weather
// second. Water-equivalent depth (SWE) is in mm, world distances in m.
// Initial snow scales exactly like Weather.update: +rate*dt/14000.
const {min,max,floor,ceil,round,abs,sqrt,sin,cos,hypot,pow}=Math;
const clip=x=>max(0,min(1,x));
const ease=x=>(x=clip(x),x*x*(3-2*x));
export const N=640, CELL=1/80, RANGE=N*CELL, AREA=400;
const TREE_X=-128,TREE_Y=-32, GRID=AREA/N;
const ZERO=48, MAX=255-ZERO;
export const LOCALE=[TREE_X,TREE_Y,1/AREA,ZERO/255];
const MAX_MARKS=256;
const iceLatent=333400, vaporLatent=2450000; // J/kg, 1 mm of water = 1 kg/m²

export class WaterBalance {
    constructor(){this.mode=0;this.storm=0;}
    advance(w,sunZ,daylight){
        const mode=w.snow>0?1:w.id==='after'?2:0;
        const reset=mode!==this.mode||(mode===2&&w.wet>this.lastWet+.0001);
        this.lastWet=w.wet;
        const dt=mode&&!reset?max(0,w.time-this.clock):0;
        if(reset||this.type!==w.id){
            this.depth=w.snow*14000/3600;
            this.sun=0;this.ambient=0;
            if(reset)this.storm=0;
        }
        this.mode=mode;this.type=w.id;this.clock=w.time;
        if(!mode||!dt)return reset;
        // Surface energy budget. Approximate irradiance, cloud extinction,
        // transfer coefficients and temperature are scenario inputs, not
        // readings from the school. Account for the existing sky clock.
        const beam=840*max(0,sunZ)*min(1,daylight*1.34)*pow(1-w.cloud,.86);
        if(mode===1){
            const gain=w.flakes*dt/3600;
            this.storm+=gain;
            this.depth=min(18,this.depth+gain);
            const loss=max(0,-w.temp)*(3.6+.72*w.ref);
            this.sun+=dt*max(0,.28*beam-loss)/iceLatent;
            // Small conductive loss on warm, exposed roof slabs and pavement.
            this.ambient+=dt*max(0,10.2+2.1*w.temp-.29*w.ref)/iceLatent;
        }else{
            this.sun+=dt*.58*beam/vaporLatent;
            this.ambient+=dt*max(0,w.temp)*(1.6+.54*w.ref)/vaporLatent;
        }
        return reset;
    }
    film(canopy,low,direct){
        // Matched by wetFilm() on the GPU, including shade and drainage.
        const water=(.074+.232*low)*(1-.72*canopy)-.032-this.ambient-this.sun*direct;
        return ease((water+.021)/.124);
    }
}

const crowns={sap:1.10,crown:1.60,locust:1.60,ash:1.70,oak:2.20,column:.92,cloud:2.34};
function rasterCanopy(data,flora){
    // Branch length and scale come from the procedural plant geometry.
    // Interception is fractional, and overlapping crowns admit less snow.
    for(const [kind,x,y,z,h,az,tilt,spread,detail] of flora){
        if(!crowns[kind]||detail>3||h<1.5||z>3)continue;
        const c=cos(az),s=sin(az),lean=(tilt||0)*h*.63;
        const u=(x-TREE_X-lean*(c-.63*s))/GRID-.5,v=(y-TREE_Y-lean*(s+.63*c))/GRID-.5;
        const r=crowns[kind]*(h/7.2)*spread*1.38/GRID;
        const dx=max(.92,r),dy=max(.85,.90*r);
        const cap=kind==='column'?.72:kind==='cloud'?.79:kind==='sap'?.49:.68;
        for(let j=max(0,ceil(v-dx));j<=min(N-1,floor(v+dx));j++)
            for(let i=max(0,ceil(u-dx));i<=min(N-1,floor(u+dx));i++){
                const a=((i-u)*c+(j-v)*s)/dx,b=((j-v)*c-(i-u)*s)/dy;
                const q=1-a*a-b*b;
                if(q<=0)continue;
                const t=4*(j*N+i)+2;
                data[t]=round(data[t]+(255-data[t])*cap*ease(q*1.34));
            }
    }
}

// A single RGBA8 image uses two independent mappings. BA is a permanent
// campus-scale map (interception and tiny pavement lows). RG is a local
// 12.5 mm grid storing signed compression and floor elevation. Its origin
// moves only in integral texels. The stamp history stays in world space.
export class Tracks {
    constructor(flora=[]){
        this.data=new Uint8Array(N*N*4);
        let seed=0x55ab2971;
        for(let k=0;k<this.data.length;k+=4){
            seed=(Math.imul(1664525,seed)+1013904223)>>>0;
            this.data[k]=ZERO;this.data[k+1]=128;
            this.data[k+3]=seed>>>24;
        }
        rasterCanopy(this.data,flora);
        this.touched=[];this.marks=[];this.x=this.y=Infinity;
        this.replayAt=Infinity;this.dirty=true;
    }
    sample(x,y,channel){
        const u=(x-TREE_X)/GRID-.5,v=(y-TREE_Y)/GRID-.5;
        if(u<0||v<0||u>=N-1||v>=N-1)return channel===2?0:.5;
        const i=floor(u),j=floor(v),a=u-i,b=v-j,f=this.data,t=4*(j*N+i)+channel;
        return ((f[t]*(1-a)+f[t+4]*a)*(1-b)+(f[t+4*N]*(1-a)+f[t+4*N+4]*a)*b)/255;
    }
    clear(){
        for(const i of this.touched){this.data[i]=ZERO;this.data[i+1]=128;}
        if(this.touched.length)this.dirty=true;
        this.touched.length=0;
    }
    breakTrail(){this.front=this.rear=undefined;}
    reset(){
        this.marks.length=0;this.clear();this.breakTrail();this.replayAt=Infinity;
    }
    move(x,y,swe){
        const a=round(x)-RANGE*.5,b=round(y)-RANGE*.5;
        if(this.x===a&&this.y===b&&swe<this.replayAt)return;
        this.x=a;this.y=b;this.clear();
        this.replayAt=Infinity;
        let n=0;
        for(const m of this.marks){
            if(swe>=m.until)continue;
            this.marks[n++]=m;
            this.paint(m,swe);
        }
        this.marks.length=n;
    }
    record(m,swe){
        this.marks.push(m);
        if(this.marks.length>MAX_MARKS)this.marks.shift();
        this.paint(m,swe);
    }
    foot(x,y,z,yaw,side,swe,depth){
        const sign=side<0?-1:1;
        const a=yaw-sign*.073;
        this.record({kind:'step',x,y,z,dx:-sin(a),dy:cos(a),sign,
            deposited:swe,until:swe+min(2.6,max(.24,depth*.67))},swe);
    }
    wheel(x,y,z,dx,dy,axle,swe,depth){
        const tire=axle>0?'front':'rear',last=this[tire];
        this[tire]={x,y,z};
        let length=last?hypot(x-last.x,y-last.y):Infinity;
        if(length<.001)return;
        if(length<.66&&abs(z-last.z)<.085){
            dx=(x-last.x)/length;dy=(y-last.y)/length;
            x=(x+last.x)*.5;y=(y+last.y)*.5;
        }else{
            // The first mark ends exactly at the hub projection.
            length=.062;x-=dx*length*.5;y-=dy*length*.5;
        }
        this.record({kind:'wheel',x,y,z,dx,dy,len:.5*length,
            deposited:swe,until:swe+min(2.9,max(.22,depth*.76))},swe);
    }
    paint(m,swe){
        const tire=m.kind==='wheel',u=(m.x-this.x)/CELL-.5,v=(m.y-this.y)/CELL-.5;
        const radius=tire?m.len+.048:.167;
        const a=max(0,ceil(u-radius/CELL)),b=min(N-1,floor(u+radius/CELL));
        const c=max(0,ceil(v-radius/CELL)),d=min(N-1,floor(v+radius/CELL));
        if(a>b||c>d)return;
        this.replayAt=min(this.replayAt,swe+.026,m.until);
        const fresh=clip((m.until-swe)/(m.until-m.deposited));
        const height=round(128+m.z*240),f=this.data;
        for(let j=c;j<=d;j++)for(let i=a;i<=b;i++){
            const x=(i-u)*CELL,y=(j-v)*CELL;
            const l=y*m.dy+x*m.dx,r=x*m.dy-y*m.dx;
            let edge,value;
            if(tire){
                // A 43 mm tyre and shallow raised shoulders. Rounded ends
                // join adjacent segments without double-counting pressure.
                const q=max(0,abs(l)-m.len);
                edge=sqrt(q*q+r*r)-.0215;
                if(edge>.019)continue;
                value=.935-.198*ease((.009-abs(r))/.009);
            }else{
                // Rounded heel, narrow medial arch and asymmetric forefoot.
                // Separate lug rows remain perceptible at a walking distance.
                const h=r*m.sign;
                const w=h-.007*ease((l+.065)/.061)+.010*ease((l-.019)/.067);
                const heel=(sqrt((w/.038)**2+((l+.083)/.052)**2)-1)*.039;
                const arch=(sqrt(((w-.012)/.030)**2+((l+.026)/.061)**2)-1)*.03;
                const fore=(sqrt((w/.051)**2+((l-.054)/.084)**2)-1)*.053;
                edge=min(heel,arch,fore);
                if(edge>.019)continue;
                const tread=cos((l-.364*abs(w))*157.1);
                value=(heel<min(arch,fore)?.96:fore<arch?.91:.64)-.39*ease((tread+.16)/1.12);
            }
            const deep=ease((.0065-edge)/.014);
            const lip=.20*ease((.018-abs(edge-.009))/.012);
            const signed=round(fresh*MAX*(deep*value-(1-deep)*lip));
            if(!signed)continue;
            const k=4*(j*N+i),old=f[k]-ZERO;
            if((signed>0&&old>=signed)||(signed<0&&old!==0&&old<=signed)||(signed<0&&old>0))continue;
            if(!old)this.touched.push(k);
            f[k]=ZERO+signed;f[k+1]=height;
            this.dirty=true;
        }
    }
}
