const fs=require('fs'),path=require('path'),esbuild=require('esbuild');
const env=process.env,prod=env.PROD||'dist',dest=env.HTML||'web/campus.html',folder=__dirname;
const bundle=esbuild.buildSync({
    entryPoints:[path.join(folder,env.ENTRY||'main.js')],platform:'browser',target:['es2021','safari16'],
    minify:!env.DEBUG,format:'iife',bundle:true,legalComments:'eof',write:false,charset:'utf8',
    define:{'__TEST__':env.DEV?'true':'false'}
}).outputFiles[0].text;
const assets=[...['scene.gz','labels.png','probes.bin.gz','probes.json'].map(f=>path.join(prod,f)),
    ...['branches.gz','branches.json','material.gz','texture.json','day.webp','gold.webp','blue.webp','rain.webp','flora.json','flora.webp','bed-air.mp3','bed-dusk.mp3','bed-wet.mp3','bed-room.mp3','bed-rain.mp3'].map(f=>path.join('web/assets',f))];
for(const optional of ['air.gz','hydro.gz','crown.gz']){const f=path.join('web/assets',optional);if(fs.existsSync(f))assets.push(f);}
const bounce=path.join(prod,'daylight.gz');
if(fs.existsSync(bounce)&&fs.statSync(bounce).mtimeMs>=fs.statSync(path.join(prod,'scene.gz')).mtimeMs)assets.push(bounce);
const extra=path.join(prod,env.LUX_OUT||'indirect.gz');
if(!env.NO_LUX&&fs.existsSync(extra)&&fs.statSync(extra).mtimeMs>=fs.statSync(path.join(prod,'scene.gz')).mtimeMs)assets.push(extra);
const read=name=>fs.readFileSync(path.join(folder,name),'utf-8');
let template=read(env.SHELLHTML||'shell.html');
template=template.replace('<!--VIEWS-->',()=>fs.readFileSync(path.join(prod,'views.json'),'utf8'));
let payload=assets.map(f=>'<script type="application/octet-stream" id="asset-'+path.basename(f)+'">'+fs.readFileSync(f).toString('base64')+'</script>').join('\n');
const embed=(id,name)=>{if(template.includes(id))template=template.replace(id,()=>read(name))};
template=template.replace('/*THEME*/',()=>['theme.css','chalk.css','book.css','track.css','scope.css','classcard.css','photograph.css'].map(read).join('\n'));embed('<!--CAMPUS-->','map.svg');
if(template.includes('<!--COVER-->')){
    let cover=fs.readFileSync(env.COVER||'web/assets/cover.webp').toString('base64');
    template=template.replace('<!--COVER-->',()=>cover);
}
if(template.includes('<!--MAPSVG-->'))template=template.replace('<!--MAPSVG-->',()=>fs.readFileSync(path.join(folder,'map.svg')).toString('base64'));
let text=template.replace('<!--ASSETS-->',()=>payload).replace('<!--GAME-->',()=>'<script>'+bundle.replace(/<\/script/gi,'<\\/script')+'</script>');
fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,text);
console.log('Packed',dest,(Buffer.byteLength(text)/1048576).toFixed(2),'MiB',bundle.length,'bytes JS');
