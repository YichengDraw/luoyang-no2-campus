import * as T from 'three';
import {CampusRenderer} from '../client/render.js';
import {readAssets} from '../client/assets.js';
const now=performance.now.bind(performance);
(async()=>{
    const p=new URLSearchParams(location.search);
    const start=now(),data=await readAssets(()=>{});
    console.info('assets',now()-start);
    const renderer=new CampusRenderer(document.getElementById('view'),data,+(p.get('quality')||1));
    const C=renderer.camera;
    for(let a of data.S.actions)if(a.kind==='door')a.obj.rotation.z=a.rz+a.opened*a.sign*a.swing*Math.PI*.49;
    window.draw=(id,mode='day',q=0)=>{
        const v=data.S.views.find(x=>x.id===id);if(!v)throw Error(id);
        C.position.fromArray(v.eye);C.lookAt(new T.Vector3().fromArray(v.target));renderer.setFov(v.fov);
        if(mode!==renderer.mode)renderer.period(mode);
        renderer.display(1/60,true);
        renderer.display(1/60);
        return [renderer.drawCalls,renderer.triangles,Math.round(renderer.indoor*100)];
    };
    window.bench=async (frames=24)=>{
        const t=now();
        for(let i=0;i<frames;i++){
           renderer.display(1/60);await new Promise(r=>requestAnimationFrame(r));
        }
        return [Math.round(frames/(now()-t)*1000),renderer.drawCalls,renderer.triangles];
    };
    window.renderer=renderer;window.data=data;
    console.info('built',now()-start);
    window.draw('gate_drone');console.info('first image',now()-start);window.ready=true;
})().catch(e=>{console.error(e.stack);window.failed=true;});
