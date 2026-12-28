// Input comes from bake_navigation.py --check. Compute exact 2-D clearance
// of level walking segments to the model's projected oriented boxes.
import {readFileSync} from 'node:fs';
import {routeTo,NAV_DESTINATIONS as D} from '../client/navigation.js';
const projected=JSON.parse(readFileSync(0,'utf8'));
const cell=3, ix=v=>Math.floor(v/cell);
const indexes=projected.map(list=>{
 const bins=new Map();
 for(const rec of list) {
    const [x,y,w,d,c,s]=rec, dx=w*Math.abs(c)+d*Math.abs(s)+.39, dy=w*Math.abs(s)+d*Math.abs(c)+.39;
    for(let i=ix(x-dx);i<=ix(x+dx);++i)for(let j=ix(y-dy);j<=ix(y+dy);++j) {
      const k=i*1024+j;if(!bins.has(k))bins.set(k,[]);
      bins.get(k).push(rec);
    }
 }
 return bins;
});
function sep(a,b,[x,y,w,d,c,s]) {
 const ax=(a.x-x)*c+(a.y-y)*s,ay=(a.y-y)*c-(a.x-x)*s;
 const bx=(b.x-x)*c+(b.y-y)*s,by=(b.y-y)*c-(b.x-x)*s;
 if(Math.min(ax,bx)>w+.38||Math.min(ay,by)>d+.38||Math.max(ax,bx)<-w-.38||Math.max(ay,by)<-d-.38) return 1;
 const dx=bx-ax,dy=by-ay,len=dx*dx+dy*dy;
 const u0=dx?(-w-ax)/dx:-Infinity,u1=dx?(w-ax)/dx:Infinity;
 const v0=dy?(-d-ay)/dy:-Infinity,v1=dy?(d-ay)/dy:Infinity;
 if((dx||Math.abs(ax)<=w)&&(dy||Math.abs(ay)<=d)&&Math.max(0,Math.min(u0,u1),Math.min(v0,v1))<=Math.min(1,Math.max(u0,u1),Math.max(v0,v1))) return 0;
 const p=(x,y)=>Math.max(0,Math.abs(x)-w)**2+Math.max(0,Math.abs(y)-d)**2;
 let dist=Math.min(p(ax,ay),p(bx,by));
 for(const x of [-w,w])for(const y of [-d,d]) {
    const t=((x-ax)*dx+(y-ay)*dy)/(len||1);
    if(t>0&&t<1)dist=Math.min(dist,(x-ax-t*dx)**2+(y-ay-t*dy)**2);
 }
 return Math.sqrt(dist);
}
const ids=Object.keys(D), hits=new Map(), seen=new Set();let checks=0,min=Infinity,bad=0,count=0;
for(const src of ids)for(const dest of ids) {
 const r=routeTo(D[src].p,dest), points=r?.points||[];
 for(let j=1;j<points.length;j++){
   let a=points[j-1],b=points[j]; if(a.step||a.floor!==b.floor)continue;
   const key=[a.x,a.y,b.x,b.y,a.floor].join(',');
   if(seen.has(key))continue;
   seen.add(key);++count;
   const bins=indexes[a.floor],entries=new Set();
   const steps=Math.max(1,Math.ceil(Math.hypot(b.x-a.x,b.y-a.y)/.29));
   for(let k=0;k<=steps;k++){
     const i=ix(a.x+(b.x-a.x)*k/steps), j=ix(a.y+(b.y-a.y)*k/steps);
     const bin=bins.get(i*1024+j); if(bin)for(const e of bin)entries.add(e);
   }
   for(let e of entries) {
      const d=sep(a,b,e);++checks;
      min=Math.min(min,d);
      if(d>=.273)continue;
      ++bad;const hkey=[a.floor,e[0],e[1],e[6]].join('/');
      const o=hits.get(hkey)||{d:1,n:0};++o.n;
      if(d<o.d) Object.assign(o,{d,src,dest,link:[a.x,a.y,b.x,b.y].map(k=>+k.toFixed(3))});
      hits.set(hkey,o);
   }
 }
}
console.log({count,checks,min,bad,distinct:hits.size});
for(const [k,v] of [...hits.entries()].sort((a,b)=>a[1].d-b[1].d).slice(0,18)){
 console.log(k,v.n,v.d.toFixed(4),v.src+'->'+v.dest,JSON.stringify(v.link))
}
if(bad) process.exitCode=1;

