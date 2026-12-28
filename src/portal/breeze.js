if (C.anemos?.length) (() => {
  /*AIRFIELD*/
  const page=$('airPage'),deck=$('winds'),level=$('airGrade'),angle=$('airFrom'),layer=$('airFloor');
  const map=$('airTrace'),ctx=map.getContext('2d'),places=C.anemos;
  const motion=$('airMotion');
  let running=!matchMedia('(prefers-reduced-motion: reduce)').matches, visible=false,loading=false,field;
  let x=0,y=0,site=0,ref=0,altitude=1.6,dirs=[],request=0,previous=0,phase=0;
  const nameAliases={spring:'喷泉池畔',axis:'连桥下',teach_open:'架空层',basket:'篮球场',dining:'餐厅前',track:'蓝色跑道',houde_plaza:'厚德楼前',arrival:'北门前'};
  const title=i=>nameAliases[places[i][0]]||places[i][1];
  const buttons=places.map(([id,txt],i)=>{
    const n=document.createElement('button');n.type='button';n.textContent=title(i);
    n.appendChild(document.createElement('small'));
    n.addEventListener('click',()=>choose(i));$('airSpots').appendChild(n);
    return n;
  });
  function horizontal(X,Y){
    const vec=field.lookup(X,Y,altitude);
    return Math.hypot(vec[0],vec[1])*ref
  }
  function meters(m){return m.toFixed(1)+' m/s'}
  function read(){
    const named=site>=0;
    let nearest=site;
    if(!named){
      let best=Infinity;
      places.forEach((p,i)=>{const d=(p[2]-x)**2+(p[3]-y)**2;if(d<best){best=d;nearest=i}});
    }
    $('airStation').textContent=named?title(site):'图上选点';
    $('airPin').hidden=false;
    $('airPin').style.left=((142+x)/360*100)+'%';
    $('airPin').style.top=((390-y)/428*100)+'%';
    if(field){
      const speed=horizontal(x,y),v=field.mean;
      $('airLocal').textContent=ref>0&&speed<.08?'近静风或遮挡':meters(speed);
      $('airLocal').title=speed>.15?'局部来风为'+compass(windBearing(v[0],v[1]))+'风':'';
    }
    const a=$('airVisit'),u=new URL($('wxEnter').href);
    u.searchParams.set('go',places[nearest][0]);
    u.searchParams.set('wind',level.value);u.searchParams.set('dir',angle.value);
    a.href=u.href;a.textContent=(named?'去':'就近去')+title(nearest)+' ↗';
    const weather=C.moments.find(m=>m[0]===u.searchParams.get('weather'));
    $('airWeather').textContent=(weather?weather[1]+' · ':'')+'带着当前风向和风力进入漫游。';
    buttons.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===site)));
  }
  function choose(i){
    site=i;x=places[i][2];y=places[i][3];read()
  }
  function custom(u,v){
    site=-1;x=clamp(u,-135.6,207.6);y=clamp(v,-27.6,392.4);read();
  }
  map.onpointerdown=e=>{
    const box=map.getBoundingClientRect();
    custom((e.clientX-box.left)*360/box.width-142,390-(e.clientY-box.top)*428/box.height)
  };
  map.onkeydown=e=>{
    const vec={ArrowLeft:[-2.4,0],ArrowRight:[2.4,0],ArrowUp:[0,2.4],ArrowDown:[0,-2.4]}[e.key];
    if(vec){e.preventDefault();custom(x+vec[0],y+vec[1])}
  };
  function readControls(){
    ref=WINDS[+level.value];altitude=+layer.value;
    $('airGradeMark').textContent=level.value+' 级';
    $('airFromMark').textContent=ref?compass(+angle.value)+'风 '+angle.value+'°':'静风';
    angle.disabled=!ref;
    $('airReference').textContent=meters(ref);
    if(!field)return;
    field.set(+angle.value);
    places.forEach((p,i)=>{
      const m=horizontal(p[2],p[3]);buttons[i].lastChild.textContent=m.toFixed(1);
      buttons[i].title=title(i)+' · '+meters(m);
    });
    read();trace();present();toggle();
  }
  // Integrate average horizontal streamlines at the selected elevation.
  // Only the animation speed and visible length are rescaled for legibility.
  function trace(){
    dirs=[];if(!ref)return;
    let state=163;
    function noise(){state=(1664525*state+1013904223)>>>0;return state/4294967296}
    for(let j=0;j<42;j++)for(let i=0;i<34;i++){
      let u=-135.6+10.1*(i+.1+.8*noise()),v=-27.6+(j+.1+.8*noise())*10;
      let path=[],init=0;
      for(let l=0;l<23;l++){
        const g=field.lookup(u,v,altitude);
        const m=hypot(g[0],g[1]);
        if(m<.038||u>207.6||v>392.4||u< -135.6||v< -27.6)break;
        if(l===0)init=m;
        const a=field.lookup(u+.38*g[0]/m,v+.38*g[1]/m,altitude);
        const speed=hypot(a[0],a[1]);
        if(speed<.025)break;
        path.push(142+u,390-v);u+=a[0]*.76/speed;v+=a[1]*.76/speed;
      }
      if(path.length>=16){
        dirs.push({p:path,offset:noise(),v:(.29+.53*Math.sqrt(ref/5))*init,
         tint:init<.4?'#205d75':init<.77?'#00747a':init<1.02?'#aa5629':'#a13825'});
      }
    }
  }
  ctx.setTransform(3,0,0,3,0,0);ctx.lineJoin='round';ctx.lineCap='round';
  function present(){
    ctx.clearRect(0,0,360,428);
    for(const {p,offset,v,tint} of dirs){
      const n=p.length/2,f=(phase*v+offset)%1;
      const end=clamp(Math.floor(f*(n-1))+1,1,n-1);
      const start=max(0,end-8);
      ctx.beginPath();ctx.moveTo(p[start*2],p[start*2+1]);
      for(let k=start+1;k<=end;k++)ctx.lineTo(p[k*2],p[k*2+1]);
      ctx.strokeStyle=tint;ctx.lineWidth=.76;ctx.globalAlpha=.76*min(1,5*(1-f),6*f);ctx.stroke();
      const a=p[end*2],b=p[end*2+1];
      ctx.fillStyle=tint;ctx.beginPath();ctx.arc(a,b,.87,0,2*PI);ctx.fill();
      if(!running&&end>=3){
        const dx=a-p[end*2-2],dy=b-p[end*2-1];
        ctx.beginPath();ctx.moveTo(a-2.6*dx-dy*1.35,b-2.6*dy+dx*1.35);ctx.lineTo(a,b);ctx.lineTo(a-2.6*dx+dy*1.35,b-2.6*dy-dx*1.35);ctx.stroke();
      }
    }
    ctx.globalAlpha=1;
  }
  function active(){return running&&field&&ref&&visible&&!document.hidden&&!deck.hidden}
  function frame(t){
    request=0;if(!active())return;
    if(t-previous>=32){
      phase+=min(.07,(t-previous)/1000);previous=t;present()
    }
    request=requestAnimationFrame(frame);
  }
  function toggle(){
    if(request)cancelAnimationFrame(request);
    request=0;previous=performance.now();motion.disabled=!ref;
    motion.textContent=!ref?'静风':running?'暂停流线':'播放流线';
    motion.setAttribute('aria-pressed',String(!!(running&&ref)));
    if(active())request=requestAnimationFrame(frame)
  }
  motion.onclick=()=>{running=!running;present();toggle()};
  if('IntersectionObserver' in window){
    new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;toggle()}).observe(map)
  }else visible=true;
  document.addEventListener('visibilitychange',toggle);
  function data(){
    if(loading||field)return;
    loading=true;
    const s=document.createElement('script');
    function fail(){loading=false;s.remove();$('airLocal').textContent='风场加载失败';$('airHow').textContent='请用新版 Chrome 或 Safari 打开完整的校园目录。'}
    s.src='校园图集/预览/风场.js';
    s.decodeBreeze=async txt=>{
      try{
        const bytes=atob(txt),compressed=new Uint8Array(bytes.length);
        for(let i=0;i<bytes.length;i++)compressed[i]=bytes.charCodeAt(i);
        const stream=new Blob([compressed]).stream().pipeThrough(new DecompressionStream('gzip'));
        field=new AirField(new Uint8Array(await new Response(stream).arrayBuffer()));
        loading=false;s.remove();readControls();deck.dataset.ready='1';
      }catch(e){fail()}
    };
    s.onerror=fail;document.body.append(s)
  }
  page.hidden=false;
  // Keep the weather card and the map on the same exact wind bearing.
  function share(){
    $('wxSpeed').value=level.value;
    const menu=$('wxFrom');
    let other=menu.querySelector('[data-custom]');
    if(other)other.remove();
    if(![...menu.options].some(o=>o.value===angle.value)){
      other=new Option(compass(+angle.value)+' '+angle.value+'°',angle.value);other.dataset.custom='1';menu.add(other)
    }
    menu.value=angle.value;menu.dispatchEvent(new Event('change'));readControls();
  }
  level.oninput=angle.oninput=share;layer.onchange=readControls;
  page.onclick=()=>{
    $('rainPage').click();$('weatherDesk').hidden=true;
    $('rainPage').setAttribute('aria-pressed','false');page.setAttribute('aria-pressed','true');deck.hidden=false;
    if(!$('airBack').hasAttribute('src'))$('airBack').src='校园图集/预览/校园平面.svg';
    angle.value=$('wxFrom').value;level.value=$('wxSpeed').value;
    if(site>=0)choose(site);
    readControls();data();
  };
  function open(){if(location.hash==='#winds'){page.click();$('natureSwitch').scrollIntoView({block:'start'})}}
  window.addEventListener('hashchange',open);open();
})();
