// Running on the eight blue lanes. All dimensions come from model/sports.py,
// _track(), in the campus frame. No scene edits or changes to Simulation.
// Lane 1 starts at the common line. Outer lanes start partway into bend one.
const X=126, Y=200, STRAIGHT=84.39, FINISH=Y-STRAIGHT/2, FAR=Y+STRAIGHT/2;
const R=36.5, WIDTH=1.22, OUTER=R+8*WIDTH, SPRINT=FINISH+100;
const {PI,atan2,sin,cos,abs,hypot,min,max,round}=Math;
const LAP=2*STRAIGHT+2*PI*(R+.30); // 400.0012 m before rounding to nominal length.
const titles={training:'100 米训练',sprint:'标准百米',lap:'400 米'};
const laneFor=r=>max(1,min(8,1+Math.floor((r-R)/WIDTH)));
const wrap=(s,c)=>s-round(s/c)*c;
const metres=d=>d<10?max(0,d).toFixed(1):String(round(d));
function stamp(seconds){
    const cs=round(seconds*100),mins=Math.floor(cs/6000);
    const two=n=>String(n).padStart(2,'0');
    return (mins?mins+':':'')+two(Math.floor(cs/100)%60)+'.'+two(cs%100);
}
function course(event,lane){
    const edge=R+WIDTH*(lane-1),center=edge+WIDTH/2;
    if(event!=='lap'){
        const dir=event==='sprint'?-1:1;
        const start=dir===1?FINISH:SPRINT;
        return {event,lane,center,dir,start,len:100,nominal:100,
            point:s=>({x:X-center,y:start+dir*s,tx:0,ty:dir}),
            project:p=>({s:(p.y-start)*dir,off:X-p.x-center})};
    }
    // The paint follows the lane centre; distances use the measuring line,
    // 30 cm from the kerb and 20 cm from the inside of lanes 2 through 8.
    const meter=edge+(lane===1?.30:.20),arc=PI*meter,cycle=2*(arc+STRAIGHT);
    const stagger=2*PI*(meter-R-.30);
    function point(s){
        let u=s+stagger;
        u-=Math.floor(u/cycle)*cycle;
        if(u<arc){
            const a=u/meter;
            return {x:X-center*cos(a),y:FINISH-center*sin(a),tx:sin(a),ty:-cos(a)};
        }
        u-=arc;
        if(u<STRAIGHT)return {x:X+center,y:FINISH+u,tx:0,ty:1};
        u-=STRAIGHT;
        if(u<arc){
            const a=u/meter;
            return {x:X+center*cos(a),y:FAR+center*sin(a),tx:-sin(a),ty:cos(a)};
        }
        return {x:X-center,y:FAR-(u-arc),tx:0,ty:-1};
    }
    function project(p,near=0){
        let u=p.x-X,r,d;
        if(p.y<FINISH){
            r=hypot(u,FINISH-p.y);
            d=atan2(FINISH-p.y,-u)*meter;
        }else if(p.y>FAR){
            r=hypot(u,p.y-FAR);
            d=arc+STRAIGHT+atan2(p.y-FAR,u)*meter;
        }else{
            r=abs(u);
            d=u>=0?arc+p.y-FINISH:2*arc+STRAIGHT+FAR-p.y;
        }
        // Unwrap across the common line. Backtracking subtracts progress.
        return {s:near+wrap(d-stagger-near,cycle),off:r-center};
    }
    return {event,lane,center,meter,arc,stagger,cycle,point,project,len:LAP,nominal:400};
}
function invitation(p,yaw){
    const r=X-p.x,d=p.y-FINISH,straight=r>=R&&r<=OUTER;
    if(straight&&abs(p.y-SPRINT)<5.5)return {event:'sprint',lane:laneFor(r)};
    // The stagger of lane 2 and the extended sprint straight overlap in plan.
    // Use the painted radial mark only when looking down its bend.
    if(d<0){
        const radius=hypot(r,d);
        if(radius>=R+WIDTH&&radius<=OUTER){
            const lap=course('lap',laneFor(radius)),line=lap.point(0);
            if(abs(lap.project(p).s)<3.1&&(!straight||d<-8||-sin(yaw)*line.tx+cos(yaw)*line.ty>.50))
                return {event:'lap',lane:lap.lane};
        }
    }
    if(straight&&abs(d)<7.7)return {event:cos(yaw)<-.50?'lap':'training',lane:laneFor(r),choices:true};
    return null;
}
function crossing(before,after,line){
    // Cross the actual transverse paint line, including the sloped outer
    // starts. The sample times are physics seconds, never Date/performance.
    const a=(before.x-line.x)*line.tx+(before.y-line.y)*line.ty;
    const b=(after.x-line.x)*line.tx+(after.y-line.y)*line.ty;
    return before.t+(after.t-before.t)*max(0,min(1,b>a?-a/(b-a):0));
}
function snapshot(sim,c,near=0){
    const p=sim.position,proj=c.project(p,near);
    return {x:p.x,y:p.y,t:sim.time,s:abs(proj.s)<1e-7?0:proj.s,off:proj.off};
}
function turnTo(p,yaw,q){
    const a=atan2(q.x-p.x,q.y-p.y)+yaw;
    return atan2(sin(a),cos(a));
}

export class Track{
    constructor(sim,hud=null,notice=()=>{}){
        this.sim=sim;this.hud=hud;this.notice=notice;
        this.phase='idle';this.invite=null;this.result=null;this.best={};
        this.elapsed=0;this.distance=0;this.turn=0;this.hint='';this.cause='';
        if(hud)this._mount(hud);
    }
    get active(){return this.phase==='armed'||this.phase==='approach'||this.phase==='running';}
    prompt(){
        const p=this.invite;
        return p?'预备 · '+titles[p.event]:'';
    }
    use(event){
        if(this.active||this.phase==='finished'){
            this.cancel();return true;
        }
        this.update();
        const p=this.invite;
        if(!p)return false;
        event=event||p.event;
        if(!Object.prototype.hasOwnProperty.call(titles,event)||(!p.choices&&p.event!==event))return false;
        const c=this.c=course(event,p.lane);
        this.invite=null;this.cause='';this.event=event;this.lane=p.lane;
        this.spawn=this.sim.spawn;this._previous=snapshot(this.sim,c);
        this.phase='approach';this.distance=this.elapsed=this._peak=this._wrong=0;
        this.startTime=null;this.result=null;this.splits=[];this._lastDraw=-1;
        this._prepare(this._previous);this._draw(true);
        return true;
    }
    cancel(reason=''){
        const tell=this.active&&reason;
        this.phase='idle';this.invite=null;this.cause=reason;this.hint='';
        this._hide();
        if(tell)this.notice(reason+' · 计时已取消',3);
    }
    update(blocked=false){
        const sim=this.sim,p=sim.position;
        if(this.phase==='idle'){
            // The only check on most frames. No DOM reads or allocations
            // outside the three painted start areas.
            if(p.x<79||p.x>116||p.y<112||p.y>264||p.y>166&&p.y<252){
                if(this.invite)this.cancel();
                return;
            }
            if(blocked||sim.selection||sim.ground===false||this._blocked()){
                if(this.invite)this.cancel();
                return;
            }
            const next=invitation(p,sim.yaw);
            if(!next){
                if(this.invite)this.cancel();
                return;
            }
            const old=this.invite;
            if(old&&old.event===next.event&&old.lane===next.lane&&old.choices===next.choices)return;
            this.invite=next;this._draw(true);
            return;
        }
        if(blocked||this._blocked()||this.spawn!==sim.spawn){this.cancel();return;}
        if(this.phase==='finished'){
            if(sim.time>=this._until||hypot(p.x-this._previous.x,p.y-this._previous.y)>16)this.cancel();
            return;
        }
        const last=this._previous,dt=sim.time-last.t;
        // The physics controller advances at most 0.15 s per rendered frame
        // and human running tops out at 5.63 m/s. Reject discontinuous warps.
        if(dt<0||dt>.36||hypot(p.x-last.x,p.y-last.y)>dt*6.05+.08){
            this.cancel('位置发生跳变');return;
        }
        const cur=snapshot(sim,this.c,last.s);
        this._previous=cur;
        if(this.phase==='running'){
            this._run(last,cur);
        }else if(this.phase==='armed'&&last.s<=0&&cur.s>=0&&cur.s>last.s&&abs(cur.off)<=WIDTH/2+.025){
            this.startTime=crossing(last,cur,this.c.point(0));
            this.phase='running';this._lastDraw=-1;this._run(last,cur);
        }else this._prepare(cur);
        if(this.phase!=='idle')this._draw();
    }
    _blocked(){
        const s=this.sim;
        return s.flying||s.riding||s.seated||s.holding||s.inspecting||
            s.position.z<.52||s.position.z>2.10||this._directions?.hidden===false||
            this.hud?.classList.contains('touring')||this.hud?.classList.contains('playing');
    }
    _prepare(p){
        const c=this.c,lap=c.event==='lap';
        if(abs(p.off)>9||p.s<(lap?-c.stagger-11:-13)||p.s>(lap?13:112)){
            this.cancel('已离开起跑区');return;
        }
        const ready=p.s<=0&&p.s>=-8&&abs(p.off)<=WIDTH/2+.025;
        this.phase=ready?'armed':'approach';
        const behind=p.s>0;
        const target=ready?p.s+4.6:behind?-1.65:min(-.7,p.s+4.8);
        this.turn=turnTo(p,this.sim.yaw,c.point(target));
        if(ready)this.hint=abs(this.turn)>1.7?'转身对准箭头':'跨过白线自动计时';
        else if(behind)this.hint=p.s>5?'前往起跑线，过线后转身':'退到起跑线后再转身';
        else if(abs(p.off)>.61)this.hint='回到第 '+c.lane+' 道的白线后';
        else this.hint='沿第 '+c.lane+' 道前往起跑线';
        this.toStart=abs(p.s);
    }
    _run(last,p){
        const c=this.c,off=abs(p.off),r=c.center+p.off;
        if(r<R-.05||r>OUTER+.05||off>WIDTH/2+.30){
            this.cancel('已跑出第 '+c.lane+' 道');return;
        }
        // Permit a brief touch of the line, but no sustained lane change.
        this._wrong=off>WIDTH/2+.035?this._wrong+p.t-last.t:0;
        if(this._wrong>.47){this.cancel('连续跨道');return;}
        this._peak=max(this._peak,p.s);
        if(this._peak-p.s>2){this.cancel('逆向超过 2 米');return;}
        const m=c.nominal/c.len;
        this.distance=min(c.nominal,max(0,p.s*m));
        this.elapsed=p.t-this.startTime;
        const split=c.nominal===100?50:100,gate=split*(this.splits.length+1);
        if(gate<c.nominal&&this.distance>=gate){
            this.splits.push(crossing(last,p,c.point(gate/m))-this.startTime);
        }
        if(p.s>=c.len-1e-7){
            this.elapsed=crossing(last,p,c.point(c.len))-this.startTime;
            this.distance=c.nominal;this.splits.push(this.elapsed);
            const best=this.best[c.event]??Infinity;
            this.best[c.event]=min(best,this.elapsed);
            this.result={event:c.event,lane:c.lane,time:this.elapsed,splits:this.splits.slice(),
                best:this.best[c.event],record:this.elapsed<best};
            this.phase='finished';this._until=p.t+9;this._lastDraw=-1;
            return;
        }
        const lead=4.3;
        let aim=c.point(min(c.len,p.s+lead));
        // In the last few metres, aim beyond the finish rather than at a
        // single centre point, so the arrow doesn't flip sideways at the line.
        if(p.s+lead>c.len)aim={x:aim.x,y:aim.y+aim.ty*(p.s+lead-c.len)};
        this.turn=turnTo(p,this.sim.yaw,aim);
        this.warning=off>.51||abs(this.turn)>1.57;
        if(abs(this.turn)>1.57)this.hint='转身，沿箭头方向跑';
        else if(off>.51)this.hint='回到第 '+c.lane+' 道中间';
        else if(c.len-p.s<13)this.hint='直跑冲线';
        else if(c.event!=='lap')this.hint='保持直行';
        else{
            const d=p.s+c.stagger,b=c.arc;
            if(d<b||d>=b+STRAIGHT&&d<2*b+STRAIGHT)this.hint='沿弯道向左跑';
            else if(d<b+STRAIGHT&&b+STRAIGHT-d<9)this.hint='前方左转入弯';
            else this.hint='沿直道跑';
        }
    }
    // Mount only within the game's HUD. With hud=null the same state machine
    // runs without DOM, rendering, network requests or browser clock access.
    _mount(hud){
        const doc=hud.ownerDocument;
        const root=this.root=doc.createElement('section');
        root.className='ly-track';root.hidden=true;
        root.setAttribute('aria-label','蓝色跑道计时');
        root.innerHTML=
            '<div class="ly-track-line">'+
                '<span class="ly-track-dial"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2 21 21 12 17 3 21Z"/></svg></span>'+
                '<div class="ly-track-copy"><strong></strong><small></small></div>'+
                '<output aria-live="off"></output>'+
                '<button class="ly-track-close" aria-label="结束计时" title="结束计时 · E">'+
                    '<svg viewBox="0 0 24 24"><path d="M6 6 18 18M18 6 6 18"/></svg></button>'+
            '</div>'+
            '<div class="ly-track-select">'+
                '<button data-race="training">反向百米</button>'+
                '<button data-race="sprint">去百米起点</button>'+
                '<button data-race="lap">400 米</button>'+
            '</div><div class="ly-track-progress"><span></span></div>';
        const get=s=>root.querySelector(s);
        this._ui={title:get('strong'),hint:get('small'),arrow:get('.ly-track-dial svg'),time:get('output'),
            close:get('.ly-track-close'),menu:get('.ly-track-select'),bar:get('.ly-track-progress span')};
        this._ui.close.onclick=()=>this.cancel();
        for(const b of this._ui.menu.children)b.onclick=()=>this.use(b.dataset.race);
        this._directions=hud.querySelector('#directions');
        hud.appendChild(root);
    }
    _hide(){
        if(!this.root||this.root.hidden)return;
        this.root.hidden=true;this.hud.classList.remove('ly-track-live','ly-track-offer');
    }
    _draw(force=false){
        if(!this.root||!force&&this.sim.time-this._lastDraw<.039)return;
        this._lastDraw=this.sim.time;
        const p=this.invite,u=this._ui,done=this.phase==='finished',run=this.phase==='running';
        const mode=p?'invite':done?'done':run?'run':'ready';
        if(this.root.hidden||this.root.dataset.mode!==mode){
            this.root.dataset.mode=mode;this.root.hidden=false;
            this.hud.classList.toggle('ly-track-live',!p);
            this.hud.classList.toggle('ly-track-offer',!!p);
            u.close.hidden=!!p;
        }
        const choice=!!p?.choices;
        if(u.menu.hidden===choice||force){
            u.menu.hidden=!choice;
            this.root.classList.toggle('ly-track-choices',choice);
        }
        let heading,advice,readout;
        if(p){
            heading='第 '+p.lane+' 道 · '+(choice?'白线起跑':titles[p.event]);
            advice=choice?'选项目预备，跨过起跑线开始计时':'按动作提示预备，过线开始';
            readout='';
            if(choice)for(const b of u.menu.children)b.classList.toggle('chosen',b.dataset.race===p.event);
        }else if(done){
            const r=this.result;
            heading=titles[r.event]+' · '+(r.record?'本次最佳':'最佳 '+stamp(r.best));
            advice=(r.event==='lap'?'每百米 ':'每 50 米 ')+r.splits.map((s,i)=>(s-(r.splits[i-1]||0)).toFixed(2)).join(' / ')+' 秒';
            readout=stamp(r.time);
        }else{
            heading=titles[this.event]+' · '+this.lane+' 道';
            heading+=run?' · 余 '+metres(this.c.nominal-this.distance)+' 米':' · 距起点';
            advice=this.hint;
            readout=run?stamp(this.elapsed):metres(this.toStart)+' 米';
            u.arrow.style.transform='rotate('+this.turn+'rad)';
            if(run)u.bar.style.transform='scaleX('+this.distance/this.c.nominal+')';
        }
        this.root.classList.toggle('ly-alert',run&&!!this.warning);
        if(u.title.textContent!==heading)u.title.textContent=heading;
        if(u.hint.textContent!==advice)u.hint.textContent=advice;
        if(u.time.textContent!==readout)u.time.textContent=readout;
    }
    dispose(){
        this.cancel();this.root?.remove();this.root=null;
    }
}
