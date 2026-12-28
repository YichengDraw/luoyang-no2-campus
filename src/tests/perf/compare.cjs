require('./driver.cjs')(async ({id,mode,q,steps,count,moves,save,debug,variant,skip})=>{
    const {R,sim}=game,r=R.r,g=r.getContext(),C=R.camera,v=R.visibility;
    if(R.grade!==q)R.setQuality(q);if(R.mode!==mode)game.setPeriod(mode);
    v.enabled=false;R.time=5;await game.go(id);if(sim.spawn.id!==id)throw Error(id);
    const base=C.position.clone(),angle=C.quaternion.clone(),right=base.clone().set(1,0,0).applyQuaternion(angle);
    const one=new Uint8Array(4),sync=()=>g.readPixels(1,1,1,1,g.RGBA,g.UNSIGNED_BYTE,one);
    const W=g.drawingBufferWidth,H=g.drawingBufferHeight;
    const read=()=>{const a=new Uint8Array(4*W*H);g.readPixels(0,0,W,H,g.RGBA,g.UNSIGNED_BYTE,a);return a};
    const tick=(t=0)=>{
        const drive=moves?.29*Math.sin(t*.16):0;
        C.position.copy(base).addScaledVector(right,drive);C.quaternion.copy(angle);if(moves)C.rotateY(drive*.39);
        R.frame=26;R.display(0);
    };
    v.variant=variant;v.skip=skip;
    const capture=on=>{v.enabled=on;R.lens.reset();tick();return read();};
    for(let i=0;i<4;i++)tick();
    const before=capture(false),baseline=[R.drawCalls,R.triangles],images={};
    if(save)images.before=R.canvas.toDataURL('image/png').split(',')[1];
    const after=capture(true),current=[R.drawCalls,R.triangles],hidden=v.last,swaps=v.swaps;
    if(save)images.after=R.canvas.toDataURL('image/png').split(',')[1];
    const diff=[0,0,0];
    for(let j=0;j<after.length;j+=4){
        const e=Math.max(Math.abs(before[j]-after[j]),Math.abs(before[j+1]-after[j+1]),Math.abs(before[j+2]-after[j+2]));
        if(e){diff[0]++;diff[1]=Math.max(diff[1],e);diff[2]+=e}
    }
    const replay=variant==='replay';
    const move=j=>{
        if(!replay)return tick(j);
        const d=.705*Math.sin(j*.105);
        C.position.copy(base).addScaledVector(right,d);C.quaternion.copy(angle);C.rotateY(d*.31);C.rotateX(.06*Math.sin(j*.167));
        R.display(1/60);
    };
    const ab=[[],[]],overhead=[0,0],round=x=>+x.toFixed(3);
    for(let k=0;k<count;k++)for(const a of k%2?[1,0]:[0,1]){
        v.enabled=!!a;R.lens.reset();
        if(replay){
            C.position.copy(base);C.quaternion.copy(angle);R.time=5;R.frame=90;
            R.display(0,true);R.display(0);
        }else{tick(0);tick(1);}
        sync();
        const t0=performance.now();
        for(let j=0;j<steps;j++)move(j);
        const cpu=performance.now()-t0;sync();const full=performance.now()-t0;
        ab[a].push(round(full/steps));overhead[a]+=cpu/steps/count;
    }
    const median=a=>{const b=[...a].sort((x,y)=>x-y),m=b.length>>1;return b.length?round(b.length%2?b[m]:(b[m-1]+b[m])*.5):null};
    const bytes=v.static.reduce((n,k)=>n+(k.alt?.attributes.it.data.array.byteLength||0),0)+v.branches.reduce((n,k)=>n+k.dst.array.byteLength,0);
    return {id,mode,q,extraMB:round(bytes/1048576),baseline,current,diff,ms:ab.map(median),cpu:overhead.map(round),raw:debug?ab:undefined,hidden,planes:v.planes.length,swaps,images};
});
