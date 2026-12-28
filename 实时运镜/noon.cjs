// Solar angle and sky colour come from the project's original on-site solar model.
const path=require('node:path'),{buildSync}=require('esbuild');
const env=process.env,mode=env.SUN,stamp=env.SUNDATE||'2026-12-22';
const lo=Number(env.SUN_START||590),hi=Number(env.SUN_END||933);
const smooth=t=>t*t*(3-2*t);
// The shot is cut between the desk notebook and the observation booth.
const a=[-42.953,34.042,9.804,-49.240,35.996,9.357];
const b=[-43.364,35.309,10.232,-49.621,37.116,9.784];
exports.cuts=selected=>selected.map(c=>{
    if(c.name!=='class_window')return c;
    const s={...c,solar:mode,id:'class_teacher'};
    s.frames=c.frames.map((f,j)=>{
        const u=j/(c.frames.length-1),t=.71*u+.29*smooth(u);
        const eye=a.map((v,k)=>v+(b[k]-v)*t);
        return [...eye,70.2,f[7]];
    });
    return s;
});
exports.install=async p=>{
    const module=path.resolve(env.MOVIE_SRC||'src','client','solar.mjs');
    const code=buildSync({entryPoints:[module],platform:'browser',globalName:'WinterSun',format:'iife',bundle:true,write:false}).outputFiles[0].text;
    await p.addScriptTag({content:code});
    await p.evaluate(({lo,hi,stamp,gain})=>{
        const old=window.actFilm;
        window.actFilm=(game,c,j,dt)=>{
            old(game,c,j,dt);
            if(!c.solar)return;
            const t=j/(c.frames.length-1);
            const minute=lo+(hi-lo)*t;
            const light=WinterSun.lightPreset(stamp,minute);
            const R=game.R;
            R.captureExposure=gain;R.period('day',light);
            if((j===0||j===c.frames.length-1)&&j!==c.logged){c.logged=j;console.log('MOV SOLAR '+c.solar+' '+minute.toFixed(1)+' min, h='+light.elevation.toFixed(2)+' az='+light.bearing.toFixed(2));}
        };
    },{lo,hi,stamp,gain:Number(env.DAY_EXPOSURE||.943)});
};
