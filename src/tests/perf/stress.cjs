require('./driver.cjs')(async ({id,mode,q,steps,variant,save})=>{
    const {R,sim:s,windows:w,fx}=game,r=R.r,g=r.getContext(),C=R.camera,v=R.visibility;
    if(R.grade!==q)R.setQuality(q);if(R.mode!==mode)game.setPeriod(mode);
    v.enabled=false;R.time=5;await game.go(id);if(s.spawn.id!==id)throw Error(id);
    const door=(s.byType.door||[]).slice().sort((a,b)=>a.center.distanceToSquared(s.eye)-b.center.distanceToSquared(s.eye))[0];
    if(id==='sash'){
        s.warp({...game.views.find(a=>a.id==='class_window'),eye:[-46.48,38.742,10.20],target:[-46.311,39.20,10.236],mode:'walk',fov:78});
        for(let j=0;j<4;j++)s.frame(1/60);
        if(!w.use())throw Error('sash switch failed '+w.prompt());
    }
    if(id==='arrival')s.gate(1,true);
    if(['teach_corridor','class_front','dorm_room'].includes(id)){
        C.lookAt(door.center);s.startDoor(door,1);
    }
    const base=C.position.clone(),angle=C.quaternion.clone(),right=base.clone().set(1,0,0).applyQuaternion(angle);
    const W=g.drawingBufferWidth,H=g.drawingBufferHeight;
    const images={},a=new Uint8Array(W*H*4),b=new Uint8Array(W*H*4);
    const frame=(opt,data)=>{
        v.enabled=opt;R.lens.reset();R.frame=26;R.display(0);
        g.readPixels(0,0,W,H,g.RGBA,g.UNSIGNED_BYTE,data);
    };
    let impacts=0,restored=0,firstBad=null;
    const diff=[0,0,0],mirror=new Set(),gather=()=>R.statics.children.map(o=>[o,o.visible,o.geometry,o.instanceMatrix,o.count]);
    let modes=[],maxMB=0;
    for(let i=0;i<steps;i++){
        if(i===Math.floor(steps*.57)){
            if(id==='sash'&&!w.use())throw Error('sash close failed '+w.prompt());
            if(id==='arrival')s.gate(0,true);
            if(['teach_corridor','class_front','dorm_room'].includes(id))s.startDoor(door,0);
        }
        for(let j=0;j<(id==='arrival'?20:8);j++){w.update(1/60);s.frame(1/60);fx.update(1/60)}
        const d=i%4*.056,shift=Math.sin(i*.76)*.158,rotate=(i%4===0?0:i%4*.0107);
        C.position.copy(base).addScaledVector(right,shift);
        C.quaternion.copy(angle);C.rotateY(rotate);
        if(i%9===6)C.rotateY(1.13);
        if(i%9===7)C.rotateY(-.48);
        if(i%7===4)C.position.addScaledVector(right,1.08);
        if(i%8===5)R.setFov(53);else if(i%8===6)R.setFov(78);
        R.time+=.137;
        // Refresh secondary passes once. Then compare the main pass without
        // allowing time, physics or the source camera to change in between.
        v.enabled=true;R.display(0);const originals=gather();
        frame(false,a);
        if(save&&i===3)images.ref=R.canvas.toDataURL('image/png').split(',')[1];
        frame(true,b);
        if(save&&i===3)images.opt=R.canvas.toDataURL('image/png').split(',')[1];
        for(const [o,visible,geometry,matrix,n] of originals){
            if(o.geometry!==geometry||o.instanceMatrix!==matrix||o.visible!==visible||o.count!==n)throw Error('leaked geometry '+id+' '+i+' '+o.name);
        }
        restored++;
        for(let j=0;j<b.length;j+=4){
            const e=Math.max(Math.abs(a[j]-b[j]),Math.abs(a[j+1]-b[j+1]),Math.abs(a[j+2]-b[j+2]));
            if(e){if(firstBad===null)firstBad=i;diff[0]++;diff[1]=Math.max(diff[1],e);diff[2]+=e}
        }
        if(id==='sash')modes.push([...w.open][0]?.t||0);
        if(id==='arrival')modes.push(s.gates[0].t);
        if(['teach_corridor','class_front','dorm_room'].includes(id))modes.push(door.t);
        mirror.add(R.u.hasMirror.value);
    }
    if(id==='sash'&&Math.max(...modes.map(Math.abs))<.95)throw Error('incomplete sash opening');
    const extra=v.static.reduce((n,k)=>n+(k.alt?.attributes.it.data.array.byteLength||0),0)+v.branches.reduce((n,k)=>n+k.dst.array.byteLength,0);
    return {id,mode,q,diff,firstBad,restored,mirror:[...mirror],studio:!!R.studio?.live,window:R.panes.renders,range:modes.length?[Math.min(...modes),Math.max(...modes),modes[modes.length-1]]:null,extraMB:+(extra/1048576).toFixed(2),images};
});
