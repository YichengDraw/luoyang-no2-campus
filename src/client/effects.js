import {aero} from './fluidforces.js';
import {Basin} from './basin.js';
import * as T from 'three';
import {FountainJets} from './jets.js';
import {Rain} from './rain.js';
export class Effects{
    constructor(renderer,sim){
        this.sim=sim;this.renderer=renderer;this.u=renderer.u;
        this.group=renderer.effects;
        this.press={value:1};this.scale={value:840};
        this.jet=new FountainJets(renderer,sim.byType.jet||[],this.press,this.scale);
        this.rain=new Rain(renderer,sim,this.scale);
        this.arc=this.trajectory();
        this.pressure=1;
        this.group.add(this.rain,this.jet,this.arc);
        renderer.basin=new Basin(renderer,this);
    }
    trajectory(){
        const g=new T.BufferGeometry();
        const p=new Float32Array(64*3);
        g.setAttribute('position',new T.BufferAttribute(p,3).setUsage(T.DynamicDrawUsage));
        const m=new T.ShaderMaterial({
            vertexShader:`uniform float scale;varying float lum;
            void main(){vec4 q=modelViewMatrix*vec4(position,1.);
              lum=1.-smoothstep(1.,16.,-q.z);
              gl_PointSize=clamp(scale*.024/max(.15,-q.z),2.,9.);gl_Position=projectionMatrix*q;}`,
            fragmentShader:`varying float lum;void main(){if(length(gl_PointCoord-.5)>.44)discard;gl_FragColor=vec4(.976,.889,.544,.35+.48*lum);}`,
            transparent:true,depthWrite:false,uniforms:{scale:this.scale}});
        let a=new T.Points(g,m);a.frustumCulled=false;a.renderOrder=21;return a;
    }
    update(dt){
        let sim=this.sim,r=this.renderer;
        this.scale.value=r.main.height/(2*Math.tan(r.camera.fov*Math.PI/360));
        this.rain.update();
        this.jet.update(dt,sim.fountain,sim.eye);
        r.basin.update(dt);
        this.arc.visible=!!(sim.holding&&sim.charging);
        if(this.arc.visible){
            let b=sim.holding,g=this.arc.geometry,att=g.attributes.position;
            let v=sim.throwVelocity(b),p=b.center.clone();
            let h=.026,count=0,ball=b.kind==='basketball'||b.kind==='football';
            const w=new T.Vector3(Math.cos(sim.yaw)*8.94,Math.sin(sim.yaw)*8.94,0),a=new T.Vector3();
            for(let j=0;j<64;j++){
                if(ball){
                    const step=1/90;
                    for(let sub=0;sub<2;sub++){
                        aero(a,r.weather,p,r.weather.time+(j*2+sub)*step,b.radius,b.body.mass(),v,w);
                        v.addScaledVector(a,step);v.z-=9.80665*step;
                        p.addScaledVector(v,step);v.multiplyScalar(1/(1+.072*step));w.multiplyScalar(1/(1+.271*step));
                    }
                }else{
                    v.z-=9.80665*h;v.multiplyScalar(1-.22*h);p.addScaledVector(v,h);
                }
                if(p.z<sim.eye.z-1.57)break;
                att.setXYZ(j,p.x,p.y,p.z);count++;
            }
            g.setDrawRange(0,count);att.needsUpdate=true;
        }
    }
}
