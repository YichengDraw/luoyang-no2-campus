import {PI,RAD,wrap,clamp,pose,lens} from './geometry.mjs';
import {PITCH_LIMIT as maxPitch,ZOOM_MIN,ZOOM_MAX,destination,fragment,localAddress} from './address.mjs';
import {createViewer,decode} from './viewer.js';
import {setIcon} from './icons.js';
import {$,buildUI,times,toggle} from './ui.js';

const data=JSON.parse($('data').textContent),{views,routes}=data;
$('data').remove();
const host=$('viewport'),root=document.documentElement,drawer=$('drawer'),tour=$('tour');
const reduce=matchMedia('(prefers-reduced-motion: reduce)');
const pointers=new Map();
const viewer=createViewer(host,refresh);
const ui=buildUI(data,{go,step,light,refresh,route:startRoute});
const state=root.dataset;
state.renderer=viewer.type;
state.package=data.split?'split':'single';
let current=-1,pending=-1,period='',preference='day',ticket=0;
let request,failed=-1,journey=routes[0],requestedRoute=journey,photoSize,requestedLook;
let w=1,h=1,requested=0,last=0,transition=0,relight=false,auto=false;
let view,tx=1,ty=1,yaw=0,pitch=0,zoom=1,goalYaw=0,goalPitch=0,goalZoom=1,vx=0,vy=0;
let toastTimer,loadTimer,hideTimer,dragStart,previous,pinched=false;
function toast(text,ms=1950){
  clearTimeout(toastTimer);
  $('toast').textContent=text;$('toast').hidden=false;
  toastTimer=setTimeout(()=>$('toast').hidden=true,ms);
}
function refresh(){
  if(!requested&&!document.hidden)requested=requestAnimationFrame(frame);
}
function frame(now){
  requested=0;
  if(current<0)return;
  const dt=last?clamp((now-last)/1000,.001,.05):1/60;last=now;
  const spin=auto&&!drawer.open&&!pointers.size;
  if(spin)goalYaw+=dt*RAD*2.65;
  if(!pointers.size&&Math.abs(vx)+Math.abs(vy)>1e-4){
    goalYaw+=vx*dt;goalPitch+=vy*dt;
    const friction=Math.exp(-dt*6.9);vx*=friction;vy*=friction;
  }
  goalPitch=clamp(goalPitch,-maxPitch,maxPitch);
  const a=reduce.matches?1:1-Math.exp(-dt*(pointers.size?54:13.8));
  yaw+=a*(goalYaw-yaw);pitch+=a*(goalPitch-pitch);zoom+=a*(goalZoom-zoom);
  if(Math.abs(yaw)>PI){const offset=yaw-wrap(yaw);yaw-=offset;goalYaw-=offset}
  const moving=Math.abs(goalYaw-yaw)+Math.abs(goalPitch-pitch)+Math.abs(goalZoom-zoom)>1e-5;
  if(!moving){yaw=goalYaw;pitch=goalPitch;zoom=goalZoom}
  [tx,ty]=lens(view.fov,w/h,zoom);
  const progress=transition?clamp((now-transition)/(relight?590:435),0,1):1;
  if(progress>=1)transition=0;
  viewer.draw([yaw,pitch,tx,ty],progress*progress*(3-2*progress),relight);
  ui.projectLinks(w,h,view.heading+yaw,pitch,tx,ty);
  state.yaw=yaw.toFixed(5);state.pitch=pitch.toFixed(5);state.zoom=zoom.toFixed(4);
  state.ready=transition||pending>=0?'loading':'true';
  if(moving||spin||transition||Math.abs(vx)+Math.abs(vy)>1e-4)refresh();
  else {
    last=0;
    if(!pointers.size&&pending<0&&failed<0)syncAddress();
  }
}
function resize(){
  const nextW=Math.max(1,host.clientWidth),nextH=Math.max(1,host.clientHeight);
  if(w===nextW&&h===nextH)return;
  w=nextW;h=nextH;viewer.resize(w,h);ui.resizeMap();refresh();
}
function preferred(i){
  const variants=views[i].variants;
  return variants[preference]?preference:Object.keys(variants)[0];
}
function step(delta){
  const route=pending>=0?requestedRoute:journey;
  const i=route.items.indexOf(pending>=0?pending:Math.max(current,0));
  go(route.items[(i+delta+route.items.length)%route.items.length],route);
}
function light(time){
  const i=pending>=0?pending:current;
  if(i<0)return;
  if(!views[i].variants[time]){toast('此机位未收录「'+times[time]+'」');return}
  preference=time;go(i,pending>=0?requestedRoute:journey);
}
function reset(){
  if(!view)return;
  stop();goalYaw=yaw-wrap(yaw);
  goalPitch=view.pitch;goalZoom=1;refresh();
}
function problem(i,key){
  failed=i;
  clean(false);
  $('problemTitle').textContent='未能载入「'+views[i].title+'」';
  $('problemText').textContent=data.split?
    '请把网页和名为“全景数据”的文件夹放在同一目录中。若收到的是压缩包，请先完整解压，再打开网页。':
    '请用浏览器打开完整的全景网页，或从目录选择另一个机位。';
  $('problemFile').textContent=data.split?'全景数据 / '+key+'.js':'';
  $('problemFile').hidden=!data.split;
  $('keep').hidden=current<0;
  $('loadProblem').hidden=false;
}
$('another').onclick=()=>ui.open('list');
$('keep').onclick=()=>{$('loadProblem').hidden=true;failed=-1;refresh()};
$('retry').onclick=()=>{if(failed>=0)go(failed,requestedRoute,requestedLook)};
function startRoute(route){
  go(route.items[0],route);
}
function commitRoute(){
  journey=requestedRoute;
  state.route=journey.id;state.position=String(journey.items.indexOf(current)+1);
  state.stops=String(journey.items.length);
  ui.update(current,period,photoSize[0],photoSize[1],viewer.type==='canvas2d',journey);
  syncAddress();
}
function syncAddress(){
  if(current<0)return;
  const hash=fragment(views[current],period,journey,{yaw,pitch,zoom});
  if(location.hash===hash)return;
  try{history.replaceState(null,'',localAddress(location,hash))}
  catch{try{history.replaceState(null,'',hash)}catch{}}
}
function restoreLook(look){
  stop();
  yaw=goalYaw=look.yaw;
  pitch=goalPitch=clamp(look.pitch,-maxPitch,maxPitch);
  zoom=goalZoom=look.zoom;
}
async function copyBookmark(){
  if(current<0||pending>=0)return;
  if(!drawer.open)ui.open('info');
  syncAddress();
  const hash=fragment(views[current],period,journey,{yaw,pitch,zoom});
  const field=$('bookmarkAddress'),feedback=$('bookmarkResult');
  field.value=localAddress(location,hash);
  try{
    await navigator.clipboard.writeText(field.value);
    feedback.textContent='已复制当前视角的本机地址';
    field.hidden=true;
  }catch{
    feedback.textContent='已选中地址，复制后即可保存';
    field.hidden=false;field.focus();field.select();
  }
}
async function go(i,route=journey,look=null){
  const time=preferred(i),v=views[i],serial=++ticket;
  requestedRoute=route.items.includes(i)?route:routes[0];
  requestedLook=look;
  request?.abort();request=null;
  $('loadProblem').hidden=true;failed=-1;
  pending=i;
  clearTimeout(loadTimer);
  if(current===i&&time===period){
    if(look){restoreLook(look);commitRoute()}
    else if(requestedRoute!==journey){commitRoute();reset()}
    $('loading').hidden=true;pending=-1;refresh();return;
  }
  state.ready='loading';
  request=new AbortController();
  loadTimer=setTimeout(()=>$('loading').hidden=false,225);
  try{
    const image=await decode(v.variants[time],data.split,request.signal,current>=0);
    if(serial!==ticket)return;
    const initial=current<0;
    relight=current===i;
    viewer.set(image);
    if(!relight){
      view=pose(v);yaw=goalYaw=0;
      pitch=goalPitch=clamp(view.pitch,-maxPitch,maxPitch);zoom=goalZoom=1;
      vx=vy=0;
    }
    if(look)restoreLook(look);
    current=i;period=time;pending=-1;
    transition=initial||reduce.matches||viewer.type==='canvas2d'?0:performance.now();
    state.camera=v.id;state.light=time;
    photoSize=[image.naturalWidth,image.naturalHeight];
    commitRoute();
    refresh();
  }catch(err){
    if(serial!==ticket)return;
    console.warn('全景载入失败',v.id,time,err);
    pending=-1;state.ready=current<0?'error':'true';
    problem(i,v.variants[time]);
  }finally{
    if(serial===ticket){request=null;clearTimeout(loadTimer);$('loading').hidden=true}
  }
}
function fromHash(){
  const target=destination(location,views,routes);
  preference=Object.keys(times).includes(target.light)?target.light:'day';
  if(target.missing)toast('此版本未收录该机位，已定位到路线起点',3200);
  if(drawer.open)drawer.close();
  go(target.index,target.journey,target.look);
}
function spin(value){
  vx=vy=0;auto=value;
  toggle($('spin'),auto);
  setIcon($('spin'),auto?'pause':'spin');
  $('spin').querySelector('span').textContent=auto?'暂停慢转':'自动慢转';
  $('spin').setAttribute('aria-label',auto?'暂停慢转':'自动慢转');
  $('spin').title=$('spin').getAttribute('aria-label')+'  空格';
  refresh();
}
function stop(){vx=vy=0;if(auto)spin(false)}
function magnify(ratio){
  if(!view)return;
  stop();
  goalZoom=clamp(goalZoom*ratio,ZOOM_MIN,ZOOM_MAX);
  refresh();
}
function turn(dx,dy){
  if(!view)return;
  stop();goalYaw+=dx*RAD;goalPitch+=dy*RAD;refresh();
}
function reveal(){
  tour.classList.remove('quiet');clearTimeout(hideTimer);
  if(tour.classList.contains('clean'))hideTimer=setTimeout(()=>tour.classList.add('quiet'),2100);
}
function clean(value){
  tour.classList.toggle('clean',value);
  tour.querySelectorAll('.decor').forEach(n=>n.inert=value);
  reveal();refresh();
  if(value)host.focus({preventScroll:true});
}
function toggleClean(){clean(!tour.classList.contains('clean'))}
function fullscreen(){return document.fullscreenElement||document.webkitFullscreenElement}
function checkFull(){
  const full=!!fullscreen();
  setIcon($('full'),full?'shrink':'expand');
  const label=full?'退出全屏':'全屏查看';
  $('full').title=label+'  F';$('full').setAttribute('aria-label',label);
  resize();
}
async function toggleFull(){
  try{
    if(fullscreen())await (document.exitFullscreen||document.webkitExitFullscreen).call(document);
    else await (root.requestFullscreen||root.webkitRequestFullscreen).call(root);
  }catch{toggleClean();toast('当前浏览器可轻点画面切换沉浸模式')}
}
function gesture(){
  const [a,b]=Array.from(pointers.values());
  return b?{x:(a.x+b.x)/2,y:(a.y+b.y)/2,d:Math.max(8,Math.hypot(a.x-b.x,a.y-b.y)),t:performance.now()}:
    {...a,d:0,t:performance.now()};
}
host.addEventListener('pointerdown',e=>{
  if(e.button!==0||pointers.size>=2||!view)return;
  host.focus({preventScroll:true});
  host.setPointerCapture(e.pointerId);
  pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
  previous=gesture();
  if(pointers.size===1){dragStart=previous;pinched=false;vx=vy=0}
  else{pinched=true;stop()}
  host.classList.add('dragging');
});
host.addEventListener('pointermove',e=>{
  if(!pointers.has(e.pointerId))return;
  pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
  const next=gesture(),dt=Math.max(.008,(next.t-previous.t)/1000);
  const dx=next.x-previous.x,dy=next.y-previous.y;
  if(next.d&&previous.d)magnify(next.d/previous.d);
  const rx=-2*dx*tx/w,ry=2*dy*ty/h;
  if(auto&&(Math.abs(dx)+Math.abs(dy)>0))spin(false);
  goalYaw+=rx;
  goalPitch=clamp(goalPitch+ry,-maxPitch,maxPitch);
  if(!pinched&&!reduce.matches){
    vx=.42*vx+.58*clamp(rx/dt,-2.6,2.6);
    vy=.42*vy+.58*clamp(ry/dt,-1.8,1.8);
  }
  previous=next;refresh();
});
function endPointer(e){
  if(!pointers.delete(e.pointerId))return;
  if(pointers.size){previous=gesture();return}
  host.classList.remove('dragging');
  const tap=e.type==='pointerup'&&!pinched&&Math.hypot(dragStart.x-e.clientX,dragStart.y-e.clientY)<5&&performance.now()-dragStart.t<370;
  if(tap||performance.now()-previous.t>80||e.type!=='pointerup')vx=vy=0;
  if(tap)toggleClean();
  refresh();
}
for(const type of ['pointerup','pointercancel','lostpointercapture'])host.addEventListener(type,endPointer);
host.addEventListener('wheel',e=>{
  e.preventDefault();
  const dy=e.deltaY*(e.deltaMode===1?17:e.deltaMode===2?300:1);
  magnify(Math.exp(-clamp(dy*(e.ctrlKey?.008:.00132),-.39,.39)));
},{passive:false});
document.addEventListener('pointermove',()=>{if(tour.classList.contains('clean'))reveal()},{passive:true});
document.addEventListener('keydown',e=>{
  // Store the current direction even if the browser's bookmark shortcut is
  // used while the panorama is in motion. The browser still handles the key.
  if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='d'&&pending<0&&failed<0)syncAddress();
  if(e.metaKey||e.ctrlKey||e.altKey||drawer.open)return;
  if(e.key===' '&&e.target.matches('button:focus-visible'))return;
  switch(e.key.toLowerCase()){
    case 'arrowright':e.shiftKey?turn(10,0):step(1);break;
    case 'arrowleft':e.shiftKey?turn(-10,0):step(-1);break;
    case 'arrowup':turn(0,8);break;
    case 'arrowdown':turn(0,-8);break;
    case '+':case '=':magnify(1.22);break;
    case '-':case '_':magnify(1/1.22);break;
    case 'r':case '0':reset();break;
    case ' ':spin(!auto);break;
    case 'f':toggleFull();break;
    case 'm':ui.open('map');break;
    case 't':ui.open('routes');break;
    case 'l':ui.open('list');break;
    case 'i':ui.open('info');break;
    case 'b':copyBookmark();break;
    case '?':ui.open('info',true);break;
    case 'p':$('pins').click();break;
    case 'h':toggleClean();break;
    case 'escape':clean(false);break;
    case '1':case '2':case '3':case '4':light(Object.keys(times)[+e.key-1]);break;
    default:return;
  }
  e.preventDefault();
});
$('spin').onclick=()=>spin(!auto);
$('plus').onclick=()=>magnify(1.25);
$('minus').onclick=()=>magnify(.8);
$('reset').onclick=reset;
$('clean').onclick=$('reveal').onclick=toggleClean;
$('full').onclick=toggleFull;
$('bookmark').onclick=copyBookmark;
for(const name of ['fullscreenchange','webkitfullscreenchange'])document.addEventListener(name,checkFull);
window.addEventListener('hashchange',fromHash);
window.addEventListener('resize',resize);
document.addEventListener('visibilitychange',()=>{
  if(document.hidden){cancelAnimationFrame(requested);requested=0;last=0}
  else refresh();
});
resize();
fromHash();
