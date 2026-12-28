import * as T from 'three';
import {PianoSound} from './pianoSound.js';
import {icon} from './guide.js';

const bases=[21,24,36,48,60,72,84,96];
const whites='ASDFGHJK',between='WERTYUI';
const notes=['C','C♯','D','D♯','E','F','F♯','G','G♯','A','A♯','B'];
const name=n=>notes[n%12]+(Math.floor(n/12)-1);
const {clamp}=T.MathUtils;
const V=T.Vector3;

export class Piano {
    constructor(R,sim,ui){
        this.active=false;
        this.R=R;this.sim=sim;this.ui=ui;
        const instrument=sim.byType.piano?.[0];
        if(!instrument)return;
        this.origin=instrument.origin;
        this.angle=instrument.rz;
        this.X=new V(Math.cos(this.angle),Math.sin(this.angle),0);
        this.Y=new V(-this.X.y,this.X.x,0);
        this.aim=this.point(0,-.082,.767);
        this.sound=new PianoSound(sim.audio);
        this.keys=new Map();this.links=new Map();this.contacts=new Map();
        this.objects=[];this.moving=new Set();
        this.ray=new T.Raycaster();
        const hinge=(a,travel)=>({obj:a.obj,x:a.origin.clone().sub(this.origin).dot(this.X),travel,depth:0,speed:0,held:false});
        for(const a of sim.byType.pianokey){
            const black=a.proto==='key_ebony';
            const k={...hinge(a,black?.061:.035),black,midi:a.midi,owners:new Set()};
            this.keys.set(a.midi,k);
            this.objects.push(k.obj);this.links.set(k.obj,k);
        }
        this.pedal=hinge(sim.byType.pianopedal[0],.134);
        this.register=4;this.level=1;
        this.mapping=new Map();this.touches=new Set();
    }
    point(x,y,z){
        const p=this.origin.clone().addScaledVector(this.X,x).addScaledVector(this.Y,y);
        p.z+=z;return p;
    }
    prompt(){
        const s=this.sim;
        if(!this.aim||this.active||s.riding||s.flying||s.holding||s.inspecting||s.eye.distanceToSquared(this.aim)>6.25)return '';
        const d=this.aim.clone().sub(s.eye);
        if(d.dot(this.Y)<.12||Math.abs(d.z)>1.3)return '';
        // Aim at the manual to play. Looking straight ahead on the bench
        // leaves the normal stand-up action available.
        return d.normalize().dot(s.forward)>(s.seated?.935:.84)?'弹钢琴':'';
    }
    enter(){
        if(!this.prompt())return false;
        if(!this.panel)this.build();
        this.sim.quietInput();
        if(document.pointerLockElement)document.exitPointerLock();
        this.active=true;
        document.body.classList.add('atPiano');
        this.panel.showModal();
        this.panel.focus({preventScroll:true});
        this.changeRegister(0);this.controls();
        this.R.invalidate();this.ui.wake();
        return true;
    }
    exit(focus=true){
        if(!this.active)return;
        this.releaseAll();
        this.active=false;
        for(const k of this.moving){
            k.depth=k.speed=k.minimum=0;
            k.obj.rotation.set(0,0,this.angle,'ZXY');
        }
        this.moving.clear();
        document.body.classList.remove('atPiano');
        this.panel.close();
        this.sim.quietInput();this.sim.updateCamera(0,true);
        this.R.setFov(this.sim.cameraFov);this.R.invalidate();
        if(focus)document.getElementById('view').focus({preventScroll:true});
        this.ui.wake();
    }
    changeRegister(step){
        this.register=clamp(this.register+step,0,bases.length-1);
        this.mapping.clear();
        const first=bases[this.register];
        let i=-1;
        for(const k of this.keys.values()){
            k.mapped=false;
            k.label.hidden=!k.held;
            if(k.held)k.label.textContent=notes[k.midi%12];
            if(k.midi<first||k.midi>first+12)continue;
            const letter=k.black?between[i]:whites[++i];
            this.mapping.set('Key'+letter,k);
            k.label.textContent=this.ui.coarse?notes[k.midi%12]:letter;
            k.mapped=true;k.label.hidden=false;
        }
        this.nodes.range.textContent=name(first)+' – '+name(first+12);
        this.nodes.lower.disabled=this.register===0;
        this.nodes.higher.disabled=this.register===bases.length-1;
        this.layout=true;this.ui.wake();
    }
    frameKeyboard(){
        const C=this.R.camera,aspect=C.aspect;
        const size=Math.max(.253,.385*aspect);
        const extent=Math.max(0,.615-size*.389);
        const first=bases[this.register];
        const x=clamp((this.keys.get(first).x+this.keys.get(first+12).x)/2,-extent,extent);
        this.cameraPos=this.point(x,-.61,1.274);
        const target=this.point(x,-.052,.78),d=target.distanceTo(this.cameraPos);
        this.fov=2*Math.atan(size*Math.max(aspect,1.21)/(2*d*aspect))*180/Math.PI;
        this.pitch=Math.atan2(target.z-this.cameraPos.z,.558);
        this.w=innerWidth;this.h=innerHeight;
        this.panel.style.setProperty('--key-size',clamp(.0126*this.w/size,11,19)+'px');
    }
    place(k){
        if(k.label.hidden)return;
        const y=k.black?-.113:-.247,z=k.black?.046:.016;
        const q=k.obj.localToWorld(new V(0,y,z)).project(this.R.camera);
        k.label.style.left=(q.x+1)*50+'%';k.label.style.top=(1-q.y)*50+'%';
    }
    update(dt){
        if(!this.active)return;
        const C=this.R.camera;
        if(this.w!==innerWidth||this.h!==innerHeight)this.layout=true;
        if(this.layout)this.frameKeyboard();
        if(this.R.fov!==this.fov)this.R.setFov(this.fov);
        C.position.copy(this.cameraPos);
        C.rotation.set(Math.PI*.5+this.pitch,0,this.angle,'ZXY');
        C.updateMatrixWorld();
        if(this.layout){
            for(const k of this.keys.values())this.place(k);
            this.layout=false;
        }
        if(this.audible!==this.ui.audio())this.controls();
        if(this.moving.size)this.R.moved=true;
        for(const k of this.moving){
            // Closed form of a damped hinge returning to the stop. Force
            // changes the descent speed. Resolve quick taps across frames.
            const down=k.held||k.minimum>0,goal=down?1:0;
            const omega=k===this.pedal?48:down?78+62*k.force:68;
            const t=Math.min(dt,.1),x=k.depth-goal,a=k.speed+omega*x,fall=Math.exp(-omega*t);
            k.depth=clamp(goal+(x+t*a)*fall,0,1);
            k.speed=(k.speed-omega*t*a)*fall;
            k.minimum=Math.max(0,k.minimum-t);
            if(Math.abs(k.depth-goal)<.001&&goal===Number(k.held)){
                k.depth=goal;k.speed=0;this.moving.delete(k);
            }
            k.obj.rotation.set(k.travel*k.depth,0,this.angle,'ZXY');
            if(k.label)this.place(k);
        }
    }
    hit(x,y){
        this.ray.setFromCamera({x:2*x/innerWidth-1,y:1-2*y/innerHeight},this.R.camera);
        const h=this.ray.intersectObjects(this.objects,true)[0];
        if(!h)return;
        const localY=h.point.sub(this.origin).dot(this.Y);
        if(localY>.102)return; // behind the fallboard
        return {key:this.links.get(h.object.parent),y:localY};
    }
    press(id,k,force){
        if(this.contacts.get(id)===k)return;
        this.release(id);
        if(!k)return;
        this.contacts.set(id,k);k.owners.add(id);
        if(k.held)return;
        k.held=true;k.force=clamp(force,.12,1);k.minimum=.032;
        this.moving.add(k);
        if(!k.mapped){
            k.label.textContent=notes[k.midi%12];k.label.hidden=false;this.place(k);
        }
        k.label.classList.add('pressed');
        this.sound.strike(k.midi,k.force);
        this.readout();
    }
    release(id){
        const k=this.contacts.get(id);
        if(!k)return;
        this.contacts.delete(id);k.owners.delete(id);
        if(k.owners.size)return;
        k.held=false;k.label.hidden=!k.mapped;
        this.moving.add(k);k.label.classList.remove('pressed');
        this.sound.release(k.midi);
        this.readout();
    }
    sustain(){
        const down=this.latched||this.space||false;
        if(this.pedal.held===down)return;
        this.pedal.held=down;this.pedal.minimum=0;
        this.moving.add(this.pedal);this.sound.sustain(down);
        this.nodes.pedal.setAttribute('aria-pressed',String(down));
    }
    releaseAll(){
        this.sound.silence();
        this.space=this.latched=false;this.sustain();
        for(const id of this.contacts.keys()){
            this.contacts.get(id).minimum=0;this.release(id);
        }
        this.touches.clear();
    }
    readout(){
        const names=Array.from(new Set(this.contacts.values()),k=>name(k.midi));
        this.nodes.note.textContent=names.join(' · ')||'三角钢琴';
    }
    controls(){
        if(this.audible&&!this.ui.audio())this.releaseAll();
        this.audible=this.ui.audio();
        const b=this.nodes.sound;
        b.innerHTML=icon(this.audible?'volume':'mute')+(this.audible?'声音开':'开启声音');
        b.setAttribute('aria-pressed',String(this.audible));
        this.nodes.force.textContent='力度 · '+['轻','中','重'][this.level];
    }
    key(e,down){
        if(!this.active||!e.isTrusted)return;
        const code=e.code;
        if(down&&(e.ctrlKey||e.metaKey||e.altKey))return;
        e.stopImmediatePropagation();
        if(code==='Tab'||code==='Enter')return;
        e.preventDefault();
        if(e.repeat)return;
        this.ui.wake();
        if(code==='Space'){this.space=down;this.sustain();return;}
        if(!down){this.release(code);return;}
        if(code==='Escape'){this.exit();return;}
        if(code==='KeyZ'||code==='ArrowLeft'){this.changeRegister(-1);return;}
        if(code==='KeyX'||code==='ArrowRight'){this.changeRegister(1);return;}
        const k=this.mapping.get(code);
        if(k)this.press(code,k,e.shiftKey?1:[.31,.62,.89][this.level]);
    }
    pointer(e){
        if(!this.active||!e.isTrusted)return;
        const id=e.pointerId;
        if(e.type==='pointerdown'){
            if(e.button!==0)return;
            e.preventDefault();this.nodes.surface.setPointerCapture(id);this.touches.add(id);
        }
        if(e.type!=='pointermove'&&e.type!=='pointerdown'){
            this.touches.delete(id);this.release(id);return;
        }
        const hit=this.hit(e.clientX,e.clientY);
        if(e.pointerType==='mouse')this.nodes.surface.style.cursor=hit?'pointer':'default';
        if(!this.touches.has(id))return;
        if(!hit){this.release(id);return;}
        const v=[.32,.65,.91][this.level];
        const depth=clamp(((hit.key.black?.064:.008)-hit.y)/(hit.key.black?.10:.193),0,1);
        const pressure=e.pressure>0&&e.pressure!==.5?e.pressure-.5:0;
        this.press(id,hit.key,e.shiftKey?1:v*(.74+.4*depth)+.46*pressure);
    }
    build(){
        const p=this.panel=document.createElement('dialog');
        p.id='pianoPlay';p.setAttribute('aria-label','三角钢琴');
        p.classList.toggle('finger',this.ui.coarse);
        p.innerHTML=markup;
        document.body.append(p);
        const b=this.nodes=Object.fromEntries(Array.from(p.querySelectorAll('[data-pn]'),n=>[n.dataset.pn,n]));
        for(const k of this.keys.values()){
            const l=k.label=document.createElement('kbd');
            l.className=k.black?'ebony':'ivory';l.hidden=true;b.surface.append(l);
        }
        const release=()=>{if(this.active)this.releaseAll();};
        window.addEventListener('blur',release);
        document.addEventListener('visibilitychange',()=>{if(document.hidden)release();});
        window.addEventListener('keydown',e=>this.key(e,true),true);
        window.addEventListener('keyup',e=>this.key(e,false),true);
        p.oncancel=e=>{e.preventDefault();this.exit();};
        p.oncontextmenu=e=>e.preventDefault();
        for(const t of ['pointerdown','pointermove','pointerup','pointercancel','lostpointercapture'])
            b.surface.addEventListener(t,e=>this.pointer(e));
        b.back.onclick=()=>this.exit();
        b.lower.onclick=()=>this.changeRegister(-1);
        b.higher.onclick=()=>this.changeRegister(1);
        b.pedal.onclick=()=>{this.latched=!this.latched;this.sustain();};
        b.force.onclick=()=>{this.level=(this.level+1)%3;this.controls();};
        b.sound.onclick=()=>{this.releaseAll();this.ui.toggleSound();this.controls();};
    }
}

const markup=`
<style>
body.atPiano #hud{display:none!important}
#pianoPlay{position:fixed;inset:0;width:100%;height:100%;max-width:none;max-height:none;background:none;color:#f6f5e9;border:0;margin:0;padding:0;outline:none;overflow:hidden;touch-action:none;--edge:clamp(12px,min(2.7vw,3.7vh),40px)}
#pianoPlay::backdrop{background:none}
#pianoPlay [data-pn=surface]{position:absolute;inset:0;touch-action:none;background:linear-gradient(#04100f85,transparent 23%,transparent 72%,#04100f99)}
#pianoPlay kbd{position:absolute;padding:0;border:none;font:600 var(--key-size)/1.7 -apple-system,BlinkMacSystemFont,Arial,sans-serif;transform:translate(-50%,-50%);text-align:center;pointer-events:none}
#pianoPlay kbd.ivory{color:#192e29b8}
#pianoPlay kbd.ebony{font-size:calc(var(--key-size)*.87);color:#fffefaed;text-shadow:0 1px 2px #000}
#pianoPlay.finger kbd.ebony{font-size:clamp(9px,calc(var(--key-size)*.61),13px);letter-spacing:-.02em}
#pianoPlay kbd.pressed{background:#eabc79;color:#153934;text-shadow:none;min-width:1.65em;border-radius:16px;box-shadow:0 0 0 2px #183e37b5}
#pianoPlay .top,#pianoPlay .bottom{position:absolute;display:flex;align-items:center;justify-content:space-between;pointer-events:none;left:max(var(--edge),env(safe-area-inset-left));right:max(var(--edge),env(safe-area-inset-right));gap:12px}
#pianoPlay .top{top:max(var(--edge),env(safe-area-inset-top))}
#pianoPlay .bottom{bottom:max(var(--edge),env(safe-area-inset-bottom));justify-content:center}
#pianoPlay .capsule{display:flex;align-items:center;gap:4px;pointer-events:auto;background:#112824e8;border:1px solid #ffffff3d;box-shadow:0 3px 16px #0002;border-radius:32px;padding:4px;font-size:14px}
#pianoPlay button{min-height:40px;min-width:40px;gap:8px;padding:0 15px;border-radius:32px;white-space:nowrap;touch-action:manipulation}
#pianoPlay button:hover{background:#ffffff17}
#pianoPlay button:disabled{opacity:.35;cursor:default}
#pianoPlay button[aria-pressed=true]:not([data-pn=sound]),#pianoPlay [data-pn=sound][aria-pressed=false]{background:#edc48d;color:#1b342f}
#pianoPlay .arrow{font:24px/1 sans-serif;padding:0 10px}
#pianoPlay small{font:500 11px/1.1 -apple-system,sans-serif;color:inherit;opacity:.7;border:1px solid currentColor;padding:3px 5px;border-radius:5px}
#pianoPlay [data-pn=range]{min-width:70px;text-align:center;font-variant-numeric:tabular-nums}
#pianoPlay [data-pn=note]{margin-right:auto;margin-left:6px;letter-spacing:1px;font:500 20px/1.4 var(--serif);text-shadow:0 1px 5px #000a;white-space:nowrap;text-overflow:ellipsis;overflow:hidden;max-width:45%}
#pianoPlay .hint{position:absolute;bottom:calc(max(var(--edge),env(safe-area-inset-bottom)) + 57px);text-align:center;width:100%;font-size:13px;color:#fff;text-shadow:0 1px 6px #000;pointer-events:none}
#pianoPlay.finger small,#pianoPlay.finger .desktop,#pianoPlay:not(.finger) .touchOnly{display:none}
@media(max-width:640px),(max-height:540px){
 #pianoPlay{--edge:11px}
 #pianoPlay .bottom{gap:5px}
 #pianoPlay .capsule{padding:2px;gap:0;font-size:13px}
 #pianoPlay button{min-width:34px;min-height:38px;padding:0 11px;gap:5px}
 #pianoPlay small{display:none}
 #pianoPlay [data-pn=note]{font-size:17px;max-width:32%}
 #pianoPlay [data-pn=range]{min-width:56px}
}
@media(max-width:640px){#pianoPlay [data-pn=note]{position:absolute;left:50%;transform:translateX(-50%);margin:0;letter-spacing:0}}
@media(max-width:365px){#pianoPlay button{padding:0 8px}#pianoPlay [data-pn=note]{font-size:15px;max-width:28%}}
@media(max-height:739px){#pianoPlay .hint{display:none}}
</style>
<div data-pn="surface" aria-label="点按或滑动琴键"></div>
<div class="top">
 <div class="capsule"><button data-pn="back">离开琴台 <small>Esc</small></button></div>
 <span data-pn="note">三角钢琴</span>
 <div class="capsule"><button data-pn="sound"></button></div>
</div>
<div class="hint"><span class="desktop">按琴键上的字母或用鼠标弹奏 · 按住 Shift 加重力度</span><span class="touchOnly">点按或滑过琴键 · 支持多指同时弹奏</span></div>
<div class="bottom">
 <div class="capsule">
  <button class="arrow" data-pn="lower" aria-label="降低音区"><small>Z</small>‹</button>
  <span data-pn="range"></span>
  <button class="arrow" data-pn="higher" aria-label="提高音区">›<small>X</small></button>
 </div>
 <div class="capsule">
  <button data-pn="force" title="切换弹奏力度"></button>
  <button data-pn="pedal" aria-pressed="false" title="点按切换延音踏板，或按住空格键">延音 <small>空格</small></button>
 </div>
</div>`;
