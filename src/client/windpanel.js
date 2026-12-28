import {climates,skyName,isSnow} from './weather.js';
import {WINDS,WNAME,compass,windBearing} from './airfield.mjs';
const element=id=>document.getElementById(id);
const clip=(x,a,b)=>Math.min(b,Math.max(a,x));
const css=`
#climatePanel{position:absolute;z-index:4;top:max(83px,calc(env(safe-area-inset-top) + 56px));right:max(31px,env(safe-area-inset-right));
width:min(338px,calc(100vw - 28px));max-height:calc(100dvh - 108px - env(safe-area-inset-top) - env(safe-area-inset-bottom));overflow:auto;
padding:15px 17px 13px;background:linear-gradient(151deg,rgba(18,45,42,.96),rgba(16,34,35,.92));border:1px solid #ffffff38;
color:#f6f3e6;box-shadow:0 9px 32px #081a1d2e;backdrop-filter:blur(17px);-webkit-backdrop-filter:blur(17px);border-radius:15px;
pointer-events:auto;font-size:13px;font-variant-numeric:tabular-nums;line-height:1.45;text-shadow:none;overscroll-behavior:contain;scrollbar-width:thin}
#hud.minimal #climatePanel,#hud.minimal #climatePanel *{pointer-events:none}
#climatePanel .line{display:flex;align-items:center;justify-content:space-between;gap:5px}
#climatePanel h3{font:600 17px/1.34 var(--serif);letter-spacing:.08em;margin:0}
#climatePanel button{font-size:13px;letter-spacing:.032em;padding:4px 5px;line-height:1.25}
#climatePanel .close{color:#cee0d9;margin-right:-5px}
#climatePanel .scenes{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:5px;margin:12px 0 11px}
#climatePanel .scenes button{background:#d0eee613;color:#e3f0ea;padding:8px 2px;border:1px solid transparent;border-radius:7px}
#climatePanel .scenes button:hover{background:#d0eee62c}
#climatePanel .scenes button[aria-pressed=true]{background:#f4e4bd;color:#203e36;font-weight:600;border-color:#f5edd9}
#climatePanel .level{font:500 30px/1.14 var(--serif);letter-spacing:.014em}
#climatePanel .level small{font:400 14px/1.4 inherit;letter-spacing:0;margin-left:4px}
#climatePanel .accent,#climatePanel .live b{color:#ffdfaa;font-weight:500}
#climatePanel .unit{color:#bfd6ce;font-size:11.5px;letter-spacing:.01em}
#climatePanel .slider{display:block;margin:2px 0}
#climatePanel input[type=range]{display:block;appearance:none;width:100%;height:23px;margin:0;cursor:pointer;touch-action:none;background:transparent;outline-offset:1px;
background:linear-gradient(90deg,#f6d396 var(--val,0%),#d1e7db38 var(--val,0%)) center/100% 3px no-repeat}
#climatePanel input[type=range]::-webkit-slider-thumb{appearance:none;background:#fff3db;width:14px;height:14px;border-radius:50%;box-shadow:0 1px 5px #0004}
#climatePanel input[type=range]::-moz-range-thumb{background:#fff3db;width:14px;height:14px;border:0;border-radius:50%}
#climatePanel .metrics{padding:11px 0 2px;border-top:1px solid #fff2}
#climatePanel .headwind{display:flex;align-items:center;gap:14px;padding-top:5px}
#climatePanel .headwind>div{flex:1}
#climatePanel .dial{height:93px;width:93px;touch-action:none;cursor:crosshair;stroke:none;fill:#cce5dc;color:#cce5dc;overflow:visible}
#climatePanel .dial text{font-size:12px;text-anchor:middle;dominant-baseline:middle;stroke:none}
#climatePanel .info{margin:6px 0 8px;line-height:1.55;color:#c4dfd5;font-size:12px}
#climatePanel .foot{border-top:1px solid #ffffff24;padding-top:8px}
#climatePanel .foot button{padding:4px 0;color:#e7c895}
#climatePanel #returnClimate{color:#cce0d7}
#climatePanel .live{padding:8px 10px 7px;background:#04080836;border-radius:8px;margin:7px 0 3px;font-size:12px}
#climatePanel #localMeasure{white-space:nowrap}
#climatePanel .precip{padding-top:5px}
#hud.climate-open #narrate,#hud.climate-open #quick{visibility:hidden}
#climateButton.active{background:#efe3bc2a;color:#ffdfaa}
#wxOpen{color:#23534b;background:#61998c32}
#hud.climate-open #minimap{visibility:hidden}
@media(max-width:750px),(max-height:655px){
 #climatePanel{top:max(58px,calc(env(safe-area-inset-top) + 44px));right:max(13px,env(safe-area-inset-right));
    max-height:calc(100dvh - 76px - env(safe-area-inset-top) - env(safe-area-inset-bottom));padding:12px 14px;width:min(308px,calc(100vw - 26px))}
 #climatePanel .scenes{margin:9px 0;gap:4px}#climatePanel .scenes button{padding:6px 0}
 #climatePanel .dial{width:79px;height:79px}#climatePanel .headwind{gap:10px}
 #climatePanel .level{font-size:24px}#climatePanel .metrics{padding-top:7px}
 #climatePanel .info{margin:4px 0}#climatePanel .foot{padding-top:4px}
 #climatePanel .live{margin-top:4px;padding:6px 7px}
 #climatePanel input[type=range]{height:24px}
}
@media(max-width:370px){.toolbar #areaLabel span strong{display:block;max-width:91px;white-space:nowrap;text-overflow:ellipsis;overflow:hidden}}
@media(max-height:420px){#climatePanel .scenes{grid-template-columns:repeat(6,1fr)}#climatePanel{width:min(360px,calc(100vw - 24px))}}
`;
export function installClimate({renderer,start,active,close,wake,sun,period}){
    const hud=element('hud'),root=document.createElement('section');
    root.hidden=true;root.id='climatePanel';root.setAttribute('aria-label','天气与风');
    const slider=(id,title,n,step=1)=>'<input type="range" min="0" max="'+n+'" step="'+step+'" aria-label="'+title+'" id="'+id+'">';
    root.innerHTML=`<style>${css}</style>
    <div class="line"><h3>天气与风</h3><button class="close" id="foldClimate" title="收起并保留天气 · Y">收起　−</button></div>
    <div class="scenes">${climates.map(k=>'<button data-climate="'+k+'">'+skyName(k)+'</button>').join('')}</div>
    <div class="line metrics"><div><b class="level" id="windLabel"></b>　<span id="windLabelName"></span></div>
       <div style="text-align:right"><div id="windValue"></div><div class="unit">开阔地 10 米风速</div></div></div>
    ${slider('windGrade','风力等级',17)}
    <div class="line unit"><span>0 级</span><span>17 级</span></div>
    <div class="headwind">
        <svg class="dial" id="windRose" viewBox="0 0 100 100" aria-label="拖动选择来风方向">
          <circle cx="50" cy="50" r="36" stroke="#bedaca69" fill="#0b2b2b4f"/>
          ${Array.from({length:32},(_,i)=>'<path d="M50 14v'+(i%4?3:7)+'" transform="rotate('+11.25*i+' 50 50)" stroke="#c4d9ce7d" />').join('')}
          <text x="50" y="6">北</text><text x="94" y="50">东</text><text x="50" y="95">南</text><text x="6" y="50">西</text>
          <g id="dialArrow"><circle cx="50" cy="18" r="3.5" fill="#f9ce8e"/>
          <path d="M50 25v48m-6-8 6 8 6-8" fill="none" stroke="#f4d7a2" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></g>
        </svg>
        <div>
          <label class="slider"><span class="line">来风方向<b id="windAzimuth" class="accent"></b></span>${slider('windDir','来风方向',359)}</label>
          <label class="slider"><span class="line">阵风幅度<span id="gustValue"></span></span>${slider('gustRatio','阵风幅度',60)}</label>
        </div>
    </div>
    <label class="slider precip" id="rainControl"><span class="line"><span id="precipType"></span><span id="rainValue"></span></span>${slider('rainGauge','降水强度',120,.1)}</label>
    <label class="slider"><span class="line">能见度<span id="sightValue"></span></span>${slider('sight','能见度',100)}</label>
    <div class="line live"><span id="airPlace">此处风速</span><b id="localMeasure"></b></div>
    <div class="info" id="climateNote"></div>
    <div class="line foot"><button id="returnClimate">恢复默认</button><button id="solarLink">日照时间　→</button></div>`;
    hud.appendChild(root);
    const at=element,env=()=>renderer()?.weather;
    function update(){
        const w=env();if(!w)return;
        for(const b of root.querySelectorAll('[data-climate]'))b.setAttribute('aria-pressed',String(b.dataset.climate===w.id));
        function set(key,value,label){
            const input=at(key);input.value=value;input.style.setProperty('--val',100*input.value/input.max+'%');
            input.setAttribute('aria-valuetext',label);
        }
        at('windLabel').innerHTML=w.level+'<small>级</small>';
        at('windLabelName').textContent=w.level>=13?'极端风况':WNAME[w.level];
        at('windValue').textContent=w.ref.toFixed(1)+' m/s';
        set('windGrade',w.level,w.level+' 级');
        const direction=compass(w.angle)+' · '+w.angle+'°';
        at('windAzimuth').textContent=direction;
        at('dialArrow').setAttribute('transform','rotate('+w.angle+' 50 50)');
        set('windDir',w.angle,direction);
        const g=Math.round(w.gust*100);
        at('gustValue').textContent=g+'%';set('gustRatio',g,g+'%');
        const snow=isSnow(w.id);
        at('rainControl').hidden=!(w.rate>0||snow||['drizzle','shower','heavy','storm'].includes(w.id));
        at('precipType').textContent=snow?'降雪量折合水深':'降雨强度';
        const rain=w.rate.toFixed(1)+' mm/h';
        at('rainValue').textContent=rain;at('rainGauge').max=snow?15:120;
        set('rainGauge',w.rate,rain);
        const v=renderer().u.visibilityM.value;
        const vs=v>=1000?(v/1000).toFixed(1)+' 公里':Math.round(v)+' 米';
        at('sightValue').textContent=vs;set('sight',Math.log(v/40)*100/Math.log(500),vs);
        at('climateNote').textContent=w.level>=12?'极端风力用于观察水花和降水的偏转。植被和建筑保持完整。':
           w.level===0?'静风。走到水池边，观察水柱回落和雨滴引起的波纹。':'拖动风向盘即可改变来风。箭头沿风向指向下风侧。';
        const btn=at('climateButton');
        btn.classList.toggle('active',w.custom||w.userWind||!root.hidden);
        btn.querySelector('span').textContent=w.custom?w.name+' '+w.level+'级':'天气';
        btn.title=w.name+' · '+compass(w.angle)+'风 '+w.level+' 级 · Y';
        live(1,true);
    }
    let acc=0;
    function live(dt,now=false){
        acc+=dt;if(root.hidden||(!now&&acc<.15))return;acc=0;
        const r=renderer(),v=r.u.localAir.value,m=Math.hypot(v.x,v.y);
        const indoors=r.indoor>.72;
        at('airPlace').textContent=indoors?'当前室内':'此处水平风速';
        at('localMeasure').textContent=indoors?'室内通风未建模':(m>.15?compass(windBearing(v.x,v.y))+'风　':'')+m.toFixed(1)+' m/s';
    }
    function fold(){
        root.hidden=true;hud.classList.remove('climate-open');
        at('climateButton').setAttribute('aria-expanded','false');
        if(env())update();
        at('view').focus({preventScroll:true});
    }
    async function show(){
        if(!root.hidden&&at('popup').hidden){fold();return;}
        if(!active()){await start();if(!active())return;}else close();
        if(!at('dayPanel').hidden)sun().fold();
        if(document.pointerLockElement)document.exitPointerLock();
        root.hidden=false;hud.classList.add('climate-open');
        at('climateButton').setAttribute('aria-expanded','true');root.scrollTop=0;
        update();wake();
    }
    const changed=()=>{update();wake();};
    function setScene(id){
        const w=env();if(!w)return;w.set(id);
        if(renderer().mode==='rain'&&id!=='shower')period('day');
        changed();
    }
    for(let b of root.querySelectorAll('[data-climate]'))b.onclick=()=>setScene(b.dataset.climate);
    const wind=()=>{env().setWind(+at('windGrade').value,+at('windDir').value,+at('gustRatio').value/100);changed();};
    at('windDir').oninput=at('windGrade').oninput=at('gustRatio').oninput=wind;
    at('rainGauge').oninput=e=>{env().setRate(+e.target.value);changed();};
    at('sight').oninput=e=>{const w=env();w.sight=40*Math.pow(500,+e.target.value/100);w.light();changed();};
    const rose=at('windRose');
    function turn(e){const q=rose.getBoundingClientRect(),x=e.clientX-q.left-q.width*.5,y=e.clientY-q.top-q.height*.5;
        if(Math.hypot(x,y)>6){at('windDir').value=Math.round(Math.atan2(x,-y)*180/Math.PI+360)%360;wind();}}
    rose.onpointerdown=e=>{e.preventDefault();rose.setPointerCapture(e.pointerId);turn(e);};
    rose.onpointermove=e=>{if(rose.hasPointerCapture(e.pointerId))turn(e);};
    at('returnClimate').onclick=()=>{const w=env();w.userWind=false;w.angle=342;setScene('clear');w.custom=false;period('day');changed();};
    at('solarLink').onclick=()=>{fold();sun().show();};
    at('foldClimate').onclick=fold;
    root.addEventListener('keydown',e=>{
        if(e.code==='Escape'){fold();e.preventDefault();e.stopPropagation();}
        else if(e.target instanceof HTMLInputElement&&e.code!=='KeyY')e.stopPropagation();
    });
    root.addEventListener('wheel',e=>e.stopPropagation());
    function link(params){
        const w=env();if(!w)return;
        if(climates.includes(params.get('weather')))w.set(params.get('weather'));
        const valid=k=>params.has(k)&&isFinite(+params.get(k));
        if(valid('wind')||valid('dir')||valid('gust'))w.setWind(valid('wind')?+params.get('wind'):w.level,valid('dir')?+params.get('dir'):w.angle,valid('gust')?+params.get('gust')/100:w.gust);
        if(valid('rain'))w.setRate(+params.get('rain'));
        if(valid('visibility')){w.sight=clip(+params.get('visibility'),40,20000);w.light();}
        update();
    }
    return {show,fold,update,live,link,get opened(){return !root.hidden;}};
}
