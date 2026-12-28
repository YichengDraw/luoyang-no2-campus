// Campus coordinates, SI units. Wind direction is the bearing the air arrives from.
// GB/T 28591-2012, reference at 10 m above open, flat land. Exact calm at 0.
export const WINDS=[0,.9,2.5,4.4,6.7,9.4,12.3,15.5,19,22.6,26.5,30.6,34.8,39.2,43.8,48.6,53.5,57.5];
export const WNAME='无风 软风 轻风 微风 和风 清劲风 强风 疾风 大风 烈风 狂风 暴风 飓风 13级风 14级风 15级风 16级风 17级风'.split(' ');
export const ROSE='北 北东北 东北 东东北 东 东东南 东南 南东南 南 南西南 西南 西西南 西 西西北 西北 北西北'.split(' ');
const {hypot,sin,cos,PI,floor,min,max,log1p,sqrt}=Math;
const clamp=(u,a,b)=>min(b,max(a,u));
export const axis=151.7;
export function airVector(bearing){const a=(bearing+180-axis)*PI/180;return [sin(a),cos(a)];}
export function windBearing(x,y){return (Math.atan2(-x,-y)*180/PI+axis+360)%360;}
export function compass(value){return ROSE[Math.round((value+360)/22.5)%16];}
export function fallSpeed(mm){return max(.32,9.65-10.3*Math.exp(-.6*clamp(mm,.1,7.0)));}
export function drops(rain){
    // A discrete Marshall–Palmer spectrum. Normalise water volume flux to the
    // requested rate; sample by impact cross-section for visible particles.
    const count=64,d=new Float32Array(count),flux=new Float32Array(count),area=new Float32Array(count);
    const lambda=4.1*Math.pow(max(.015,rain),-.21);
    let q=0,a=0,total=0;
    for(let i=0;i<count;i++){
        const size=d[i]=.15+.085*i,n=8000*Math.exp(-lambda*size)*.085;
        a+=n*size*size;area[i]=a;
        const hits=n*fallSpeed(size);total+=hits;
        q+=hits*PI/6*size*size*size*.0036;flux[i]=q;
    }
    for(let i=0;i<count;i++){area[i]/=a;flux[i]/=q;}
    return {d,area,flux,lambda,n:total*rain/q,
        sample(t,volume=false){
            const c=volume?flux:area;
            let k=0;while(k<count-1&&t>c[k])k++;
            return d[k];}};
}
export class AirField{
    constructor(data){
        this.mean=new Float32Array(4);this.direction=NaN;
        this.dx=1;this.height=[0,1];this.x0=0;this.y0=0;
        if(!data){this.x=this.y=this.z=2;this.n=0;this.texels=new Uint8Array(32).fill(128);this.set(0);return;}
        const dv=new DataView(data.buffer,data.byteOffset,data.byteLength);
        const int=i=>dv.getInt32(i*4,true),flt=i=>dv.getFloat32(i*4,true);
        this.x=int(0);this.y=int(1);this.z=int(2);this.n=int(3);
        this.dx=flt(4);this.x0=flt(5);this.y0=flt(6);this.q=flt(7);this.variance=flt(8);
        this.height=Array.from({length:this.z},(_,i)=>flt(9+i));
        const l=this.x*this.y*this.z;
        this.texels=new Uint8Array(l*4);
        this.volume=new Int8Array(this.n*l*4);
        if(data.length!==(this.z+9+this.n*l)*4||this.z!==9)throw Error('风场数据不完整');
        let p=(this.z+9)*4;
        for(let k=0;k<this.n;k++)for(let c=0;c<4;c++){
            let a=4*l*k+c;
            for(let r=0;r<this.y*this.z;r++){
                let last=0;
                for(let i=0;i<this.x;i++){last+=data[p++];this.volume[a]=last;a+=4;}
            }
        }
        this.set(0);
    }
    set(a){
        a=(a%360+360)%360;
        if(a===this.direction)return false;
        this.direction=a;
        [this.ex,this.ey]=airVector(a);
        if(!this.n){
            this.q=68;this.variance=192;
            for(let i=0;i<this.texels.length;i+=4){
                this.texels[i]=128+this.ex*50;this.texels[i+1]=128+this.ey*50;this.texels[i+2]=128;this.texels[i+3]=138;
            }
            return true;
        }
        const u=a*this.n/360,k=floor(u),alpha=u-k,N=this.texels.length;
        const v=this.volume,lo=k*N,hi=(k+1)%this.n*N;
        // Interpolate vectors rather than angles so crossing north is continuous.
        for(let i=0;i<N;i++)this.texels[i]=128.5+v[lo+i]*(1-alpha)+v[hi+i]*alpha;
        return true;
    }
    lookup(x,y,z){
        const {dx,x0,y0,height:h,texels:t,mean:m}=this;
        const fx=(x-x0)/dx,fy=(y-y0)/dx;
        const exterior=clamp(max(-fx,-fy,fx-this.x+1,fy-this.y+1,(z-h[h.length-1])*.5)*.18,0,1);
        if(exterior>=1||!this.n){
            let v=log1p(max(.05,z)/.12)/log1p(10/.12);
            m[0]=v*this.ex;m[1]=v*this.ey;m[2]=0;m[3]=.06;return m;
        }
        const xx=clamp(fx,0,this.x-1),yy=clamp(fy,0,this.y-1);
        let i=min(this.x-2,floor(xx)),j=min(this.y-2,floor(yy)),k=0;
        while(k<this.z-2&&h[k+1]<z)k++;
        const a=xx-i,b=yy-j,c=clamp((z-h[k])/(h[k+1]-h[k]),0,1);
        const row=this.x*4,slice=this.y*row,p=4*i+row*j+slice*k;
        for(let l=0;l<4;l++){
            const u=p+l,v=p+slice+l;
            const bot=(t[u]*(1-a)+t[u+4]*a)*(1-b)+(t[u+row]*(1-a)+t[u+row+4]*a)*b;
            const top=(t[v]*(1-a)+t[v+4]*a)*(1-b)+(t[v+row]*(1-a)+t[v+row+4]*a)*b;
            m[l]=(bot*(1-c)+top*c-128)/(l===3?this.variance:this.q);
        }
        if(z<h[0]){
            const gain=log1p(max(.02,z)/.026)/log1p(h[0]/.026);
            m[0]*=gain;m[1]*=gain;m[2]*=gain;m[3]*=gain;
        }
        if(exterior>0){
            let v=log1p(max(.05,z)/.12)/log1p(10/.12);
            m[0]+=exterior*(v*this.ex-m[0]);m[1]+=exterior*(v*this.ey-m[1]);m[2]*=1-exterior;m[3]+=(.06-m[3])*exterior;
        }
        return m;
    }
    sample(out,x,y,z,t,ref,gust){
        if(ref===0)return out.set(0,0,0);
        const [u,v,w,rms]=this.lookup(x,y,z);
        const m=Math.sqrt(u*u+v*v+w*w);
        if(!gust||m<.001)return out.set(ref*u,ref*v,ref*w);
        const tau=t*(.70+.026*ref),along=x*this.ex+y*this.ey;
        const p=.071*along-.477*tau,s=.147*x-.109*y+.23*z+.913*tau;
        const pulse=.51*sin(p)+.27*sin(s+1.78)+.18*sin(s*1.64+2.65*tau)+.08*cos(5.18*tau+p);
        const spread=min(.58,rms/max(.14,m));
        const g=ref*(1+gust*(1+.81*spread)*pulse);
        const cross=(.18+.88*spread)*gust*sin(1.27*tau+.067*y-.212*z)*ref;
        return out.set(g*u-cross*v,g*v+cross*u,g*w+min(m*.17,rms)*gust*ref*cos(s+tau*.73));
    }
}
