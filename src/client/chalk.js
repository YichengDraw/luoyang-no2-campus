import * as T from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import Rapier from '@dimforge/rapier3d-compat';
import {vertex,frag} from './shaders.js';

const V=T.Vector3, Z=new V(0,0,1), {clamp,lerp}=T.MathUtils;
const pigments=[
    ['白粉笔','#f6f1dd','te-chalk'], ['黄粉笔','#ffe084','#d2b062'],
    ['红粉笔','#f9a599','#c79690'], ['蓝粉笔','#93d6f5','te-map']
];
const FELT=.126, PAD=.062, COVER=.011;
const direction=s=>s===-1?'左板':'右板';

// Work from the same instance transforms as geometry.js, before the source
// arrays are freed. Only screens with a matching physical pair qualify.
function boardIndex(scene,actions){
    const shape=scene.protos?.['te-blackboard'];
    if(!shape)return [];
    const faces=shape.filter(p=>p[1]==='te-board');
    const edge=Math.max(...shape.filter(p=>p[1]==='te-wire').map(p=>Math.abs(p[2])+p[5]/2));
    const tray=Math.max(...shape.filter(p=>p[1]==='te-chalk'&&p[0]==='b').map(p=>p[4]+p[7]/2));
    const displays=actions.filter(a=>a.kind==='screen');
    const rooms=[];
    for(const group of new Set(displays.map(a=>a.area))){
        for(const p of scene.parts[group]||[]){
            if(p[0]!=='i'||p[1]!=='te-blackboard')continue;
            const angle=p[8], right=new V(Math.cos(angle),Math.sin(angle),0);
            const normal=new V(right.y,-right.x,0), origin=new V(p[2],p[3],p[4]);
            // The preparation room enlarges the same board by 1.124 and
            // places an illustrated slide 28 mm ahead of its screen.
            const expected=origin.clone().addScaledVector(normal,.137*p[6]).addScaledVector(Z,1.716*p[7]);
            const display=displays.find(a=>expected.distanceToSquared(a.center)<.04**2);
            if(!display)continue;
            const room={right,normal,display,rotation:new T.Quaternion().setFromEuler(new T.Euler(Math.PI/2,0,angle,'ZXY'))};
            for(const box of faces){
                const side=Math.sign(box[2]), scale=p[5];
                const inner=Math.max(Math.abs(box[2])-box[5]/2,edge)+.008;
                const outer=Math.abs(box[2])+box[5]/2-.008;
                const lower=Math.max(tray,box[4]-box[7]/2)+.006;
                const upper=box[4]+box[7]/2-.008;
                const center=origin.clone().addScaledVector(right,side*(inner+outer)*.5*scale)
                    .addScaledVector(normal,(box[6]*.5-box[3])*scale).addScaledVector(Z,(upper+lower)*.5*scale);
                room[side]={room,side,center,width:(outer-inner)*scale,height:(upper-lower)*scale};
            }
            rooms.push(room);
        }
    }
    return rooms;
}

// The original notes are raised meshes (text, line segments and a circle).
// Put strokes on the exact slate plane and move only their depth test in
// front of those 0–9.5 mm details. Projected x/y and material sampling stay
// in board coordinates, even when looking down the length of the wall.
const sheetVertex=vertex.replace('gl_Position=projectionMatrix*viewMatrix*wp;',`
    gl_Position=projectionMatrix*viewMatrix*wp;
    float separation=max(.05,dot(cameraPosition-wp.xyz,vN)-${COVER});
    gl_Position.z+=projectionMatrix[3][2]*${COVER}/separation;
`);
const sheetFragment='uniform sampler2D chalkSheet;\n'+frag.replace('vec3 base=vColor.rgb;',`
    vec4 ink=texture2D(chalkSheet,vUV);
    if(ink.a<.035)discard;
    vec2 tooth=floor(vUV*vec2(955.,1030.));
    float grit=fract(52.982*fract(dot(tooth,vec2(.06711,.005838))));
    float strength=smoothstep(.015,.83,ink.a)*(.968-.18*grit*grit);
    vec3 base=mix(vColor.rgb,ink.rgb,strength);
`);

function surface(R,geometry,name){
    const data=new Float32Array(geometry.attributes.position.count*2);
    for(let i=0;i<data.length;i+=2)data[i]=R.table.index[name];
    return geometry.setAttribute('attr',new T.BufferAttribute(data,2));
}

function layer(R,page,resolution){
    const {center,width,height,room}=page.panel;
    const sheet=document.createElement('canvas');
    sheet.width=resolution;
    sheet.height=Math.round(resolution*height/width);
    const ctx=sheet.getContext('2d');
    // Draw and replay in metres, independent of viewport and texture size.
    ctx.scale(sheet.width/width,sheet.height/height);
    ctx.lineCap='round';ctx.lineJoin='round';
    const map=new T.CanvasTexture(sheet);
    map.colorSpace=T.SRGBColorSpace;
    map.generateMipmaps=false;map.minFilter=T.LinearFilter;
    const material=new T.ShaderMaterial({
        uniforms:{...R.u,chalkSheet:{value:map}},vertexShader:sheetVertex,fragmentShader:sheetFragment
    });
    const mesh=new T.Mesh(surface(R,new T.PlaneGeometry(width,height),'te-board'),material);
    mesh.name='板书';mesh.position.copy(center);mesh.quaternion.copy(room.rotation);
    R.effects.add(mesh);
    page.ctx=ctx;page.map=map;page.mesh=mesh;
    replay(page);
}

function unload(page){
    if(!page.mesh)return;
    page.mesh.removeFromParent();
    page.mesh.material.dispose();page.mesh.geometry.dispose();page.map.dispose();
    page.ctx.canvas.width=0;
    page.mesh=page.map=page.ctx=null;
}

function inkSegment(ctx,line,i){
    const pts=line.pts;
    const x=pts[i], y=pts[i+1], r=pts[i+2];
    const start=i===0||pts[i-1]===0;
    const a=start?x:pts[i-3], b=start?y:pts[i-2];
    if(!r)return;
    ctx.fillStyle=line.color;
    if(line.rub){
        // The felt face is rectangular. Interpolate over long pointer jumps.
        const n=Math.max(1,Math.ceil(Math.max(Math.abs(a-x),Math.abs(b-y))/.009));
        for(let j=1;j<=n;j++)ctx.fillRect(lerp(a,x,j/n)-FELT/2,lerp(b,y,j/n)-PAD/2,FELT,PAD);
    }else{
        ctx.beginPath();
        if(start){
            ctx.arc(x,y,r,0,Math.PI*2);ctx.fill();
        }else{
            ctx.strokeStyle=line.color;ctx.lineWidth=r+pts[i-1];
            ctx.moveTo(a,b);ctx.lineTo(x,y);ctx.stroke();
        }
    }
}

function replay(page){
    const {ctx,steps,count,panel}=page;
    let i=count-1;
    while(i>=0&&!steps[i].clean)i--;
    ctx.clearRect(0,0,panel.width,panel.height);
    if(i>=0){
        ctx.fillStyle=steps[i].color;
        ctx.fillRect(0,0,panel.width,panel.height);
    }
    while(++i<count){
        const line=steps[i];
        for(let k=0;k<line.pts.length;k+=3)inkSegment(ctx,line,k);
    }
    page.mesh.visible=!!count;
    page.map.needsUpdate=true;
}

function remember(page,line){
    page.steps.length=page.count;
    page.steps.push(line);
    page.count++;
    page.mesh.visible=true;
}

function tools(R){
    const group=new T.Group(),chalk=new T.Group(),eraser=new T.Group();
    const mesh=(parent,g,mat,x,y,z)=>{
        const m=R.shaded(surface(R,g,mat),false,false);
        m.position.set(x,y,z);parent.add(m);
        return m;
    };
    const profile=[[.0037,.0058,.005],[.0059,.0068,.066],[.0067,.0063,.002]];
    let offset=0;
    for(const [lo,hi,h] of profile){
        mesh(chalk,new T.CylinderGeometry(hi,lo,h,10),pigments[0][2],0,offset+h/2,0);
        offset+=h;
    }
    chalk.quaternion.setFromUnitVectors(new V(0,1,0),new V(.76,-.49,.65).normalize());
    const box=(w,h,d,r)=>new RoundedBoxGeometry(w,h,d,1,r);
    mesh(eraser,box(FELT,PAD,.015,.004),'te-gasket',0,0,.008);
    mesh(eraser,box(FELT+.003,PAD+.002,.019,.004),'te-oak',0,0,.024);
    mesh(eraser,box(FELT-.018,PAD-.013,.003,.001),'te-cork',0,0,.034);
    for(let j=-1;j<=1;j++)mesh(eraser,box(.072,.0021,.002,.0006),'te-oak',0,.008*j,.036);
    group.name='粉笔与板擦';group.add(chalk,eraser);group.visible=false;
    R.effects.add(group);
    return {group,chalk,eraser};
}

// A moving contact makes a short filtered friction sound. Use the existing
// ambience bus (including its room response, mute switch and device state).
function scrape(audio,rub){
    const ctx=audio?.ctx;
    if(!audio?.enabled||ctx?.state!=='running'||!audio.bus)return;
    const source=ctx.createBufferSource(),band=ctx.createBiquadFilter(),gain=ctx.createGain();
    const buf=ctx.createBuffer(1,Math.round(ctx.sampleRate*.225),ctx.sampleRate),data=buf.getChannelData(0);
    for(let i=0;i<data.length;i++)data[i]=Math.random()*2-1;
    source.buffer=buf;source.loop=true;band.type='bandpass';band.Q.value=rub?.72:2.7;
    gain.gain.value=0;
    source.connect(band).connect(gain).connect(audio.bus);
    source.start();
    let last=-1;
    return {
        move(speed){
            const t=ctx.currentTime;
            if(t-last<.015)return;
            last=t;
            band.frequency.setTargetAtTime((rub?590:2460)*(1+.36*speed+.09*Math.random()),t,.015);
            gain.gain.cancelScheduledValues(t);
            gain.gain.setTargetAtTime(.017+.054*speed,t,.006);
            gain.gain.setTargetAtTime(0,t+.021,.018);
        },
        stop(){
            const t=ctx.currentTime;
            gain.gain.cancelScheduledValues(t);gain.gain.setTargetAtTime(0,t,.008);
            source.stop(t+.052);
        }
    };
}

const path=d=>'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+d+'"/></svg>';
const symbol=name=>'<svg aria-hidden="true"><use href="#ic-'+name+'"/></svg>';
const button=(key,label,html,tip=label)=>'<button type="button" data-chalk="'+key+'" title="'+tip+'" aria-label="'+label+'">'+html+'</button>';

function controls(){
    const bar=document.createElement('section');
    bar.className='chalk-workspace';bar.setAttribute('role','dialog');bar.setAttribute('aria-modal','true');
    bar.setAttribute('aria-label','黑板书写');
    bar.innerHTML=`
    <div class="chalk-head">
        <div class="chalk-chip chalk-sides" role="group" aria-label="选择黑板">
            ${button('left','左板','左板','左板 · ←')}${button('right','右板','右板','右板 · →')}
        </div>
        <div class="chalk-chip chalk-actions">
            ${button('photo','拍下黑板',symbol('camera'),'拍下黑板 · K')}
            ${button('finish','完成书写',symbol('done')+'完成','完成书写 · E')}
        </div>
    </div>
    <div class="chalk-stage" aria-label="按住拖动，在黑板上书写"></div>
    <div class="chalk-chip chalk-tray" role="group" aria-label="书写工具">
        <div class="chalk-colors">
        ${pigments.map(([label,c],i)=>button(String(i),label,'<span style="--pigment:'+c+'"></span>',label+' · '+(i+1))).join('')}
        </div>
        ${button('rub','板擦',path('m3.7 13.7 10.1-10a2 2 0 0 1 2.8 0l4 4a2 2 0 0 1 0 2.8L11.1 20H7l-3.3-3.4a2 2 0 0 1 0-2.9ZM8.5 9l6.7 6.8M10 20h11')+'<span>板擦</span>','板擦 · B')}
        <i></i>
        ${button('undo','撤销',path('m8.5 5-5 5 5 5M4 10h9.5a6 6 0 1 1 0 11'),'撤销 · Ctrl + Z')}
        ${button('redo','重做',path('m15.5 5 5 5-5 5M20 10h-9.5a6 6 0 1 0 0 11'),'重做 · Ctrl + Shift + Z')}
        <i></i>${button('clean','擦净当前黑板','清板')}
    </div>
    <div class="chalk-hint" role="status"></div>`;
    document.getElementById('world').append(bar);
    return bar;
}

export class Chalk{
    constructor(renderer,sim,{photograph,coarse=false}={}){
        this.R=renderer;this.sim=sim;this.photo=photograph;this.coarse=coarse;
        this.canvas=renderer.r.domElement;
        this.rooms=boardIndex(sim.scene,sim.actions);
        this.surfaceColor=sim.scene.mats['te-board'][0];
        this.active=this.ready=false;this.brush=0;
        this.pages=new Map();this.cachedAt=new V(1e6,1e6,1e6);
        this.delta=new V();
    }
    aim(){
        const s=this.sim;
        if(this.active||s.flying||s.riding||s.seated||s.holding||s.inspecting||s.charging||!s.ground)return;
        const eye=s.eye,dir=s.forward;
        for(const room of this.rooms){
            if(s.selection&&s.selection!==room.display)continue;
            if(eye.distanceToSquared(room.display.center)>24)continue;
            const denom=dir.dot(room.normal);
            if(denom>-.31)continue;
            const left=room[-1],d=this.delta.copy(left.center).sub(eye).dot(room.normal)/denom;
            if(d<.105||d>2.55)continue;
            const z=eye.z+dir.z*d-left.center.z;
            if(Math.abs(z)>.5*left.height)continue;
            for(const side of [-1,1]){
                const face=room[side];
                const h=this.delta.copy(eye).addScaledVector(dir,d).sub(face.center).dot(room.right);
                if(Math.abs(h)>face.width*.5)continue;
                if(s.world.castRay(new Rapier.Ray(eye,dir),d-.048,true,undefined,0x0002ffff,s.col,s.body))return;
                return face;
            }
        }
    }
    prompt(){
        const panel=this.aim();
        return panel?'在'+direction(panel.side)+'写字':'';
    }
    build(){
        this.el=controls();
        this.stage=this.el.querySelector('.chalk-stage');
        this.hint=this.el.querySelector('.chalk-hint');
        this.buttons=Object.fromEntries([...this.el.querySelectorAll('button')].map(b=>[b.dataset.chalk,b]));
        this.cursor=tools(this.R);
        this.ray=new T.Raycaster();
        this.stage.oncontextmenu=e=>e.preventDefault();
        this.stage.onpointerdown=e=>this.start(e);
        this.stage.onpointermove=e=>this.move(e);
        this.stage.onpointerleave=()=>{this.cursor.group.visible=false;};
        this.stage.onpointerup=e=>{if(e.pointerId===this.pointer){this.mark(e);this.finish();}};
        this.stage.onpointercancel=this.stage.onlostpointercapture=e=>{if(e.pointerId===this.pointer)this.finish();};
        // A fast swipe can suppress the next synthesized click in Chromium.
        // Complete a touch/pen tap directly and ignore its compatibility click.
        this.el.onpointerdown=e=>{
            if(e.pointerType==='mouse'||e.button!==0)return;
            const button=e.target.closest('button');
            if(!button||button.disabled)return;
            e.preventDefault();
            this.tap={button,id:e.pointerId};
            button.setPointerCapture(e.pointerId);
        };
        this.el.onpointercancel=e=>{if(e.pointerId===this.tap?.id)this.tap=null;};
        this.el.onpointerup=e=>{
            if(e.pointerId!==this.tap?.id)return;
            e.preventDefault();
            const {button}=this.tap,r=button.getBoundingClientRect();
            this.tap=null;
            this.suppressClick=performance.now()+650;
            if(button.disabled||e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)return;
            if(button.dataset.chalk==='finish'){
                // The browser can hit-test a synthesized click *after* the
                // dialog is gone. Consume just that tap, never the next press.
                const {pointerId,clientX,clientY}=e;
                const guard=new AbortController(),options={capture:true,signal:guard.signal};
                const cancel=()=>guard.abort();
                window.addEventListener('click',click=>{
                    if(click.detail&&(click.pointerId===pointerId||Math.hypot(click.clientX-clientX,click.clientY-clientY)<10)){
                        click.preventDefault();click.stopImmediatePropagation();cancel();
                    }
                },options);
                window.addEventListener('pointerdown',cancel,options);
                setTimeout(cancel,650);
            }
            this.invoke(button.dataset.chalk);
        };
        this.el.onclick=e=>{
            if(e.detail&&performance.now()<this.suppressClick)return;
            const button=e.target.closest('button');
            if(button&&!button.disabled)this.invoke(button.dataset.chalk);
        };
    }
    enter(){
        if(this.active)return true;
        const face=this.aim();
        if(!face)return false;
        if(!this.el)this.build();
        this.active=true;this.spawn=this.sim.spawn;
        this.restoreLock=document.pointerLockElement===this.canvas;
        if(this.restoreLock)document.exitPointerLock();
        this.sim.quietInput();this.sim.velocity.setScalar(0);
        this.el.hidden=false;
        document.documentElement.classList.add('chalk-active');
        this.events=new AbortController();
        const opts={capture:true,signal:this.events.signal};
        window.addEventListener('keydown',e=>this.key(e),opts);
        window.addEventListener('resize',()=>{this.finish();this.layout();},opts);
        window.addEventListener('blur',()=>this.finish(),opts);
        this.select(face);
        this.buttons.finish.focus({preventScroll:true});
        this.say('按住拖动，在黑板上书写',2600);
        return true;
    }
    exit(restore=true){
        if(!this.active)return;
        this.finish();this.events.abort();this.tap=null;
        this.active=this.ready=false;
        this.el.hidden=true;document.documentElement.classList.remove('chalk-active');
        this.sim.quietInput();
        this.sim.cameraFov=this.sim.nativeFov;
        this.R.setFov(this.sim.nativeFov);this.sim.updateCamera(0,true);
        this.R.camera.updateMatrixWorld(true);
        this.panel=this.page=null;
        this.trim(true);
        if(restore){
            this.canvas.focus({preventScroll:true});
            if(this.restoreLock&&this.canvas.requestPointerLock){
                try{this.canvas.requestPointerLock()?.catch(()=>{});}catch{}
            }
        }
    }
    say(message,ms=1250){
        this.hint.textContent=message;this.hint.classList.toggle('on',!!message);
        this.until=performance.now()+ms;
    }
    select(panel){
        this.finish();
        this.panel=panel;
        const C=this.R.camera;
        this.from={pos:C.position.clone(),q:C.quaternion.clone(),fov:this.R.fov};
        this.age=0;this.ready=false;
        this.duration=matchMedia('(prefers-reduced-motion: reduce)').matches?0:.32;
        this.page=this.pages.get(panel);
        this.layout();this.trim(true);this.sync();
    }
    layout(){
        const {center,width,height,room}=this.panel;
        const stage=this.stage.getBoundingClientRect(),bounds=this.canvas.getBoundingClientRect();
        const d=1.24;
        const scale=Math.max(width/(stage.width-14),height/(stage.height-14))*1.035;
        // Match the clear rectangle between the controls, including landscape
        // phones with asymmetric safe areas. renderer.setFov accepts horizontal FOV.
        const dx=(bounds.left+bounds.right-stage.left-stage.right)*.5;
        const dy=(stage.top+stage.bottom-bounds.top-bounds.bottom)*.5;
        this.goal=center.clone().addScaledVector(room.normal,d).addScaledVector(room.right,dx*scale).addScaledVector(Z,dy*scale);
        this.fov=2*Math.atan(scale*Math.max(bounds.width,1.21*bounds.height)/(2*d))*180/Math.PI;
        this.bounds=bounds;
    }
    update(dt){
        if(!this.active){
            if(this.pages.size)this.trim();
            return;
        }
        if(this.spawn!==this.sim.spawn){this.exit(false);return;}
        if(this.hint.textContent&&performance.now()>=this.until)this.say('');
        const C=this.R.camera;
        this.age+=dt;
        const u=this.duration?Math.min(1,this.age/this.duration):1;
        const t=u*u*(3-2*u);
        this.ready=u>=1;
        C.position.lerpVectors(this.from.pos,this.goal,t);
        C.quaternion.slerpQuaternions(this.from.q,this.panel.room.rotation,t);
        const fov=lerp(this.from.fov,this.fov,t);
        if(fov!==this.R.fov)this.R.setFov(fov);
        C.updateMatrixWorld(true);
        if(this.dirty)this.flush();
    }
    trim(force=false){
        // Keep vector strokes for the session. Release the CPU/GPU rasters
        // of distant rooms, replaying only the nearest edited boards on return.
        const eye=this.sim.eye;
        if(!force&&eye.distanceToSquared(this.cachedAt)<.7)return;
        this.cachedAt.copy(eye);
        const candidates=[];
        for(const p of this.pages.values()){
            const q=p.panel;
            if(p===this.page)candidates.push([0,p]);
            else if(p.count&&Math.abs(q.center.z-eye.z)<2.75&&q.center.distanceToSquared(eye)<196)
                candidates.push([q.center.distanceToSquared(eye)+1,p]);
        }
        const visible=new Set(candidates.sort((a,b)=>a[0]-b[0]).slice(0,this.coarse?2:4).map(p=>p[1]));
        for(const p of this.pages.values())if(p.mesh&&!visible.has(p))unload(p);
        for(const p of visible)if(!p.mesh)layer(this.R,p,this.coarse?640:896);
    }
    acquire(){
        if(!this.page){
            this.page={panel:this.panel,steps:[],count:0};
            this.pages.set(this.panel,this.page);this.trim(true);
        }
        return this.page;
    }
    flush(){
        if(this.dirty&&this.page?.map)this.page.map.needsUpdate=true;
        this.dirty=false;
    }

    sync(){
        const b=this.buttons;
        const pressed=(key,state)=>b[key].setAttribute('aria-pressed',String(state));
        pressed('left',this.panel.side<0);pressed('right',this.panel.side>0);
        pigments.forEach((p,i)=>pressed(i,this.brush===i));
        pressed('rub',this.brush===-1);
        b.undo.disabled=!this.page?.count;
        b.redo.disabled=!this.page||this.page.count>=this.page.steps.length;
        const {group,chalk,eraser}=this.cursor;
        group.quaternion.copy(this.panel.room.rotation);
        chalk.visible=this.brush>=0;eraser.visible=!chalk.visible;
        if(chalk.visible){
            const index=this.R.table.index[pigments[this.brush][2]];
            for(const m of chalk.children){
                const attr=m.geometry.attributes.attr;
                if(attr.getX(0)===index)continue;
                for(let i=0;i<attr.count;i++)attr.setX(i,index);
                attr.needsUpdate=true;
            }
        }
    }
    key(e){
        if(!this.active||e.altKey)return;
        const nav=e.ctrlKey||e.metaKey;
        if(nav&&!['KeyZ','KeyY'].includes(e.code))return;
        e.stopImmediatePropagation();
        if((e.code==='Space'||e.code==='Enter')&&this.el.contains(e.target))return;
        e.preventDefault();
        if(e.code==='Tab'){
            const items=[...this.el.querySelectorAll('button:enabled')];
            const i=items.indexOf(document.activeElement);
            items[(i+(e.shiftKey?-1:1)+items.length)%items.length].focus({preventScroll:true});
            return;
        }
        if(e.repeat)return;
        const action=({KeyE:'finish',Escape:'finish',KeyK:'photo',KeyB:'rub',
            KeyZ:e.shiftKey?'redo':'undo',KeyY:'redo',ArrowLeft:'left',ArrowRight:'right',
            Digit1:'0',Digit2:'1',Digit3:'2',Digit4:'3'})[e.code];
        if(action&&!this.buttons[action].disabled)this.invoke(action);
    }
    invoke(key){
        this.finish();
        if(key==='finish'){this.exit();return;}
        if(key==='photo'){
            this.photo?.();this.say('已拍下黑板');
            return;
        }
        if(key==='left'||key==='right'){
            const side=key==='left'?-1:1;
            if(side!==this.panel.side)this.select(this.panel.room[side]);
            this.say('');return;
        }
        if(key==='undo'||key==='redo'||key==='clean'){
            const p=this.acquire();
            if(key==='clean'){
                if(p.count&&p.steps[p.count-1].clean)return;
                remember(p,{clean:true,color:this.surfaceColor});
                this.say('已擦净'+direction(this.panel.side)+'，可撤销');
            }else{
                p.count=clamp(p.count+(key==='undo'?-1:1),0,p.steps.length);
                this.say('');
            }
            replay(p);
        }else{
            this.brush=key==='rub'?-1:Number(key);
            this.say(this.brush===-1?'板擦':pigments[this.brush][0],740);
        }
        this.sync();
    }
    point(e){
        const {bounds,panel}=this;
        if(!this.ready||!this.active)return;
        this.ray.setFromCamera({x:2*(e.clientX-bounds.left)/bounds.width-1,y:1-2*(e.clientY-bounds.top)/bounds.height},this.R.camera);
        const {origin,direction}=this.ray.ray;
        const {normal,right}=panel.room;
        const d=this.delta.copy(panel.center).sub(origin).dot(normal)/direction.dot(normal);
        if(d<=0)return;
        this.delta.copy(origin).addScaledVector(direction,d).sub(panel.center);
        const x=this.delta.dot(right)+panel.width*.5,y=panel.height*.5-this.delta.z;
        const inside=x>=0&&y>=0&&x<=panel.width&&y<=panel.height;
        const group=this.cursor.group;
        group.visible=inside;
        if(inside){
            // Follow the same view ray as the writing point and keep the tool
            // above raised legacy lettering while it is being rubbed out.
            group.position.copy(origin).addScaledVector(direction,d+(COVER+.001)/direction.dot(normal));
        }
        return {x,y,inside};
    }
    start(e){
        if(!this.ready||this.pointer!=null||e.button!==0||!this.point(e)?.inside)return;
        e.preventDefault();
        this.stage.setPointerCapture(e.pointerId);
        this.pointer=e.pointerId;this.say('');
        const rub=this.brush===-1;
        this.line={rub,color:rub?this.surfaceColor:pigments[this.brush][1],pts:[]};
        remember(this.acquire(),this.line);
        this.sound=scrape(this.sim.audio,rub);
        this.lastTime=e.timeStamp;
        this.mark(e);this.sync();
    }
    move(e){
        if(this.pointer==null){
            if(e.pointerType!=='touch')this.point(e);
            return;
        }
        if(e.pointerId!==this.pointer)return;
        const samples=e.getCoalescedEvents?.();
        if(samples?.length)for(const s of samples)this.mark(s);
        else this.mark(e);
    }
    mark(e){
        const hit=this.point(e);
        if(!hit)return;
        const {panel,line}=this,pts=line.pts,n=pts.length;
        const x=clamp(hit.x,0,panel.width),y=clamp(hit.y,0,panel.height);
        const first=!n||!pts[n-1];
        if(first&&!hit.inside)return;
        const distance=first?0:Math.hypot(x-pts[n-3],y-pts[n-2]);
        if(!first&&distance<.0006&&hit.inside)return;
        const pressure=e.pointerType==='pen'&&e.pressure?e.pressure:.55;
        const radius=.0021+.0043*pressure;
        pts.push(x,y,radius);
        inkSegment(this.page.ctx,line,n);
        if(!hit.inside)pts.push(0,0,0); // pen lifted beyond the edge
        this.dirty=true;
        const speed=first?.33:clamp(1000*distance/Math.max(5,e.timeStamp-this.lastTime),.04,1);
        this.sound?.move(speed);
        this.lastTime=e.timeStamp;
    }
    finish(){
        this.cursor.group.visible=false;
        if(this.pointer==null)return;
        const id=this.pointer;
        this.pointer=null;
        if(this.stage.hasPointerCapture(id))this.stage.releasePointerCapture(id);
        this.flush();
        this.sound?.stop();
        this.sound=this.line=null;
    }
    dispose(){
        this.exit(false);
        for(const p of this.pages.values())unload(p);
        this.pages.clear();
        if(this.cursor){
            this.cursor.group.removeFromParent();
            this.cursor.group.traverse(m=>m.geometry?.dispose());
        }
        this.el?.remove();
    }
}

