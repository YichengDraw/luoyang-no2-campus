import {createPhotographer} from './photograph.js';
import {installClimate} from './windpanel.js';
import {installSun} from './sunclock.js';
import * as T from 'three';
import {readAssets,tick} from './assets.js';
import {CampusRenderer,seasons} from './render.js';
import {bootPhysics,Simulation,names} from './physics.js';
import {Effects} from './effects.js';
import {Studio} from './studio.js';
import {Lessons} from './course.js';
import {Acoustics} from './acoustics.js';
import {Guide,icon,title,chapters,pad,itinerary} from './guide.js';
import {CampusNavigation,NAV_DESTINATIONS,routeTo} from './navigation.js';
import {PingPong} from './pingpong.js';
import {Taps} from './taps.js';
import {fitTaps} from './tap_fittings.js';
import {BookReader} from './book.js';
import {Chalk} from './chalk.js';
import {Scope} from './scope.js';
import {Piano} from './piano.js';
import {SandPlay} from './sandplay.js';
import {ClassCards} from './classcard.js';
import {Splash} from './splash.js';
import {SlidingWindows} from './windows.js';
import {Track} from './track.js';

const $=id=>document.getElementById(id),find=s=>document.querySelector(s),all=s=>Array.from(document.querySelectorAll(s));
const views=JSON.parse($('views').textContent),canvas=$('view'),hud=$('hud');
const coarse=matchMedia('(pointer:coarse)').matches;
const guide=new Guide(views,key=>go(key)),sound=new Acoustics();
let q=coarse?0:1,mode='day',audioOn=true,mini=true,active=false,loading=false,panel=null,last=0,raf=0,touring=false,stage=0,tourClock=0;
let limitTimer=0,R,sim,book,fx,table,track,chalk,scope,splash,windows,toastUntil=0,narrationEnd=0,lastLabel=0,fadeToken=0,quickUntil=0,screenTimer=0;
let mouse=null,pointers=new Map(),pan=null,pinch=0,showHud=true,worldAge=0,lastEdit=0;
const nav=new CampusNavigation();
const bend=$('bend');
let throwFinger=null,sideDrag=0;
const isHeldBall=()=>sim?.holding?.kind==='basketball'||sim?.holding?.kind==='football';
function sideSpin(){
    if(!isHeldBall())return 0;
    if(throwFinger)return sideDrag;
    return Number(Boolean(sim.keys.KeyX))-Number(Boolean(sim.keys.KeyZ));
}
function flick(x){
    const dx=x-throwFinger.x;
    sideDrag=Math.sign(dx)*T.MathUtils.clamp((Math.abs(dx)-7)/59,0,1);
}
function aimBend(){
    const can=sim.charging&&isHeldBall();
    bend.hidden=!can;
    if(!can)return;
    const amount=sideSpin(),n=Math.round(Math.abs(amount)*100);
    const t=n?(amount<0?'← 左旋  ':'右旋 →  ')+n+'%':(throwFinger?'左右滑动加侧旋':'Z 左旋  ·  X 右旋');
    if(bend.textContent!==t)bend.textContent=t;
    bend.dataset.side=n?(amount<0?'left':'right'):'none';
}
const pointOfDeparture=()=>!active||!sim||sim.flying?[-1.62,-7.7,0]:[sim.position.x,sim.position.y,sim.position.z-.864];
const originMessage=()=>!active||!sim||sim.flying?'从北门出发':'从当前位置出发';
const pathBox=$('directions');
function trail(layer,route,index=1){
    let svg=$(layer);
    if(!route||!route.points.length){
        svg.style.display='none';return;
    }
    let [x,y]=pointOfDeparture();
    const xy=q=>(q.x+142).toFixed(2)+' '+(390-q.y).toFixed(2);
    const path='M'+xy({x,y})+' L'+route.points.slice(index).map(xy).join(' ');
    for(let p of svg.querySelectorAll('path'))p.setAttribute('d',path);
    const last=route.points.at(-1),end=svg.querySelector('circle');
    end.setAttribute('cx',last.x+142);end.setAttribute('cy',390-last.y);
    svg.removeAttribute('hidden');svg.style.display='block';
}
function endRoute(){
    nav.cancel();pathBox.hidden=true;trail('routeLine',null);trail('miniRoute',null);
}
function metre(d){
    if(d>=1000)return (d/1000).toFixed(1)+' 公里';
    return (d<3?Math.max(.1,d).toFixed(1):Math.round(d))+' 米';
}
guide.preview=key=>{
    if(panel!=='map')return;
    let r=key?routeTo(pointOfDeparture(),key):nav.route;
    trail('routeLine',r,key?1:nav.index);
    $('mapTip').textContent=r?originMessage()+'　·　'+r.title+'　'+metre(key?r.distance:lastDistance):'点地名直接前往，点「步行」'+originMessage();
}
let lastDistance=0,routeClock=0;
guide.walkTo=async key=>{
    if(loading)return;
    track?.cancel();chalk?.exit(false);scope?.exit(false);sim?.piano?.exit(false);sim?.sand?.exit(false);
    const gate=!active||!sim||sim.flying;
    stopTour();
    if(table?.active)table.exit();
    if(gate)await go('arrival');else setPopup();
    if(!active||!sim)return;
    if(sim.seated)sim.unsit();
    const route=nav.start(pointOfDeparture(),key);
    if(!route){endRoute();notice('请到附近通道后再开始引路');return;}
    quickUntil=0;narrationEnd=0;toastUntil=0;routeClock=0;
    lastDistance=route.distance;updateRoute();
    canvas.focus({preventScroll:true});wake();
}
function updateRoute(){
    if(!nav.active)return;
    const n=nav.update(pointOfDeparture(),sim.yaw,{flying:sim.flying,riding:!!sim.riding});
    if(!n||table?.active){endRoute();return;}
    if(n.done){endRoute();notice(n.hint,3.6);return;}
    pathBox.hidden=false;
    $('heading').style.transform='rotate('+n.turn+'rad)';
    if(sim.time<routeClock)return;
    routeClock=sim.time+.086;lastDistance=n.distance;
    $('dest').textContent=n.title+'　'+metre(n.distance);
    let hint=n.hint;
    if(n.next?.door&&n.toTurn<3&&sim.selection?.kind==='door'&&!sim.selection.goalFraction)hint='按 E 开门';
    hint=controlText(hint);
    const level=n.level||'';
    $('toTurn').textContent=hint+' · '+metre(n.toTurn)+(level&&level!=='室外'?' · '+level:'');
    trail('miniRoute',nav.route,nav.index);
}
$('endRoute').onclick=()=>endRoute();
const quality=['流畅','标准','精细','极致'];
const periods=Object.keys(seasons);
let sunClock,cameraKit,climate;
const highKeys=new Set(['Space','ArrowUp','ArrowDown','ArrowRight','ArrowLeft','KeyC','KeyQ','KeyW','KeyA','KeyS','KeyD','ControlLeft','ShiftLeft','ShiftRight']);
const chooseTest=(k,f)=>__TEST__?new URLSearchParams(location.search).get(k)??f:f;
q=+chooseTest('q',q);mode=chooseTest('mode','day');
const clock=()=>performance.now()/1000;
const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const frame=()=>new Promise(requestAnimationFrame);
function controlText(text){
    if(!coarse)return text;
    return text.replace('W 蹬车　A D 转向　空格刹车　B 车铃　E 下车','推摇杆骑车和转向 · 按住「刹车」减速')
        .replace('按 J 近看，拖动旋转 · E 放下','点「近看」后可拖动旋转')
        .replace('按住鼠标左键或 T','按住「投」').replace('按 J 辅助投篮 · 长按左键自行蓄力','点「辅助投篮」或长按「投」蓄力')
        .replace('按 E 或前进键起身','点「起身」或推摇杆').replace(' · E 放下',' · 点动作键放下')
        .replace('按 E 开始对打','点「打乒乓球」').replace('按 E 下车','点「下车」').replace('按 E 开门','点「开门」')
        .replace('再按 E 施力','再点「转动地球仪」加速').replace('再按 E 换页','点「切换课件」继续').replace('再按 E 关闭','点「关闭大屏」')
        .replace('，按 J','，点「射门」').replace(' · 空格上升，C 下降',' · 用上下按钮升降').replace(' · Shift + E 可同时拉起两颗','');
}
function notice(message,len=2.9){
    $('notice').textContent=controlText(message);$('notice').classList.add('on');toastUntil=clock()+len;
}
function setProgress(r,message){
    $('progress').hidden=false;
    $('progress').querySelector('div span').style.width=Math.round(r*100)+'%';
    $('progress').querySelector('p span').textContent=message;
    $('progress').querySelector('small').textContent=Math.round(r*100)+'%';
}
const canRestore=()=>active&&!touring&&!table?.active&&!sim?.riding&&!sim?.seated;
function updateSettings(){
    for(const el of all('.sound')){
        el.innerHTML=icon(audioOn?'volume':'mute')+(el.closest('#settings')?'<span>声音'+(audioOn?'开':'关')+'</span>':'');
        el.title=audioOn?'关闭环境音':'开启环境音';
        el.setAttribute('aria-pressed',String(audioOn));
    }
    $('qualityTag').textContent=quality[q]+'画质';
    all('[data-quality]').forEach(x=>x.classList.toggle('selected',+x.dataset.quality===q));
    all('[data-weather]').forEach(x=>x.classList.toggle('selected',x.dataset.weather===mode));
    $('periodBtn').innerHTML=icon(mode==='day'?'sun':mode)+'<span>'+seasons[mode].label+'</span>';
    sunClock?.label();climate?.update();
    $('miniToggle').textContent=mini?'小地图开':'小地图关';$('minimap').hidden=!mini;
    $('miniToggle').setAttribute('aria-pressed',String(mini));
    $('back').style.visibility=active?'visible':'hidden';
    $('shotButton').hidden=!active;
    $('cameraButton').hidden=!active;
    $('restoreButton').hidden=!canRestore();
}
function label(v,first=false){
    let i=guide.index[v.id]?.i||0;
    $('stamp').textContent=pad(i+1);$('chapter').textContent=v.area;
    $('landmark').textContent=title(v);$('description').textContent=controlText(v.note||'');
    $('touchHint').hidden=!(coarse&&first&&!touring);
    $('narrate').classList.add('in');narrationEnd=clock()+(touring?7:5.4);
}
function setPopup(name=null){
    if(loading)return;
    panel=panel===name?null:name;
    if(panel){
        if(climate?.opened)climate.fold();
        chalk?.exit(false);scope?.exit(false);sim?.piano?.exit(false);sim?.sand?.exit(false);
        if(document.pointerLockElement)document.exitPointerLock();
        sim?.quietInput();pan=null;mouse=null;
        if(active)sound.disable();
        if(panel==='map'){
            guide.show(guide.category??0,guide.grp??-1);
            if(active)guide.locate(sim.eye,sim.yaw);else $('mapMe').hidden=true;
            guide.preview(null);
        }
    }else if(active){
        if(audioOn)sound.enable().catch(()=>{audioOn=false;updateSettings();});
        canvas.focus({preventScroll:true});schedule();
    }
    $('popup').hidden=!panel;$('atlas').hidden=panel!=='map';$('settings').hidden=panel!=='settings';
    sim?.cards?.show(panel==='classcard');
    updateSettings();last=0;
}
function initButtons(){
    for(let [j,name] of quality.entries()){
        const b=document.createElement('button');b.textContent=name;b.dataset.quality=j;
        b.onclick=()=>{q=j;if(R&&R.grade!==j)R.setQuality(j);updateSettings();};$('qualities').appendChild(b);
    }
    for(let name of periods){
        const b=document.createElement('button');
        b.innerHTML=icon(name==='day'?'sun':name)+seasons[name].label;b.dataset.weather=name;
        b.onclick=()=>setPeriod(name);
        $('periods').appendChild(b);
    }
    for(let b of all('[data-click]'))b.addEventListener('click',e=>{e.preventDefault();command(b.dataset.click);});
    $('minimapImg').ondragstart=()=>false;$('atlasImg').ondragstart=()=>false;
    updateSettings();
}
function exposeGame(){
    if(__TEST__){
        window.game={sim,book,nav,R,climate,sound,fx,table,track,chalk,scope,splash,windows,views,guide,go,command,startTour,stopTour,setPeriod,
            get panel(){return panel},get active(){return active},get tour(){return touring},
            get q(){return q},snapshot:()=>({eye:sim.eye.toArray(),yaw:sim.yaw,pitch:sim.pitch,selection:sim.selection?.kind,held:sim.holding?.kind,grounded:sim.ground,
                 draw:R.drawCalls,tris:R.triangles,mode:R.mode,notice:$('notice').textContent,place:sim.spawn.id,flying:sim.flying})};
        window.ready=true;
    }
}
async function boot(key){
    if(loading)return;
    setPopup();loading=true;
    $('failure').hidden=true;find('.begin').hidden=true;
    setProgress(.065,'准备校园');await frame();await tick();
    try{
        if(!R){
            if(!canvas.getContext('webgl2',{alpha:false,antialias:false,powerPreference:'high-performance'}))throw Error('WEBGL');
            const phys=bootPhysics();
            const resources=await readAssets(setProgress);
            setProgress(.52,'布置建筑与树木');await frame();await tick();
            fitTaps(resources.S);
            windows=new SlidingWindows(resources.S);
            R=new CampusRenderer(canvas,resources,q);
            setProgress(.76,'准备碰撞和物件');await phys;await frame();await tick();
            sim=new Simulation(R,resources.S,notice);
            windows.bind(R,sim);sim.windows=windows;sim.audio=sound;sim.taps=new Taps(R,sim,sound);book=new BookReader(R,sim);sim.lessons=new Lessons(R,sim.actions);
            R.studio=sim.studio=new Studio(R,sim);
            fx=new Effects(R,sim);table=new PingPong(R,sim,notice);
            scope=new Scope(R,sim,{coarse});
            sim.sand=new SandPlay(R,sim,{coarse,wake});
            sim.piano=new Piano(R,sim,{coarse,wake,audio:()=>audioOn,toggleSound:()=>command('sound')});
            sim.cards=new ClassCards(sim,resources.S.classcards,setPopup);
            chalk=new Chalk(R,sim,{notice,photograph,coarse});track=new Track(sim,hud,notice);splash=new Splash(R,sim);sim.splash=splash;
            delete resources.S.parts;delete resources.S.protos;delete resources.branches;
        }
        setProgress(.92,'计算光影');await frame();await tick();
        if(mode!==R.mode)R.period(mode);if(q!==R.grade)R.setQuality(q);
        climate.link(direct);sunClock.link(direct);
        sim.warp(key);sim.frame(1/60);R.weather.update(0,sim.eye);fx.update(.016);R.display(.015,true);
        guide.locate(sim.eye,sim.yaw);
        setProgress(1,'准备就绪');await frame();await frame();
        loading=false;active=true;last=0;lastEdit=clock();
        $('veil').classList.add('on');
        $('cover').hidden=true;$('progress').hidden=true;find('.begin').hidden=false;
        hud.hidden=false;showHud=true;hud.classList.remove('minimal');
        canvas.focus({preventScroll:true});
        quickUntil=clock()+13;
        setPopup();updateSettings();label(sim.spawn,true);
        exposeGame();schedule();requestAnimationFrame(()=>$('veil').classList.remove('on'));
    }catch(e){
        console.error(e);$('progress').hidden=true;$('failure').hidden=false;
        $('failure').textContent=e.message==='WEBGL'?'这个浏览器没有启用 WebGL 2。请换用开启硬件加速的 Chrome 或 Safari，也可直接打开配套的全景导览。':'加载遇到问题。请重新打开此文件，选择流畅画质或使用配套的全景导览。';
        audioOn=false;sound.disable();loading=false;
        if(__TEST__){window.failed=e.stack||String(e);}
    }
}
async function go(id='arrival',asTour=false){
    if(loading||!guide.index[id])return;
    track?.cancel();chalk?.exit(false);scope?.exit(false);sim?.piano?.exit(false);sim?.sand?.exit(false);
    endRoute();if(!asTour)stopTour();
    toastUntil=0;lastEdit=clock();
    if(table?.active)table.exit();
    if(audioOn&&!sound.enabled)sound.enable().catch(()=>{audioOn=false;updateSettings();});
    if(!active){await boot(id);return;}
    if(panel)setPopup();
    const token=++fadeToken;sim.quietInput();$('veil').classList.add('on');
    if(!__TEST__)await wait(231);
    if(token!==fadeToken||!active)return;
    sim.warp(id);sim.frame(1/60);R.weather.update(0,sim.eye);fx.update(.016);R.display(.016,true);
    last=0;lastLabel=0;label(sim.spawn);worldAge=0;quickUntil=clock()+5;
    if(!__TEST__)await frame();
    $('veil').classList.remove('on');schedule();
}
function setPeriod(next){
    sunClock?.reset();
    mode=next;if(R)R.period(next);updateSettings();
    if(active&&!panel)notice(seasons[mode].label,1.18);
}
function fullscreen(){
    if(document.fullscreenElement)document.exitFullscreen?.();
    else if(document.documentElement.requestFullscreen)document.documentElement.requestFullscreen().catch(()=>notice('请使用浏览器窗口的全屏按钮'));
    else notice('请使用浏览器窗口的全屏按钮');
}
function cameraMode(){
    if(!active||loading||cameraKit?.opened||panel&&panel!=='settings')return;
    if(table?.active||book?.active||scope?.active||chalk?.active||sim?.piano?.active||sim?.sand?.active)return;
    if(!$('dayPanel')?.hidden&&!panel)return;
    if(climate.opened)climate.fold();
    cameraKit??=createPhotographer({
        pause(){setPopup('camera');$('popup').hidden=true;},
        resume(){setPopup();last=0;}
    });
    cameraKit.show(R,title(sim.spawn));
}
function photograph(){
    if(!active)return;
    setPopup();R.display(0);
    const a=document.createElement('a');
    a.download='洛阳二高 · '+title(sim.spawn)+' · '+seasons[mode].label+'.png';
    canvas.toBlob(file=>{
        if(!file){notice('当前浏览器无法导出图像');return;}
        a.href=URL.createObjectURL(file);a.click();setTimeout(()=>URL.revokeObjectURL(a.href),20000);
        notice('已拍下当前画面');
    },'image/png');
}
function spot(){
    if(table?.active)return coarse?'退出对打':'';
    if(table?.near()&&!sim.holding&&!sim.riding&&!sim.seated)return '打乒乓球';
    if(chalk.active||scope.active||sim.piano.active||sim.sand.active)return '';
    const hint=track.prompt()||chalk.prompt()||scope.prompt()||sim.piano.prompt()||sim.sand.prompt()||sim.cards.prompt()||windows.prompt();if(hint)return hint;
    const label=sim.prompt();
    if(label==='切换课件'){
        const lesson=sim.lessons.active.get(sim.selection.p.join(','));
        if(lesson&&lesson.page===lesson.deck.pages.length-1)return '关闭大屏';
    }
    return label;
}
function use(){
    if(table.active){table.exit();return;}
    if(!sim.holding&&!sim.riding&&!sim.seated&&table.near()){
        track.cancel();sim.quietInput();table.enter();$('narrate').classList.remove('in');
        quickUntil=0;notice(coarse?'滑动球拍接球 · 点画面发球或加力':'移动球拍接球 · 点击发球或加力 · E 退出',4.7);return;
    }
    if(sim.sand.enter()||sim.piano.enter()||sim.cards.enter()||scope.enter()||chalk.enter()){
        track.cancel();pointers.clear();stopTour();endRoute();quickUntil=0;
        $('narrate').classList.remove('in');return;
    }
    if(track.use()||windows.use()){quickUntil=0;$('narrate').classList.remove('in');return;}
    sim.use();$('narrate').classList.remove('in');
}
function command(key){
    if(loading)return;
    switch(key){
    case 'start':go();break;
    case 'climate':climate.show();break;
    case 'map':case 'settings':setPopup(key);break;
    case 'close':setPopup();break;
    case 'fullscreen':fullscreen();break;
    case 'mini':mini=!mini;updateSettings();break;
    case 'shot':photograph();break;
    case 'camera':cameraMode();break;
    case 'restore':
        if(canRestore()){
            if(panel)setPopup();
            track?.cancel();sim.resetNearby();
        }
        break;
    case 'bell':if(active&&sim.riding)sim.play('bell',sim.eye);break;
    case 'sound':
        audioOn=!audioOn;
        if(audioOn&&active&&!panel)sound.enable().catch(()=>{audioOn=false;updateSettings();});
        else if(!audioOn)sound.disable();
        updateSettings();break;
    case 'weather':setPeriod(periods[(periods.indexOf(mode)+1)%periods.length]);break;
    case 'fly':if(!table.active){stopTour();track?.cancel();sim.fly();}break;
    case 'tour':if(touring)stopTour();else startTour();break;
    case 'next':if(touring)nextTour();break;
    case 'use':stopTour();use();break;
    case 'sport':stopTour();if(!table.active)sim.sport();break;
    case 'home':
        track?.cancel();chalk?.exit(false);scope?.exit(false);sim?.piano?.exit(false);sim?.sand?.exit(false);
        endRoute();stopTour();if(table.active)table.exit();sim.quietInput();active=false;setPopup();
        if(document.pointerLockElement)document.exitPointerLock();
        hud.hidden=true;$('cover').hidden=false;last=0;sound.disable();
        break;
    }
}
let tourBook=null,advancing=false;
async function nextTour(){
    if(advancing)return;
    if(stage>=itinerary.length){stopTour();notice('导览结束 · 可以自由探索了');return;}
    advancing=true;
    const id=itinerary[stage++];
    await go(id,true);
    if(active&&touring){
        tourClock=0;tourBook={yaw:sim.yaw,pitch:sim.pitch,fov:sim.nativeFov};
        $('routeName').textContent=title(sim.spawn);$('routeN').textContent=pad(stage)+' / '+pad(itinerary.length);
        $('route').hidden=false;hud.classList.add('touring');
    }
    advancing=false;
}
function startTour(){
    track?.cancel();chalk?.exit(false);scope?.exit(false);sim?.piano?.exit(false);sim?.sand?.exit(false);
    if(panel)setPopup();
    stage=0;touring=true;nextTour();
}
function stopTour(){
    if(!touring)return;
    touring=false;$('route').hidden=true;hud.classList.remove('touring');
    if(sim&&tourBook){sim.nativeFov=tourBook.fov;}
    tourBook=null;
}
function autoCamera(dt){
    if(!touring||!tourBook||advancing)return;
    tourClock+=dt;
    const len=9.8,p=Math.min(tourClock/len,1),m=.5-.5*Math.cos(p*Math.PI);
    sim.yaw=tourBook.yaw+(stage%2?1:-1)*(m-.5)*.226;
    sim.pitch=tourBook.pitch+Math.sin(p*Math.PI)*.027;
    sim.nativeFov=tourBook.fov*(1.033-.085*m);
    if(p>=1)nextTour();
}
function tickHud(){
    const t=clock(),tt=table.active;
    updateRoute();
    if(t>toastUntil)$('notice').classList.remove('on');
    if(t>narrationEnd)$('narrate').classList.remove('in');
    const primary=touring?'':spot();
    if(primary!==$('interact').lastElementChild.textContent)$('interact').lastElementChild.textContent=primary;
    $('interact').hidden=!primary;
    const action=tt||touring?'':sim.canInspect?(sim.inspecting?'结束近看':'近看'):sim.holding?.kind==='basketball'?'辅助投篮':sim.selection?.kind==='football'?'射门':'';
    $('sport').hidden=!action||sim.charging;
    if(action!==$('sport').lastElementChild.textContent)$('sport').lastElementChild.textContent=action;
    $('interact').classList.toggle('paired',!!action&&!sim.charging);
    if(sim.charging)$('interact').hidden=true;
    $('reticle').classList.toggle('active',!!primary);$('reticle').hidden=touring||tt||sim.zoom;
    $('power').hidden=!sim.charging;aimBend();
    if(sim.charging)$('power').firstElementChild.style.width=(100*sim.power).toFixed(1)+'%';
    hud.classList.toggle('inspecting',!!sim.inspecting);hud.classList.toggle('holding',!!sim.holding);hud.classList.toggle('flying',!!sim.flying);hud.classList.toggle('playing',tt);
    if(coarse)hud.classList.toggle('riding',!!sim.riding);
    $('tennis').hidden=!tt;
    if(tt)$('tennis').textContent=table.scoreText;
    $('quick').style.opacity=touring||tt||t>quickUntil?0:1;
    if(t-lastLabel>.12){
        if(tt){
            $('area').textContent='体育馆 · 乒乓球台';$('minimap').hidden=true;$('travel').hidden=true;
        }else{
            guide.locate(sim.eye,sim.yaw);$('minimap').hidden=!mini;$('travel').hidden=false;
            const kind=sim.riding?'骑行':sim.flying?'飞行':sim.seated?'就座':'步行';
            if($('travel').lastElementChild.textContent!==kind){
                $('travel').innerHTML=icon(sim.flying?'plane':'shoe')+'<span>'+kind+'</span>';
                if(coarse)$('mobUp').setAttribute('aria-label',sim.riding?'刹车':sim.flying?'上升':'跳跃');
            }
        }
        $('speed').textContent=tt?'':sim.riding?Math.round(sim.speed*3.6)+' km/h':sim.flying?'高度 '+Math.max(0,sim.eye.z).toFixed(1)+' m':
          sim.holding&&sim.holding.kind==='football'?'足球入网 '+sim.score.football:sim.holding&&sim.holding.kind==='basketball'?'进篮 '+sim.score.basketball:'';
        lastLabel=t;
    }
}
function schedule(){
    if(raf||limitTimer||document.hidden||!active||panel)return;
    const idle=clock()-lastEdit;
    if(idle>16&&!touring&&!table?.active&&!sim?.charging&&!sim?.riding&&!(sim?.speed>.32)){
        if(!limitTimer)limitTimer=setTimeout(()=>{limitTimer=0;raf=requestAnimationFrame(draw);},idle>60?103:51);
    }else raf=requestAnimationFrame(draw);
}
function draw(stamp){
    raf=0;if(document.hidden||!active||panel)return;
    const dt=last?Math.min(.147,(stamp-last)/1000):1/60;last=stamp;
    autoCamera(dt);windows.update(dt);sunClock.advance(dt);R.weather.update(dt,sim.eye);climate.live(dt);
    if(table.active)table.update(dt);
    else sim.frame(dt);
    track.update(touring||table.active||nav.active||chalk.active||scope.active||sim.piano.active||sim.sand.active);
    fx.update(dt);chalk.update(dt);splash.update(dt);sim.taps.update(dt);book.update(dt);scope.update(dt);sim.piano.update(dt);sim.sand.update(dt);R.display(dt);scope.draw();
    worldAge+=dt;tickHud();schedule();
}
function unlock(){
    if(document.pointerLockElement)document.exitPointerLock();
}
function wheel(e){
    if(!active||panel||table.active||chalk?.active||scope?.active)return;e.preventDefault();stopTour();
    if(sim.inspecting){sim.examLength=T.MathUtils.clamp(sim.examLength*Math.exp(e.deltaY*.0017),.275,1.18);return;}
    sim.nativeFov=T.MathUtils.clamp(sim.nativeFov*Math.exp(e.deltaY*.0011),26,106);
}
function keydown(e){
    if(loading||e.metaKey||e.ctrlKey||e.altKey)return;
    let key=e.code;
    if(panel==='classcard'&&key==='KeyE'){if(!e.repeat)setPopup();return;}
    if(key==='Escape'){
        if(climate?.opened){climate.fold();return;}
        if(panel)setPopup();
        else if(sim?.inspecting)sim.inspect();
        else if(table?.active)table.exit();
        else if(touring)stopTour();
        else if(track?.active)track.cancel();
        else if(!showHud){showHud=true;hud.classList.remove('minimal');}
        return;
    }
    if(!active&&key==='Enter'&&!panel&&!e.repeat&&e.target.tagName!=='BUTTON'){e.preventDefault();go();return;}
    if(['KeyM','KeyH'].includes(key)){if(!e.repeat)command(key==='KeyM'?'map':'settings');return;}
    if(!active||panel)return;
    if(key==='Tab'){unlock();return;}
    if(key==='KeyN'&&!e.repeat){endRoute();return;}
    if(key==='KeyP'&&!e.repeat){showHud=!showHud;hud.classList.toggle('minimal',!showHud);return;}
    if(key==='KeyI'&&!e.repeat&&!e.target?.matches?.('input,textarea,select,[contenteditable]')){cameraMode();return;}
    if(key==='KeyK'&&!e.repeat&&!sim?.piano?.active){photograph();return;}
    if(key==='KeyU'&&!e.repeat){if(climate.opened)climate.fold();sunClock.show();return;}
    if(key==='KeyY'&&!e.repeat){if(!sim.piano.active&&!sim.sand.active)climate.show();return;}
    if(key==='KeyV'&&!e.repeat){command('weather');return;}
    if(table.active){
        if(key==='KeyE'&&!e.repeat)table.exit();
        if(key==='Space'){e.preventDefault();if(!e.repeat)table.hit();}
        return;
    }
    if(touring&&['ArrowRight','Enter'].includes(key)){if(!e.repeat)nextTour();return;}
    if((key==='KeyZ'||key==='KeyX')&&isHeldBall()){
        sim.keys[key]=true;e.preventDefault();return;
    }
    if(highKeys.has(key)){
        stopTour();sim.keys[key]=true;e.preventDefault();
        if(!e.repeat&&key==='Space')sim.jump();return;
    }
    if(e.repeat)return;
    if(key==='KeyE'){command('use');return;}
    if(key==='KeyF'){command('fly');return;}
    if(key==='KeyG'){command('tour');return;}
    if(key==='KeyR'){track?.cancel();sim.resetNearby();return;}
    if(key==='KeyT'){sim.charge(true);return;}
    if(key==='KeyB'&&sim.riding){command('bell');return;}
    if(key==='KeyJ'){command('sport');return;}
    if(key==='KeyL'){
        if(document.pointerLockElement)unlock();else lock();
    }
}
function lock(){
    if(!coarse&&active&&!panel&&!table.active&&canvas.requestPointerLock){
        try{canvas.requestPointerLock()?.catch(()=>notice('拖动画面也可以转向'));}catch{}
    }
}
function interactStart(e){
    if(!active||panel)return;
    e.preventDefault();canvas.focus({preventScroll:true});stopTour();
    if(table.active){
        if(e.button===0)table.hit();
        if(!document.pointerLockElement)table.pointer(e.clientX/innerWidth,e.clientY/innerHeight);
        return;
    }
    if(e.button===2){sim.zoom=true;return;}
    if(e.button!==0)return;
    if(e.pointerType!=='touch'&&sim.holding&&!sim.inspecting){sim.charge(true);return;}
    if(!document.pointerLockElement){
        canvas.setPointerCapture(e.pointerId);
        pointers.set(e.pointerId,[e.clientX,e.clientY]);
        if(pointers.size>1){const [a,b]=Array.from(pointers.values());pinch=Math.hypot(a[0]-b[0],a[1]-b[1]);}
        mouse=e.pointerId;
    }
}
function motion(e){
    if(!active||panel)return;
    if(table.active){
        if(document.pointerLockElement)table.move(e.movementX,e.movementY);
        else table.pointer(e.clientX/innerWidth,e.clientY/innerHeight);
        return;
    }
    if(document.pointerLockElement===canvas){if(!touring)sim.look(e.movementX,e.movementY);return;}
    if(!pointers.has(e.pointerId))return;
    const previous=pointers.get(e.pointerId);
    pointers.set(e.pointerId,[e.clientX,e.clientY]);
    if(pointers.size>=2){
        const [a,b]=Array.from(pointers.values()),delta=Math.hypot(a[0]-b[0],a[1]-b[1]);
        if(delta>8&&pinch>8&&sim.inspecting)sim.examLength=T.MathUtils.clamp(sim.examLength*pinch/delta,.275,1.18);
        else if(delta>8&&pinch>8)sim.nativeFov=T.MathUtils.clamp(sim.nativeFov*pinch/delta,26,106);
        pinch=delta;return;
    }
    const f=e.pointerType==='touch'?1.93:1.43;
    sim.look((e.clientX-previous[0])*f,(e.clientY-previous[1])*f);
}
function pointerEnd(e){
    if(!sim)return;
    pointers.delete(e.pointerId);
    if(e.button===2)sim.zoom=false;
    if(sim.charging&&e.button===0&&e.pointerType!=='touch')sim.charge(false,sideSpin());
    if(!pointers.size)mouse=null;
}
function touchActions(){
    const stick=$('stick'),knob=stick.firstElementChild;
    let pointer=null;
    const slide=e=>{
        if(e.pointerId!==pointer)return;
        let r=stick.getBoundingClientRect(),x=e.clientX-r.left-r.width*.5,y=e.clientY-r.top-r.height*.5;
        let n=Math.max(Math.hypot(x,y),37);
        knob.style.transform='translate('+x*37/n+'px,'+y*37/n+'px)';
        sim.stick.x=x/n;sim.stick.y=-y/n;sim.keys.Run=n>50;
    };
    stick.onpointerdown=e=>{stick.setPointerCapture(e.pointerId);pointer=e.pointerId;slide(e);};
    stick.onpointermove=slide;
    stick.onpointerup=stick.onpointercancel=()=>{pointer=null;sim.stick.x=0;sim.stick.y=0;sim.keys.Run=false;knob.style.transform='none';};
    for(let [id,key] of [['mobUp','Space'],['mobDown','KeyC'],['mobThrow','KeyT']]){
        let b=$(id);
        b.onpointerdown=e=>{
            b.setPointerCapture(e.pointerId);e.stopPropagation();
            if(key==='Space')sim.jump();
            if(key==='KeyT'){
                throwFinger={id:e.pointerId,x:e.clientX};sideDrag=0;sim.charge(true);
            }
            sim.keys[key]=true;
        };
        if(key==='KeyT')b.onpointermove=e=>{if(throwFinger?.id===e.pointerId)flick(e.clientX);};
        b.onpointerup=b.onpointercancel=e=>{
            if(key==='KeyT'){
                if(throwFinger?.id!==e.pointerId)return;
                if(e.type==='pointerup'){flick(e.clientX);sim.charge(false,sideSpin());}
                else {sim.charging=false;sim.power=0;}
                throwFinger=null;sideDrag=0;
            }
            sim.keys[key]=false;
        };
    }
}
window.addEventListener('keydown',keydown);
window.addEventListener('keyup',e=>{if(!sim)return;sim.keys[e.code]=false;if(e.code==='KeyT'&&!throwFinger)sim.charge(false,sideSpin());});
window.addEventListener('blur',()=>{sim?.quietInput();throwFinger=null;sideDrag=0;pointers.clear();last=0;});
window.addEventListener('focus',schedule);
document.addEventListener('visibilitychange',()=>{
    if(document.hidden){sim?.quietInput();sound.disable();if(raf)cancelAnimationFrame(raf);raf=0;}
    else if(active&&!panel){last=0;if(audioOn)sound.enable();schedule();}
});
canvas.addEventListener('dblclick',lock);
canvas.addEventListener('pointerdown',interactStart);
window.addEventListener('pointermove',motion);
window.addEventListener('pointerup',pointerEnd);
window.addEventListener('pointercancel',pointerEnd);
canvas.addEventListener('contextmenu',e=>e.preventDefault());canvas.addEventListener('wheel',wheel,{passive:false});
document.addEventListener('pointerlockchange',()=>{pointers.clear();sim?.quietInput();if(document.pointerLockElement)notice('Esc 释放鼠标 · M 查看地图');});
function wake(){
    lastEdit=clock();
    if(limitTimer){clearTimeout(limitTimer);limitTimer=0;schedule();}
}
for(const e of ['pointermove','keydown','wheel','pointerdown','focus'])window.addEventListener(e,wake,{passive:true});
initButtons();touchActions();
sunClock=installSun({renderer:()=>R,active:()=>active,start:()=>go(),close:()=>setPopup(),select:setPeriod});
climate=installClimate({renderer:()=>R,active:()=>active,start:()=>go(),close:()=>setPopup(),sun:()=>sunClock,period:setPeriod,wake});
const direct=new URLSearchParams(location.search);
if(direct.has('go')&&(direct.get('go')==='tour'||guide.index[direct.get('go')])){
    audioOn=false;
    if(/^[0-3]$/.test(direct.get('q')??''))q=+direct.get('q');
    if(periods.includes(direct.get('mode')))mode=direct.get('mode');
    if(direct.get('go')==='tour')startTour();else go(direct.get('go'));
}
