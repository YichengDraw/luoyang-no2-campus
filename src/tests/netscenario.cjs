// Shared by the offline browser and headless Rapier tests. Keep self-contained
// so Playwright can evaluate the same game sequence inside the page.
module.exports=function exerciseNets(ctx){
    const browser=!ctx,{sim:s,R}=ctx||window.game;
    const nets=s.nets,shots={},runs=[];
    const check=(q,m)=>{if(!q)throw Error(m);};
    const advance=n=>{while(n--)s.frame(1/60);};
    const round=n=>Math.round(n*1000)/1000;
    check(nets,'BallNets is not loaded');
    const goals=nets.units.filter(u=>u.spec.kind==='goal'),practice=nets.units.filter(u=>u.spec.kind==='practice');
    const sheets=R.campus.solids.filter(k=>k.softNet).length;
    check(goals.length===2&&practice.length===9,'goal instances: '+goals.length+'/'+practice.length);
    check(sheets===4*(goals.length+practice.length),'goal sheets: '+sheets);
    const ground=goals[0].obj.position;
    check(practice.every(u=>u.obj.position.distanceTo(ground)<128&&u.obj.position.distanceTo(ground)>1),'bad training-goal transform');
    const canvas=browser&&document.createElement('canvas'),c=browser&&canvas.getContext('2d');
    function capture(name,u,focus){
        if(!browser)return;
        const {camera:cam}=R,hoop=u.spec.hoop;
        const pos=(x,y,z)=>u.obj.position.clone().add({x:x*u.c-y*u.s,y:x*u.s+y*u.c,z});
        cam.up.set(0,0,1);
        if(hoop){
            cam.position.copy(pos(1.09,-.64,-.255));cam.lookAt(pos(0,.035,-.159));R.setFov(59);
        }else{
            cam.position.copy(pos(focus.x+1.96,-.29,1.42));cam.lookAt(pos(focus.x,1.59,focus.z));R.setFov(68);
        }
        cam.updateMatrixWorld(true);R.display(0,true);
        canvas.width=R.canvas.width;canvas.height=R.canvas.height;
        c.drawImage(R.canvas,0,0);
        shots[name]=canvas.toDataURL('image/jpeg',.96);
    }
    for(const id of ['hoops','basket','football']){
        const soccer=id==='football',kind=soccer?'football':'basketball';
        s.warp(id);advance(16);
        const ball=s.selection;
        check(ball?.kind===kind,id+' wrong selection: '+ball?.kind);
        if(!soccer){s.use();advance(35);check(s.holding===ball,id+' pickup failed');}
        const a=s.actionAt(soccer?'goal':'hoop'),u=nets.units.find(o=>o.a===a);
        check(u&&u.spec.kind===(soccer?'goal':id==='hoops'?'indoor':'hoop'),id+' net anchor mismatch');
        const rest=u.mesh.geometry,start=s.time,before=s.score[kind];
        const local=()=>{
            const x=ball.center.x-a.p[0],y=ball.center.y-a.p[1];
            return {x:u.c*x+u.s*y,y:u.c*y-u.s*x,z:ball.center.z-a.p[2]};
        };
        if(soccer)check(s.kick(),'kick refused');else s.sport();
        check(!s.holding,'throw refused');
        let first=0,last=0,live=0,max=0,peak=0,dropped=false,changes=0,prev=-1;
        let focus={x:0,z:1.05},touch=false,pull=false;
        for(let j=0;j<175;j++){
            s.frame(1/60);
            const q=local(),t=s.time-start;
            if(!soccer&&u.impacts&&q.z<-.59)dropped=true;
            if(!u.live)continue;
            const f=u.live.field;
            if(f.hits){
                if(!first)first=t;
                last=u.lastHit-start;
                live++;const g=u.mesh.geometry;
                check(g!==rest&&g.instanceCount===rest.instanceCount,id+' static wire while touching');
                const v=g.attributes.ix.data.version;
                if(v!==prev){prev=v;changes++;}
                if(f.offset>max){max=f.offset;peak=t;}
                if(!touch&&f.offset>.012){
                    touch=true;focus={x:q.x,z:Math.max(.48,Math.min(2.04,q.z))};
                    capture(id+'-touch',u,focus);
                }
                if(touch&&!pull&&t-first>(soccer?.026:.038)){
                    pull=true;capture(id+'-stretch',u,focus);
                }
            }
        }
        const score=s.score[kind]-before;
        const metrics={id,kind:u.spec.kind,score,first:round(first),last:round(last),peakTime:round(peak),
            offset:round(max),impacts:u.impacts,live,updates:changes,restores:u.restores,
            settled:!u.live&&u.mesh.geometry===rest,exit:soccer?null:dropped};
        runs.push(metrics);
        const report=JSON.stringify(metrics);
        check(score===1&&s.netWave?.type===(soccer?1:2)&&s.netWave.birth>=start,report);
        check(max>(soccer?.04:.015)&&max<.85&&changes>3&&u.impacts>=1&&metrics.settled&&touch&&pull,report);
        check(soccer||dropped,report);
        check((ball.cols[0].collisionGroups()&0x10)===0,'mask after release: '+id);
        capture(id+'-rest',u,focus);
        s.resetProp(ball);advance(12);
        check((ball.cols[0].collisionGroups()&0x10)===0,'mask after reset: '+id);
    }
    // Move the actual player capsule from outside the goal through its opening.
    // Keep the original inclined net as the pedestrian barrier.
    const u=goals[0];
    const eye=u.obj.position.clone().add({x:.76*u.s,y:-.76*u.c,z:1.63});
    s.at(eye);s.yaw=u.a.rz||0;s.pitch=0;advance(5);
    s.keys={KeyW:true};advance(89);s.keys={};advance(10);
    const distance=(s.eye.y-u.a.p[1])*u.c-(s.eye.x-u.a.p[0])*u.s;
    check(!s.flying&&distance>0&&distance<1.92,'pedestrian barrier '+distance);
    check(nets.units.every(u=>!u.live),'solver still running at rest');
    return {sheets,units:nets.units.length,pedestrian:round(distance),runs,shots};
};
