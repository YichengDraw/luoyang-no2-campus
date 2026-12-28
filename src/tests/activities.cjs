const assert=require('node:assert/strict');
module.exports=({sim,stat,advance,turnTo,out,S})=>{
  let results={},failed=[];
  const pick=(id,kind)=>{
    if(!S.views.some(v=>v.id===id))return;
    sim.warp(id);advance(.23);
    let r=stat(),s=sim.selection;
    if(r.select!==kind)failed.push(id+' selected '+r.select+' (wanted '+kind+')');
    results[id]=[r.eye,r.select];
    console.log(id,r.select||'-',r.eye.join(','),r.ground);
    return s;
  };
  for(let [id,want] of Object.entries({lesson_book:'book',lesson_light:'switch',lesson:'screen',spring:'jet',assembly:'screen',bike:'bicycle',globe:'globe',cradle:'pendulum'})){
    let x=pick(id,want);if(!x)continue;
    if(want==='book'){sim.use();advance(.54);if(sim.holding!==x)failed.push(id+' failed to lift');sim.use();sim.resetProp(x);}
  }
  for(let id of ['hoops','basket']){
    let a=pick(id,'basketball');
    if(a?.kind!=='basketball')continue;
    sim.use();advance(.6);if(a!==sim.holding)failed.push('pickup '+id);
    let ring=sim.actionAt('hoop'),score=sim.score.basketball;
    const start=a.center.clone();sim.sport();
    let peak=start.z,swish=false,error=500;
    for(let i=0;i<155;i++){
      sim.frame(1/60);peak=Math.max(a.center.z,peak);
      if(a.center.z>ring.center.z-.03)error=Math.min(error,ring.center.distanceTo(a.center));
      if(sim.netWave&&sim.netWave.type===2&&sim.netWave.birth>sim.time-.09)swish=true;
    }
    results[id].push({launch:start.toArray(),peak,error,score:sim.score.basketball-score,swish});
    console.log(id,'peak',peak.toFixed(3),'net',swish,'scored',sim.score.basketball-score);
    if(!swish||sim.score.basketball-score!==1)failed.push(id+' missed');
    sim.resetProp(a);advance(.2);
  }
  let ball=pick('football','football');if(ball?.kind==='football'){
    let clock=sim.time,score=sim.score.football;
    const success=sim.kick();advance(1.4);
    let net=sim.netWave?.birth>clock&&sim.netWave.type===1;
    let goal=sim.actionAt('goal');
    results.football.push({kick:success,score:sim.score.football-score,net,pos:ball.center.toArray(),goal:goal.center.toArray()});
    console.log('football',results.football.at(-1));
    if(!success||sim.score.football-score!==1||!net)failed.push('kick score/net');
    sim.resetProp(ball);advance(.22);
  }
  console.log('activities',failed.length?failed:'OK');
  out.activities={results,failed};
  if(failed.length&&process.env.CHECK)process.exitCode=1;
}
