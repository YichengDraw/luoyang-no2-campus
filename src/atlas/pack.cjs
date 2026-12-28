// PANO_DIR=/path/to/panos VIEWS=/path/to/views.json HTML=/path/to/全景校园.html node src/atlas/pack.cjs
// SPLIT=1 emits one demand-loaded local script per panorama in a sibling 全景数据 folder.
const fs=require('node:fs'), path=require('node:path'), {spawnSync}=require('node:child_process');
const esbuild=require('esbuild');
const env=process.env,split=env.SPLIT==='1';
for (const key of ['PANO_DIR','VIEWS','HTML'])if(!env[key])throw Error('Missing '+key);
const read=name=>fs.readFileSync(path.join(__dirname,name),'utf8');
const viewsFile=JSON.parse(fs.readFileSync(env.VIEWS,'utf8'));
const files=new Map(fs.readdirSync(env.PANO_DIR).filter(f=>/\.jpe?g$/i.test(f)).map(f=>[f.replace(/\.jpe?g$/i,''),path.join(env.PANO_DIR,f)]));
const views=[], photos=[], previews=[];
const ids=new Set();
for (const raw of viewsFile.views||viewsFile){
  const {id,title,eye,target,fov,mode,area,note}=raw;
  const variants={}; let preview;
  for(const time of ['day','gold','blue','rain']){
    const file=files.get(id+'-'+time);
    if(!file||!fs.statSync(file).size)continue;
    if(!preview)preview=file;
    const stem=/^[a-zA-Z0-9_-]+$/.test(id)?'view-'+id:'camera-'+Buffer.from(id).toString('hex');
    const key=split?stem+'-'+time:'p'+(photos.length+1);
    photos.push({file,key});
    variants[time]=key;
  }
  if(!preview)continue;
  if(ids.has(id))throw Error('Duplicate camera '+id);
  ids.add(id);
  if(!title||eye?.length!==3||target?.length!==3||![...eye,...target].every(Number.isFinite))throw Error('Missing title or invalid pose for '+id);
  const [x,y,z]=target.map((v,i)=>v-eye[i]);
  previews.push({file:preview,pitch:Math.atan2(z,Math.hypot(x,y)),fov:fov||72});
  views.push({id,title,eye,target,fov,mode,area,note,variants});
}
if(!views.length)throw Error('No matching panoramas found in '+env.PANO_DIR);
if(!env.NO_THUMBS){
  const result=spawnSync(env.PYTHON||'python3',[path.join(__dirname,'thumbs.py')],{
    input:JSON.stringify(previews),encoding:'utf8',maxBuffer:48*1024*1024
  });
  if(result.status===0){
    JSON.parse(result.stdout).forEach((thumb,i)=>views[i].thumb=thumb);
  }else console.warn('No thumbnails. '+(result.stderr||result.error||'').toString().slice(-400));
}
const license=fs.readFileSync(path.resolve(path.dirname(require.resolve('three')),'../LICENSE'),'utf8');
const js=esbuild.buildSync({entryPoints:[path.join(__dirname,'main.js')],platform:'browser',
  target:['es2021','safari16'],minify:!env.DEBUG,format:'iife',bundle:true,
  nodePaths:(env.NODE_PATH||'').split(path.delimiter).filter(Boolean),legalComments:'eof',
  write:false,charset:'utf8'
}).outputFiles[0].text.replace(/<\/script/gi,'<\\/script');
const collection=require('./routes.cjs')(views);
// Read label centres directly from the same illustrated plan the visitor sees.
// The plan generator translates by (142,390), inverts Y, then sets centred type.
const map=read('../client/map.svg'),labels=[];
for(const [,attributes,value] of map.matchAll(/<text\b([^>]+)>([^<]+)<\/text>/g)){
  const xy=attributes.match(/translate\(([-.\d]+)[ ,]+([-.\d]+)\)/);
  const em=+attributes.match(/font-size="([.\d]+)"/)?.[1];
  if(!xy||!em)continue;
  const half=[Math.min(value.length,18)*em*.53+1,em*.63+1];
  if(/rotate\(8\d/.test(attributes))half.reverse();
  labels.push([142+Number(xy[1]),390-Number(xy[2]),...half]);
}
const json=JSON.stringify({...collection,license,split,labels}).replaceAll('<','\\u003c');
const [before,after]=read('shell.html').replace('/* CSS */',()=>read('style.css'))
  .replace('@@LOCAL_SCRIPTS@@',split?' file:':'')
  .replace('@@MAP@@',()=>Buffer.from(map).toString('base64'))
  .replace('@@JSON@@',()=>json).replace('/* BUNDLE */',()=>js).split('<!-- PHOTOS -->');
if(!after)throw Error('Missing panorama slot');
fs.mkdirSync(path.dirname(env.HTML),{recursive:true});
const dir=path.join(path.dirname(env.HTML),'全景数据');
if(split)fs.mkdirSync(dir,{recursive:true});
// No giant string joins. In particular a large atlas may exceed V8's single-string size limit.
const fd=fs.openSync(env.HTML+'.part','w');
let dataBytes=0;
try{
  fs.writeFileSync(fd,before);
  for(const {file,key} of photos){
    if(split){
      const dest=path.join(dir,key+'.js'),stored=fs.statSync(dest,{throwIfNoEntry:false});
      const original=fs.statSync(file);
      // Keep already-complete chunks stable across partial exports.
      const bytes=4*Math.ceil(original.size/3)+('document.currentScript?.deliverPanorama?.("'+key+'","");\n').length;
      if(stored&&stored.size===bytes&&stored.mtimeMs>=original.mtimeMs){dataBytes+=bytes;continue}
    }
    const image=fs.readFileSync(file);
    if(image[0]!==255||image[1]!==216)throw Error('Invalid JPEG '+file);
    const b64=image.toString('base64');
    if(split){
      const dest=path.join(dir,key+'.js');
      // The only receiver is the requesting script element. Stale script loads
      // cannot change the current image, and no scene payload is stored globally.
      const src='document.currentScript?.deliverPanorama?.("'+key+'","'+b64+'");\n';
      fs.writeFileSync(dest+'.part',src);
      fs.renameSync(dest+'.part',dest);
      dataBytes+=src.length;
    }else{
      fs.writeFileSync(fd,'<script type="application/octet-stream" id="'+key+'">'+b64+'</script>\n');
    }
  }
  fs.writeFileSync(fd,after);
}finally{fs.closeSync(fd)}
fs.renameSync(env.HTML+'.part',env.HTML);
console.log(views.length+' 机位 · '+photos.length+' 全景 · '+views.filter(v=>v.thumb).length+' 缩略图 · '+(fs.statSync(env.HTML).size/1048576).toFixed(1)+' MiB · '+env.HTML);
if(split)console.log('独立数据 · '+(dataBytes/1048576).toFixed(1)+' MiB · '+dir);
console.log(collection.routes.map(r=>r.title+' '+r.items.length).join(' · '));
console.log(collection.views.map(v=>v.id+':'+Object.keys(v.variants).map(k=>k[0]).join('')).join(' '));
