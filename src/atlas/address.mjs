import {RAD,PI,clamp,pose,wrap} from './geometry.mjs';

export const PITCH_LIMIT=PI*.499;
export const ZOOM_MIN=.73,ZOOM_MAX=3.65;

function readPart(s){
  try{return decodeURIComponent(s||'')}
  catch{return s||''}
}
function number(params,name,defaultValue){
  const value=params.get(name);
  return value?.trim()&&Number.isFinite(Number(value))?Number(value):defaultValue;
}

// A portal may use ?scene=... or a direct fragment. A fragment is authoritative
// even in a browser that retains the incoming query on local file: URLs.
export function destination(url,views,routes){
  const raw=url.hash.slice(1);
  const [path,options='']=raw.startsWith('scene=')||raw.startsWith('route=')?['',raw]:raw.split('?');
  const params=new URLSearchParams(raw?options:url.search);
  const [id,light,route]=path.split('/').map(readPart);
  const camera=id||params.get('scene');
  let journey=routes.find(r=>r.id===(route||params.get('route')))||routes[0];
  let index=views.findIndex(v=>v.id===camera);
  const missing=!!camera&&index<0;
  if(index<0)index=journey.items[0];
  else if(!journey.items.includes(index))journey=routes[0];
  const wanted=light||params.get('light')||'day';
  const view=pose(views[index]);
  const yaw=wrap((number(params,'yaw',0)%360)*RAD);
  const pitch=clamp(number(params,'pitch',view.pitch/RAD)*RAD,-PITCH_LIMIT,PITCH_LIMIT);
  const zoom=clamp(number(params,'zoom',1),ZOOM_MIN,ZOOM_MAX);
  return {index,journey,light:wanted,missing,
    look:missing?{yaw:0,pitch:view.pitch,zoom:1}:{yaw,pitch,zoom}};
}

// yaw is relative to the panorama's centre. Pitch is measured up from the
// horizon. Using degrees in the address keeps hand-authored links readable.
export function fragment(camera,light,journey,look){
  const key='#'+encodeURIComponent(camera.id)+'/'+light+(journey.id==='all'?'':'/'+encodeURIComponent(journey.id));
  if(!look)return key;
  const options=new URLSearchParams();
  const yaw=+((wrap(look.yaw)/RAD).toFixed(3));
  if(yaw)options.set('yaw',yaw);
  if(Math.abs(look.pitch-pose(camera).pitch)>RAD*.0006)options.set('pitch',+(look.pitch/RAD).toFixed(3));
  if(Math.abs(look.zoom-1)>.00006)options.set('zoom',+look.zoom.toFixed(4));
  const suffix=options.toString();
  return key+(suffix?'?'+suffix:'');
}

export function localAddress(location,hash){
  const clean=new URL(location.href);
  clean.search='';
  clean.hash=hash;
  return clean.href;
}
