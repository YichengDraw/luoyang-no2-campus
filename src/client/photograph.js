import * as T from 'three';
import {Aperture,sensor,resolution} from './aperture.js';

const {min,max,round,sqrt,hypot,log,exp,asin}=Math;
const clamp=T.MathUtils.clamp;
const str=n=>String(n).padStart(2,'0');
const stops=[1.4,1.8,2,2.8,4,5.6,8,11,16];
const ratios={'3:2':1.5,'16:9':16/9,'4:3':4/3,'1:1':1,'4:5':.8,'2:3':2/3};
const names=['画幅','焦距','光圈','对焦','曝光','输出'];
const range=(k,name,lo,hi,step,foot)=>`
  <div class="vfUnit">
    <div class="vfRow"><label for="vf${k}">${name}</label><output id="vf${k}Value"></output></div>
    <input type="range" min="${lo}" max="${hi}" step="${step}" id="vf${k}">
    <div class="vfSteps">${foot}</div>
  </div>`;
const link=(id,label)=>`<button data-set="${id}">${label}</button>`;
const dF=t=>.155*exp(log(400/.155)*t/1000);
const tF=d=>round(log(d/.155)/log(400/.155)*1000);
const parts=`
<header class="vfTop">
  <div class="vfName"><h2 id="vfTitle">校园摄影</h2><span id="vfPlace"></span></div>
  <div class="vfTools">
    <button id="vfThird" aria-label="三分线" title="三分线" aria-pressed="false"><svg viewBox="0 0 24 24"><rect x="2" y="3" width="20" height="18" rx="1"/><path d="M9 3v18M15 3v18M2 9h20M2 15h20"/></svg><span class="vfLabel">三分线</span></button>
    <button id="vfReset" aria-label="还原参数" title="还原参数"><svg viewBox="0 0 24 24"><path d="M4 10a8 8 0 1 1 1 7M4 4v6h6"/></svg><span class="vfLabel">重置</span></button>
    <div class="vfExit"><button id="vfBack" title="返回漫游 · Esc"><svg viewBox="0 0 24 24"><path d="m5 5 14 14M5 19 19 5"/></svg><span class="vfLabel">返回漫游</span></button></div>
  </div>
</header>
<main class="vfSpace">
  <div class="vfViewport">
    <div class="vfImage" aria-label="取景区，拖动转向，点按对焦">
      <div class="vfGrid" hidden></div>
      <div class="vfFocus"></div>
    </div>
  </div>
  <div class="vfHint">
    <span class="vfDesk"><b>点击对焦</b>　·　拖动转向　·　滚轮变焦　·　回车拍摄</span>
    <span class="vfHand"><b>点按对焦</b>　拖动转向　双指变焦</span>
  </div>
</main>
<section class="vfSide">
  <fieldset><nav class="vfTabs">${names.map((n,i)=>`<button data-tab="${i}" aria-pressed="${i===1}">${n}</button>`).join('')}</nav>
  <div class="vfUnit">
    <div class="vfRow"><label>构图</label><span id="vfAspect"></span></div>
    <div class="vfChoices">${Object.keys(ratios).map(q=>`<button data-ratio="${q}">${q}</button>`).join('')}</div>
  </div>
  ${range('Mm','等效焦距',14,135,1,[18,24,35,50,85,135].map(x=>link('mm-'+x,x)).join(''))}
  ${range('Stop','光圈',0,8,1,'<span>浅景深</span>'+link('stop-5','f/5.6')+'<span>深景深</span>')}
  ${range('Focus','对焦距离',0,1000,1,link('focus-0','近景')+link('focus-center','中心对焦')+link('focus-1000','无限远'))}
  ${range('EV','曝光补偿',-6,6,1,'<span>−2</span>'+link('ev-0','归零')+'<span>+2</span>')}
  <div class="vfUnit vfFooter">
    <div class="vfRow"><label for="vfSize">长边</label><select id="vfSize"><option>1440</option><option>1920</option><option>2560</option><option>3840</option></select></div>
    <div class="vfRow"><label for="vfQuality">采样</label><select id="vfQuality"><option value="12">快速 · 12 次</option><option value="40">精细 · 40 次</option><option value="96">高精度 · 96 次</option></select></div>
  </div></fieldset>
  <div class="vfAction">
    <progress id="vfBar" max="100" hidden></progress>
    <button id="vfSave" class="vfGo"><svg><use href="#ic-camera"/></svg><span>拍摄并保存</span></button>
    <span id="vfCount" role="status" aria-live="polite"></span>
  </div>
</section>`;
const next=()=>new Promise(requestAnimationFrame);
const px=v=>v.toFixed(1)+'px';
export function createPhotographer({pause,resume}){
    const root=document.createElement('dialog');root.id='finder';
    root.setAttribute('aria-labelledby','vfTitle');root.innerHTML=parts;document.body.appendChild(root);
    const el=id=>root.querySelector('#vf'+id),find=k=>root.querySelector('.vf'+k);
    const frame=find('Image'),holder=find('Viewport'),mark=find('Focus'),pointers=new Map();
    let camera=null,homeNode,filename,state,raf=0,serial=0,timer=0,done=0,initial,capturing=false,aim=null;
    let pinchStart=null,shifted=false,tab=1;
    let message='',until=0;
    const count=el('Count'),submit=el('Save'),bar=el('Bar');
    const dims=()=>resolution(+el('Size').value,state.aspect);
    const text=()=>dims().join(' × ')+'　PNG';
    function result(value){
        count.textContent=message=value;until=performance.now()+3200;
        setTimeout(()=>{if(camera&&!capturing&&count.textContent===value&&performance.now()>=until)count.textContent=text()},3250);
    }
    function select(node,on){node.setAttribute('aria-pressed',String(on));}
    function section(which){
        tab=which;
        root.querySelectorAll('[data-tab]').forEach((a,i)=>select(a,i===tab));
        root.querySelectorAll('.vfUnit').forEach((a,i)=>a.classList.toggle('current',i===tab));
    }
    function update(){
        const s=state;
        root.querySelectorAll('[data-ratio]').forEach(a=>select(a,ratios[a.dataset.ratio]===s.aspect));
        el('Aspect').textContent=s.aspect<1?'竖幅':s.aspect>1?'横幅':'方形';
        el('Mm').value=s.mm;el('MmValue').textContent=s.mm+' mm';
        el('Stop').value=stops.indexOf(s.stop);el('StopValue').textContent='f/'+s.stop;
        el('Focus').value=tF(min(400,s.focus));
        el('FocusValue').textContent=s.focus>=400?'∞':s.focus<1?(s.focus*100).toFixed(1)+' cm':s.focus.toFixed(s.focus<10?2:1)+' m';
        el('EV').value=round(3*s.ev);el('EVValue').textContent=(s.ev>0?'+':'')+s.ev.toFixed(1)+' EV';
        if(!capturing)count.textContent=performance.now()<until?message:text();
        const w=min(holder.clientWidth,holder.clientHeight*s.aspect);
        frame.style.width=px(w);frame.style.height=px(w/s.aspect);
    }
    function busy(b){
        capturing=b;root.querySelector('fieldset').disabled=b;el('Reset').disabled=b;
        submit.classList.toggle('vfBusy',b);submit.querySelector('span').textContent=b?'停止拍摄':'拍摄并保存';
        bar.hidden=!b;bar.value=0;frame.style.cursor=b?'progress':'crosshair';
        if(!b&&camera)count.textContent=text();
    }
    function meter(){
        if(!aim)return;
        const [x,y]=aim;
        const d=camera.meter(x,y);
        state.focus=d>=398?4000:clamp(d,.155,400);
        aim=null;
        mark.classList.remove('vfFound');mark.style.left=x*100+'%';mark.style.top=y*100+'%';
        void mark.offsetLeft;mark.classList.add('vfFound');update();
    }
    function invalidate(){
        serial++;
        cancelAnimationFrame(raf);clearTimeout(timer);raf=timer=0;
    }
    function failure(e){
        if(!camera)return;
        busy(false);
        count.textContent='生成失败，请调低长边像素再试';
        console.warn('摄影',e);
    }
    function refresh(point=null){
        if(!camera||capturing)return;
        invalidate();
        if(point)aim=point;
        const version=serial;
        update();
        raf=requestAnimationFrame(()=>{
            if(!camera||version!==serial)return;
            try{
                update();
                const k=max(frame.clientWidth,frame.clientHeight);
                const side=max(80,min(camera.R.grade?1660:960,round(k*min(1.6,devicePixelRatio||1))));
                camera.setup(state,side,false);meter();
                const n=state.stop<3&&state.mm>40?(camera.R.grade===0?18:26):(camera.R.grade===0?8:12);
                timer=setTimeout(async()=>{
                    try{
                        for(let i=0;i<n;i++){
                            if(!camera||version!==serial)return;
                            camera.sample(state,i,n);
                            if(i%2||i===n-1){camera.present();await next();}
                        }
                        if(camera&&version===serial){root.dataset.ready='1';root.dataset.version=String(version);}
                    }catch(e){failure(e);}
                },95);
            }catch(e){failure(e);}
        });
        root.dataset.ready='0';
    }
    async function take(){
        if(!camera)return;
        if(capturing){busy(false);refresh();result('本次拍摄已取消');return;}
        invalidate();until=0;const version=serial;
        busy(true);pointers.clear();
        const owner=camera;
        const n=+el('Quality').value;
        count.textContent='准备拍摄';
        try{
            await next();
            if(!camera||version!==serial)return;
            camera.setup(state,+el('Size').value,true);meter();
            const settings={...state};
            for(let i=0;i<n;i++){
                if(!camera||version!==serial)return;
                owner.sample(settings,i,n);
                if(i%2||i===n-1){
                    owner.present();
                    bar.value=100*(i+1)/n;count.textContent='拍摄中　'+(i+1)+' / '+n;
                    if(i+1<n)await next();
                }
            }
            count.textContent='保存图片';
            const png=await new Promise(res=>owner.R.canvas.toBlob(res,'image/png'));
            if(!camera||version!==serial)return;
            if(!png)throw Error('PNG');
            const link=document.createElement('a'),date=new Date();
            link.href=URL.createObjectURL(png);
            const time=[date.getHours(),date.getMinutes(),date.getSeconds()].map(str).join('');
            link.download='洛阳二高 · '+filename+' · '+settings.mm+'mm · '+time+'.png';
            link.click();
            setTimeout(()=>URL.revokeObjectURL(link.href),45000);
            done++;root.dataset.saved=String(done);
            busy(false);refresh();result('已保存　'+dims().join(' × '));
        }catch(e){if(version===serial)failure(e);}
    }
    function input(key,val){
        if(!camera||capturing)return;
        switch(key){
            case 'mm':state.mm=round(clamp(+val,14,135));break;
            case 'stop':state.stop=stops[+val];break;
            case 'focus':aim=null;state.focus=+val===1000?4000:dF(+val);break;
            case 'ev':state.ev=+val/3;break;
        }
        refresh();
    }
    for(const key of ['Mm','Stop','Focus','EV'])el(key).oninput=e=>input(key.toLowerCase(),e.target.value);
    for(const key of ['Size','Quality'])el(key).onchange=()=>count.textContent=text();
    root.querySelectorAll('[data-tab]').forEach(a=>a.onclick=()=>section(+a.dataset.tab));
    root.querySelectorAll('[data-set]').forEach(a=>a.onclick=()=>{
        let [k,v]=a.dataset.set.split('-');
        if(v==='center')refresh([.5,.5]);else input(k,v);
    });
    root.querySelectorAll('[data-ratio]').forEach(a=>a.onclick=()=>{state.aspect=ratios[a.dataset.ratio];refresh();});
    el('Reset').onclick=()=>{camera.forward.copy(camera.old.rotation);state={...initial};refresh([.5,.5]);};
    el('Third').onclick=()=>{const lines=find('Grid');lines.hidden=!lines.hidden;select(el('Third'),!lines.hidden);};
    submit.onclick=take;
    const distance=()=>{const [a,b]=pointers.values();return max(1,hypot(a.x-b.x,a.y-b.y));};
    frame.onpointerdown=e=>{
        if(!camera||capturing||e.button!==0)return;e.preventDefault();
        frame.setPointerCapture(e.pointerId);
        pointers.set(e.pointerId,{x:e.clientX,y:e.clientY,a:e.clientX,b:e.clientY});
        shifted=pointers.size!==1;
        if(pointers.size===2)pinchStart=[distance(),state.mm];
    };
    const dir=new T.Vector3(),z=new T.Vector3(0,0,1),xAxis=new T.Vector3(1,0,0);
    const turn=new T.Quaternion();
    frame.onpointermove=e=>{
        const start=pointers.get(e.pointerId);
        if(!camera||capturing||!start)return;
        const x=e.clientX,y=e.clientY,dx=x-start.x,dy=y-start.y;
        if(!shifted&&hypot(start.a-x,start.b-y)<4)return;
        shifted=true;start.x=x;start.y=y;
        if(pointers.size===2){input('mm',pinchStart[1]*distance()/pinchStart[0]);return;}
        if(pointers.size>2)return;
        const speed=sensor(state.aspect)[0]/(state.mm*max(40,frame.clientWidth));
        const q=camera.forward,angle=asin(clamp(dir.set(0,0,-1).applyQuaternion(q).z,-1,1));
        q.premultiply(turn.setFromAxisAngle(z,dx*speed));
        q.multiply(turn.setFromAxisAngle(xAxis,clamp(angle+dy*speed,-1.565,1.565)-angle));
        refresh();
    };
    frame.onpointerup=e=>{
        if(!pointers.delete(e.pointerId)||!camera||capturing||shifted)return;
        const r=frame.getBoundingClientRect();
        refresh([clamp((e.clientX-r.x)/r.width,0,1),clamp((e.clientY-r.y)/r.height,0,1)]);
    };
    frame.onpointercancel=e=>pointers.delete(e.pointerId);
    frame.onwheel=e=>{e.preventDefault();input('mm',state.mm*exp(-e.deltaY*.0014));};
    frame.oncontextmenu=e=>e.preventDefault();
    function close(){
        if(!camera)return;
        invalidate();pointers.clear();busy(false);
        const c=camera;camera=null;aim=null;
        homeNode.replaceWith(c.R.canvas);root.close();
        try{c.close()}finally{resume();}
    }
    root.oncancel=e=>{e.preventDefault();close();};
    el('Back').onclick=close;
    window.addEventListener('keydown',e=>{
        if(!camera||e.metaKey||e.altKey||e.ctrlKey)return;
        e.stopImmediatePropagation();
        const form=['INPUT','BUTTON','SELECT'].includes(e.target?.tagName);
        if(e.code==='Escape'||e.code==='KeyI'){
            e.preventDefault();if(!e.repeat)close();
        }else if(e.code==='Enter'&&!form){
            e.preventDefault();if(!e.repeat)take();
        }
    },true);
    window.addEventListener('resize',()=>{if(camera&&!capturing)refresh();});
    function show(R,label){
        if(camera)return;
        pause();camera=new Aperture(R);until=0;
        filename=label.replace(/[\/\\:*?"<>|]/g,'·');el('Place').textContent=label;
        const aspect=innerWidth<innerHeight?.8:1.5;
        const mm=round(clamp(18*R.camera.projectionMatrix.elements[0]*min(1,aspect),14,135));
        initial={aspect,mm,stop:2.8,focus:15,ev:0};state={...initial};
        homeNode=document.createComment('取景器');R.canvas.before(homeNode);frame.prepend(R.canvas);
        root.showModal();el('Size').value=R.grade===0?'1440':'2560';el('Quality').value=R.grade===0?'12':'40';
        for(const o of el('Size').options)o.disabled=+o.value>R.deviceMax;
        root.tabIndex=-1;root.focus({preventScroll:true});
        section(1);busy(false);refresh([.5,.5]);
    }
    return {show,close,get opened(){return !!camera;}};
}
