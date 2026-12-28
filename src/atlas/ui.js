import {category,clusters,mapBadges,mapPoint,neighbors,project,RAD} from './geometry.mjs';
import {icon,setIcon} from './icons.js';

export const $=id=>document.getElementById(id),pad=n=>String(n).padStart(2,'0');
export const times={day:'白昼',gold:'夕照',blue:'暮蓝',rain:'雨后'};
const make=(tag,content,cls)=>{
  const n=document.createElement(tag);
  if(content)n.textContent=content;
  if(cls)n.className=cls;
  return n;
};
export function toggle(button,value){button.setAttribute('aria-pressed',String(value))}
function current(btn,value){btn.setAttribute('aria-current',String(value))}
const keys=[
  ['环视与缩放','拖动 · 滚轮或双指'],
  ['前后机位','←  /  →'],
  ['左右环视','Shift + ←  /  →'],
  ['抬头与低头','↑  /  ↓'],
  ['放大与缩小','+  /  −'],
  ['恢复机位','R'],
  ['自动慢转','空格'],
  ['漫游路线','T'],
  ['校园地图 · 机位目录','M  /  L'],
  ['复制当前视角地址','B'],
  ['切换光线与天气','weather'],
  ['附近机位','P'],
  ['全屏查看','F'],
  ['隐藏或显示界面','轻点画面 · H'],
  ['重建说明 · 操作指南','I  /  ?'],
  ['退出当前面板','Esc']
];
// Some source notes also describe walking interactions in the companion 3D model.
function note(v){
  const text=({
    arrival:'穿过门廊，前方是喷泉与校园中轴。',
    bridge:'连桥两端分别接入教学区和厚德楼。',
    gate:'校名金属字按正门实景描出轮廓。薄挑檐下有斜撑。',
    spring:'北门航拍能看到方池与水柱。喷头数量和喷水高度按照片估计。',
    lesson:'黑板中间的大屏参考教室实拍，课件按高中课程内容编写。',
    lesson_light:'黑板前和课桌上方都装有吊灯。开关位置按空间估计。',
    lesson_book:'浅木纹桌面与灰色包边参考实拍，书名、封面和课文为场景创作。',
    hoops:'地板颜色、伸缩看台和幕布参考毕业典礼实景。',
    football:'足球场的球门和标线按场地比例估算。'
  })[v.id]||v.note||'';
  return (text.match(/[^。！？]+[。！？]?/g)||[]).filter(s=>!/(按键|按下|鼠标|靠近|落座|拿起|拾取|操作|推开|可坐|可开|可拉|可移动|可翻|可踢|可投|可点击|按 E|向前走|可以进入|可进)/.test(s)).join('').trim();
}
function excerpt(v){
  const all=note(v);
  if(!all)return '';
  if(all.length<=40)return all;
  const sentence=all.match(/^[^。！？]*[。！？]?/)[0];
  return sentence.length<=45?sentence:'';
}
export function buildUI(data,actions){
  const {views,routes}=data;
  const drawer=$('drawer'),catalog=$('catalog'),entries=$('entries'),plan=$('plan'),info=$('info');
  const lights=[...document.querySelectorAll('[data-light]')];
  const chapters=routes.filter(r=>r.type==='chapter');
  const filters=['本路线','全部',...chapters.map(r=>r.title)];
  let idx=0,group='全部',activeTab='',ray,links=[],visibleLinks=true,angle=0,lastPose;
  let route=routes[0],segments=[],captionBounds;
  document.querySelectorAll('[data-icon]').forEach(b=>setIcon(b,b.dataset.icon));
  $('license').textContent='three.js\n'+data.license;
  let weatherKeys;
  for(const [description,key] of keys){
    const field=make('dd',key);
    if(key==='weather')weatherKeys=field;
    $('shortcuts').append(make('dt',description),field);
  }
  const go=i=>{drawer.close();actions.go(i)};
  function entry(i,number=i+1){
    const v=views[i],b=make('button','','entry'),box=make('span');
    current(b,i===idx);b.dataset.view=v.id;
    if(v.thumb){
      const img=make('img','','cover');
      img.alt='';img.loading='lazy';img.decoding='async';img.src='data:image/jpeg;base64,'+v.thumb;
      b.append(img);
    }
    box.append(make('small',pad(number)+'   /   '+(v.area||category(v))),make('strong',v.title));
    b.append(box,icon(i===idx?'here':'go'));
    b.onclick=()=>go(i);
    return b;
  }
  function filter(name,showActive=false){
    group=name;
    [...$('filters').children].forEach((b,i)=>current(b,filters[i]===name));
    const matches=group==='本路线'?
      route.items.map((i,n)=>entry(i,n+1)):
      views.map((v,i)=>group==='全部'||group===category(v)?entry(i):null).filter(Boolean);
    entries.replaceChildren(...matches);
    const active=showActive&&entries.querySelector('[aria-current=true]');
    entries.scrollTop=active?Math.max(0,active.offsetTop-entries.offsetTop-(entries.clientHeight-active.offsetHeight)/2):0;
  }
  for(const name of filters){
    const b=make('button',chapters.find(r=>r.title===name)?.short||name);
    if(name==='本路线')b.id='routeFilter';
    b.title=name;
    b.onclick=()=>filter(name);$('filters').append(b);
  }
  function showRoutes(){
    const cards=$('routeCards');
    const covers={all:'overall',essentials:'class_front',schoolday:'track',architecture:'teach_bridge',
      gate:'name',teaching:'class_review',science:'museum',arts:'atelier',sport:'hoops',life:'dine',sky:'roofs'};
    cards.replaceChildren();
    let previousType;
    for(const r of routes){
      const section=r.type==='chapter'?'分区参观':'全校与主题路线';
      if(r.type==='chapter'&&r.items.length<2)continue;
      if(section!==previousType){cards.append(make('h3',section));previousType=section}
      const active=route.id===r.id,b=make('button','','journey');
      b.dataset.route=r.id;current(b,active);
      const first=views[r.items[0]],last=views[r.items.at(-1)];
      const summary=make('span','','routeCardBody'),line=make('span','','line');
      line.append(make('strong',r.title),make('small',r.items.length+' 站'));
      const stops=r.items.length<3?r.items.map(i=>views[i].title).join(' → '):
        [first.title,views[r.items[Math.floor(r.items.length/2)]].title,last.title].join(' → ');
      const description=r.type==='all'?chapters.map(c=>c.short).join(' · '):
        r.items.length>=5&&r.description?r.description:stops;
      summary.append(line,make('span',description,'routeBlurb'));
      const lead=r.items.find(i=>views[i].thumb&&views[i].id===covers[r.id])??
        r.items.find(i=>views[i].thumb);
      if(lead!==undefined){
        const cover=make('img','','cover');cover.alt='';cover.loading='lazy';
        cover.src='data:image/jpeg;base64,'+views[lead].thumb;b.append(cover);
      }
      b.append(summary,icon(active?'here':'go'));
      b.title='从'+first.title+'开始';
      b.onclick=()=>{drawer.close();actions.route(r)};
      cards.append(b);
    }
  }
  function baseMap(value){
    plan.classList.toggle('plain',value);
    toggle($('mapBase'),value);
    $('mapBase').textContent=value?'看机位':'看底图';
  }
  $('mapBase').onclick=()=>baseMap(!plan.classList.contains('plain'));
  function drawMap(){
    const markers=$('markers'),width=$('plan').querySelector('.mapbox').clientWidth||360;
    const groups=clusters(views,idx,Math.max(25,32*360/width),route.items);
    const badges=mapBadges(groups,data.labels,width);
    const points=route.type==='all'?'':route.items.map(i=>{
      const p=mapPoint(views[i]);return p.x+','+p.y;
    }).join(' ');
    $('journeyLine').querySelectorAll('polyline').forEach(p=>p.setAttribute('points',points));
    $('routeMapNote').hidden=!points;
    markers.replaceChildren();
    $('leaders').replaceChildren();
    function pick(g,button,scroll){
      markers.querySelector('.pick')?.classList.remove('pick');
      button.classList.add('pick');
      const items=g.items.map(i=>entry(i,route.items.indexOf(i)+1));
      $('locations').replaceChildren(...items);
      $('mapHint').textContent=(g.edge?'图外':route.type==='all'?'所选区域':route.short)+' · '+g.items.length+' 个机位';
      $('mapHint').title=g.edge?'图外机位标在图边':'';
      if(scroll){
        const target=items[0].getBoundingClientRect(),box=plan.getBoundingClientRect();
        if(target.bottom>box.bottom)plan.scrollTop+=Math.min(target.bottom-box.bottom+14,Math.max(0,button.getBoundingClientRect().top-box.top-24));
      }
    }
    for(const [i,g] of groups.entries()){
      const active=i===0,b=make('button',g.items.length===1?'':String(g.items.length),'marker'+(active?' active':'')+(g.items.length===1?' single':''));
      const {x,y}=badges[i];
      if(x!==g.x||y!==g.y){
        for(const [tag,attributes] of [['line',{x1:g.x,y1:g.y,x2:x,y2:y}],['circle',{cx:g.x,cy:g.y,r:.9}]]){
          const element=document.createElementNS('http://www.w3.org/2000/svg',tag);
          for(const [key,value] of Object.entries(attributes))element.setAttribute(key,value);
          $('leaders').append(element);
        }
      }
      b.style.left=x/3.6+'%';b.style.top=y/4.28+'%';
      b.title=g.items.map(i=>views[i].title).join(' · ');
      b.setAttribute('aria-label',b.title);
      b.onclick=()=>pick(g,b,true);
      if(active){
        ray=make('span','','ray');ray.style.transform='rotate('+angle+'rad)';b.append(ray);
      }
      markers.append(b);
      if(active)pick(g,b,false);
    }
  }
  function open(tab,guide=false){
    const sections={routes:$('journeys'),list:catalog,map:plan,info};
    activeTab=tab;
    for(const [key,node] of Object.entries(sections)){
      node.hidden=tab!==key;current($('tab-'+key),key===tab);
    }
    if(!drawer.open)drawer.showModal();
    if(drawer.contains(document.activeElement)&&document.activeElement.id.startsWith('tab-'))$('tab-'+tab).focus({preventScroll:true});
    sections[tab].scrollTop=0;
    if(tab==='list')filter(route.type!=='all'?'本路线':category(views[idx])===group?group:'全部',true);
    if(tab==='map'){baseMap(false);drawMap()}
    if(tab==='routes')showRoutes();
    if(tab==='info'){
      $('bookmarkResult').textContent='可在本机浏览器收藏当前视角';
      $('bookmarkAddress').hidden=true;
    }
    if(guide)$('guide').scrollIntoView({block:'start'});
  }
  drawer.addEventListener('click',e=>{
    if(e.target===drawer&&e.clientX<drawer.getBoundingClientRect().left)drawer.close();
  });
  drawer.addEventListener('close',()=>{activeTab='';actions.refresh()});
  $('close').onclick=()=>drawer.close();
  for(const key of ['routes','map','list','info'])$('tab-'+key).onclick=()=>open(key);
  $('routes').onclick=()=>open('routes');
  $('list').onclick=()=>open('list');
  $('map').onclick=$('compass').onclick=()=>open('map');
  $('about').onclick=$('evidence').onclick=()=>open('info');
  $('help').onclick=()=>open('info',true);
  $('prev').onclick=()=>actions.step(-1);$('next').onclick=()=>actions.step(1);
  for(const c of chapters){
    const b=make('button',c.short);
    b.style.setProperty('--stops',c.items.length);
    b.dataset.chapter=c.id;
    b.title=c.title+' · '+c.items.length+' 站';
    b.onclick=()=>actions.go(c.items[0]);
    $('chapters').append(b);
  }
  function setRoute(next){
    route=next;
    $('routeFilter').hidden=route.type==='all';
    const n=filters.length-Number($('routeFilter').hidden);
    $('filters').style.setProperty('--columns',n);
    $('filters').style.setProperty('--compact',n<=4?n:n===9?3:Math.ceil(n/2));
    const long=route.type==='all'&&views.length>16&&chapters.length>1;
    $('chapters').hidden=!long;
    document.documentElement.classList.toggle('chaptered',long);
    $('prev').disabled=$('next').disabled=route.items.length===1;
    $('count').textContent=pad(route.items.length);
    $('routes').querySelector('span').textContent=route.type==='all'?'漫游路线':route.short+'路线';
    $('progress').replaceChildren();
    segments=route.items.map((i,pos)=>{
      const b=make('button'),v=views[i];
      b.dataset.view=v.id;
      b.dataset.lights=Object.keys(v.variants).join(' ');
      b.title=pad(pos+1)+' · '+v.title;b.tabIndex=-1;
      b.setAttribute('aria-label',b.title);
      b.onclick=()=>actions.go(i);
      $('progress').append(b);return b;
    });
  }
  setRoute(route);
  for(const light of lights)light.onclick=()=>actions.light(light.dataset.light);
  function setLinks(value){
    visibleLinks=value;
    // Project before revealing the layer. Otherwise a dormant, offscreen link
    // can briefly sit at (0,0) and steal a click from a visible destination.
    if(value&&lastPose)projectLinks(...lastPose);
    $('links').hidden=!value;toggle($('pins'),value);actions.refresh();
  }
  $('pins').onclick=()=>setLinks(!visibleLinks);
  function update(index,time,width,height,software,journey){
    if(journey!==route)setRoute(journey);
    idx=index;
    const v=views[idx],pos=route.items.indexOf(idx),n=route.items.length;
    const before=views[route.items[(pos+n-1)%n]],after=views[route.items[(pos+1)%n]];
    $('prev').title='上一站 · '+before.title+'  ←';
    $('next').title='下一站 · '+after.title+'  →';
    $('toNext').textContent=n>1?'下一站  '+after.title:'';
    $('trail').textContent=route.type==='all'?'':route.title;
    $('title').textContent=v.title;
    document.title=v.title+' · 洛阳二高 · 全景校园';
    $('area').textContent=v.area||category(v);
    $('index').textContent=pad(pos+1);
    $('brief').textContent=excerpt(v);
    $('detail').textContent=note(v);
    $('detail').hidden=!note(v);
    $('infotitle').textContent=v.title;
    $('infoarea').textContent=pad(pos+1)+'  /  '+pad(n)+' · '+(v.area||category(v));
    $('lighting').textContent=times[time]+' · '+width+' × '+height;
    $('rendering').textContent='Blender Cycles 离线渲染的 360° 全景。光线和天气为模拟效果。拖动可从固定机位环视，画面中的箭头指向附近机位，可直接跳转。地图中朱红色圆点标出当前位置，扇形表示朝向。'+(software?'当前浏览器采用软件绘制，显示分辨率已调低。':'');
    $('status').textContent=route.title+'，第 '+(pos+1)+' 站，'+v.title+'，'+times[time];
    for(const b of lights){
      const key=b.dataset.light;
      b.disabled=!v.variants[key];b.hidden=b.disabled;
      b.title=times[key]+'  '+(Object.keys(times).indexOf(key)+1);
      toggle(b,key===time);
    }
    const available=Object.keys(times).flatMap((key,i)=>v.variants[key]?[i+1]:[]);
    weatherKeys.textContent=available.join('  /  ');
    weatherKeys.previousElementSibling.hidden=weatherKeys.hidden=
      document.querySelector('.lights').hidden=available.length<=1;
    segments.forEach((b,i)=>{current(b,i===pos);b.classList.toggle('past',i<pos)});
    [...$('chapters').children].forEach((b,i)=>current(b,chapters[i].items.includes(idx)));
    $('links').replaceChildren();lastPose=null;captionBounds=null;
    links=neighbors(views,idx,route.items).map(n=>{
      const to=views[n.i],b=make('button','','pin');
      b.hidden=true;
      b.dataset.view=to.id;
      b.append(icon('arrow'),make('span',to.title));
      b.setAttribute('aria-label','切换到'+to.title);
      b.onclick=()=>actions.go(n.i);$('links').append(b);
      return {...n,b};
    });
    $('pins').disabled=!links.length;
    if(drawer.open)open(activeTab);
  }
  function projectLinks(w,h,yaw,pitch,tx,ty){
    lastPose=[w,h,yaw,pitch,tx,ty];
    angle=yaw;
    // Geographic north is 151.7 degrees counterclockwise from campus +Y on map.svg.
    const deg=-151.7-yaw/RAD;
    $('needle').setAttribute('transform','rotate('+deg+')');
    $('north').setAttribute('transform','rotate('+(-deg)+' 0 -19)');
    if(ray)ray.style.transform='rotate('+angle+'rad)';
    if(!visibleLinks||$('tour').classList.contains('clean'))return;
    captionBounds??=$('caption').getBoundingClientRect();
    const small=w<=530,margin=small?17:32,spots=[];
    const top=w<=610?128:h<510?80:118;
    const bottom=h-(small?158:h<510?112:204);
    for(const l of links){
      const pos=project(l.bearing-yaw,l.alt,pitch,tx,ty);
      const x=pos&&pos[0]*w,y=pos&&pos[1]*h;
      const reach=Math.min(small?77:99,(small?5.9:6.5)*views[l.i].title.length+29);
      const ok=pos&&spots.length<(small?1:2)&&x>margin+reach&&x<w-margin-reach&&y>top&&y<bottom&&
        (x-reach>captionBounds.right+12||y<captionBounds.top-32)&&
        !spots.some(s=>Math.abs(s.x-x)<reach+s.reach+18&&Math.abs(s.y-y)<58);
      l.b.hidden=!ok;
      if(ok){
        l.b.style.transform='translate3d('+x.toFixed(1)+'px,'+y.toFixed(1)+'px,0) translate(-50%,-50%)';
        spots.push({x,y,reach});
      }
    }
  }
  return {open,update,projectLinks,resizeMap(){captionBounds=null;if(drawer.open&&activeTab==='map')drawMap()}};
}
