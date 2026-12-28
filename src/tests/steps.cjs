module.exports=({sim,advance,out})=>{
 const V=sim.eye.constructor;
 const segments=[
  ['tile',[13.02,30.31,1.62],[16.38,30.55],.18],
  ['read',[13.92,124.9,1.62],[16.05,126.09],.18],
  ['rail',[31.06,18.90,1.62],[36.21,19.037],0],
  ['museum',[22.18,48.72,1.79],[28.35,51.39],.78],
  ['chalk',[17.83,205.014,1.62],[22.772,210.63],0],
  ['curb',[13.7,29.77,1.62],[16.807,30.312],.18],
 ];
 const records=[];
 for(const opt of [[.252,.14]]){

  const [height,width]=opt;sim.controller.enableAutostep(height,width,false);
  let results=[];
  for(const [id,x,y,z] of segments){
   sim.warp('arrival');sim.at(new V(...x));advance(.22);
   let top=-10,stuck=0,stop;
   for(let n=0;n<380;n++){
    const dx=y[0]-sim.position.x,dy=y[1]-sim.position.y;
    if(Math.hypot(dx,dy)<.094){stop='ok';break;}
    sim.yaw=Math.atan2(-dx,dy);sim.keys={KeyW:true,ShiftLeft:!!process.env.RUNNER};
    sim.frame(1/60);top=Math.max(top,sim.position.z-.864);
    if(sim.speed<.29&&n>10)stuck++;else stuck=0;
    if(stuck>12){
       const ctrl=sim.controller,col=ctrl.computedCollision(0);
       stop='at'+sim.position.x.toFixed(2)+','+sim.position.y.toFixed(2);
       if(process.env.OBS)console.log(id,stop,sim.ground,sim.vz.toFixed(2),Math.round(top*100),Array.from({length:ctrl.numComputedCollisions()},(_,i)=>{let c=ctrl.computedCollision(i);return [sim.solids.get(c.collider.handle)?.m,c.normal1.x,c.normal1.y,c.normal1.z,c.witness1.z].map(v=>typeof v==='string'?v:v?.toFixed(3))}).slice(0,4));
       break;
    }
   }
   results.push([id,stop,Math.round(top*100)].join(' '));sim.keys={};
  }
  records.push([opt,results]);console.log('STEPS',opt.join('/'),results.join(' | '));
 }
 out.steps=records;
};
