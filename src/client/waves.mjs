// Linear damped shallow-water equation in metres, with zero-flux stone edges.
// The 16.5 mm depth is the difference between the modeled basin and water plane.
export const radiusX=3.035,radiusY=2.215,centre=12.76;
const {ceil,max,min,abs,round,sqrt,sin,cos,exp}=Math;
export class RippleField{
    constructor(width=240){
        this.nx=width;this.ny=round(width*radiusY/radiusX);
        this.count=this.nx*this.ny;
        this.height=new Float32Array(this.count);
        this.speed=new Float32Array(this.count);
        this.flux=new Float32Array(this.count);
        this.froth=new Float32Array(this.count);
        this.dx=radiusX*2/(this.nx-1);this.dy=radiusY*2/(this.ny-1);
        this.dt=1/60;this.depth=.0165;this.c=sqrt(9.80665*this.depth);
        this.seed=112365;this.age=0;
        this.texels=new Uint8Array(this.count*4);
    }
    random(){return (this.seed=Math.imul(1664525,this.seed)+1013904223>>>0)/4294967296}
    clear(){
        this.height.fill(0);this.speed.fill(0);this.froth.fill(0);
    }
    elevation(x,y){
        const i=max(0,min(this.nx-1,round((x+radiusX)/this.dx)));
        const j=max(0,min(this.ny-1,round((y+radiusY-centre)/this.dy)));
        return max(-.012,min(.017,this.height[j*this.nx+i]));
    }
    impact(x,y,size,v,bubbles=0){
        const {nx,ny,dx,dy,speed,froth}=this;
        if(abs(x)>radiusX||abs(y-centre)>radiusY)return false;
        const u=(x+radiusX)/dx,w=(y-centre+radiusY)/dy;
        // A displacement with a negative centre and a raised rim. Remove the
        // small residual per stamp, including where the footprint hits a wall.
        let sum=0,count=0;
        const k=1/(size*size),n=ceil(2.6*size/dx);
        const a=max(0,round(u)-n),b=min(nx-1,round(u)+n);
        const c=max(0,round(w)-n),d=min(ny-1,round(w)+n);
        for(let j=c;j<=d;j++)for(let i=a;i<=b;i++){
            const r=(i-u)*dx,t=(j-w)*dy,q=(r*r+t*t)*k;
            const dot=(q-1)*exp(-q)*v;
            const l=i+j*nx;
            speed[l]+=dot;sum+=dot;count++;
            if(bubbles&&q<2.6)froth[l]=min(1,froth[l]+bubbles*exp(-1.2*q));
        }
        const mean=sum/count;
        for(let j=c;j<=d;j++)for(let i=a;i<=b;i++)speed[i+j*nx]-=mean;
        return true;
    }
    advance(){
        const {nx,ny,dx,dy,dt,c,height:h,speed:v,flux:t,froth:f}=this;
        const ax=dt*c*c/(dx*dx),ay=dt*c*c/(dy*dy);
        const decay=exp(-1.52*dt),visc=.026;
        for(let j=0;j<ny;j++){
            const a=j>0?nx:0,b=j+1<ny?nx:0;
            for(let i=0,l=nx*j;i<nx;i++,l++){
                const left=i?l-1:l,right=i+1<nx?l+1:l;
                const x=h[left]+h[right]-2*h[l],y=h[l-a]+h[l+b]-2*h[l];
                const delta=v[left]+v[right]+v[l-a]+v[l+b]-4*v[l];
                t[l]=decay*(v[l]+ax*x+ay*y+visc*delta);
            }
        }
        for(let i=0;i<this.count;i++){
            v[i]=t[i];h[i]+=dt*t[i];f[i]*=.929;
        }
        this.age+=dt;
    }
    encode(){
        const {nx,ny,height:h,froth:f,texels:data,dx,dy}=this;
        const kx=189/dx,ky=189/dy;
        for(let j=0;j<ny;j++)for(let i=0,l=j*nx;i<nx;i++,l++){
            const u=4*l;
            const x=i&&i+1<nx?h[l-1]-h[l+1]:0,y=j&&j+1<ny?h[l-nx]-h[l+nx]:0;
            data[u]=max(0,min(255,128.5+kx*x));
            data[u+1]=max(0,min(255,128.5+ky*y));
            data[u+2]=max(0,min(255,128.5+h[l]*7980));
            data[u+3]=max(0,min(255,255*f[l]));
        }
    }
}
