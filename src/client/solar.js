import * as T from 'three';

const {PI,exp,log1p,sqrt,sin,cos,min,max}=Math;
const V=T.Vector3, Z=new V(0,0,1), Y=new V(0,1,0);
const clamp=(x,l,h)=>max(l,min(h,x));
const unit=t=>clamp(t,0,1);

// The six cells are in series. The least illuminated one limits the
// usable current. Electrical and motor constants are illustrative SI values.
export class SolarMotor {
    constructor(){
        this.angle=0;this.omega=0;
        this.light=0;this.current=0;this.volts=0;
        this.inertia=9.3e-6;
        this.resistance=7.2;
        this.flux=.014;
    }
    get rpm(){return this.omega*30/PI;}
    step(dt,irradiance){
        this.light=irradiance;
        const isc=.049*irradiance;
        const voc=6*.036*log1p(isc/2.5e-8);
        // Linearised PV load line and motor back EMF. The blocking diode
        // prevents reverse current at low light as the blades run down.
        const k=this.flux,R=this.resistance;
        const start=this.omega;
        this.current=isc>1e-9?max(0,(voc-k*start)/(R+voc/isc)):0;
        this.volts=this.current>0?this.current*R+k*start:0;
        const torque=k*this.current;
        const opposing=1.6e-5+4.52e-6*start+9.4e-8*start*start;
        this.omega=max(0,start+dt*(torque-opposing)/this.inertia);
        this.angle=(this.angle+.5*dt*(start+this.omega))%(2*PI);
    }
}

// A Gaussian pencil with a dimmer peripheral spill. Match the projection
// used for the visible pool of light on the table and on the panel.
function received(dx,dy,dz,ray,incidence){
    const h=dx*ray.x+dy*ray.y+dz*ray.z;
    if(h<=0||incidence<=0)return 0;
    const r2=dx*dx+dy*dy+dz*dz;
    const sigma=.017+.136*h;
    const t=max(0,r2-h*h)/(sigma*sigma);
    if(t>=26)return 0;
    return min(2.4,incidence/sqrt(r2)*1.86/(r2+.021)*(.89*exp(-t)+.11*exp(-.33*t)));
}

function lightSpot(trainer){
    const group=new T.Group();
    const mat=new T.ShaderMaterial({
        uniforms:{lens:{value:trainer.lens},axis:{value:trainer.ray},
            panelPoint:{value:trainer.panel},panelNormal:{value:trainer.normal},
            halfPanel:{value:new T.Vector2(...trainer.a.size).multiplyScalar(.5)}},
        transparent:true,depthWrite:false,blending:T.AdditiveBlending,
        vertexShader:[
           'varying vec3 xyz, faceDir;',
           'void main(){',
           '  vec4 pos=modelMatrix*vec4(position,1.0);',
           '  xyz=pos.xyz; faceDir=mat3(modelMatrix)*normal;',
           '  gl_Position=projectionMatrix*viewMatrix*pos;',
           '}'
        ].join('\n'),
        fragmentShader:[
           'varying vec3 xyz, faceDir;',
           'uniform vec3 lens,axis,panelPoint,panelNormal;',
           'uniform vec2 halfPanel;',
           'void main(){',
           '  vec3 q=xyz-lens;',
           '  float h=dot(q,axis);float incidence=-dot(q,faceDir);',
           '  if(h<=0.0||incidence<=0.0)discard;',
           '  float r2=dot(q,q);float sigma=0.017+0.136*h;',
           '  float t=max(0.0,r2-h*h)/(sigma*sigma);',
           '  if(t>=26.0)discard;',
           '  float e=incidence*inversesqrt(r2)*1.86/(r2+0.021)*(0.89*exp(-t)+0.11*exp(-0.33*t));',
           // Stop the light behind the cells. The 18 mm lens radius casts
           // a wider penumbra on the parts of the desk farther from the panel.
           '  float w=dot(q,panelNormal);',
           '  if(faceDir.z>0.5&&abs(w)>1e-5){',
           '    float f=dot(panelPoint-lens,panelNormal)/w;',
           '    if(f>0.0&&f<1.0){',
           '      vec3 atPanel=lens+f*q-panelPoint;',
           '      vec2 edge=vec2(length(atPanel.xy),abs(atPanel.z))-halfPanel;',
           '      float penumbra=max(0.0005,0.018*(1.0-f));',
           '      e*=smoothstep(-penumbra,penumbra,max(edge.x,edge.y));',
           '    }',
           '  }',
           '  float v=e/(e+1.29);',
           '  gl_FragColor=vec4(v*vec3(0.75,0.84,1.0),1.0);',
           '}'
        ].join('\n')
    });
    const a=trainer.a;
    const panel=new T.Mesh(new T.PlaneGeometry(...a.size),mat);
    panel.rotation.x=PI/2;
    group.add(panel);
    // Two oak tops with a 10 mm joint. Leave the joint unlit.
    const wood=new T.PlaneGeometry(2.347,1.137);
    for(const x of [-1.18,1.18]){
        const top=new T.Mesh(wood,mat);
        top.position.set(x+.394,-.1115,-.1282);
        group.add(top);
    }
    group.position.copy(trainer.panel);
    group.rotation.z=trainer.yaw;
    group.visible=false;
    trainer.sim.renderer.effects.add(group);
    return group;
}

export class SolarTrainer {
    constructor(sim,a){
        this.sim=sim;this.a=a;
        this.blade=sim.byType.exhibitPiece.find(p=>p.group==='sunTrainer'&&p.piece==='blade');
        this.yaw=a.rz-a.rest;
        this.state=new SolarMotor();
        this.restQ=new T.Quaternion().setFromAxisAngle(Z,a.rz);
        this.targetQ=new T.Quaternion();
        this.rotation=new T.Matrix4();
        this.lens=new V();this.ray=new V();this.right=new V();this.up=new V();
        this.hand=new V();this.reticle=new V();this.delta=new V();
        this.normal=new V(0,-1,0).applyAxisAngle(Z,this.yaw);
        // Offset the illuminated surface 1.2 mm in front of the bus bars.
        this.panel=new V(...a.panel).applyAxisAngle(Z,this.yaw).add(a.origin).addScaledVector(this.normal,.0055);
        a.center.copy(this.panel).lerp(a.origin,.20);
        this.spot=lightSpot(this);
        this.cells=[];
        for(let i=-1;i<=1;i++)for(let j of [-1,1]){
            const samples=[];
            // A 3 × 3 quadrature on each rectangular cell.
            for(const u of [-1,0,1])for(const v of [-1,0,1]){
                const x=i*.105+u*.095/3;
                samples.push(new V(x*cos(this.yaw),x*sin(this.yaw),j*.0585-.0005+v*.107/3).add(this.panel));
            }
            this.cells.push(samples);
        }
        this.indicator=new T.Mesh(new T.CircleGeometry(.0039,12),
            new T.MeshBasicMaterial({color:new T.Color(.10,1.8,.75)}));
        this.switchTip=new V(0,-.063,.0227);
        this.indicator.visible=false;
        sim.renderer.effects.add(this.indicator);
        this.held=false;this.travel=0;
    }
    get prompt(){return this.held?'放回手电':'拿起手电';}
    toggle(){
        this.held=!this.held;
        this.sim.play?.(this.held?'pickup':'switch',this.a.center,.42);
        if(this.held)this.sim.notify?.('瞄准电池板，观察蓝色叶片');
    }
    restore(){
        if(!this.held&&!this.travel)return;
        this.held=false;this.travel=0;
        this.a.obj.position.copy(this.a.origin);
        this.a.obj.quaternion.copy(this.restQ);
        this.spot.visible=this.indicator.visible=false;
        this.state.current=this.state.volts=this.state.light=0;
        this.sim.renderer.moved=true;
    }
    aim(dt){
        const s=this.sim,D=s.forward,E=s.eye;
        const a=this.a,obj=a.obj;
        this.travel=unit(this.travel+(this.held?dt:-dt)/.29);
        const t=this.travel,e=t*t*(3-2*t);
        const right=this.right.crossVectors(D,Z);
        if(right.lengthSq()<1e-8)right.set(1,0,0);
        else right.normalize();
        this.up.crossVectors(right,D);
        const slope=Math.tan((s.camera?.fov||45)*PI/360);
        const lateral=min(.158,.222*slope*(s.camera?.aspect||1.6));
        const down=min(.154,.269*slope);
        this.hand.copy(E).addScaledVector(D,.428).addScaledVector(right,lateral).addScaledVector(this.up,-down);
        // Converge the torch and the view ray on the actual plane of the cells.
        const c=this.normal.dot(D),v=this.normal.dot(this.delta.subVectors(this.panel,E));
        const d=c<-.05&&v<0?clamp(v/c,.765,3.6):1.35;
        this.reticle.copy(E).addScaledVector(D,d);
        this.ray.subVectors(this.reticle,this.hand).normalize();
        right.crossVectors(this.ray,Z);
        if(right.lengthSq()<1e-8)right.set(1,0,0);
        else right.normalize();
        this.up.crossVectors(right,this.ray);
        this.targetQ.setFromRotationMatrix(this.rotation.makeBasis(right,this.ray,this.up));
        obj.position.lerpVectors(a.origin,this.hand,e);
        obj.position.z+=.144*sin(PI*e);
        obj.quaternion.slerpQuaternions(this.restQ,this.targetQ,e);
        this.ray.copy(Y).applyQuaternion(obj.quaternion);
        this.lens.copy(obj.position).addScaledVector(this.ray,a.tip);
        this.spot.visible=this.indicator.visible=this.held&&t>.68;
        this.indicator.position.copy(this.switchTip).applyQuaternion(obj.quaternion).add(obj.position);
        this.indicator.quaternion.copy(obj.quaternion);
        return this.spot.visible;
    }
    flux(){
        const P=this.lens,N=this.normal;
        const incidence=this.delta.subVectors(P,this.panel).dot(N);
        if(incidence<=0)return 0;
        let least=Infinity;
        for(const group of this.cells){
            let response=0;
            for(const v of group)response+=received(v.x-P.x,v.y-P.y,v.z-P.z,this.ray,incidence);
            least=min(least,response/group.length);
        }
        return least;
    }
    update(dt){
        if(!this.held&&this.travel===0&&this.state.omega===0)return;
        if(this.held&&this.sim.eye.distanceToSquared(this.panel)>2.73**2)this.held=false;
        const lit=(this.held||this.travel>0)&&this.aim(dt);
        this.state.step(dt,lit?this.flux():0);
        this.blade.obj.rotation.z=(this.blade.rz||0)+this.state.angle;
        this.sim.renderer.moved=true;
    }
}
