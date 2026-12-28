// The blue 190 x 260 mm book in teaching.py. Its normal pickup, grip, collision
// shape, rotation, release and sleep are managed by Simulation throughout.
import * as T from 'three';
const {abs,max,min,cos,sin,PI,hypot}=Math;
const {lerp,clamp,damp}=T.MathUtils;
const smooth=x=>{x=clamp(x,0,1);return x*x*(3-2*x);};
const hinge=.0935,deck=.01220,width=.1835,height=.2515,nx=44,ny=9;
const headings=['车速表读数没变','同一片扇叶上的两点','谁在拉着小球转弯'];
const marks=['自行车过弯','转动的吊扇','桌面上的小球'];
const sans='"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif';
const serif='"Songti SC","STSong","Noto Serif CJK SC","Noto Sans CJK SC",serif';
const math='"Cambria Math","Times New Roman","Noto Serif",serif';
const ink='#243439',jade='#155a57',blue='#254f67',rust='#a04631',pale='#e3ebe1';
const W=900,H=1234;

// Original text and diagrams. No downloaded pages or additional art assets.
function printPage(page,figure,scale){
    const canvas=document.createElement('canvas');
    canvas.width=Math.round(W*scale);canvas.height=Math.round(H*scale);
    const c=canvas.getContext('2d',{alpha:false});
    c.scale(canvas.width/W,canvas.height/H);
    function fill(x,y,w,h,color){c.fillStyle=color;c.fillRect(x,y,w,h);}
    function line(x,y,u,v,color=jade,weight=4){
        c.strokeStyle=color;c.lineWidth=weight;c.beginPath();c.moveTo(x,y);c.lineTo(u,v);c.stroke();
    }
    function text(value,x,y,size=37,color=ink,weight=400,font=sans,align='left',limit=748){
        c.textAlign=align;c.textBaseline='alphabetic';c.fillStyle=color;
        c.font=weight+' '+size+'px '+font;c.fillText(value,x,y,limit);
    }
    function middle(value,y,size=41,color=blue,font=math){text(value,450,y,size,color,600,font,'center');}
    function paragraph(lines,y,step=59){
        lines.forEach((v,i)=>text(v,87,y+step*i,37,ink,400,serif));
    }
    function circle(x,y,r,col,weight=0){
        c.beginPath();c.arc(x,y,r,0,PI*2);
        if(weight){c.strokeStyle=col;c.lineWidth=weight;c.stroke();}
        else{c.fillStyle=col;c.fill();}
    }
    function arrow(x,y,u,v,col=rust,t=5){
        line(x,y,u,v,col,t);
        c.save();c.translate(u,v);c.rotate(Math.atan2(v-y,u-x));
        c.beginPath();c.moveTo(2,0);c.lineTo(-24,-10);c.lineTo(-20,0);c.lineTo(-24,10);
        c.closePath();c.fillStyle=col;c.fill();c.restore();
    }
    const number=String(page+1).padStart(2,'0');
    fill(0,0,W,H,'#f7f4e8');
    text(figure?'物理   /   运动与相互作用':'圆周运动   /   课堂练习',82,78,27,jade,500);
    text(figure?'插图  '+number:'例题  '+number,812,78,27,jade,500,sans,'right');
    line(78,107,820,107,jade,3);
    line(78,1123,820,1123,'#57908b',2);
    text('校园情境练习   ·   原创示例',82,1177,25,jade);
    text(number,813,1180,33,jade,600,math,'right');
    if(figure){
        text(marks[page],84,198,55,jade,700,serif);
        fill(78,251,742,624,page===1?'#e6ebe3':'#e4eae4');
        if(page===0){
            // Clockwise at A and B. Both tangent arrows have the same length.
            const ox=435,oy=587,r=218;
            circle(ox,oy,r,'#adc3ba',88);
            c.setLineDash([19,18]);circle(ox,oy,r,'#fbf8e9',5);c.setLineDash([]);
            line(ox,oy,ox,oy-r,blue);line(ox,oy,ox+r,oy,blue);
            circle(ox,oy,7,blue);
            for(const [x,y] of [[ox,oy-r],[ox+r,oy]]){
                circle(x,y,17,'#f7f4e8');circle(x,y,12,blue);
            }
            arrow(ox+12,oy-r,ox+171,oy-r);arrow(ox+r,oy+12,ox+r,oy+171);
            text('A',416,321,38,blue,600,math);
            text('B',707,600,38,blue,600,math);
            text('O',395,629,36,blue,400,math);
            text('r',460,496,38,blue,400,math);
            text('v',559,337,40,rust,600,math);text('v',682,734,40,rust,600,math);
            line(435,559,463,559,blue,3);line(463,559,463,586,blue,3);
        }else if(page===1){
            const ox=434,oy=561;
            c.save();c.translate(ox,oy);
            for(const r of [74,222]){
                c.setLineDash([10,10]);circle(0,0,r,'#80a7a1',3);c.setLineDash([]);
            }
            for(let i=0;i<3;i++){
                c.save();c.rotate(i*2*PI/3);
                c.beginPath();c.moveTo(0,-16);c.lineTo(79,-28);c.lineTo(233,-39);
                c.quadraticCurveTo(260,-37,263,-21);c.lineTo(263,21);
                c.quadraticCurveTo(257,39,237,39);c.lineTo(63,27);c.lineTo(0,14);
                c.closePath();c.fillStyle='#aac7bb';c.fill();c.lineWidth=4;c.strokeStyle=jade;c.stroke();
                c.restore();
            }
            circle(0,0,44,'#f9f5e6');circle(0,0,44,jade,6);circle(0,0,27,'#d6e1d6');
            line(0,0,222,0,blue,3);
            for(const [x,label] of [[74,'A'],[222,'B']]){
                circle(x,0,11,blue);arrow(x,-11,x,-11-x*.9);text(label,x-10,78,38,blue,600,math);
            }
            c.restore();
            text('0.15 m',455,480,26,blue,500,math,'right');
            text('0.45 m',622,377,28,blue,500,math,'right');
        }else{
            const ox=348,oy=576;
            c.setLineDash([14,14]);circle(ox,oy,185,'#84a7a2',4);c.setLineDash([]);
            const end=533;
            line(ox,oy,end,oy,ink,5);circle(ox,oy,10,jade);
            circle(end+4,oy+8,30,'#b0c0b9');circle(end,oy,30,blue);circle(end-9,oy-10,7,'#e2eced');
            arrow(end,oy-28,end,oy-211,blue,6);arrow(end-27,oy,ox+29,oy,rust,6);
            text('O',305,595,38,blue,500,math);
            text('绳的拉力',356,530,31,rust,600);
            text('速度',559,409,32,blue,600);
            text('俯视图',692,826,26,jade,500,sans,'right');
            line(ox,oy+65,ox,oy+95,blue,3);line(end,oy+65,end,oy+95,blue,3);
            line(ox,oy+80,end,oy+80,blue,3);text('r',433,703,38,blue,500,math);
        }
        text(['同样长的箭头，方向不同','同转一圈，外端路程更长','速度沿切线，拉力指向圆心'][page],84,949,39,blue,600,serif);
        paragraph([
            ['从 A 点骑到 B 点时，车头转了直角。','在两点画出的速度箭头也相互垂直。'],
            ['A、B 都在这片扇叶上。转过同一角度，','B 点经过的弧长是 A 点的三倍。'],
            ['桌面光滑，小球沿圆周运动。重力和','桌面的支持力大小相等、方向相反。']
        ][page],1019,55);
    }else{
        text(headings[page],84,204,57,jade,700,serif);
        const ask=['速度也一样吗？','哪一点的线速度更大？','绳上有多大的拉力？'][page];
        text(ask,85,289,41,blue,600,serif);
        paragraph([
            ['骑车过弯，速率 v 保持在 4.0 m/s。把','弯道看成半径 r 为 8.0 m 的圆的一段。','转一圈的时间叫周期 T。每秒转过的角','度叫角速度 ω，用弧度每秒表示。'],
            ['假设教室的吊扇每秒转两圈。扇叶上有','两个点，A 点离转轴 0.15 m，B 点离转','轴 0.45 m。两点每转一圈都用 0.50 s，','所以它们的角速度相同。'],
            ['细绳牵着质量 m 为 0.20 kg 的小球，在','光滑的水平桌面上绕固定点匀速转动。','速率 v 为 1.0 m/s，半径 r 为 0.50 m。','先求向心加速度 a，再求绳的拉力 F。']
        ][page],367);
        fill(82,614,736,202,pale);fill(82,614,7,202,jade);
        const formulas=[
            ['T = 2πr / v ≈ 12.6 s','ω = v / r = 0.50 rad/s'],
            ['ω = 2π / T = 4π rad/s','v = ωr'],
            ['a = v² / r = 2.0 m/s²','F = ma = 0.40 N']
        ];
        formulas[page].forEach((s,i)=>middle(s,692+78*i,47));
        paragraph([
            ['车速表显示的是速率。速度还有方向，','方向沿着圆的切线，骑行时一直在变。'],
            ['代入半径，A 点的速率约为 1.9 m/s，','B 点约为 5.7 m/s。半径越大，速率越大。'],
            ['水平方向上只有绳的拉力。它提供小球','做圆周运动所需的向心力。']
        ][page],887,59);
        text('再想一步',86,1026,34,rust,600);
        text(['骑到圆的另一端，速度方向怎样改变？','扇叶转速减半，B 点的速率怎样变化？',
            '若速率增至两倍，拉力要增至几倍？'][page],86,1085,35,ink,500,serif);
    }
    const map=new T.CanvasTexture(canvas);
    map.colorSpace=T.NoColorSpace;map.anisotropy=3;
    map.minFilter=T.LinearMipmapLinearFilter;
    return map;
}

// Keep every inked triangle of the original front cover, back and binding.
// Only triangle indices are partitioned. UVs and campus materials are shared.
function binding(actor){
    const root=new T.Group(),spine=new T.Group(),cover=new T.Group();
    root.name='手边的课本';root.add(spine);spine.add(cover);
    spine.position.set(-hinge,0,deck);
    for(const mesh of actor.obj.children){
        const g=mesh.geometry,p=g.attributes.position,idx=g.index.array;
        const body=[],front=[];
        for(let k=0;k<idx.length;k+=3){
            const a=idx[k],b=idx[k+1],d=idx[k+2],x=p.getZ(a),y=p.getZ(b),z=p.getZ(d);
            // The sole plate reaching 14.0 mm is the front cover. The 13.9 mm
            // blue spine cap, 12.3 mm paper block and all their edges stay put.
            (min(x,y,z)>.01215&&max(x,y,z)>.01395?front:body).push(a,b,d);
        }
        for(const list of [front,body])if(list.length){
            const sub=new T.BufferGeometry();
            for(const [k,attr] of Object.entries(g.attributes))sub.setAttribute(k,attr);
            sub.setIndex(list);
            const part=new T.Mesh(sub,mesh.userData.face);
            part.frustumCulled=false;
            if(list===front){part.position.set(hinge,0,-deck);cover.add(part);}
            else root.add(part);
        }
    }
    return {root,spine,cover};
}

const pageVert=`
varying vec2 tex;
varying vec3 paperN;
void main(){
    tex=uv;
    paperN=normalMatrix*normal;
    gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
}`;
const pageFrag=`
varying vec2 tex;
varying vec3 paperN;
uniform sampler2D recto,verso;
uniform vec2 shade;
uniform float light,turn;
void main(){
    vec2 reverseUV=vec2(1.-tex.x,tex.y);
    // Ink on the back of a turning sheet must read left-to-right after
    // the sheet has turned through 180 degrees about its vertical spine.
    vec3 c=gl_FrontFacing?texture2D(recto,tex).rgb:texture2D(verso,reverseUV).rgb;
    vec3 n=normalize(paperN)*(gl_FrontFacing?1.:-1.);
    float gutter=1.-.254*exp(-tex.x*19.)-.054*exp(-tex.x*6.);
    float d=(tex.x-shade.x+.035*(tex.y-.5))/(.042+.14*shade.y);
    float penumbra=1.-.34*shade.y*exp(-d*d);
    float lambert=.81+.19*max(0.,dot(n,normalize(vec3(-.36,.38,1.))));
    float edge=1.-smoothstep(.0,max(.0027,fwidth(tex.x)),1.-tex.x);
    float wrinkle=.013*sin(tex.y*37.+tex.x*17.)*turn;
    float sheen=pow(max(dot(n,normalize(vec3(.44,.29,1.))),.0),12.);
    c=c*light*gutter*penumbra*(lambert+wrinkle-.08*edge)+.025*sheen;
    gl_FragColor=vec4(c,1.);
}`;

function leaf(recto,verso,innerCover=false){
    const u={recto:{value:recto},verso:{value:verso},light:{value:1},
        shade:{value:new T.Vector2()},turn:{value:0}};
    const g=new T.PlaneGeometry(width,height,innerCover?1:nx,innerCover?1:ny);
    if(innerCover)g.translate(width/2+.0018,0,-.00023);
    const m=new T.ShaderMaterial({uniforms:u,side:T.DoubleSide,vertexShader:pageVert,fragmentShader:pageFrag,toneMapped:false});
    const sheet=new T.Mesh(g,m);
    sheet.frustumCulled=false;
    return sheet;
}

// Integrate a varying tangent over the width of each row. The individual
// strips keep their length as the fore-edge rises and the lower corner curls.
function bend(sheet,index,t){
    if(sheet.userData.t===t)return;
    sheet.userData.t=t;
    const g=sheet.geometry,{position,normal,uv}=g.attributes;
    const wave=sin(PI*t),base=.00052+.00032*lerp(2-index,index,t);
    for(let row=0,k=0;row<=ny;row++){
        const v=uv.getY(k);let x=.0014*cos(PI*t),z=base;
        for(let col=0;col<=nx;col++,k++){
            const u=col/nx;
            const rest=.031*Math.exp(-19*u)+.009*sin(PI*u);
            const theta=t*(PI-.018)+rest*(1-2*t)+wave*(.73*(u-.33)+.19*(v-.5)+.21*u*u*u*(1-v));
            const ca=cos(theta),sa=sin(theta);
            position.setXYZ(k,x,(v-.5)*height,z);
            normal.setXYZ(k,-sa,0,ca);
            x+=width/nx*ca;z+=width/nx*sa;
        }
    }
    position.needsUpdate=normal.needsUpdate=true;
    sheet.material.uniforms.turn.value=wave;
}

function mount(model,grade){
    const scale=grade<1?.82:1;
    const diagrams=[],text=[];
    for(let i=0;i<3;i++){
        diagrams.push(printPage(i,true,scale));text.push(printPage(i,false,scale));
    }
    const sheets=[leaf(text[0],diagrams[1]),leaf(text[1],diagrams[2]),leaf(text[2],text[2])];
    const fly=leaf(diagrams[0],diagrams[0],true);
    model.spine.add(...sheets);model.cover.add(fly);
    return {sheets,fly,all:[...sheets,fly],maps:[...text,...diagrams]};
}

function turnPaper(model,book,lift,position,brightness){
    const {sheets,fly,all}=book;
    model.cover.rotation.y=-(PI-.018)*lift;
    for(const mesh of all){
        mesh.visible=lift>.024;
        mesh.material.uniforms.light.value=brightness;
        mesh.material.uniforms.shade.value.set(0,0);
    }
    if(lift<=.024)return;
    for(let i=0;i<3;i++)bend(sheets[i],i,clamp(position-i,0,1));
    const i=Math.floor(position),t=position-i;
    if(t>0){
        const below=t<.5?sheets[i+1]:(i===0?fly:sheets[i-1]);
        below.material.uniforms.shade.value.set(abs(cos(t*PI)),sin(t*PI));
    }else if(lift<.5){
        sheets[0].material.uniforms.shade.value.set(cos(PI*lift),sin(2*PI*lift));
    }
}

const commands={KeyB:'cover',KeyJ:'hold',KeyE:'release',KeyR:'desk',Escape:'hold',
    ArrowLeft:'prev',ArrowRight:'next',PageUp:'prev',PageDown:'next'};
const coverButton='<button id="bookTab" data-book="open"><kbd>B</kbd>翻阅</button>';
const buttons=`<div id="bookBar" role="group" aria-label="物理课本">
    <button data-book="prev" aria-label="上一页"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button>
    <span id="bookCount" aria-live="polite"></span>
    <button data-book="next" aria-label="下一页"><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></button>
    <button data-book="figure">图示</button>
    <button data-book="cover"><kbd>B</kbd>合书</button>
    <button data-book="hold"><kbd>J</kbd>收起</button>
    <button data-book="desk"><kbd>R</kbd>放回桌面</button>
</div>`;

export class BookReader{
    constructor(renderer,sim){
        this.R=renderer;this.sim=sim;
        this.canvas=renderer.r.domElement;this.hud=document.getElementById('hud');
        this.popup=document.getElementById('popup');
        this.phase='';this.page=0;this.actor=null;
    }
    get active(){return !!this.actor;}
    get eligible(){
        const s=this.sim;
        return !!(s.inspecting&&s.holding?.kind==='book'&&s.holding.proto==='te-handbook');
    }
    get available(){return this.eligible&&!this.hud.hidden&&this.popup.hidden;}
    controls(){
        const el=this.el=document.createElement('div');
        el.id='bookTools';el.innerHTML=coverButton+buttons;this.hud.append(el);
        this.count=el.querySelector('#bookCount');
        this.buttons=Object.fromEntries(Array.from(el.querySelectorAll('[data-book]'),b=>[b.dataset.book,b]));
        el.onclick=e=>{
            const key=e.target.closest('[data-book]')?.dataset.book;
            if(!key||!this.available)return;
            e.preventDefault();e.stopPropagation();this.canvas.focus({preventScroll:true});this.action(key);
        };
        window.addEventListener('keydown',e=>{
            if(!this.available||e.ctrlKey||e.metaKey||e.altKey)return;
            const key=commands[e.code];
            if(!key||!this.active&&key!=='cover')return;
            e.preventDefault();e.stopImmediatePropagation();
            if(!e.repeat)this.action(this.active?key:'open');
        },true);
        for(const name of ['pointerdown','pointermove','pointerup','pointercancel','lostpointercapture'])
            this.canvas.addEventListener(name,e=>this.pointer(e),true);
        this.canvas.addEventListener('wheel',e=>{
            if(!this.active||!this.available)return;
            e.preventDefault();e.stopImmediatePropagation();
            this.zoom=clamp(this.zoom*Math.exp(e.deltaY*.0011),.79,1.35);
        },{capture:true,passive:false});
    }
    labels(){
        this.count.textContent=(this.page+1)+' / 3';
        this.buttons.prev.disabled=this.page===0;
        this.buttons.next.disabled=this.page===2;
        this.buttons.figure.hidden=!this.narrow;
        this.buttons.figure.textContent=this.diagram?'正文':'图示';
    }
    pointer(e){
        if(!this.active||!this.available)return;
        if(e.cancelable)e.preventDefault();
        e.stopImmediatePropagation();
        if(e.type==='pointerdown'){
            if(this.phase!=='read'||this.drag)return;
            if(document.pointerLockElement===this.canvas){
                this.action(e.button===2?'prev':'next');return;
            }
            this.drag={id:e.pointerId,x:e.clientX,y:e.clientY};
            this.canvas.setPointerCapture(e.pointerId);return;
        }
        const d=this.drag;
        if(!d||d.id!==e.pointerId)return;
        const dx=e.clientX-d.x,dy=e.clientY-d.y;
        if(e.type==='pointermove'){
            if(!d.scrub&&abs(dx)>max(10,abs(dy)*.8))d.scrub=true;
            if(d.scrub){
                const motion=clamp(-dx/min(innerWidth*.61,innerHeight*.61),-1,1);
                this.position=clamp(this.page+motion,0,2);
            }
        }else{
            this.drag=null;
            if(e.type!=='pointerup'){this.turn(this.page);return;}
            if(!d.scrub&&hypot(dx,dy)<12){this.action(e.clientX<innerWidth/2?'prev':'next');return;}
            const amount=this.position-this.page;
            this.turn(this.page+(abs(amount)>.27?Math.sign(amount):0));
        }
    }
    action(key){
        if(key==='open'){
            if(!this.active&&this.eligible)this.enter();
        }else if(this.active){
            if(key==='next'||key==='prev'){
                if(this.phase==='read'&&!this.drag)this.turn(this.page+(key==='next'?1:-1));
            }else if(key==='figure'){
                this.diagram=!this.diagram;this.labels();
            }else if(this.phase!=='closing'&&this.phase!=='placing'){
                this.exitMode=key;this.from=this.position;this.startLift=this.lift;
                this.phase='closing';this.clock=0;this.drag=null;
                this.sim.play('book',this.actor.center,.25);
            }
        }
    }
    enter(){
        const s=this.sim,a=s.holding;
        if(!this.model){this.model=binding(a);this.R.effects.add(this.model.root);}
        if(!this.book)this.book=mount(this.model,this.R.grade);
        this.saved={length:s.examLength,x:s.examX,z:s.examZ};
        this.actor=a;this.zoom=1;this.diagram=false;this.narrow=s.camera.aspect<1.04;
        this.page=this.position=this.clock=this.lift=this.shift=0;
        this.phase='opening';this.drag=null;
        this.align=.085+Math.acos(min(1,abs(a.obj.quaternion.dot(s.camera.quaternion))))*.355;
        s.examX=s.examZ=0;
        for(const mesh of a.obj.children)mesh.visible=false;
        this.model.root.visible=true;this.hud.classList.add('book-open');this.labels();
        this.pose();
        s.play('book',a.center,.29);
    }
    turn(goal){
        goal=clamp(goal,0,2);
        if(goal===this.position){this.page=goal;this.labels();return;}
        this.from=this.position;this.to=goal;this.clock=0;this.phase='turning';
        this.duration=max(.16,.71*abs(goal-this.from));
        this.sim.play('book',this.actor.center,.24);
    }
    pose(){
        const a=this.actor,m=this.model,R=this.R;
        m.root.position.copy(a.obj.position);
        m.root.quaternion.copy(a.obj.quaternion);
        m.root.translateX(this.shift);
        const light=R.mode==='blue'?.83:R.mode==='gold'?.967:R.mode==='rain'?.94:1;
        turnPaper(m,this.book,this.lift,this.position,light);
    }
    release(){
        const a=this.actor;
        for(const mesh of a.obj.children)mesh.visible=true;
        this.actor=null;this.drag=null;this.phase='';this.cooldown=8;
        this.model.root.visible=false;this.hud.classList.remove('book-open');this.R.moved=true;
    }
    close(){
        const s=this.sim,a=this.actor;
        if(this.exitMode==='desk'){
            // At the desk the original pickup position is on the sightline.
            // Extend the spring and rotate to the recorded tabletop orientation.
            const to=a.origin.clone().sub(s.eye),reach=to.dot(s.forward);
            if(reach>.35&&reach<1.8&&to.addScaledVector(s.forward,-reach).length()<.16){
                this.start=s.examLength;this.reach=reach;this.clock=0;this.phase='placing';
                const az=a.rz-s.yaw;
                this.angle=Math.atan2(sin(az),cos(az));return;
            }
            s.resetProp(a);
        }else if(this.exitMode==='hold')s.inspect();
        else if(this.exitMode==='release')s.release(false);
        else{
            s.examX=this.saved.x;s.examZ=this.saved.z;s.examLength=this.saved.length;
        }
        this.release();
    }
    update(dt){
        const ready=this.eligible;
        if(ready&&!this.el)this.controls();
        if(!this.el)return;
        if(this.ready!==ready){
            this.ready=ready;this.hud.classList.toggle('book-ready',ready);this.el.hidden=!ready;
        }
        const s=this.sim;
        if(this.active&&(!ready||this.actor!==s.holding))this.release();
        if(!this.active){
            if(this.book&&(this.cooldown-=dt)<=0){
                for(const mesh of this.book.all){mesh.removeFromParent();mesh.material.dispose();mesh.geometry.dispose();}
                for(const map of this.book.maps){map.dispose();map.image.width=0;}
                this.book=null;
            }
            return;
        }
        this.clock+=dt;
        if(this.phase==='placing'){
            const u=smooth(this.clock/.58);
            s.examX=(-PI/2-s.pitch)*smooth(this.clock/.47);s.examZ=this.angle*u;
            s.examLength=lerp(this.start,this.reach,u);this.pose();
            if(this.clock>.78){
                s.play('book',this.actor.center,.39);s.resetProp(this.actor);this.release();
            }
            return;
        }
        const camera=s.camera,narrow=camera.aspect<1.04;
        if(this.narrow!==narrow){this.narrow=narrow;this.diagram=false;this.labels();}
        const t=Math.tan(camera.fov*PI/360);
        const fit=max(.26/(1.52*t),(narrow?.195:.38)/(1.86*t*camera.aspect))+.016;
        s.examLength=damp(s.examLength,clamp(fit*this.zoom,.325,1.23),14,dt);
        s.examX=s.examZ=0;
        if(this.phase==='opening'){
            this.lift=smooth((this.clock-this.align)/.75);
            if(this.lift===1)this.phase='read';
        }else if(this.phase==='turning'){
            const u=smooth(this.clock/this.duration);
            this.position=lerp(this.from,this.to,u);
            if(u===1){
                this.page=this.position=this.to;this.phase='read';this.diagram=false;this.labels();
            }
        }else if(this.phase==='closing'){
            const fold=this.from*.238;
            this.position=this.from*(1-smooth(this.clock/max(.12,fold)));
            this.lift=this.startLift*(1-smooth((this.clock-fold)/.56));
            if(!this.lift){this.shift=0;this.pose();this.close();return;}
        }
        // At phone widths the text or its paired illustration fills the screen.
        const center=narrow?(this.diagram?2*hinge:0):hinge;
        this.shift=damp(this.shift,center*smooth(this.lift),18,dt);
        this.pose();
    }
}
