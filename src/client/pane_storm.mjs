// A nearby pane is divided into small independent catchments. Exterior
// approach velocity is sampled from the school's existing airflow lattice.
// Units are SI in optics and meteorology, mm/s and microlitres in the film.
import {drops,fallSpeed} from './airfield.mjs';
const {min,max,exp,abs,hypot,floor}=Math;
const clamp=(x,a,b)=>min(b,max(a,x)),sat=x=>clamp(x,0,1);
export const CX=4,CY=8,FX=20,FY=32;
const N=CX*CY,CELLS=FX*FY;
const massSamples=[.07,.26,.51,.76,.93];
const weights=[.15,.22,.26,.22,.15];
const laws=new WeakMap();
let fallback=null,lastRate=-1;

// The five quadrature points represent fractions of rain *volume*. Small
// drops settle more slowly and travel further sideways below an overhang.
// Exposure studies: S0167610505001376, S0167610513002298.
export function spectrum(rain,law){
    if(!law){
        if(lastRate!==rain){lastRate=rain;fallback=drops(rain);}
        law=fallback;
    }
    let s=laws.get(law);
    if(!s){
        s=massSamples.map((p,i)=>{
            const diameter=law.sample(p,true),terminal=fallSpeed(diameter);
            return {terminal,diameter,w:weights[i],response:clamp(terminal/19.6133,.069,.49)};
        });
        laws.set(law,s);
    }
    return s;
}

export class Exposure {
    constructor(){
        this.weights=new Float64Array(N);
        this.cdf=new Float64Array(N);
        this.slopes=new Float64Array(N);
        this.velocity=new Float64Array(5);
        this.crosswind=new Float64Array(5);
        this.shield=0;this.open=1;this.t=-Infinity;
        this.cx=Infinity;this.cy=Infinity;this.turn=Infinity;
        this.aspect='静风';this.eave='无遮挡';
    }
    // Trace the slanted approach backwards to the exposed sky. A thin roof
    // at a high level casts a shorter rain shadow than a nearby awning.
    trace(p,image,base,turn){
        const slopes=this.slopes;
        slopes.fill(0);
        if(!image||!base||!Number.isFinite(base.x))return;
        const {center:o,n,u,d,w,h}=p,width=image.width,height=image.height,H=image.data;
        const horizon=.53*p.depth;
        let obscured=0;
        for(let col=0;col<CX;col++){
            const x0=((col+.5)/CX-.5)*w;
            const sx=o.x+x0*u.x+n.x*horizon,sy=o.y+x0*u.y+n.y*horizon;
            let active=(1<<CY)-1;
            for(let s=0;s<20&&active;s++){
                const r=.142+s*(.091+.0061*s);
                const a=(sx+(n.x+u.x*turn)*r-base.x)*width/40;
                const b=(sy+(n.y+u.y*turn)*r-base.y)*height/40;
                for(let row=0;row<CY;row++){
                    if(!(active&(1<<row)))continue;
                    const y0=((row+.5)/CY-.5)*h;
                    const x=floor(a+d.x*y0*width/40),y=floor(b+d.y*y0*height/40);
                    const k=col+CX*row;
                    if(x<0||y<0||x>=width||y>=height){active&=~(1<<row);continue;}
                    const gap=H[x+y*width]-o.z-x0*u.z-y0*d.z-n.z*horizon;
                    if(gap<=min(.091,.13*h)){
                        active&=~(1<<row);
                        continue;
                    }
                    slopes[k]=max(slopes[k],r/gap);
                }
            }
            for(let j=0;j<CY;j++){
                if(active&(1<<j))slopes[col+j*CX]=Infinity;
                if(slopes[col+j*CX]>0)obscured++;
            }
        }
        this.shield=obscured/N;
    }
    update(p,air,R){
        const {u,n,center:o}=p,t=R.time||0,weather=R.weather;
        const rate=weather?.rain??9;
        const into=-air.x*n.x-air.y*n.y,side=air.x*u.x+air.y*u.y,vertical=air.z||0;
        const dt=max(0,t-this.t);
        const image=R.u.rainHeight?.value?.image,base=R.u.rainBase?.value;
        const moved=(this.cx-o.x)**2+(this.cy-o.y)**2>.001225;
        const shifted=this.bx!==base?.x||this.by!==base?.y;
        const changed=this.angle!==weather?.angle||this.rate!==rate||this.grade!==weather?.level;
        if(!moved&&!shifted&&!changed&&dt<.068&&abs(into-this.into)<.53&&abs(side-this.side)<.53)return this;
        const wind=weather?.dropLaw||null;
        const spec=spectrum(rate,wind);
        const {velocity:v,crosswind:w,slopes:roof,weights:cells}=this;
        let norm=0,tangent=0;
        for(let i=0;i<5;i++){
            const a=spec[i],blend=!Number.isFinite(this.t)||dt>2?1:1-exp(-dt/a.response);
            v[i]+=blend*(into-v[i]);w[i]+=blend*(side-w[i]);
            norm+=a.w*v[i];tangent+=a.w*w[i];
        }
        const turn=clamp(-tangent/max(1.95,abs(norm)),-1.85,1.85);
        if(moved||shifted||abs(turn-this.turn)>.116){
            this.trace(p,image,base,turn);
            this.cx=o.x;this.cy=o.y;this.bx=base?.x;this.by=base?.y;this.turn=turn;
        }
        this.into=into;this.side=side;this.vertical=vertical;this.t=t;
        this.rate=rate;this.angle=weather?.angle;this.grade=weather?.level;
        this.dropInto=norm;this.dropSide=tangent;
        this.aspect=hypot(into,side)<.15?'静风':into>.15?'迎风':into<-.15?'背风':'侧风';
        cells.fill(0);
        let incident=0;
        for(let i=0;i<5;i++){
            const b=spec[i],fall=max(1.25,b.terminal-.45*vertical);
            const normal=v[i]+n.z*fall;
            const slant=.8*max(0,normal)/fall;
            const spread=(.092+.012*min(7,abs(w[i])))/(1+.56*max(0,-normal));
            const component=b.w*min(3.4,spread+slant);
            incident+=component;
            for(let j=0;j<N;j++){
                const z=max(0,roof[j]-slant)/spread;
                cells[j]+=component*(z<.001?1:z<3.9?exp(-.5*z*z):0);
            }
        }
        let sum=0;
        for(let i=0;i<N;i++){sum+=cells[i];this.cdf[i]=sum;}
        this.open=sat(sum/max(1e-10,N*incident));
        this.eave=this.shield<.02?'无遮挡':this.open<.012?'檐下遮蔽':this.open<.97?'局部遮雨':'斜雨入檐';
        this.incident=incident;this.fraction=p.sky*sum/N;
        if(sum>0)for(let i=0;i<N;i++){
            cells[i]*=N/sum;this.cdf[i]/=sum;
        }
        return this;
    }
    select(r){
        let lo=0,hi=N-1;
        while(lo<hi){
            const j=(lo+hi)>>1;
            if(r<this.cdf[j])hi=j;else lo=j+1;
        }
        return lo;
    }
    at(x,y){return this.weights[min(CX-1,max(0,floor(x*CX)))+CX*min(CY-1,max(0,floor(y*CY)))];}
}

// Conservative upwind transport of an unresolved, very thin wetting layer.
// Vertical average speed is g h²/(3 nu) with a shear term tau h/(2 mu).
// The long-wave approximation excludes the distinct drops handled separately.
// Facade runoff study: Building and Environment, S0360132312000194.
export class Glaze {
    constructor(w,h){
        this.w=w;this.h=h;this.dx=w/FX;this.dy=h/FY;
        this.area=this.dx*this.dy;
        this.mass=new Float64Array(CELLS);
        this.delta=new Float64Array(CELLS);
        this.slideX=new Float32Array(CELLS);this.slideY=new Float32Array(CELLS);
        this.total=0;this.left=0;this.stamp=0;this.peak=0;
        this.advected=0;this.trapped=0;
    }
    index(x,y){
        return clamp(floor(x/this.dx),0,FX-1)+FX*clamp(floor(y/this.dy),0,FY-1);
    }
    depth(x,y){return this.mass[this.index(x,y)]/this.area;}
    add(x,y,vol){
        this.mass[this.index(x,y)]+=vol;
        this.total+=vol;
    }
    // Unresolved spray is supplied only to the cells reached by rain.
    rain(vol,sky){
        if(!(vol>0))return;
        const amount=vol/CELLS;
        if(!sky){
            for(let i=0;i<CELLS;i++)this.mass[i]+=amount;
        }else for(let y=0;y<FY;y++){
            const row=CX*floor(y*CY/FY);
            for(let x=0;x<FX;x++)this.mass[y*FX+x]+=sky.weights[row+floor(x*CX/FX)]*amount;
        }
        this.total+=vol;
    }
    collect(x,y,area){
        const k=this.index(x,y);
        const vol=this.mass[k]*min(.36,area/this.area);
        this.mass[k]-=vol;this.total-=vol;
        this.trapped+=vol;
        return vol;
    }
    flow(dt,wind,fall,evap,ledger){
        if(this.total<=0)return;
        this.left+=dt;
        if(this.left<1/30-1e-10)return;
        const gap=this.left;this.left=0;
        const a=this.mass,b=this.delta,unit=this.area;
        // Integrate the local shear stress with a modest skin-friction
        // coefficient. Outflow at a window frame enters the runoff budget.
        const shear=.5*1.204*.0056*wind*abs(wind);
        const gravity=9806.65*max(0,fall)/(3*1.004);
        b.fill(0);
        let loss=0,run=0,shift=0;
        for(let i=0;i<CELLS;i++){
            const dry=min(a[i],gap*evap*unit),v=a[i]-dry;
            loss+=dry;
            if(v<=0){a[i]=0;continue;}
            const h=v/unit,dx=gap*shear*h/(2*.001002*this.dx),dy=gap*gravity*h*h/this.dy;
            const mag=abs(dx)+dy,k=v*min(1,.93/max(1e-10,mag));
            const side=k*abs(dx),drop=k*dy;
            this.slideX[i]+=dx*this.dx;this.slideY[i]+=dy*this.dy;
            a[i]=v-side-drop;
            if(i+FX<CELLS)b[i+FX]+=drop;
            else run+=drop;
            if(dx<0&&i%FX>0)b[i-1]+=side;
            else if(dx>0&&i%FX<FX-1)b[i+1]+=side;
            else run+=side;
            shift+=side+drop;
        }
        let peak=0,total=0;
        for(let i=0;i<CELLS;i++){a[i]+=b[i];total+=a[i];peak=max(peak,a[i]);}
        this.total=total;this.peak=peak/unit;this.advected+=shift;
        ledger.dried+=loss;ledger.runoff+=run;
        this.stamp++;
    }
}
