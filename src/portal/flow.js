/* Offline synchronized shutters and a probe over the actual surface grid. */
if(C.flow && $('water')) (() => {
  const flow=C.flow,N=flow.count, pad=x=>String(x).padStart(2,'0');
  const stamp=i=>(i*1000/flow.rate).toFixed(1);
  const range=$('jetRange'), cache=new Map();
  let drawn=-1,goal=0,token=0,started=false,timer=0,pace=12,playing=false,beat=0;
  const source=(k,i,quick=false)=>'校园图集/水景/'+(quick?'速览-':'')+['池畔','水幕'][k]+'-'+pad(i)+'.jpg';
  function pair(i,quick=false){
    const key=i+(quick?N:0);
    if(!cache.has(key)) {
      const shots=['池畔','水幕'].map((key,k)=>{
        const img=new Image();
        img.alt=(k?'喷口和水幕':'池畔全景')+'，第 '+(i+1)+' 帧';
        img.decoding='async';img.src=source(k,i,quick);return img;
      });
      const load=Promise.all(shots.map(s=>s.decode())).then(()=>shots).catch(()=>null);
      cache.set(key,load);
      if(cache.size>7)cache.delete(cache.keys().next().value);
    }
    return cache.get(key)
  }
  function stop(){
    playing=false;clearTimeout(timer);
    $('jetPlay').textContent=drawn===N-1?'重播':'慢放';$('jetPlay').setAttribute('aria-pressed','false');
  }
  async function seek(i){
    started=true;const version=++token;
    i=goal=Math.min(N-1,Math.max(0,i));
    range.value=i;
    const quick=playing&&i<N-1;
    const ready=pair(i,quick);
    if(quick)for(let j=i+1;j<=Math.min(N-1,i+3);j++)pair(j,j<N-1);
    const shots=await ready;
    if(token!==version)return;
    if(!shots){stop();cache.delete(i+(quick?N:0));$('jetIssue').textContent='检查“校园图集”中的“水景”文件夹是否完整。';return;}
    $('jetIssue').textContent='';
    ['wide','macro'].forEach((type,j)=>{
      $(type+'View').replaceChildren(shots[j]);$(type+'Raw').href=source(j,i);
    });
    drawn=i;$('water').dataset.frame=i;
    $('jetTime').textContent=pad(i+1)+' / '+N+'　'+stamp(i)+' ms';
    range.setAttribute('aria-valuetext','第 '+(i+1)+' 帧，'+stamp(i)+' 毫秒');
    $('jetBack').disabled=i===0;$('jetStep').disabled=i===N-1;
    drawField();
    if(!playing||i===N-1){stop();return;}
    const now=performance.now();beat=Math.max(beat+1000/pace,now);
    timer=setTimeout(()=>seek(i+1),Math.max(0,beat-now));
  }
  $('jetPlay').onclick=()=>{
    if(playing){scrub(Math.max(0,drawn));return}
    beat=performance.now();playing=true;$('jetPlay').textContent='暂停';$('jetPlay').setAttribute('aria-pressed','true');
    seek(drawn>=N-1?0:drawn+1);
  };
  $('jetRate').onchange=()=>{pace=+$('jetRate').value};
  function scrub(i){stop();seek(i)}
  $('jetBack').onclick=()=>scrub(goal-1);
  $('jetStep').onclick=()=>scrub(goal+1);
  range.oninput=()=>scrub(+range.value);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
  const map=$('waterLevel'),ctx=map.getContext('2d'),w=map.width,h=map.height;
  const field=ctx.createImageData(w,h),rgba=field.data;
  let planes,loading=false,column=237,row=188,values,ys;
  const palette=new Uint8ClampedArray(4096*3);
  for(let i=0;i<4096;i++){
    const cold=[13,76,112],warm=[190,83,38],paper=[244,241,222];
    const m=Math.min(1,Math.abs(i-2048)/1800)**.65;
    for(let j=0;j<3;j++)palette[i*3+j]=(1-m)*paper[j]+m*(i<2048?cold:warm)[j];
  }
  const sx=i=>15+500*i/(N-1);
  function sample(){
    if(!planes)return;
    $('jetPin').style.left=(column+.5)/w*100+'%';
    $('jetPin').style.top=(row+.5)/h*100+'%';
    values=planes.map(frame=>frame[column+row*w]/1000);
    const limit=Math.ceil(Math.max(...values.map(Math.abs),.5)*10)/10;
    ys=values.map(q=>70-60*q/limit);
    $('waveTrace').setAttribute('d',ys.map((v,i)=>(i?'L':'M')+sx(i)+' '+v).join(''));
    $('waveBounds').textContent='上下各 '+limit.toFixed(1)+' mm';
    readPoint();
  }
  function readPoint(){
    if(drawn<0||!values)return;
    const t=sx(drawn),z=values[drawn];
    $('jetDepth').textContent=(z>=.005?'+':'')+(Math.abs(z)<.005?'0.00':z.toFixed(2))+' mm';
    $('jetDepth').style.color=z>0?'#9d3e2e':'#185362';
    $('jetTick').textContent=stamp(drawn)+' ms';
    $('waveSeek').setAttribute('d','M'+t+' 3V137');
    $('waveNow').setAttribute('cx',t);$('waveNow').setAttribute('cy',ys[drawn]);
  }
  function drawField(){
    if(!planes||$('pondView').hidden||drawn<0)return;
    const data=planes[drawn];
    for(let i=0;i<data.length;i++){
      const d=3*Math.min(4095,Math.max(0,2048+data[i])),j=i*4;
      rgba[j]=palette[d];rgba[j+1]=palette[d+1];rgba[j+2]=palette[d+2];rgba[j+3]=255;
    }
    ctx.putImageData(field,0,0);readPoint();
  }
  function probe(x,y){
    column=Math.max(0,Math.min(w-1,Math.floor(x)));
    row=Math.max(0,Math.min(h-1,Math.floor(y)));
    sample();
  }
  map.onkeydown=e=>{
    const step={ArrowUp:[0,-1],ArrowRight:[1,0],ArrowDown:[0,1],ArrowLeft:[-1,0]}[e.key];
    if(!step)return;
    e.preventDefault();probe(column+step[0],row+step[1]);
  };
  function pointer(el,fn){
    function update(e){const r=el.getBoundingClientRect();fn((e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height)}
    el.onpointerdown=e=>{el.setPointerCapture(e.pointerId);update(e)};
    el.onpointermove=e=>{if(el.hasPointerCapture(e.pointerId))update(e)};
  }
  pointer(map,(x,y)=>probe(w*x,h*y));
  pointer($('waveChart'),x=>scrub(Math.round((x*530-15)/500*(N-1))));
  const toggle=$('waterPanel');
  if(!flow.maps)toggle.hidden=true;
  function panel(show){
    $('pondView').hidden=!show;
    toggle.setAttribute('aria-expanded',String(show));toggle.textContent=show?'− 收起水位图':'＋ 测一测池面起伏';
    if(show)drawField();
  }
  toggle.onclick=()=>{
    if(planes){panel($('pondView').hidden);return;}
    if(loading)return;loading=true;toggle.textContent='正在读取水位…';
    const s=document.createElement('script');
    s.src='校园图集/水景/池面.js';
    s.acceptPond=raw=>{
      planes=raw.map(str=>{
        const k=atob(str),buf=new Uint8Array(k.length);
        for(let i=0;i<k.length;i++)buf[i]=k.charCodeAt(i);
        return new Int16Array(buf.buffer)
      });
      loading=false;sample();panel(true);s.remove();
    };
    s.onerror=()=>{loading=false;toggle.textContent='重新读取水位';$('jetIssue').textContent='请检查校园图集中的水景数据。'};
    document.body.append(s);
  };
  if('IntersectionObserver' in window){
    const watch=new IntersectionObserver(entries=>{
      if(entries[0].isIntersecting){if(!started)seek(0)}
      else if(playing)stop();
    },{rootMargin:'180px 0px'});
    watch.observe($('water'));
  }else seek(0);
})();
