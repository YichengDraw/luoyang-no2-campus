if(C.moments?.length){
 let moment=0,serial=0;
 function linkWeather(){
    const [sky,label,id,mode]=C.moments[moment],wind=+$('wxSpeed').value,dir=+$('wxFrom').value;
    $('wxReading').textContent=wind+' 级';
    $('wxFrom').disabled=!wind;
    $('wxEnter').href='自由漫游.html?'+new URLSearchParams({go:id,mode,weather:sky,wind,dir});
 }
 function pickWeather(i){
   const [sky,label,id,mode,wind,bearing,where,txt]=C.moments[i],token=++serial;
   moment=i;
   for(const n of $('wxScenarios').children)n.setAttribute('aria-pressed',String(+n.dataset.n===i));
   $('wxSpeed').value=wind;$('wxFrom').value=bearing;linkWeather();
   const u=new Image();u.decoding='async';
   u.onload=()=>{if(serial===token){
       $('weatherImage').src=u.src;$('weatherImage').alt=where+' · '+label;
       $('wxPlace').textContent=where;$('wxText').textContent=txt;
   }};
   u.src='校园图集/预览/weather-'+sky+'.webp';
 }
 C.moments.forEach(([sky,label],idx)=>{const n=document.createElement('button');n.textContent=label;n.type='button';n.dataset.n=idx;n.onclick=()=>pickWeather(idx);$('wxScenarios').appendChild(n)});
 $('restoreWx').onclick=()=>pickWeather(moment);
 $('wxFrom').onchange=linkWeather;$('wxSpeed').oninput=linkWeather;pickWeather(0);
}else if($('weatherDesk')){$('weatherDesk').hidden=true}
if(C.sunCalendar){
 const bar=$('natureSwitch'),range=$('civilMinute'),run=$('sunAnim'),deck=$('daylight'),views=$$('#sunViews button');
 let shot='class_teacher',generation=0,clock=0,timer;
 const hours=t=>String(Math.floor(t/60)).padStart(2,'0')+':'+String(t%60).padStart(2,'0');
 const panels=[[$('seasonSummer'),$('toSummer'),'2026-06-21'],[$('seasonWinter'),$('toWinter'),'2026-12-22']];
 const src=(d,t)=>'校园图集/日照/'+shot+'-'+d.slice(5,7)+'-'+t+'.webp';
 function stop(){
   clock=0;clearTimeout(timer);run.setAttribute('aria-pressed','false');run.textContent='播放';
 }
 async function pair(){
   const t=+range.value,active=++generation;
   const shots=panels.map(([,a,d])=>{const im=new Image();im.src=src(d,t);return im});
   try{await Promise.all(shots.map(img=>img.decode()))}catch(exc){if(active===generation)stop();return}
   if(active!==generation)return;
   $('hourMark').textContent=hours(t);range.setAttribute('aria-valuetext',hours(t));
   panels.forEach(([im,a,date],n)=>{
      im.src=shots[n].src;
      a.href='自由漫游.html?'+new URLSearchParams({go:shot,mode:'day',weather:'clear',date,minute:t,q:2});
   });
   if(clock){
     if(t>=1020){stop();return}
     timer=setTimeout(()=>{if(clock){range.value=t+15;pair()}},325);
   }
 }
 function tab(solar){
   $('winds').hidden=true;$('airPage').setAttribute('aria-pressed','false');
   stop();deck.hidden=!solar;$('weatherDesk').hidden=solar;
   $('rainPage').setAttribute('aria-pressed',String(!solar));$('sunPage').setAttribute('aria-pressed',String(solar));
   if(solar)pair();
 }
 bar.hidden=false;
 $('sunPage').onclick=()=>tab(true);$('rainPage').onclick=()=>tab(false);
 views.forEach(b=>b.onclick=()=>{
    stop();shot=b.dataset.slot;views.forEach(v=>v.setAttribute('aria-pressed',String(v===b)));pair();
 });
 range.oninput=()=>{stop();pair()};
 run.onclick=()=>{
    if(clock){stop();return}
    if(+range.value>=1020)range.value=480;
    clock=1;run.setAttribute('aria-pressed','true');run.textContent='暂停';pair();
 };
 function anchor(){if(location.hash==='#daylight'){tab(true);bar.scrollIntoView({block:'start'})}}
 window.addEventListener('hashchange',anchor);
 document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});anchor();
}
