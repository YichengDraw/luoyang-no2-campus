/*
 * Local coordinates in metres. In a goal, +Y is toward the back net.
 * A hoop's origin is its rim centre. Discretisation and stiffness are model
 * choices. Only the frame dimensions/attachment points come from the scene.
 */
const {PI,sin,cos,hypot,sqrt,min,max,exp}=Math,G=9.80665;

function template(kind,scale,radius) {
    const rest=[],inv=[],links=[],contacts=[],vertices=[],strands=[];
    // Node and vertex offsets use triples throughout the solver.
    function point(x,y,z,mass){
        const k=rest.length;rest.push(x,y,z);inv.push(mass?1/mass:0,0,0);return k;
    }
    function link(i,j,stiffness){
        if(!inv[i]&&!inv[j])return;
        const d=hypot(rest[i]-rest[j],rest[i+1]-rest[j+1],rest[i+2]-rest[j+2]);
        links.push(i,j,d,1/stiffness);
    }
    // Bilinear subdivision for knots appearing between physical nodes.
    const knot=(i,j=i,k=i,l=j)=>{const a=3*vertices.length/4;vertices.push(i,j,k,l);return a;};
    function finish(spec){
        return Object.assign(spec,{kind,scale,radius:radius*scale,rest:Float64Array.from(rest),
            inv:Float64Array.from(inv),links:Float64Array.from(links),contacts:Uint16Array.from(contacts),
            vertices:Uint16Array.from(vertices),strands:Uint16Array.from(strands)});
    }
    return {point,link,contacts,knot,strands,finish};
}

// The back, roof and flanks are four sewn panels. Boundaries lie along rigid
// tubes, so the solver can pin the seams without duplicate moving vertices.
function goal(practice,scale){
    const w=(practice?1.5355:3.716)*scale,h=(practice?1.8855:2.496)*scale;
    const depth=(practice?1.14:2.04)*scale,split=.37*depth,b=.042*scale;
    const t=template(practice?'practice':'goal',scale,practice?.0034:.004);
    const nx=practice?12:28,nz=practice?8:10,ny=practice?5:8;
    function panel(n,m,area,xyz){
        const nodes=[],stride=n+1;
        const density=.34/scale,mass=density*area/(n*m);
        for(let j=0;j<=m;j++)for(let i=0;i<=n;i++){
            const a=nodes.length,k=t.point(...xyz(i/n,j/m),i*j*(n-i)*(m-j)?mass:0);
            nodes.push(k);
            if(i)t.link(k,nodes[a-1],4700);
            if(j)t.link(k,nodes[a-stride],4700);
            if(i&&j){
                const l=nodes[a-1],u=nodes[a-stride],d=nodes[a-stride-1];
                t.link(k,d,470);t.link(l,u,470);
                if((i+j)%2)t.contacts.push(d,l,u,k,u,l);
                else t.contacts.push(d,l,k,d,k,u);
            }
        }
        const o=2*n+1;
        for(let j=0;j<=2*m;j++)for(let i=0;i<=2*n;i++){
            const a=(j>>1)*stride+(i>>1),p=a+(i&1),r=(j&1)*stride;
            const k=t.knot(nodes[a],nodes[p],nodes[a+r],nodes[p+r]);
            // Preserve one cord at each seam. The adjoining metal tube is wider.
            if(i&&j&&j<2*m)t.strands.push(k-3,k);
            if(j&&i&&i<2*n)t.strands.push(k-o*3,k);
        }
    }
    panel(nx,nz,2*w*hypot(h-b,depth-split),(u,v)=>{
        const sag=4*u*(1-u)*sin(PI*v)*scale;
        return [w*(2*u-1),split+(depth-split)*v+.13*sag,.99*h*(1-v)+b*v-.043*sag];
    });
    panel(nx,practice?2:3,2*w*split,(u,v)=>[w*(2*u-1),split*v,h*(1-.01*v)]);
    for(const side of [-1,1])panel(ny,nz,h*(depth+split)*.5,(u,v)=>[
        side*w,(split+(depth-split)*v)*u,h*(1-.01*u)*(1-v)+b*v]);
    return t.finish({hoop:false,w,h,depth,split,drag:18,bend:108,viscous:.009,friction:.34,substeps:5,iterations:practice?4:3});
}

function hoop(indoor){
    const t=template(indoor?'indoor':'hoop',1,indoor?.003:.0031);
    // Alternating half-pitch rings make open diamonds. The flexible waist
    // gathers slightly below the ball diameter. The lower edge is unconstrained.
    const radii=indoor?[.222,.187,.149,.109,.104,.123]:[.228,.182,.14,.105,.109,.132];
    const down=indoor?[.015,.098,.18,.258,.338,.414]:[.023,.122,.21,.284,.368,.446];
    const at=(i,j)=>3*(j*12+(i+12)%12);
    for(let j=0;j<6;j++)for(let i=0;i<12;i++){
        const a=(i+.5*(j%2))*PI/6;
        t.knot(t.point(radii[j]*cos(a),radii[j]*sin(a),-down[j],j?.16/60:0));
    }
    for(let j=1;j<6;j++)for(let i=0;i<12;i++){
        const p=at(i,j);
        for(const q of [at(i,j-1),at(i+(j%2?1:-1),j-1)]){
            t.link(p,q,1000);t.contacts.push(p,q);t.strands.push(p,q);
        }
        // Gentle resistance to knot bunching and folds, no solid horizontal cap.
        t.link(p,at(i+1,j),52);
        if(j>1)t.link(p,at(i,j-2),35);
    }
    return t.finish({hoop:true,drag:11.8,bend:134,viscous:.003,friction:.43,substeps:5,iterations:4});
}

export function netTemplate(kind,scale=1){
    if(kind==='goal'||kind==='practice')return goal(kind==='practice',scale);
    if(kind==='hoop'||kind==='indoor')return hoop(kind==='indoor');
    throw new RangeError('Unknown sporting net '+kind);
}

// Prepare the endpoint buffer for the instanced cords, once per displayed frame.
export function knotPositions(t,pos=t.rest,out=new Float32Array(t.vertices.length*3/4)){
    const v=t.vertices;
    for(let i=0,k=0;i<v.length;i+=4,k+=3){
        const a=v[i],b=v[i+1],c=v[i+2],d=v[i+3];
        for(let j=0;j<3;j++)out[k+j]=(pos[a+j]+pos[b+j]+pos[c+j]+pos[d+j])*.25;
    }
    return out;
}

export class NetField{
    constructor(spec){
        this.spec=spec;
        this.pos=spec.rest.slice();
        this.prev=spec.rest.slice();
        this.vel=new Float64Array(this.pos.length);
        this.lambda=new Float64Array(spec.links.length/4);
        this.reset();
    }
    reset(){
        this.pos.set(this.spec.rest);this.vel.fill(0);
        this.offset=this.peak=this.speed=this.hits=0;
        this.quiet=0;
    }
    // Input positions are at the start of the step. Rigid-world gravity,
    // aerodynamic drag, spin lift and hard impacts are already in ball velocity.
    advance(dt,balls){
        const {spec:t,pos:x,prev:old,vel:v}=this;
        const {inv:w,rest:r,bend,substeps:n,iterations}=t;
        const h=dt/n,drag=exp(-t.drag*h);
        for(const b of balls)b.impulse=0;
        let hit=false;
        for(let s=0;s<n;s++){
            old.set(x);
            for(let i=0;i<x.length;i+=3)if(w[i]){
                x[i]+=(drag*v[i]+h*bend*(r[i]-x[i]))*h;
                x[i+1]+=(drag*v[i+1]+h*bend*(r[i+1]-x[i+1]))*h;
                // Hanging cords carry their own weight in the authored pose.
                // Tension can go slack when lifted, then gravity takes over.
                const support=max(0,G+bend*(r[i+2]-x[i+2]));
                x[i+2]+=(drag*v[i+2]+h*(support-G))*h;
            }
            for(const b of balls){
                b.ox=b.x;b.oy=b.y;b.oz=b.z;
                b.x+=b.vx*h;b.y+=b.vy*h;b.z+=b.vz*h;
            }
            this.lambda.fill(0);
            for(let iter=0;iter<iterations;iter++){
                this.constrain(h);
                for(const b of balls)this.contact(b,h);
            }
            for(let i=0;i<x.length;i+=3)if(w[i]){
                if(!t.hoop&&x[i+2]<t.radius)x[i+2]=t.radius;
                for(let k=i;k<i+3;k++)v[k]=(x[k]-old[k])/h;
            }
            for(const b of balls){
                if(!t.hoop&&b.z<b.r&&b.oz>=b.r-.01)b.z=max(b.z,min(b.oz,b.r));
                b.vx=(b.x-b.ox)/h;b.vy=(b.y-b.oy)/h;b.vz=(b.z-b.oz)/h;
                if(b.impulse>1e-8)hit=true;
            }
        }
        let d2=0,v2=0;
        for(let i=0;i<x.length;i+=3)if(w[i]){
            const dx=x[i]-r[i],dy=x[i+1]-r[i+1],dz=x[i+2]-r[i+2];
            d2=max(d2,dx*dx+dy*dy+dz*dz);
            v2=max(v2,v[i]*v[i]+v[i+1]*v[i+1]+v[i+2]*v[i+2]);
        }
        this.offset=sqrt(d2);this.speed=sqrt(v2);
        this.peak=max(this.peak,this.offset);
        if(hit)this.hits++;
        this.quiet=this.offset<.0018&&this.speed<.03?this.quiet+dt:0;
        return hit;
    }
    // Compliant distance constraints, with a multiplier per strand kept
    // through the iterations of one substep (XPBD).
    constrain(h){
        const {pos:x,prev:o,lambda:L,spec:{links:e,inv:w,viscous}}=this,ih=1/(h*h),v=viscous/h;
        for(let a=0,j=0;a<e.length;a+=4,j++){
            const i=e[a],k=e[a+1],dx=x[k]-x[i],dy=x[k+1]-x[i+1],dz=x[k+2]-x[i+2];
            const len=sqrt(dx*dx+dy*dy+dz*dz);
            if(len<1e-9)continue;
            // Cord can pull, never push. Axial damping dissipates rapid stretch.
            const d=len-e[a+2],alpha=e[a+3]*ih;
            if(d<=0&&L[j]===0)continue;
            const travel=len-(dx*(o[k]-o[i])+dy*(o[k+1]-o[i+1])+dz*(o[k+2]-o[i+2]))/len;
            const dl=max(-L[j],(d-alpha*L[j]+v*travel)/((1+v)*(w[i]+w[k])+alpha));
            L[j]+=dl;
            const p=dl*w[i]/len,q=dl*w[k]/len;
            x[i]+=dx*p;x[i+1]+=dy*p;x[i+2]+=dz*p;
            x[k]-=dx*q;x[k+1]-=dy*q;x[k+2]-=dz*q;
        }
    }
    contact(b,h){
        const {pos:x,spec:t}=this,c=t.contacts,R=b.r+t.radius;
        if(t.hoop){
            for(let a=0;a<c.length;a+=2){
                const i=c[a],j=c[a+1];
                const vx=x[j]-x[i],vy=x[j+1]-x[i+1],vz=x[j+2]-x[i+2];
                const ux=b.x-x[i],uy=b.y-x[i+1],uz=b.z-x[i+2];
                const d=vx*vx+vy*vy+vz*vz;
                const u=d>1e-10?min(1,max(0,(vx*ux+vy*uy+vz*uz)/d)):0;
                this.project(b,h,i,j,j,1-u,u,0,ux-u*vx,uy-u*vy,uz-u*vz,R);
            }
            return;
        }
        // Goal knots are closer together than a ball diameter. The interpolated
        // triangles transfer contact loads using barycentric weights.
        const bx=b.x,by=b.y,bz=b.z;
        for(let a=0;a<c.length;a+=3){
            const i=c[a],j=c[a+1],k=c[a+2];
            if(bx+R<min(x[i],x[j],x[k])||bx-R>max(x[i],x[j],x[k])||
               bz+R<min(x[i+2],x[j+2],x[k+2])||bz-R>max(x[i+2],x[j+2],x[k+2])||
               by+R<min(x[i+1],x[j+1],x[k+1])||by-R>max(x[i+1],x[j+1],x[k+1]))continue;
            const ux=b.x-x[i],uy=b.y-x[i+1],uz=b.z-x[i+2];
            const ax=x[j]-x[i],ay=x[j+1]-x[i+1],az=x[j+2]-x[i+2];
            const cx=x[k]-x[i],cy=x[k+1]-x[i+1],cz=x[k+2]-x[i+2];
            const a1=ax*ux+ay*uy+az*uz,a2=cx*ux+cy*uy+cz*uz;
            const ab=ax*cx+ay*cy+az*cz;
            const b1=a1-ax*ax-ay*ay-az*az,b2=a2-ab,c1=a1-ab,c2=a2-cx*cx-cy*cy-cz*cz;
            const u0=b1*c2-c1*b2,u1=c1*a2-a1*c2,u2=a1*b2-b1*a2;
            let p=0,q=0;
            if(a1<=0&&a2<=0){}
            else if(b1>=0&&b2<=b1)p=1;
            else if(c2>=0&&c1<=c2)q=1;
            else if(u2<=0&&a1>=0&&b1<=0)p=a1/(a1-b1||1);
            else if(u1<=0&&a2>=0&&c2<=0)q=a2/(a2-c2||1);
            else if(u0<=0&&b2>=b1&&c1>=c2){q=(b2-b1)/(b2-b1+c1-c2||1);p=1-q;}
            else{const d=u0+u1+u2||1;p=u1/d;q=u2/d;}
            this.project(b,h,i,j,k,1-p-q,p,q,ux-p*ax-q*cx,uy-p*ay-q*cy,uz-p*az-q*cz,R);
        }
    }
    project(b,h,i,j,k,A,B,C,dx,dy,dz,R){
        const d2=dx*dx+dy*dy+dz*dz;
        if(d2>=R*R||d2<1e-16)return;
        const {pos:x,prev:o,spec:{inv:w,friction}}=this;
        const d=sqrt(d2),nx=dx/d,ny=dy/d,nz=dz/d,wb=1/b.m;
        const wa=w[i]*A,wc=w[j]*B,wd=w[k]*C;
        const den=wb+A*wa+B*wc+C*wd;
        const p=(R-d)/den;
        let X=nx*p,Y=ny*p,Z=nz*p;
        // Tangential impulse at the sphere surface, capped by Coulomb friction.
        let tx=b.x-b.ox-b.r*h*(b.wy*nz-b.wz*ny)-A*(x[i]-o[i])-B*(x[j]-o[j])-C*(x[k]-o[k]);
        let ty=b.y-b.oy-b.r*h*(b.wz*nx-b.wx*nz)-A*(x[i+1]-o[i+1])-B*(x[j+1]-o[j+1])-C*(x[k+1]-o[k+1]);
        let tz=b.z-b.oz-b.r*h*(b.wx*ny-b.wy*nx)-A*(x[i+2]-o[i+2])-B*(x[j+2]-o[j+2])-C*(x[k+2]-o[k+2]);
        const vn=tx*nx+ty*ny+tz*nz;
        tx-=vn*nx;ty-=vn*ny;tz-=vn*nz;
        const tangent=sqrt(tx*tx+ty*ty+tz*tz);
        if(tangent>1e-10){
            const scale=min(friction*p/tangent,1/(den+2.5*wb));
            tx*=scale;ty*=scale;tz*=scale;
            X-=tx;Y-=ty;Z-=tz;
            const spin=2.5*wb/(b.r*h);
            b.wx+=(ny*tz-nz*ty)*spin;b.wy+=(nz*tx-nx*tz)*spin;b.wz+=(nx*ty-ny*tx)*spin;
        }
        b.x+=X*wb;b.y+=Y*wb;b.z+=Z*wb;
        x[i]-=X*wa;x[i+1]-=Y*wa;x[i+2]-=Z*wa;
        x[j]-=X*wc;x[j+1]-=Y*wc;x[j+2]-=Z*wc;
        x[k]-=X*wd;x[k+1]-=Y*wd;x[k+2]-=Z*wd;
        b.impulse+=p/h;
    }
}
