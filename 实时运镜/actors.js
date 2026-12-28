// Match the original author's Blender actor clock in metres/seconds.
const flowCues=[[.388,2.307],[.089,1.234],[.609,1.593]];
const ease=x=>(x=Math.max(0,Math.min(1,x)),x*x*(3-2*x));
window.beginFilm=({R,sim:s},c)=>{
    if(c.name==='lab_taps'){
        const v=s.scene.views.find(v=>v.id===c.id);
        const d=t=>Math.hypot(...t.a.p.map((q,i)=>q-v.target[i]));
        c.station=s.taps.units.reduce((a,b)=>d(a)<d(b)?a:b);
        if(!c.station.a.ports||d(c.station)>1)throw Error('Missing tap');
    }
    if(c.name==='glassfall'){
        R.weather.setRate(29);R.weather.setWind(5,152,.29,false);
    }else if(c.mode==='rain')R.weather.set('shower',true);
    else if(R.weather.id!=='clear')R.weather.set('clear',true);
};
window.actFilm=({R,sim:s},c,j,dt)=>{
    const t=j/24,kind=c.name;
    if(kind==='globe'||kind==='museum'||kind==='cradle'){
        for(let a of s.byType.globe||[]){
            a.phi=.62*t-.81;
            a.obj.quaternion.setFromAxisAngle(a.axisV,a.phi).premultiply(a.baseQ);
        }
        R.moved=true;
    }
    if(kind==='cradle'){
        const phase=Math.sqrt(9.80665/.381)*t;
        for(let row of Object.values(s.grouped)){
            for(const i of [0,row.length-1]){
                let a=row[i];
                a.phi=(i?Math.min(0,Math.cos(phase)):Math.max(0,Math.cos(phase)))*.767*Math.exp(-.096*t);
                a.obj.quaternion.setFromAxisAngle(a.axisV,a.phi).premultiply(a.baseQ);
            }
        }
        R.moved=true;
    }
    if(kind==='food'){
        for(let [i,a] of (s.byType.fan||[]).entries()){
            if(a.p[2]>5.8)continue;
            a.obj.rotation.z=a.rz+i*2.39+t*(8.2+Math.sin(i*.7)*1.05);
        }
        R.moved=true;
    }
    if(kind==='lab_taps'){
        const v=c.station;
        for(const [k,b] of v.ports.entries()){
            const [on,off]=flowCues[k];
            const target=t>=on&&t<off;
            if(b.flow.open!==target)b.flow.set(target);
        }
        v.asleep=false;v.busy=true;
        v.a.on=v.ports.some(u=>u.flow.open);
    }
    if(kind==='arrival'){
        for(let a of s.gates){
            a.t=ease((t-.21)/2.91);
            a.obj.position.x=a.p[0]+a.dx*a.t;
        }
        R.moved=true;
    }
};
