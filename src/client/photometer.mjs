// Read the diffuse-light and sky probes at camera height. This stays on
// the CPU. No extra texture, render pass or readPixels synchronisation.
const {min,max,floor,sqrt,exp,log2}=Math;
function ease(a,b,x){const t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t);}

export class Photometer{
    constructor(data){
        const {grid,probeData:q}=data;
        this.grid=grid;this.origin=q.origin;this.step=q.scale;this.shape=q.size;
        this.started=false;
        this.eye=new Float64Array(4);this.middle=new Float64Array(4);this.far=new Float64Array(4);
    }
    // Probe samples were traced at cell centres, 0.8 m apart in plan.
    // Match hardware filtering even when standing close to a doorway.
    read(out,x,y,z){
        const grid=this.grid,corner=this.origin,step=this.step,shape=this.shape;
        x=(x-corner[0])/step[0]-.5;y=(y-corner[1])/step[1]-.5;z=(z-corner[2])/step[2]-.5;
        const i=floor(x),j=floor(y),k=floor(z);
        if(i<0||j<0||k<0||i+1>=shape[0]||j+1>=shape[1]||k+1>=shape[2]){
            out[0]=1;out[1]=out[2]=out[3]=0;return;
        }
        const tx=x-i,ty=y-j,tz=z-k;
        const a=4*shape[0],b=a*shape[1],p=i*4+j*a+k*b;
        for(let n=0;n<4;n++){
            const m=p+n;
            out[n]=(((grid[m]*(1-tx)+grid[m+4]*tx)*(1-ty)+
                 (grid[m+a]*(1-tx)+grid[m+a+4]*tx)*ty)*(1-tz)+
                ((grid[m+b]*(1-tx)+grid[m+b+4]*tx)*(1-ty)+
                 (grid[m+b+a]*(1-tx)+grid[m+b+a+4]*tx)*ty)*tz)/255;
        }
    }
    measure(position,axis,daylight,lamps){
        const {x,y,z}=position;
        const dx=-axis[8],dy=-axis[9],dz=min(.23,max(-.21,-axis[10]));
        const eye=this.eye,mid=this.middle,far=this.far;
        this.read(eye,x,y,z);
        this.read(mid,x+1.28*dx,y+1.28*dy,z+1.28*dz);
        this.read(far,x+3.85*dx,y+3.85*dy,z+3.85*dz);
        const sky=.73*eye[0]+.27*mid[0];
        const light=q=>sqrt(q[2]*q[2]+lamps*q[3]*q[3]);
        const power=.5*light(eye)+.34*light(mid)+.16*light(far);
        // The height of a gymnasium raises its sky proxy even beneath a
        // roof. Nearby high-bay light provides independent evidence of cover.
        const sheltered=1-ease(.26,.87,sky);
        const high=ease(.16,.363,power)*(1-ease(.752,.941,sky));
        const cover=max(sheltered,high);
        const portal=ease(.491,.835,.48*mid[0]+.52*far[0])*ease(.014,.25,far[0]-eye[0]);
        const hall=high*ease(.565,.798,sky);
        const dim=1-ease(.2,.50,power);
        const lit=ease(.49,.694,power);
        const noon=ease(.33,.89,daylight),blue=1-ease(.09,.315,daylight);
        const inner=1-ease(.12,.86,sky);
        const bias=.588*inner+cover*((.253+.153*noon)*(1.-.75*lit)+(.493+.132*noon)*dim)+.299*hall;
        const gain=(1-blue)*bias*(1.-.56*portal)+blue*(.19*inner+.045*cover);
        this.cover=cover;this.view=portal;
        this.response=log2(1+gain);
        this.scene=inner*(1.-.69*blue);
    }
    update(camera,daylight,lamps,dt,instant){
        this.measure(camera.position,camera.matrixWorld.elements,daylight,lamps);
        // Adapt in photographic stops. Recovery from deep shade is quicker
        // than adaptation to a dark room. Camera compensation is independent.
        if(instant||!this.started){
            this.current=this.response;this.zone=this.scene;this.started=true;
        }else{
            const rate=this.response<this.current?3.74:2.11;
            this.current+=(this.response-this.current)*(1-exp(-rate*min(dt,.1)));
            this.zone+=(this.scene-this.zone)*(1-exp(-2.3*min(dt,.1)));
        }
        this.gain=2**this.current;
    }
}
