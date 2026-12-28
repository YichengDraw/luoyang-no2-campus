import {lightPreset,dayBounds,sunlight,hhmm} from './solar.mjs';
const css=`
#solarOpen{font-weight:600;color:#875425;background:#b9833630}
#solarOpen.selected{background:#714a2c;color:white}
#dayPanel{position:absolute;z-index:3;top:83px;right:32px;width:min(298px,calc(100vw - 26px));padding:14px 17px 12px;border:1px solid #ffffff3b;
background:rgba(15,38,35,.90);backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px);color:var(--ivory);font-size:13px;pointer-events:auto;
border-radius:13px;box-shadow:0 8px 28px #041a1b29;font-variant-numeric:tabular-nums}
#hud.minimal #dayPanel,#hud.minimal #dayPanel *{pointer-events:none}
@media(max-width:820px),(max-height:525px){#hud.sun-open #narrate,#hud.sun-open #touchHint,#hud.sun-open #reticle{visibility:hidden}}
#dayPanel .sunRow{display:flex;align-items:center;justify-content:space-between;gap:6px}
#dayPanel h3{font-weight:600;letter-spacing:.09em;font-size:14px}
#dayPanel button{min-height:28px;font-size:12px;color:#ebe9d7}
#dayPanel button:hover{color:#ffd399;text-decoration:underline}
#dayPanel .solarInfo{color:#c7d4cd;font-size:11.5px}
#dayPanel time{font-size:27px;font-weight:500;letter-spacing:-.03em;line-height:1.24}
#dayPanel input[type=date]{border:1px solid #e2ead547;border-radius:5px;background:#ffffff0d;padding:3px 5px;max-width:144px;min-height:28px;min-width:110px;font-size:13px}
#dayPanel .sunSlider{display:block;position:relative;padding:5px 0 0}
#dayPanel .sunSlider svg{display:block;width:100%;height:53px;stroke-width:1.34;overflow:visible}
#skyPath{stroke:#f2ba7f;stroke-dasharray:3 4}
#skyDay{stroke:#ffcf8d;stroke-width:1.7}
#skyDot{stroke:#fff0c8;fill:#ffd38d}
#skyTick{stroke:#ffd38d9c;stroke-width:1;stroke-dasharray:2 3}
#sunMinute{position:absolute;inset:1px 0 auto;width:100%;height:63px;opacity:.0001;cursor:ew-resize;touch-action:none;margin:0}
#dayPanel .sunSlider:focus-within{outline:1px solid #ffd38d;border-radius:4px}
#dayPanel .sunEnd{border-top:1px solid #ffffff27;margin-top:9px;padding-top:7px}
#dayPanel #resetSun{color:#ffdbab}
#dayPanel .sunRun{margin-top:6px;gap:5px}
#dayPanel .sunRun button{border:1px solid #ffffff29;line-height:1.3;padding:6px 8px;border-radius:5px;font-size:12px}
#dayPanel .sunRun button[aria-pressed=true]{border-color:#ffcf8dc9;color:#ffdfb4;background:#d8944f28}
#dayPanel #sunPlay{flex:1;background:#f3dcad;color:#262319;border-color:transparent;white-space:nowrap}
#dayPanel #sunPlay[aria-pressed=true]{background:#ffcb88}
@media (max-width:720px),(max-height:525px){
 #dayPanel{top:61px;right:14px;width:min(272px,calc(100vw - 28px));padding:9px 13px 6px}
 #dayPanel time{font-size:22px}#dayPanel .sunSlider svg{height:40px}#sunMinute{height:49px}
 #dayPanel .sunEnd{margin-top:5px;padding-top:2px}
}
@media(max-height:425px){
 #dayPanel{left:50%;transform:translateX(-50%);right:auto;top:56px;max-height:calc(100dvh - 60px);overflow-y:auto}
 #dayPanel .sunRun{margin-top:3px}#dayPanel .sunRun button{padding:4px 6px}
}
@media(max-width:425px){#periods{gap:0!important}#periods button{padding:4px 6px;font-size:12px}#periods button svg{display:none}}
`;
const at=id=>document.getElementById(id);
const days=['北','东北','东','东南','南','西南','西','西北'];
export function installSun({renderer,active,start,close,select}){
    const root=document.createElement('section');
    root.id='dayPanel';root.setAttribute('aria-label','洛阳日照');root.hidden=true;
    root.innerHTML=`<style>${css}</style>
        <div class="sunRow"><h3>洛阳日照</h3><button id="foldSun" type="button" title="收起并保留日照 · U">收起　−</button></div>
        <div class="sunRow"><time id="sunTime"></time><input id="sunDate" aria-label="日期" type="date" min="2000-01-01" max="2100-12-31" value="2026-09-01"></div>
        <label class="sunSlider">
         <svg viewBox="0 0 260 55" preserveAspectRatio="none" aria-hidden="true">
          <path stroke="#dae6d247" d="M0 51.5h260"/><path id="skyPath"/><path id="skyDay"/><path id="skyTick"/><circle id="skyDot" r="4.6"/>
         </svg>
         <input aria-label="北京时间" type="range" id="sunMinute" step="1" min="0" max="1440" value="535"/>
        </label>
        <div class="sunRow solarInfo"><span id="sunRise"></span><span id="sunSet"></span></div>
        <div class="sunRow"><span id="sunAngle"></span><span id="sunDir"></span></div>
        <div class="sunRow sunRun">
          <button id="sunJune" title="6 月 21 日" aria-pressed="false">夏季</button>
          <button id="sunDec" title="12 月 22 日" aria-pressed="false">冬季</button>
          <button id="sunPlay" aria-pressed="false">播放至日落</button>
        </div>
        <div class="sunRow sunEnd"><span class="solarInfo">北京时间 · 日照估算</span><button id="resetSun" type="button">恢复晴昼</button></div>`;
    at('hud').appendChild(root);
    const open=document.createElement('button');open.id='solarOpen';open.textContent='日照';open.title='按日期和时间看太阳方位 · U';
    at('periods').appendChild(open);
    const date=at('sunDate'),minute=at('sunMinute');
    let calendar='2026-09-01',range,delay=0,day=false,playing=false,cursor=0;
    const play=at('sunPlay');
    function playback(on){
        playing=on;
        play.textContent=on?'暂停':range&&+minute.value>=range[1]?'从日出重放':'播放至日落';
        play.setAttribute('aria-pressed',String(on));
    }
    function advance(dt){
        if(!playing||!day||root.hidden)return;
        cursor=Math.min(range[1],cursor+dt*(range[1]-range[0])/40);
        if(Math.floor(cursor)!==+minute.value){minute.value=Math.floor(cursor);commit();}
        if(cursor>=range[1])playback(false);
    }
    function calc(){
        const t=Number(minute.value),light=lightPreset(calendar,t);
        const [a,b]=range;
        const P=u=>[260*(u-a)/(b-a),51.5-Math.max(0,sunlight(calendar,u).elevation)*.589];
        const [x,y]=P(t);
        at('skyDot').setAttribute('cx',x);at('skyDot').setAttribute('cy',y);
        at('skyTick').setAttribute('d','M'+x+' 52V'+y);
        const path=end=>Array.from({length:49},(_,i)=>(i?'L':'M')+P(a+(end-a)*i/48).join(' ')).join(' ');
        at('skyDay').setAttribute('d',path(t));
        at('skyPath').setAttribute('d',path(b));
        at('sunTime').textContent=hhmm(t);minute.setAttribute('aria-valuetext',hhmm(t));
        at('sunAngle').textContent='高度 '+light.elevation.toFixed(1)+'°';
        at('sunDir').textContent=days[Math.round(light.bearing/45)%8]+' · 方位 '+light.bearing.toFixed(1)+'°';
        return light;
    }
    function label(){
        if(!day)return;
        open.classList.add('selected');
        at('periods').querySelectorAll('[data-weather]').forEach(b=>b.classList.remove('selected'));
        const span=at('periodBtn').querySelector('span');
        if(span)span.textContent=hhmm(+minute.value);
    }
    function commit(){
        clearTimeout(delay);
        if(!day)return;
        renderer()?.period('day',calc());label();
    }
    function rangeForDate(){
        range=dayBounds(calendar);
        at('sunRise').textContent='日出 '+hhmm(range[0]);
        at('sunSet').textContent='日落 '+hhmm(range[1]);
        const value=+minute.value;
        minute.min=range[0];minute.max=range[1];
        minute.value=Math.max(range[0],Math.min(range[1],value));
        at('sunJune').setAttribute('aria-pressed',String(calendar.endsWith('-06-21')));
        at('sunDec').setAttribute('aria-pressed',String(calendar.endsWith('-12-22')));
        playback(false);
    }
    function reset(){
        playback(false);
        clearTimeout(delay);day=false;root.hidden=true;at('hud').classList.remove('sun-open');open.classList.remove('selected');
    }
    function fold(){playback(false);root.hidden=true;at('hud').classList.remove('sun-open');commit();at('view').focus({preventScroll:true});}
    function link(input){
        if(!input.has('date')||!input.has('minute'))return;
        const value=input.get('date'),t=Number(input.get('minute'));
        date.value=value;
        if(!date.value||!date.validity.valid||!Number.isInteger(t)||t<0||t>1440){date.value=calendar;return;}
        calendar=value;day=true;rangeForDate();minute.value=t;commit();
        root.hidden=false;at('hud').classList.add('sun-open');
    }
    async function show(){
        if(!root.hidden&&at('popup').hidden){fold();return;}
        if(!active()){await start();if(!active())return;}else close();
        if(!day){select('day');day=true;}
        root.hidden=false;at('hud').classList.add('sun-open');rangeForDate();commit();
    }
    open.onclick=show;
    date.oninput=()=>{
        if(!date.value||!date.validity.valid)return;
        calendar=date.value;rangeForDate();calc();clearTimeout(delay);delay=setTimeout(commit,90);
    };
    date.onblur=()=>{date.value=calendar;commit();};
    minute.oninput=()=>{playback(false);calc();clearTimeout(delay);delay=setTimeout(commit,90);};
    minute.onchange=commit;
    for(const [id,tail] of [['sunJune','06-21'],['sunDec','12-22']]){
        at(id).onclick=()=>{
            date.value=calendar=calendar.slice(0,5)+tail;rangeForDate();commit();
        };
    }
    play.onclick=()=>{
        if(playing){playback(false);return;}
        cursor=+minute.value>=range[1]?range[0]:+minute.value;
        minute.value=cursor;commit();playback(true);
    };
    root.addEventListener('keydown',e=>{
        if(e.code==='Escape'){fold();e.stopPropagation();e.preventDefault();}
        else if(e.target instanceof HTMLInputElement&&e.code!=='KeyU')e.stopPropagation();
    });
    at('foldSun').onclick=fold;
    at('resetSun').onclick=()=>{reset();select('day');};
    return {reset,show,fold,label,advance,link,get enabled(){return day;}};
}
