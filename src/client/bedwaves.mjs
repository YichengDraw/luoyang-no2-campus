// Free-surface reconstruction for an impinging jet, in metres.
// Particle masses stay in TapFlow. We shape that same volume on a local grid.
// The jump depth, viscous damping and fine roughness are photography estimates.
const {PI,cos,sin,exp,min,max,hypot,sqrt,tanh}=Math;
const g=9.80665,sigma=.072,rho=998.2,eta=1/1.333;
const clamp01=v=>max(0,min(1,v));
const capillary=k=>sqrt((g*k+sigma*k*k*k/rho)*tanh(k*.00215));
const k1=2*PI/.0234,k2=2*PI/.0166,omega1=capillary(k1),omega2=capillary(k2);

export function surfaceJets(flows,last){
    const jets=[];
    for(const flow of flows){
        const amount=flow.water[last];
        if(amount<.00001)continue;
        const p=flow.hit;
        const Q=PI*p.radius*p.radius*hypot(p.velocity,flow.ux,flow.uy)*amount;
        // At the transition Q = 2 pi r h u and u approaches sqrt(g h).
        const critical=.00274*(.86+.14*amount);
        const R=max(.012,min(.047,Q/(2*PI*critical*sqrt(g*critical))));
        const t=flow.elapsed+flow.remainder;
        jets.push({x:p.x,y:p.y,R,t,amount,neck:p.radius*sqrt(amount),
            p1:omega1*t,p2:omega2*t,phase:9.1*t+47*p.x-53*p.y});
    }
    return jets;
}
export function footprint(sheet,jets,i,x,y,h){
    let wave=0,air=0;
    for(let j=0;j<jets.length;j++){
        const q=jets[j],a=x-q.x,b=y-q.y,d=a*a+b*b;
        if(d>.023)continue;
        const r=sqrt(d),den=1/max(.001,r);
        const skew=.7*(a+.34*b)*den+.69*sin(74*a-66*b-q.phase);
        const depth=clamp01(h/.00045),jet=q.amount;
        const center=exp(-d/.000094);
        const crest=(r-.0067-1.32*q.neck-.00079*skew)/.0038;
        const ring=(r-q.R*(1+.068*skew)-.0023*cos(q.phase*.77))/.00495;
        const breaking=exp(-ring*ring);
        // Outgoing gravity/capillary packets and a broken hydraulic rim.
        const phi=k1*r-q.p1+.94*skew;
        const p=sin(phi)+.409*cos(k2*r-q.p2-.798*skew);
        wave+=jet*depth*(.00066*exp(-17.3*r)*p+.00091*breaking+
            .0015*exp(-crest*crest)-.00084*center);
        air+=jet*(.64*center+.17*breaking+.076*(1+cos(phi))*exp(-16*r));
    }
    sheet.gas[i]=clamp01(sheet.gas[i]/h*.59+air);
    return max(h*.12,h+wave);
}

// Normal-incidence paraxial Snell transport through a shallow layer.
// A ray moves sideways by (1-eta)*depth*gradient(height). The divergence
// of that displacement estimates local photon compression on the bowl.
export function finishBed(bed,span,baseVolume,sculpted){
    const {coverage:c,height:z,support:s,light,dx}=bed;
    const conserve=sculpted>0?baseVolume/sculpted:1;
    for(let i=0;i<z.length;i++){
        if(c[i]>0)z[i]=s[i]+max(0.,(z[i]-s[i])*conserve);
        light[i]=0;
    }
    for(let y=1;y<span-1;y++)for(let i=y*span+1,j=i+span-2;i<j;i++){
        if(!c[i])continue;
        const h=z[i]-s[i];
        const l=z[i-1]-z[i],r=z[i+1]-z[i],p=z[i-span]-z[i],q=z[i+span]-z[i];
        const div=((r+l+p+q)*h+.25*((r-l)*(r-l)+(p-q)*(p-q)))/(dx*dx);
        const fall=max(0,1-min(c[i-1],c[i+1],c[i-span],c[i+span]));
        // Compress sub-cell peaks smoothly, including a small contact rim.
        light[i]=max(-1,min(1,-3.8*(1-eta)*div+.13*fall));
    }
}
