'use strict';
const $=id=>document.getElementById(id), $$=s=>[...document.querySelectorAll(s)], enc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
const paths={
 walk:'M14.6 4.2a1.7 1.7 0 1 1-3.4 0 1.7 1.7 0 1 1 3.4 0M6 12l1-3 5-2 3 4 4 1M12 7l-2 7 4 2 1 5M10 14l-2 4-3 3',
 play:'M6 3.7v16.6L20 12Z',tour:'M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3ZM9 3v15M15 6v15',
 pano:'M3 7c4 3 14 3 18 0v10c-4 3-14 3-18 0ZM3 7c0-4 18-4 18 0M9 14l3-2 3 2M12 12v9',
 day:'M17 12a5 5 0 1 0-10 0 5 5 0 0 0 10 0M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.4 1.4M17.6 17.6L19 19M5 19l1.4-1.4M17.6 6.4L19 5',
 gold:'M7 15a5 5 0 0 1 10 0M2 15h20M5 19h14M12 3v3M4 7l2 2M20 7l-2 2',
 blue:'M20 16A9 9 0 0 1 8 4a9 9 0 1 0 12 12ZM17 3v6M14 6h6',
 rain:'M6 15a4 4 0 0 1 1-8 6 6 0 0 1 11 1 3.5 3.5 0 0 1 0 7H6M8 18l-1 3M13 18l-1 3M18 18l-1 3',
 down:'M5 9l7 7 7-7',up:'M12 20V4m-7 7 7-7 7 7',prev:'M14.5 5 7.5 12l7 7',next:'M5 12h14m-7-7 7 7-7 7',out:'M5 19 19 5M6 5h13v13',save:'M12 3v12M6 9l6 6 6-6M3 16v4h18v-4',
 close:'M5 5l14 14M19 5 5 19',zoom:'M17 10.5a6.5 6.5 0 1 1-13 0 6.5 6.5 0 1 1 13 0M15 15l6 6M10.5 7.5v6M7.5 10.5h6',
 search:'M16.5 10a6.5 6.5 0 1 1-13 0 6.5 6.5 0 1 1 13 0M15 15l6 6'
};
const icon=k=>'<svg viewBox="0 0 24 24" aria-hidden="true" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.65" fill="'+(k==='play'?'currentColor':'none')+'"><path d="'+paths[k]+'"/></svg>';
$$('[data-icon]').forEach(b=>b.innerHTML=icon(b.dataset.icon));
const land=$('scenery'), viewById=new Map(C.views.map(v=>[v.id,v])),lights=Object.keys(C.lights);
const pano=(id,k)=>{const list=C.spheres[id]||[];return list.length?'全景校园/全景校园.html#'+id+'/'+(list.includes(k)?k:list[0]):'全景校园/全景校园.html'};
const play=(id,k)=>'自由漫游.html?go='+id+'&mode='+k;
const thumb=(v,k,big=false)=>'校园图集/预览/'+(big?'cover-':'')+v.id+'-'+k+'.webp';
const fallback=C.views[0], gate=viewById.get('gate_wide')||fallback;
const defaultLight=v=>v.file.day?'day':Object.keys(v.file)[0];
function switcher(box,available,current,change){
    box.replaceChildren();
    for(let k of lights)if(available[k]){
        const b=document.createElement('button');b.type='button';b.dataset.k=k;
        b.innerHTML='<span data-icon="'+k+'">'+icon(k)+'</span><span>'+C.lights[k]+'</span>';
        b.setAttribute('aria-pressed',String(current===k));b.onclick=()=>change(k);box.append(b);
    }
    box.hidden=box.id==='vLights'&&box.children.length===1;
}
function press(box,k){for(let b of box.children)b.setAttribute('aria-pressed',String(k===b.dataset.k));}
let choice,queued=0;
function light(k){
    choice=k;press($('period'),k);$('enter360').href=pano(gate.id,k);
    const tick=++queued;let im=land.querySelector('[data-scene="'+k+'"]');
    const show=()=>{if(tick===queued)for(const a of land.children)a.classList.toggle('lit',a===im)};
    if(!im){im=new Image();im.alt='';im.dataset.scene=k;im.decoding='async';im.onload=show;im.fetchPriority='high';im.src=thumb(gate,k,true);land.append(im)}
    if(im.complete)show();
}
choice=gate.file.gold?'gold':defaultLight(gate);switcher($('period'),gate.file,choice,light);light(choice);
const movie=$('movie'),poster=viewById.get('aerial_axis')||gate;
movie.poster=thumb(poster,poster.file.blue?'blue':defaultLight(poster),true);
function watch(at){
    if(at!==undefined){if(movie.readyState>=1)movie.currentTime=at;else movie.addEventListener('loadedmetadata',()=>{movie.currentTime=at},{once:true})}
    movie.play().catch(()=>{$('start').hidden=true;$('clock').textContent='请用下方的「打开原片」播放'});
}
const timing=x=>String(Math.floor(x/60)).padStart(2,'0')+':'+String(Math.floor(x%60)).padStart(2,'0');
for(const c of C.cuts){let b=document.createElement('button');b.innerHTML='<small>'+timing(c.time)+'</small>'+enc(c.name);b.onclick=()=>watch(c.time);$('cuts').append(b)}
$('start').onclick=()=>watch();
if(C.shots?.length){
    const spots=C.shots,pan=$('panHere'),walk=$('walkHere');
    let activeShot=-1;
    function follow(){
        const frame=Math.max(0,Math.min(spots[spots.length-1][1]-1,Math.floor(movie.currentTime*24+1e-5)));
        const j=spots.findIndex(s=>s[1]>frame);
        const [a,b,id,label,day,take]=spots[j];
        if(j!==activeShot){
            activeShot=j;
            $('inFrame').textContent=String(j+1).padStart(2,'0')+' / '+spots.length;
            $('placeTitle').textContent=label;
            $('filmLight').textContent=C.lights[day];
            pan.href=pano(id,day);pan.hidden=!C.spheres[id]?.length;
            walk.href=play(id,day);
        }
        if(take===10){
            const minutes=Math.round(590+343*(frame-a)/(b-a-1));
            $('filmLight').textContent='冬日 '+timing(minutes);
            walk.href=play(id,day)+'&weather=clear&date=2026-12-22&minute='+minutes+'&q=2';
        }
    }
    for(const kind of ['timeupdate','seeked','pause','play','loadedmetadata'])movie.addEventListener(kind,follow);
    for(const link of [walk,pan])link.addEventListener('click',()=>{movie.pause();follow()});
    $('onLocation').hidden=false;follow();
}
movie.addEventListener('play',()=>{$('start').hidden=true;$('clock').hidden=true});
movie.addEventListener('ended',()=>{$('start').hidden=false;$('clock').hidden=false});
movie.addEventListener('timeupdate',()=>C.cuts.forEach((c,i)=>$('cuts').children[i].setAttribute('aria-current',String(movie.currentTime>=c.time&&(!C.cuts[i+1]||movie.currentTime<C.cuts[i+1].time)))));
const activities=[
 ['spring','spring','迎宾广场','到池边调风看水花','day'],['lab_taps','lab_taps','实验室','试试三路水流','day'],['sandplay','sandplay','学生成长中心','布置沙盘','day'],
 ['chalk','chalk','求真楼 · 三层','在黑板写字','day'],['cradle','cradle','陈冬科技馆','放开牛顿摆','day'],['bike','bike','迎宾广场','骑车穿过桥下','gold'],
 ['lesson_book','lesson_book','求真楼 · 三层','翻开物理课本','day'],['circuit','circuit','物理实验室','接通串联电路','day'],['dorm_wash','dorm_wash','公寓 · 样板间','打开水龙头','day'],
 ['scope','scope','生物实验室','调焦看织物纤维','day'],['director','director','录播观摩室','切换教学镜头','day'],['sash','sash','求真楼 · 窗边','推开一扇窗','day'],
 ['satellite','satellite','卫星课堂','用手电带动风扇','day'],['gear','gear','陈冬科技馆','摇动齿轮画曲线','day'],['classcard','classcard','求真楼 · 走廊','查看示例课表','day'],
 ['piano','piano','艺术楼','坐到钢琴前','day'],['magnet','magnet','陈冬科技馆','带动钢球','day'],['tea','tea','教师发展中心','去水吧翻本书','day'],
 ['hoops','hoops','体育馆','投一次篮','gold'],['pingpong','pingpong','体育馆 · 二层','打乒乓球','day'],['track','track','田径场','跑一百米','day']];
for(let [id,key,room,text,k] of activities){
    const im=viewById.get(key)||viewById.get(({lab_taps:'chemistry',spring:'motto',sandplay:'growth',magnet:'museum',gear:'museum',lesson_book:'class_notes',cradle:'museum',satellite:'museum',classcard:'teach_corridor',tea:'staff_room',dorm_wash:'dorm',scope:'biology',director:'recording',pingpong:'hoops',piano:'art_room',bike:'axis'})[key])||fallback;if(!im.file[k])k=defaultLight(im);
    const a=document.createElement('a');a.className='tile';a.href=play(id,k);
    a.innerHTML='<img loading="lazy" decoding="async" alt="" src="'+thumb(im,k)+'"><div class="caption"><div><small>'+room+'</small><strong>'+text+'</strong></div><span data-icon="out">'+icon('out')+'</span></div>';
    $('activities').append(a);
}
const areas=[
 ['校门','gate_drone gate_wide wall gate arrival name motto spring houde_plaza bike axis bridge'],
 ['教学','teach_match teach_oblique purpose teach_ground teach_corridor teach_open teach_steps teach_bridge teach_terrace teach_loggia teach_court class_front class_notes class_window sash class_podium class_review lesson lesson_light lesson_book class_desk class_teacher chalk class_south recording director classcard vinyl affairs'],
 ['科技','houde meeting seminar prep faculty admin commons tea museum lab_entry gallery globe cradle gear magnet satellite vitrines orbit maker computer workshop laboratory circuit chemistry biology scope'],
 ['人文','art_court atelier music piano sancai reading stacks stackstair stackcafe lecture lecture_one lectern growth sandplay relax'],
 ['运动','gym gym_door gym_high arena assembly commencement hoops pingpong love track field_match stand_match field_wide football basket'],
 ['生活','dining food dine upstairs dorm dorm_room dorm_wash yaxian staff_room'],
 ['航拍','aerial_axis roofs overall returning']];
const areaOf=new Map(),sequence=[];
for(const [area,ids] of areas)for(const id of ids.split(' ')){areaOf.set(id,area);sequence.push(id)}
const rank=id=>sequence.includes(id)?sequence.indexOf(id):1000;
const all=C.views.slice().sort((a,b)=>rank(a.id)-rank(b.id)).flatMap(v=>lights.filter(k=>v.file[k]).map(k=>({v,k})));
let chosen='全部',entries=[],shown,idx,ready=false;
for(let name of ['全部',...areas.map(r=>r[0])]){
    let b=document.createElement('button');b.textContent=name;b.setAttribute('aria-pressed',String(chosen===name));b.onclick=()=>{chosen=name;for(const a of $('areas').children)a.setAttribute('aria-pressed',String(a===b));b.scrollIntoView({block:'nearest',inline:'nearest'});filter()};$('areas').append(b);
}
for(let k of lights){let op=document.createElement('option');op.value=k;op.textContent=C.lights[k];$('selectLight').append(op)}
function normalized(s){return s.toLowerCase().replace(/[\s，·。]/g,'')}
function filter(){
    let k=$('selectLight').value,term=normalized($('search').value);
    entries=all.filter(({v,k:t})=>(chosen==='全部'||areaOf.get(v.id)===chosen)&&(k==='all'||k===t)&&normalized(v.title+v.area+v.note+v.id+C.lights[t]).includes(term));
    const fr=document.createDocumentFragment();
    entries.forEach(({v,k},i)=>{
        const b=document.createElement('button');b.className='print';b.dataset.id=v.id;b.dataset.k=k;
        b.innerHTML='<span class="imageBox"><img loading="lazy" decoding="async" src="'+thumb(v,k)+'" alt=""></span><span class="meta"><b>'+enc(v.title)+'</b><small>'+C.lights[k]+'</small></span>';
        b.onclick=()=>open(i);fr.append(b);
    });
    if(!entries.length){let p=document.createElement('p');p.textContent='没有匹配的图。换个关键词，或选择全部区域和天色。';p.className='empty';fr.append(p)}
    $('matches').textContent=new Set(entries.map(e=>e.v.id)).size+' 个视角　·　'+entries.length+' 张';
    $('photos').replaceChildren(fr);
}
$('selectLight').onchange=filter;$('search').oninput=filter;filter();
const dialog=$('viewer'),stage=$('stage'),im=$('full');
let scale=1,x=0,y=0,modalSerial=0;
const clamp=(x,l,h)=>Math.max(l,Math.min(h,x));
function paint(){
    const r=stage.getBoundingClientRect(),w=r.width,h=r.height,s=Math.min(w/3,h/2)*scale;
    const mx=Math.max(0,(s*3-w)/2),my=Math.max(0,(s*2-h)/2);
    x=clamp(x,-mx,mx);y=clamp(y,-my,my);
    im.style.transform='translate3d('+x+'px,'+y+'px,0) scale('+scale+')';stage.classList.toggle('zoomed',scale>1);
    $('zoom').title=scale>1?'还原':'放大';
}
function zoom(t,px,py){const r=stage.getBoundingClientRect(),a=(px??r.x+r.width/2)-r.x-r.width/2,b=(py??r.y+r.height/2)-r.y-r.height/2;
    const old=scale;scale=clamp(t,1,8);x=a+(x-a)*scale/old;y=b+(y-b)*scale/old;paint()}
function show(v,k,keep=false){
    shown={v,k};const token=++modalSerial;
    const exact=entries.findIndex(e=>e.v===v&&e.k===k);
    if(exact>=0)idx=exact;
    $('num').textContent=String(idx+1).padStart(2,'0')+' / '+entries.length;
    if(keep)press($('vLights'),k);else switcher($('vLights'),v.file,k,t=>show(v,t,true));
    $('name').textContent=v.title+'　·　'+C.lights[k];$('note').textContent=v.note;
    $('raw').href=v.file[k];$('vGo').href=play(v.id,k);$('vSphere').href=pano(v.id,k);$('vSphere').hidden=!C.spheres[v.id]?.length;
    $('vSource').href='建模依据.html#'+v.id;
    im.alt=v.title+'　'+C.lights[k];im.src=thumb(v,k);stage.classList.add('waiting');
    if(!keep){scale=1;x=y=0;paint()}
    let hero=new Image();hero.onload=()=>{if(token===modalSerial){im.src=v.file[k];stage.classList.remove('waiting')}};hero.src=v.file[k];
    hero.onerror=()=>{if(token===modalSerial){stage.classList.remove('waiting');$('note').textContent='原图暂时无法读取。请把校园图集和本页一起保留。'}};
    $('prev').hidden=$('next').hidden=entries.length<2;
}
function open(i){if(!entries.length)return;
    idx=(i+entries.length)%entries.length;
    if(!dialog.open){movie.pause();dialog.showModal();document.body.classList.add('lock')}
    const {v,k}=entries[idx];show(v,k);
}
$('close').onclick=()=>dialog.close();$('next').onclick=()=>open(idx+1);$('prev').onclick=()=>open(idx-1);
dialog.addEventListener('close',()=>{document.body.classList.remove('lock');modalSerial++;im.removeAttribute('src');hands.clear()});
$('zoom').onclick=()=>zoom(scale>1?1:2.5);
document.addEventListener('keydown',e=>{
    if(!dialog.open||e.ctrlKey||e.metaKey)return;
    if(e.key==='ArrowLeft')open(idx-1);else if(e.key==='ArrowRight')open(idx+1);
    else if(e.key==='+'||e.key==='=')zoom(scale*1.45);
    else if(e.key==='-')zoom(scale/1.45);
    else if(e.key==='0')zoom(1);
    else if(/^[1-4]$/.test(e.key)&&shown.v.file[lights[+e.key-1]])show(shown.v,lights[+e.key-1],true);
    else return;e.preventDefault();
});
stage.onwheel=e=>{e.preventDefault();zoom(scale*Math.exp(-clamp(e.deltaY,-130,130)*.0028),e.clientX,e.clientY)};
stage.ondblclick=e=>zoom(scale>1?1:2.5,e.clientX,e.clientY);
window.addEventListener('resize',()=>{if(dialog.open)paint()});
const hands=new Map();let first,pinch=0,multi=false;
function span(){const [a,b]=hands.values();return Math.hypot(a.x-b.x,a.y-b.y)}
stage.onpointerdown=e=>{
    stage.setPointerCapture(e.pointerId);
    const p={x:e.clientX,y:e.clientY};hands.set(e.pointerId,p);
    if(hands.size===1){first=p;multi=false}
    if(hands.size===2){pinch=span();multi=true}
};
stage.onpointermove=e=>{
    const p=hands.get(e.pointerId);if(!p)return;
    hands.set(e.pointerId,{x:e.clientX,y:e.clientY});
    if(hands.size===2){const [a,b]=hands.values(),s=span();if(pinch>0)zoom(scale*s/pinch,(a.x+b.x)/2,(a.y+b.y)/2);pinch=s}
    else if(hands.size===1&&scale>1){x+=e.clientX-p.x;y+=e.clientY-p.y;paint()}
};
stage.onpointercancel=e=>hands.delete(e.pointerId);
stage.onpointerup=e=>{
    hands.delete(e.pointerId);if(!hands.size&&first&&!multi&&scale===1){
        const dx=e.clientX-first.x,dy=e.clientY-first.y;
        if(Math.abs(dx)>55&&Math.abs(dx)>1.8*Math.abs(dy))open(idx+(dx<0?1:-1))
    }
};
function deepLink(){
    const m=/^#view\/([\w-]+)(?:\/([\w-]+))?$/.exec(location.hash);
    if(!m)return;
    const i=entries.findIndex(e=>e.v.id===m[1]&&(!m[2]||e.k===m[2]));
    if(i!==-1){$('album').scrollIntoView({behavior:'instant'});open(i)}
}
window.addEventListener('hashchange',deepLink);deepLink();
