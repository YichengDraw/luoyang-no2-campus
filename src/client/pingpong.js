import * as T from 'three';

// gym.north() has four 2.74 m tables. Local axes: x right, y toward the
// opponent, z up from the playing surface. All dynamics use SI units.
// Table, ball, serve and score: ITTF Statutes 2026, §§2.1–2.3, 2.6, 2.11–13.
// https://db.ittf.com/sites/default/files/public/2026-02/2026_Statutes_v1_consolidated_clean.pdf#page=39
// Flight, friction and impact model informed by Koç et al., RAS 105 (2018),
// table A.3. Restitution tuned to ITTF's ~23 cm rebound from a 30 cm drop.
// https://www.ias.informatik.tu-darmstadt.de/uploads/Publications/Online_optimal_trajectory_generation.pdf#page=14
const {abs,min,max,hypot,exp,sin,cos,PI,sqrt,sign}=Math;
const H=1/480, R=.020, G=9.80665, DRAG=.141, LIFT=.0025;
const LEN=1.37, WIDTH=.7625, TOP=6.4595, NET=.1525, POST=.906;
const TABLES=Array.from({length:4},(_,index)=>({index,x:31.65+10.18*index,y:197,z:TOP}));
const clamp=(x,lo,hi)=>min(hi,max(lo,x)), mix=(a,b,t)=>a+(b-a)*t;
function smooth(t) { t=clamp(t,0,1); return t*t*(3-2*t); }
function ball(x=0,y=0,z=0) {
    return {x,y,z,vx:0,vy:0,vz:0,wx:0,wy:0,wz:0};
}

function fly(b,h) {
    const {vx,vy,vz,wx,wy,wz}=b;
    const drag=DRAG*h*sqrt(vx*vx+vy*vy+vz*vz), lift=LIFT*h;
    b.vx+=lift*(wy*vz-wz*vy)-drag*vx;
    b.vy+=lift*(wz*vx-wx*vz)-drag*vy;
    b.vz+=lift*(wx*vy-wy*vx)-drag*vz-G*h;
    b.x+=h*.5*(b.vx+vx); b.y+=h*.5*(b.vy+vy); b.z+=h*.5*(b.vz+vz);
    const damping=1-.22*h;
    b.wx*=damping; b.wy*=damping; b.wz*=damping;
}

// Impulse at the surface, relative to a moving contact patch (ux,uy,uz).
// A thin hollow ball has I = 2/3 m r². Its contact speed includes spin.
// The tangential impulse required to stop slip is bounded by Coulomb friction.
function collide(b,nx,ny,nz,e,mu,ux=0,uy=0,uz=0) {
    const cx=b.vx-ux-R*(b.wy*nz-b.wz*ny);
    const cy=b.vy-uy-R*(b.wz*nx-b.wx*nz);
    const cz=b.vz-uz-R*(b.wx*ny-b.wy*nx);
    const vn=nx*cx+ny*cy+nz*cz;
    if(vn>=0) return false;
    const j=-(1+e)*vn;
    const tx=cx-vn*nx,ty=cy-vn*ny,tz=cz-vn*nz;
    const f=min(.4,mu*j/max(1e-9,sqrt(tx*tx+ty*ty+tz*tz)));
    b.vx+=j*nx-f*tx; b.vy+=j*ny-f*ty; b.vz+=j*nz-f*tz;
    b.wx+=1.5*f/R*(ny*tz-nz*ty);
    b.wy+=1.5*f/R*(nz*tx-nx*tz);
    b.wz+=1.5*f/R*(nx*ty-ny*tx);
    return true;
}

// Sphere against the closest point on a finite solid. Use the true contact
// normal on the cord, post and table lip, so a grazing shot can roll over.
function contact(b,x,y,z,r,e,mu) {
    const dx=b.x-x,dy=b.y-y,dz=b.z-z,d2=dx*dx+dy*dy+dz*dz;
    if(d2>=r*r || d2<1e-14) return false;
    const k=1/sqrt(d2),nx=dx*k,ny=dy*k,nz=dz*k;
    b.x=x+nx*r; b.y=y+ny*r; b.z=z+nz*r;
    return collide(b,nx,ny,nz,e,mu);
}
const TABLE=1, CORD=2, EDGE=4, FLOOR=8;
function step(b) {
    fly(b,H);
    let event=0;
    if(abs(b.y)<R+.011 && b.z<NET+R+.011 && b.z>-R && abs(b.x)<POST+R+.012) {
        const z=clamp(b.z,0,NET-.0024);
        if(contact(b,b.x<0?-POST:POST,0,min(z,NET-.009),R+.009,.58,.21)) event|=CORD;
        else if(contact(b,clamp(b.x,-POST,POST),0,z,R+.0024,b.z>NET?.41:.13,.46)) event|=CORD;
    }
    if(b.z<R && b.z>-.081-R && abs(b.x)<WIDTH+R && abs(b.y)<LEN+R) {
        const top=b.z>0;
        const bounce=top?clamp(.906-.017*(abs(b.vz)-2.37),.84,.93):.62;
        if(contact(b,clamp(b.x,-WIDTH,WIDTH),clamp(b.y,-LEN,LEN),clamp(b.z,-.081,0),R,bounce,.102)) {
            event|=top?TABLE:EDGE;
        }
    }
    if(b.z<R-.76) {
        b.z=R-.76;
        if(collide(b,0,0,1,.61,.27)) event|=FLOOR;
    }
    return event;
}

// Choose paddle orientation and velocity instead of steering a ball in flight.
// The intended change of angular velocity determines the tangential fraction
// of the impact. Spin along the impulse cannot be controlled by that impact.
const RUBBER=.788;
function racket(b,vx,vy,vz,spin,side) {
    const dx=vx-b.vx,dy=vy-b.vy,dz=vz-b.vz;
    const size=max(1e-6,hypot(dx,dy,dz)), x=dx/size,y=dy/size,z=dz/size;
    const a=spin-b.wx,c=-b.wy,d=side-b.wz;
    const tx=c*z-d*y,ty=d*x-a*z,tz=a*y-c*x;
    const k=min(R/(1.5*size),.535/max(1e-6,hypot(tx,ty,tz)));
    const s=sqrt(max(0,1-k*k*(tx*tx+ty*ty+tz*tz)));
    const nx=s*x+k*tx,ny=s*y+k*ty,nz=s*z+k*tz;
    const j=(1/(1+RUBBER)-2.5)*size*s;
    const ux=b.vx-R*(b.wy*nz-b.wz*ny)+2.5*dx+j*nx;
    const uy=b.vy-R*(b.wz*nx-b.wx*nz)+2.5*dy+j*ny;
    const uz=b.vz-R*(b.wx*ny-b.wy*nx)+2.5*dz+j*nz;
    return {nx,ny,nz,ux,uy,uz};
}
function strike(b,p) {
    return collide(b,p.nx,p.ny,p.nz,RUBBER,.69,p.ux,p.uy,p.uz);
}

// Solve for a stroke that lands on (x,y) in t seconds. Rehearse just the
// free flight at a coarser rate, then apply the stroke once at actual contact.
function aim(b,x,y,t,spin,side) {
    let vx=(x-b.x)/t,vy=(y-b.y)/t,vz=(R-b.z)/t+.5*G*t;
    const n=Math.ceil(110*t),h=t/n;
    for(let i=0;i<3;i++) {
        const p={...b};
        strike(p,racket(p,vx,vy,vz,spin,side));
        for(let j=0;j<n;j++) fly(p,h);
        vx+=1.14*(x-p.x)/t;
        vy+=1.14*(y-p.y)/t;
        vz+=1.14*(R-p.z)/t;
    }
    return racket(b,vx,vy,vz,spin,side);
}

// Read the incoming flight with the same clock and collision model as play.
// Both bats must get there themselves. This forecast never edits the live ball.
const TOSS=184, WINDUP=46;
function intercept(b,d,serve) {
    const p={...b};
    let count=serve?0:1, best=null, cost=Infinity;
    for(let i=1;i<760;i++) {
        const event=step(p);
        if(event&(FLOOR|EDGE)) break;
        if(event&TABLE) {
            if(count>=2 || (count===0)!==(p.y*d<0)) break;
            count++;
        }
        const y=p.y*d;
        if(count===2 && y>1.414 && p.z>.091 && p.z<.65) {
            const v=abs(y-1.48)+.58*abs(p.z-.25)+2*max(0,.18-p.z);
            if(v<cost) {
                cost=v;
                best={left:i,at:{...p},dir:-d,stroke:null,serve:false};
            }
        }
        if(y>1.64) break;
    }
    return best;
}

function hand(dir) {
    return {dir,x:0,z:.232,follow:null};
}
class Match {
    constructor(sound,notify) {
        this.sound=sound;
        this.notify=notify;
        this.p1=hand(1); this.p2=hand(-1);
        this.control=0; this.height=0; this.swipe=0; this.lift=0;
        this.clock=0; this.accum=0;
        this.points=[0,0];
        this.ready();
    }
    bat(d) { return d>0?this.p1:this.p2; }
    ready() {
        const total=this.points[0]+this.points[1];
        this.server=(total<20?Math.floor(total/2):total)%2?-1:1;
        this.phase='ready';
        this.wait=0; this.hits=0; this.bounces=0;
        this.plan=null; this.let=false; this.power=0;
        this.p1.follow=this.p2.follow=null;
        this.side=Math.random()<.5?-1:1;
        this.b=ball(this.restX(),-1.50*this.server,.212);
    }
    restX() {
        return this.server===1 ? .54*this.p1.x-.096 : .11*this.side;
    }
    get scoreText() {
        let text;
        if(this.phase==='over') text=(this.winner===1?'你赢了':'对手获胜')+' · 点击再来';
        else if(this.phase==='point') text=this.winner===0?'擦网重发':this.winner===1?'你得分':'对手得分';
        else if(this.phase==='ready' && this.server===1) text='点击发球';
        else if(this.phase==='ready' || this.phase==='toss') text=this.server===1?'你发球':'对手发球';
        else text='第 '+this.hits+' 拍';
        return '你 '+this.points[0]+' : '+this.points[1]+' 对手 · '+text;
    }
    input(x,h) {
        x=clamp(x,-.852,.852); h=clamp(h,-1,1);
        this.swipe=clamp(this.swipe+(x-this.control)*3,-1,1);
        this.lift=clamp(this.lift+(h-this.height)*1.8,-1,1);
        this.control=x; this.height=h;
    }
    hit() {
        if(this.phase==='over' || this.phase==='point') {
            if(this.wait<.28) return;
            if(this.phase==='over') this.points=[0,0];
            this.ready();
        }
        if(this.phase==='ready') {
            if(this.server===1) this.toss();
            return;
        }
        if(this.phase==='rally' && this.plan?.dir===1 && !this.power) {
            this.power=.88;
            this.plan.stroke=null;
        }
    }
    toss() {
        this.phase='toss';
        this.b.vz=2.24;
        const p={...this.b};
        for(let i=0;i<TOSS;i++) step(p);
        this.plan={dir:this.server,at:p,left:TOSS,serve:true,stroke:null};
    }
    // Aim assistance chooses the bat velocity and angle. A player can press
    // for a drive, brush up/down for spin or sweep across for wider placement.
    prepare(plan) {
        const {dir:d,at:b}=plan;
        const player=d===1, rand=plan.jitter??=(2*Math.random()-1);
        if(plan.serve) {
            const lateral=player?this.swipe:.38*rand;
            const x=b.x*.70+.073*lateral;
            return aim(b,x,-.77*d,.151+rand*.004,-d*(36+14*lateral),-d*21*lateral);
        }
        let x,y,t,spin,side;
        if(player) {
            const drive=this.power>0;
            const lift=clamp(this.lift+.81*this.height,-1,1);
            const sweep=clamp(this.swipe+.38*(this.control-b.x),-1,1);
            const place=.50*this.control+.46*sweep+.034*rand;
            const clean=1-smooth(abs(this.control-b.x)/.356);
            x=place;
            if(drive) x+=.228*clean*(abs(place)>.062?sign(place):this.p2.x>0?-1:1);
            y=(drive?.95:.80)+rand*.072+.061*lift;
            t=(drive?.405-.069*clean:.448)-.028*lift+.009*rand;
            spin=-((drive?97:51)+78*lift);
            side=-66*sweep;
        } else {
            // Start near the middle, then work progressively wider angles.
            const skill=smooth((this.hits-1)/9);
            const sideOfTable=Math.random()<.59?-sign(this.p1.x||this.side):this.side;
            const width=(.084+.40*skill)*(.60+.40*Math.random());
            x=.24*b.x+.76*sideOfTable*width+.045*rand;
            y=-.80-rand*.107;
            t=.491-.047*skill+.020*rand;
            spin=58+rand*37;
            side=42*rand;
        }
        const p=aim(b,clamp(x,-.638,.638),y,t,spin,side);
        // A shot on the rim twists the blade. This matters most on a drive.
        let offset=this.bat(d).x-b.x;
        if(!player) offset+=clamp(this.error-offset,-1.88*plan.left*H,1.88*plan.left*H);
        const edge=smooth((abs(offset)-.038)/.039);
        if(edge) {
            p.nx+=sign(offset)*edge*.063;
            p.nz+=edge*(.046*rand-.043);
            const k=1/hypot(p.nx,p.ny,p.nz);
            p.nx*=k; p.ny*=k; p.nz*=k;
        }
        return p;
    }
    send(plan,offset) {
        const b=this.b, p=plan.stroke;
        const bat=this.bat(plan.dir);
        bat.follow={...plan,offset,age:0};
        this.plan=null;
        // Offset is measured in the tilted plane of the actual blade.
        if(!plan.serve && hypot(offset,offset*p.nx/p.ny)>.076) return;
        if(!strike(b,p)) return;
        this.last=plan.dir;
        this.phase='rally'; this.hits++; this.air=0; this.power=0;
        this.serving=plan.serve; this.bounces=plan.serve?0:1; this.let=false;
        this.sound('bat',b,.55+.06*abs(b.vy));
        this.plan=intercept(b,this.last,plan.serve);
        this.react=.154+.074*Math.random();
        // Estimating the bounce gets harder with spin and pace. Misreads
        // displace the opponent's blade and can produce a genuine miss.
        const rush=clamp((abs(b.vy)-5.8)/3,0,1);
        const turn=clamp(hypot(b.wx,b.wz)/160,0,1);
        const difficulty=smooth((this.hits-2)/9);
        this.error=(2*Math.random()-1)*(.031+.044*difficulty+.023*turn+.022*rush);
    }
    finish(winner,why) {
        this.wait=0; this.winner=winner;
        this.plan=null;
        this.phase='point';
        if(winner===0) { this.notify('发球擦网，重新发球'); return; }
        this.points[winner>0?0:1]++;
        const [a,b]=this.points;
        if(max(a,b)>=11 && abs(a-b)>=2) this.phase='over';
        const who=winner===1?'你':'对手';
        if(this.phase==='over') this.notify(who+'获胜 · '+a+' : '+b);
        else this.notify(why+' · '+who+'得分');
    }
    event(event) {
        const b=this.b,d=this.last;
        if(event&CORD) {
            this.sound('net',b,.47);
            this.let=true;
        }
        if(event&TABLE) {
            this.sound('table',b,min(1,.20+.23*abs(b.vz)));
            if(this.bounces===2) return this.finish(d,'二跳');
            if(this.bounces===0 && d*b.y>0) return this.finish(-d,'发球未落本方台面');
            if(this.bounces===1 && d*b.y<0) return this.finish(-d,this.let?'下网':'回球未过网');
            this.bounces++;
            if(this.bounces===2 && this.serving && this.let) return this.finish(0);
        }
        if((event&(FLOOR|EDGE)) || abs(b.y)>2.14 || abs(b.x)>1.42 || this.air>2) {
            if(this.bounces===2) return this.finish(d,'未接到球');
            this.finish(-d,this.let?'下网':'出界');
        }
    }
    moveBat(bat) {
        const d=bat.dir,player=d===1,plan=this.plan;
        let x=player?this.control:0,z=player?.234+.102*this.height:.235;
        if(bat.follow) {
            bat.follow.age+=H;
            if(bat.follow.age>.23) bat.follow=null;
        }
        if(plan?.dir===d) {
            const time=plan.left*H,target=plan.at;
            if(plan.serve) x=target.x;
            else if(player) {
                const reach=this.power>0?.296:.190;
                x+=clamp(target.x-x,-reach,reach)*smooth((.37-time)/.196);
            } else if(this.air>=this.react) x=target.x+this.error;
            z=mix(z,target.z,smooth((.343-time)/.187));
        }
        const speed=player?4.62:1.88;
        bat.x+=clamp((x-bat.x)*31,-speed,speed)*H;
        bat.z+=clamp((z-bat.z)*28,-2.8,2.8)*H;
    }
    tick() {
        this.clock+=H; this.wait+=H;
        this.swipe*=.986; this.lift*=.987;
        this.power=max(0,this.power-H);
        this.moveBat(this.p1); this.moveBat(this.p2);
        const b=this.b;
        if(this.phase==='ready') {
            b.x=this.restX();
            if(this.server===-1 && this.wait>1.05) this.toss();
            return;
        }
        if(this.phase==='point' || this.phase==='over') {
            if(this.wait<.70) {
                const e=step(b);
                if((e&FLOOR) && b.vz>.8) this.sound('floor',b,.34);
            }
            if(this.wait>.99 && this.phase==='point') this.ready();
            return;
        }
        const event=step(b);
        if(this.phase==='rally') {
            this.air+=H;
            this.event(event);
        }
        const plan=this.plan;
        if(plan) {
            plan.left--;
            if(plan.left<=WINDUP && (!plan.stroke || (plan.dir===1 && plan.left%12===4))) {
                plan.stroke=this.prepare(plan);
            }
            if(plan.left===0) this.send(plan,this.bat(plan.dir).x-b.x);
        }
    }
    advance(dt) {
        this.accum+=clamp(dt,0,.15);
        const ticks=Math.floor(this.accum/H+1e-9);
        this.accum=max(0,this.accum-ticks*H);
        for(let i=0;i<ticks;i++) this.tick();
    }
}

// A laminated blade and a flared, inlaid grip. Shared geometry and shaders
// stay attached to the renderer's effects layer so campus depth passes skip them.
const surfaceVS=/*glsl*/`
varying vec3 p, n, eye;
void main(){
    p=position;
    vec4 w=modelMatrix*vec4(position,1.);
    n=mat3(modelMatrix)*normal;
    eye=cameraPosition-w.xyz;
    gl_Position=projectionMatrix*viewMatrix*w;
}
`;
const surfaceFS=/*glsl*/`
varying vec3 p, n, eye;
uniform float daylight, lampFactor, kind;
float speck(vec2 q) {
    vec3 k=fract(vec3(q.xyx)*vec3(.1031,.1030,.0973));
    k+=dot(k,k.yzx+33.33);
    return fract((k.x+k.y)*k.z);
}
void main(){
    vec3 N=normalize(n), V=normalize(eye);
    vec3 light=normalize(vec3(.54,-.24,.81));
    float shade=dot(light,N)*.145+N.z*.088;
    float gloss=.104;
    vec3 color;
    if(kind<.5){
        // Pips-in rubber, pale sponge, alternating plies of timber.
        float y=abs(p.y);
        color=p.y<0.?vec3(.81,.102,.078):vec3(.105,.117,.128);
        if(y<.0032) {
            color=mix(vec3(.28,.144,.062),vec3(.82,.655,.43),step(.38,fract(855.*y)));
        } else if(y<.0051) color=vec3(.98,.694,.33);
        float r=length(p.xz*vec2(1.,.936));
        color*=.97+.055*speck(floor(p.xz*1250.));
        float mould=abs(r-.069);
        color*=1.-.16*(1.-smoothstep(.0003,.0016,mould));
        color*=.82+.18*smoothstep(-.076,-.052,p.z);
    } else if(kind<1.5) {
        float grain=sin(p.x*1983.+3.5*sin(62.*p.z)+.85*sin(178.*p.z));
        float u=abs(p.x)+.012*(p.z+.125);
        color=mix(vec3(.62,.369,.166),vec3(.89,.68,.412),.5+.23*grain+.21*sin(p.x*1265.+p.z*32.));
        if(u<.0068) color=vec3(.095,.188,.237);
        if(u<.0048) color=vec3(.948,.793,.505);
        if(u<.0038) color=vec3(.138,.328,.426);
        if(abs(p.z+.168)<.0015 || p.z<-.1755) color=vec3(.16,.13,.115);
        float badge=length(vec2(p.x,p.z+.097));
        if(badge<.005) {color=badge>.0039?vec3(.94,.781,.5):vec3(.65,.122,.064);gloss=.35;}
        color*=.93+.07*speck(floor(p.xz*700.));
    } else {
        // Two faint die marks and seam rotate with the orange ball.
        color=vec3(1.,.661,.129);
        float seam=1.-smoothstep(.0001,.00051,abs(p.x));
        float die=1.-smoothstep(.00027,.00092,abs(length(p.xz)-.0037));
        color*=1.-.060*seam-.41*die;
        gloss=.40;
        shade=shade*1.27+.032;
    }
    float rim=pow(1.-abs(clamp(dot(N,V),-1.,1.)),3.);
    float spec=pow(max(0.,dot(N,normalize(V+light))),27.);
    float available=.79+.21*daylight+.125*lampFactor;
    vec3 warm=mix(vec3(.905,.954,1.),vec3(1.,.988,.944),daylight);
    gl_FragColor=vec4(color*(.914+shade)*warm*available+gloss*(spec+.23*rim)+.024,1.);
}
`;
function gameObjects(renderer) {
    const group=new T.Group(),player=new T.Group();
    renderer.effects.add(group);
    group.name='Table tennis';
    const mat=kind=>new T.ShaderMaterial({
        vertexShader:surfaceVS,fragmentShader:surfaceFS,
        uniforms:{kind:{value:kind},daylight:renderer.u.daylight,lampFactor:renderer.u.lampFactor}
    });
    const lathe=(a,n)=>new T.LatheGeometry(a.map(([x,y])=>new T.Vector2(x,y)),n);
    const blade=lathe([[0,-.0067],[.0748,-.0067],[.0757,-.0064],[.076,-.0059],
        [.076,.0059],[.0757,.0064],[.0748,.0067],[0,.0067]],60);
    blade.scale(1,1,1.066);
    const handle=lathe([[0,-.178],[.014,-.178],[.016,-.176],[.0168,-.172],[.0144,-.140],
        [.0132,-.112],[.0136,-.088],[.0152,-.079],[.0152,-.071],[.012,-.066],[.009,-.064],[0,-.064]],30);
    handle.rotateX(PI/2).scale(1,.78,1);
    player.add(new T.Mesh(blade,mat(0)),new T.Mesh(handle,mat(1)));
    const opponent=player.clone(),orb=new T.Mesh(new T.SphereGeometry(R,32,20),mat(2));
    const shadow=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
        transparent:true,depthWrite:false,
        uniforms:{strength:{value:.46},ground:{value:0},bounds:{value:new T.Vector4()}},
        vertexShader:`varying vec2 q;
            void main(){q=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
        fragmentShader:`varying vec2 q;
            uniform vec4 bounds;
            uniform float strength,ground;
            void main(){
                vec2 p=q*bounds.zw+bounds.xy;
                if(ground<.5 && (abs(p.x)>.7625 || abs(p.y)>1.37))discard;
                float falloff=1.-smoothstep(.12,1.,length(q));
                gl_FragColor=vec4(.031,.045,.067,falloff*strength);
            }`
    }));
    group.add(player,opponent,orb,shadow);
    return {group,player,opponent,orb,shadow};
}

// Use the very same contact normal, offset and instantaneous paddle velocity
// as the impact solver. Ease into the swing, then recover to the ready pose.
function pose(obj,bat,m) {
    const d=bat.dir;
    const e=m.plan?.dir===d?m.plan:bat.follow;
    const ready=m.phase==='ready' && m.server===d;
    const t=e?(e.age??-e.left*H):-1;
    let x=bat.x,y=-1.555*d,z=bat.z+.005*sin(m.clock*2.6+d);
    let nx=-.22*x,ny=d,nz=.135;
    if(t<0 && e) {
        const down=smooth((t+.34)/.17);
        y-=.048*d*down;
        z-=.058*down;
    }
    // Balance the idle ball on the upward-facing rubber. Swing clear as
    // soon as the vertical toss begins, before winding up for the serve.
    if(ready || (e?.serve && t<0)) {
        const age=ready?0:t+TOSS*H;
        const open=1-smooth((age-.027)/.196);
        x=mix(x,m.b.x,open);
        y=mix(y,-1.5*d,open);
        z=mix(z,.212-R-.0067+min(.057,age*1.63),open);
        nx*=1-open; ny*=1-.99999*open; nz=mix(nz,d>0?-1:1,open);
    }
    let lean=.85-.28*x*d;
    if(e?.stroke) {
        const p=e.stroke, b=e.at;
        const offset=e.offset??(x-b.x);
        const v=t<0?smooth(1+t/(H*WINDUP)):1-smooth((t-.037)/.193);
        const l=t<0?.032:.053;
        const h=t/(1+(t/l)**2);
        const depth=R+.0067;
        x=mix(x,b.x+offset-depth*p.nx+p.ux*h,v);
        y=mix(y,b.y-clamp(offset,-.076,.076)*p.nx/p.ny-depth*p.ny+p.uy*h,v);
        z=mix(z,b.z-depth*p.nz+p.uz*h,v);
        nx=mix(nx,p.nx,v); ny=mix(ny,p.ny,v); nz=mix(nz,p.nz,v);
        lean+=.18*v;
    }
    obj.position.set(x,y,z);
    obj.rotation.set(Math.atan2(nz,hypot(nx,ny)),-lean,Math.atan2(-nx,ny),'ZXY');
}

// Brief hollow impact on a timber bat or a much larger laminated table.
// Feed the existing room bus, so the campus mute and reverb stay in control.
function tapSample(ctx,blade) {
    const rate=ctx.sampleRate;
    const buffer=ctx.createBuffer(1,Math.ceil(.092*rate),rate);
    const a=buffer.getChannelData(0);
    const modes=blade
        ? [[1075,.064,.0102],[1588,.038,.0065],[2987,.071,.0037],[4729,.038,.0027]]
        : [[317,.035,.0192],[558,.036,.0136],[951,.029,.008],[3159,.056,.0048],[5024,.027,.003]];
    let last=0;
    for(let i=0;i<a.length;i++) {
        const t=i/rate;
        const noise=2*Math.random()-1;
        let value=(noise-last)*.063*exp(-t/.0014);
        last=noise;
        for(const [freq,amp,tau] of modes) {
            const phase=t+.00019*(1-exp(-t/.0014));
            value+=amp*sin(2*PI*freq*phase)*exp(-t/tau);
        }
        a[i]=value*min(1,t/.00016)*min(1,(.092-t)/.011);
    }
    return buffer;
}

export class PingPong {
    constructor(renderer,sim,notify=()=>{}) {
        this.renderer=renderer; this.sim=sim; this.notify=notify;
        this.active=false;
        this.pos=new T.Vector3(); this.forward=new T.Vector3();
        this.axis=new T.Vector3(); this.q=new T.Quaternion();
    }
    near() {
        if(this.active) return this.table;
        const {eye:p,holding,seated,riding}=this.sim;
        if(holding || seated || riding || abs(p.z-(TOP+.86))>1.03) return null;
        let found=null,range=2.02;
        for(const t of TABLES) {
            const dist=hypot(max(0,abs(p.x-t.x)-LEN),max(0,abs(p.y-t.y)-WIDTH));
            if(dist<range) { found=t; range=dist; }
        }
        return found;
    }
    enter() {
        if(this.active) return false;
        const t=this.near();
        if(!t) return false;
        const r=this.renderer,c=r.camera;
        this.save={position:c.position.clone(),quaternion:c.quaternion.clone(),fov:r.fov};
        this.sim.quietInput();
        this.table=t;
        // +Y local points along the long axis of the selected table.
        this.dir=this.sim.eye.x<=t.x?1:-1;
        this.objects??=gameObjects(r);
        const {group,orb}=this.objects;
        group.position.set(t.x,t.y,t.z);
        group.rotation.z=-this.dir*PI/2;
        group.visible=true;
        orb.quaternion.identity();
        this.match=new Match((kind,b,gain)=>this.sound(kind,b,gain),this.notify);
        this.active=true;
        this.aspect=0;
        this.update(0);
        return true;
    }
    exit() {
        if(!this.active) return false;
        const r=this.renderer,c=r.camera;
        this.objects.group.visible=false;
        this.active=false;
        this.match=null;
        this.sim.quietInput();
        c.position.copy(this.save.position);
        c.quaternion.copy(this.save.quaternion);
        r.setFov(this.save.fov);
        c.updateMatrixWorld();
        return true;
    }
    get scoreText() { return this.match?.scoreText??''; }
    pointer(x,y) {
        if(this.active) this.match.input((x-.5)*this.span,(.665-y)*2.65);
    }
    move(dx,dy) {
        if(!this.active) return;
        const m=this.match,w=this.renderer.canvas.clientWidth;
        const scale=2.1/clamp(.74*w,560,1110);
        m.input(m.control+dx*scale,m.height-dy*scale*2.15);
    }
    hit() { this.match?.hit(); }
    sound(kind,b,gain) {
        const audio=this.sim.audio;
        if(!audio?.enabled) return;
        const t=this.table,d=this.dir,p=this.pos.set(t.x+d*b.y,t.y-d*b.x,t.z+b.z);
        if(kind==='net') return audio.one('swish',p,gain*.48);
        const ctx=audio.ctx;
        if(!ctx || !audio.bus) return audio.one(kind==='bat'?'switch':'cradle',p,gain*.67);
        const blade=kind==='bat';
        const index=blade?'paddleSound':'tableSound';
        const source=ctx.createBufferSource(),level=ctx.createGain(),pan=ctx.createStereoPanner();
        source.buffer=this[index]??=tapSample(ctx,blade);
        source.playbackRate.value=(kind==='floor'?.79:.968)+.042*gain+.016*Math.random();
        const distance=this.renderer.camera.position.distanceTo(p);
        level.gain.value=.95*gain/(1+.3*max(0,distance-1.25));
        pan.pan.value=clamp(1.4*b.x/distance,-.85,.85);
        source.connect(level); level.connect(pan); pan.connect(audio.bus);
        source.onended=()=>{source.disconnect(); level.disconnect(); pan.disconnect();};
        source.start();
    }
    update(dt) {
        if(!this.active) return;
        const r=this.renderer,c=r.camera,m=this.match,d=this.dir,t=this.table;
        // Preserve an approximately 77 degree horizontal field on phones
        // and leave vertical room for the toss on ultra-wide screens.
        if(this.aspect!==c.aspect) {
            this.aspect=c.aspect;
            const h=max(.802,.416*c.aspect);
            r.setFov(360/PI*Math.atan(h*max(1.21,c.aspect)/c.aspect));
            this.span=2*1.34*h;
        }
        m.advance(dt);
        const b=m.b,{player,opponent,orb,shadow}=this.objects;
        const end=m.phase==='point'||m.phase==='over';
        pose(player,m.p1,m); pose(opponent,m.p2,m);
        orb.visible=!end || m.wait<.70;
        orb.position.set(b.x,b.y,b.z);
        if(orb.visible) {
            const axis=this.axis.set(b.wx,b.wy,b.wz),w=axis.length();
            if(w>1e-4) orb.quaternion.premultiply(this.q.setFromAxisAngle(axis.multiplyScalar(1/w),w*min(.15,dt)));
            const floor=abs(b.x)>WIDTH || abs(b.y)>LEN || b.z<0;
            const alt=max(0,b.z-R+(floor?.76:0)),radius=.033+.112*alt;
            const u=shadow.material.uniforms;
            u.ground.value=floor?1:0;
            u.strength.value=.58/(1+5.5*alt);
            u.bounds.value.set(b.x,b.y,radius,radius);
            shadow.position.set(b.x,b.y,floor?-.757:.0014);
            shadow.scale.set(radius,radius,1);
        }
        shadow.visible=orb.visible;
        c.position.set(t.x-2.59*d,t.y,t.z+1.055);
        c.rotation.set(PI*.5-.438,0,-d*PI/2,'ZXY');
        this.forward.set(0,0,-1).applyQuaternion(c.quaternion);
        this.sim.audio?.update(dt,{eye:c.position,forward:this.forward,mode:r.mode,indoors:1,
            speed:0,grounded:true,fly:false,riding:false,water:false,surface:'rubber'});
    }
}

