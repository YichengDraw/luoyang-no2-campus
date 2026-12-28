if(C.dropSections&&$('impact'))(()=>{
 const glass=$('dropGlass'),ctx=glass.getContext('2d'),range=$('dropSeek');
 const choice=$('dropChoice'),player=$('dropPlay');
 let series,example,index=0,next=0,playing=false,loading=false;
 const width=glass.width,height=glass.height,mid=width/2;
 function stop(){
   clearTimeout(next);playing=false;player.setAttribute('aria-pressed','false');
   player.textContent=example&&index===example.last?'重播':'慢放';
 }
 function draw(i){
   if(!example)return;
   index=Math.min(example.last,Math.max(0,i));range.value=index;
   const clock=(index*example.timestep_ms).toFixed(3)+' ms';
   $('dropClock').textContent=clock;
   $('dropStamp').textContent='纵剖面　'+clock;
   $('dropSize').textContent='直径 '+example.diameter_mm.toFixed(2)+' mm';
   range.setAttribute('aria-valuetext',clock);
   $('dropPrev').disabled=index===0;$('dropNext').disabled=index>=example.last;
   const a=example.facets[index],rad=example.radius_mm;
   const scale=mid/rad,base=height*.5;
   const cols=Array.from({length:mid},()=>[]);
   // The z-r faces can turn back on themselves, enclosing droplets or bubbles.
   // Scan through all crossings from below so a cavity stays filled with air.
   const skin=new Path2D();
   for(let k=0;k<a.length;k+=4){
     const p=a[k]*.001*scale,u=a[k+1]*.001*scale,q=a[k+2]*.001*scale,v=a[k+3]*.001*scale;
     for(const sign of [-1,1]){
       skin.moveTo(mid+sign*u,base-p);skin.lineTo(mid+sign*v,base-q)
     }
     const end=Math.min(mid,Math.ceil(Math.max(u,v)-.5));
     for(let col=Math.max(0,Math.ceil(Math.min(u,v)-.5));col<end;col++){
       cols[col].push(base-p-(q-p)*(col+.5-u)/(v-u));
     }
   }
   const bg=ctx.createLinearGradient(0,0,0,height);
   bg.addColorStop(0,'#092431');bg.addColorStop(.55,'#285365');bg.addColorStop(1,'#113341');
   ctx.fillStyle=bg;ctx.fillRect(0,0,width,height);
   const water=ctx.createLinearGradient(0,0,0,height);
   water.addColorStop(0,'#bbeced');water.addColorStop(.46,'#68bbc9');water.addColorStop(1,'#126d80');
   ctx.fillStyle=water;
   // Tiny discontinuities at adaptive cell boundaries are closed only on screen.
   for(let col=0;col<mid;col++){
     let line=cols[col];
     for(let d=1;index>0&&d<7&&line.length%2!==1;d++){
       const l=cols[col-d],r=cols[col+d];
       if(l&&l.length%2)line=l;else if(r&&r.length%2)line=r;
     }
     // A perfectly flat interface coincident with a grid face has no mixed cell.
     // At t=0 the sphere alone has two cuts. Restore the known pool plane as well.
     if(line.length%2===0)line=[...line,base];
     line.sort((a,b)=>a-b);
     for(let n=0;n<line.length;n+=2){
       const bottom=line[n+1]??height;
       ctx.fillRect(mid+col,line[n],1,bottom-line[n]);
       ctx.fillRect(mid-col-1,line[n],1,bottom-line[n])
     }
   }
   ctx.save();ctx.beginPath();
   const unit=rad>=16?5:2;
   for(let j=-20;j<=20;j++){
     const x=mid+scale*j*unit,z=base-scale*j*unit;
     ctx.moveTo(x,0);ctx.lineTo(x,height);ctx.moveTo(0,z);ctx.lineTo(width,z)
   }
   ctx.strokeStyle='#d7ecdd1c';ctx.lineWidth=1.5;ctx.stroke();ctx.restore();
   ctx.save();ctx.beginPath();ctx.setLineDash([13,13]);
   ctx.moveTo(0,base);ctx.lineTo(width,base);ctx.strokeStyle='#ffe6a9a3';ctx.lineWidth=1.8;ctx.stroke();ctx.restore();
   ctx.lineCap='round';ctx.strokeStyle='#c5f5ff56';ctx.lineWidth=8;ctx.stroke(skin);
   ctx.strokeStyle='#ebffff';ctx.lineWidth=2.35;ctx.stroke(skin);
   ctx.fillStyle='#f4fbf5';ctx.font='28px sans-serif';
   const length=unit*scale;
   ctx.fillRect(45,height-42,length,4);
   ctx.fillRect(45,height-50,3.5,15);ctx.fillRect(45+length-3.5,height-50,3.5,15);
   ctx.fillText(unit+' mm',45,height-65);
   $('impact').dataset.frame=index;
   if(!playing||index===example.last){stop();return;}
   next=setTimeout(()=>draw(index+1),Math.max(33,example.timestep_ms*195));
 }
 function pick(first=false){
   stop();example=series[+choice.value];range.max=example.last;
   $('dropExplain').textContent='每帧间隔 '+example.timestep_ms+' 毫秒，最细网格约 '+example.voxel_um.toFixed(1)+' 微米。图中的水平虚线标记静水面。';
   draw(first?Math.round(example.last*.33):0);
 }
 function play(){
   if(!example)return;
   if(playing){stop();return}
   playing=true;player.textContent='暂停';player.setAttribute('aria-pressed','true');draw(index===example.last?0:index+1)
 }
 choice.onchange=()=>pick();
 player.onclick=glass.onclick=play;
 range.oninput=()=>{stop();draw(+range.value)};
 $('dropPrev').onclick=()=>{stop();draw(index-1)};
 $('dropNext').onclick=()=>{stop();draw(index+1)};
 $('dropHead').onclick=()=>{stop();draw(0)};
 function read(){
   if(loading||series)return;loading=true;
   const s=document.createElement('script');s.src='校园图集/水景/雨滴.js';
   s.impactData=data=>{
     series=data;
     data.forEach((e,k)=>{
       e.facets=e.facets.map(raw=>{
         const b=atob(raw),buf=new Uint8Array(b.length);
         for(let n=0;n<b.length;n++)buf[n]=b.charCodeAt(n);
         return new Int16Array(buf.buffer)
       });
       choice.add(new Option(e.diameter_mm.toFixed(2)+' mm　/　'+e.speed.toFixed(2)+' m/s',k))
     });
     choice.value=Math.max(0,series.findIndex(e=>e.source==='leaf3'));
     pick(true);s.remove()
   };
   s.onerror=()=>{loading=false;$('dropStamp').textContent='请检查校园图集内的水景文件。'};
   document.body.append(s)
 }
 document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
 if('IntersectionObserver' in window){
    new IntersectionObserver(([e])=>{if(e.isIntersecting)read();else stop()},{rootMargin:'160px 0px'}).observe($('impact'))
 }else read()
})();
