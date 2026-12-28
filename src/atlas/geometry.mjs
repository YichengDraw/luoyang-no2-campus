// +Y runs up the illustrated plan, into the campus from the north gate.
export const PI=Math.PI, RAD=PI/180, clamp=(x,min,max)=>Math.max(min,Math.min(max,x));
export function wrap(a){return a-Math.floor((a+PI)/(2*PI))*2*PI}
export function pose(view){
  const [x,y,z]=view.target.map((v,i)=>v-view.eye[i]);
  return {heading:Math.atan2(x,y),pitch:Math.atan2(z,Math.hypot(x,y)),fov:clamp(+view.fov||72,35,100)};
}
// Preserve the specified horizontal field of view on a regular landscape frame.
// Limit the vertical spread in portrait, where the full width would distort the perimeter.
export function lens(fov,aspect,zoom){
  const nominal=Math.tan(fov*RAD/2)*clamp((aspect/1.6)**.39,.59,1.12);
  const th=Math.min(nominal,1.22*aspect)/zoom;
  const tx=Math.min(th,1.8,1.65*aspect);
  return [tx,tx/aspect];
}
export function project(bearing,alt,pitch,tx,ty){
  const c=Math.cos(alt),s=Math.sin(alt),z=c*Math.cos(bearing);
  const v=s*Math.cos(pitch)-z*Math.sin(pitch),front=z*Math.cos(pitch)+s*Math.sin(pitch);
  return front<=0?null:[.5+.5*Math.sin(bearing)*c/(front*tx),.5-.5*v/(front*ty)];
}
export function mapPoint(v){
  const x=v.eye[0]+142, y=390-v.eye[1];
  return {x:clamp(x,15,345),y:clamp(y,15,413),edge:x<15||x>345||y<15||y>413};
}
export function clusters(views,index,spacing=27,order=views.map((_,i)=>i)){
  const result=[];
  for(const i of [index,...order.filter(i=>i!==index)]){
    const p=mapPoint(views[i]);
    let g=result.find(g=>Math.hypot(p.x-g.x,p.y-g.y)<spacing);
    if(!g){g={...p,items:[]};result.push(g)}
    g.items.push(i);
  }
  return result;
}
// The red camera stays exactly where it was surveyed in the model. Give other
// badges room around printed names, with a fine line back to each true location.
export function mapBadges(groups,labels,width){
  const scale=360/width,placed=[];
  for(const [index,g] of groups.entries()){
    let best={x:g.x,y:g.y},cost=Infinity;
    if(index){
      const radius=(g.items.length>1?11:8)*scale;
      function sample(x,y,travel){
        if(x<radius||360-x<radius||y<radius||428-y<radius)return;
        let score=travel;
        for(const p of placed)if(Math.hypot(p.x-x,p.y-y)<30*scale)return;
        for(const p of groups)if(p!==g&&Math.hypot(p.x-x,p.y-y)<30*scale)return;
        for(const [cx,cy,hw,hh] of labels){
          const dx=Math.max(0,Math.abs(x-cx)-hw),dy=Math.max(0,Math.abs(y-cy)-hh);
          const gap=radius-Math.hypot(dx,dy);
          if(gap>0)score+=35+gap*3;
        }
        if(score<cost){best={x,y};cost=score}
      }
      sample(g.x,g.y,0);
      for(const r of [3,6,9,12,15,18,21,23,25,27,29]){
        if(cost<=r)break;
        for(let j=0;j<24&&cost>r;j++){
          const a=j*PI/12;
          sample(g.x+Math.sin(a)*scale*r,g.y-Math.cos(a)*scale*r,r);
        }
      }
    }
    placed.push(best);
  }
  return placed;
}
export function category(v){
  if(v.chapter)return v.chapter;
  const id=v.id;
  if(/^(class_|teach_|lesson)/.test(id))return '教学楼';
  if(/^(maker|museum|cradle|globe|vitrines|orbit|gallery|lab_entry|houde|meeting|prep|sancai|atelier|music|reading|stacks|art_court|laboratory|lectern|lecture|lecture_one|growth)$/.test(id))return '科教与艺术';
  if(/^(gym|gym_door|gym_high|hoops|arena|assembly|pingpong|basket|track|football|field_wide|field_match|love)$/.test(id))return '运动场馆';
  if(/^(dorm|dining|food|dine|upstairs|yaxian)/.test(id))return '校园生活';
  if(/^(overall|roofs|gate_drone|gate_wide|aerial_axis)$/.test(id))return '空中看校园';
  return '校门与中轴';
}
// Pointers denote camera bearings only. Avoid projecting outdoor scenes onto interior walls.
function interior(v){
  const s=v.id;
  if(/^class_(?!south)|^lesson($|_)/.test(s))return 'class';
  if(/^(class_south|houde|maker|lecture_one)$/.test(s))return s;
  if(/^dorm_(room|wash)/.test(s))return 'dorm';
  if(/^(dine|food|upstairs)$/.test(s))return 'food';
  if(/^(arena|hoops|assembly|gym_high|pingpong)$/.test(s))return 'arena';
  if(/^(museum|cradle|globe|vitrines|orbit|gallery)$/.test(s))return 'museum';
  if(/^(meeting|prep|sancai|atelier|music|stacks|laboratory|lectern|lecture|growth)$/.test(s))return s.replace(/^lectern$/,'lecture');
  return '';
}
export function neighbors(views,index,order=views.map((_,i)=>i)){
  const v=views[index],inside=interior(v),high=v.eye[2]>15&&v.mode==='fly';
  const candidates=[];
  for(const i of order){
    if(i===index)continue;
    const t=views[i];
    if(high){
      // At aerial heights use at most one representative viewpoint per building.
      if(interior(t)&&!['class_front','museum','hoops','food'].includes(t.id))continue;
    }else if(interior(t)!==inside)continue;
    const [dx,dy,dz]=t.eye.map((x,j)=>x-v.eye[j]),d=Math.hypot(dx,dy);
    if(d<1.5||d>(high?500:inside?45:128)||(!high&&Math.abs(dz)>17))continue;
    const score=d+Math.abs(dz)*1.4+(category(v)===category(t)?0:15);
    candidates.push({i,score,bearing:Math.atan2(dx,dy),alt:Math.atan2(dz-(high?0:1.13),d)});
  }
  const out=[];
  for(const p of candidates.sort((a,b)=>a.score-b.score)){
    if(out.every(o=>Math.abs(wrap(o.bearing-p.bearing))>21*RAD))out.push(p);
    if(out.length>=7)break;
  }
  return out;
}
