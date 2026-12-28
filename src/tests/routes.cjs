module.exports=async({sim,turnTo,advance,stat,S,out})=>{
    const V=sim.eye.constructor;
    const r=v=>v.toArray().map(x=>Math.round(x*100)/100);
    out.routes={};
    function walk(name,spawn,points,options={}){
        sim.warp('arrival');sim.at(new V(...spawn));advance(.21);
        let data=out.routes[name]={start:r(sim.eye),path:[],ok:true},noMove=0;
        if(sim.flying){data.ok=false;console.log('NO SPAWN',name);return;}
        for(let [x,y,top] of points){
            let tread=Math.hypot(x-sim.position.x,y-sim.position.y);
            let stuck=null,n=0,travel=0;
            for(let j=0;j<80*(tread+2);j++){
                let dx=x-sim.position.x,dy=y-sim.position.y;
                if(Math.hypot(dx,dy)<.094)break;
                sim.yaw=Math.atan2(-dx,dy);sim.pitch=-.037;
                sim.keys={KeyW:true,ShiftLeft:!!options.run};
                sim.frame(1/60);travel+=sim.speed/60;n++;
                noMove=sim.speed<.27?noMove+1:0;
                if(noMove>14){
                    stuck=[];
                    for(let i=0;i<sim.controller.numComputedCollisions();i++){
                        const hit=sim.controller.computedCollision(i),c=hit.collider;
                        let elem=sim.objects.get(c.handle),mat=sim.solids.get(c.handle)?.m;
                        if(hit.normal1.z>.75)continue;
                        const size=c.halfExtents?.();
                        stuck.push([elem?.kind||mat,r(new V().copy(c.translation())),size?r(new V().copy(size)):null]);
                    }
                    break;
                }
            }
            sim.keys={};advance(.19);
            let at=r(sim.eye),dist=Math.hypot(at[0]-x,at[1]-y);
            let ok=dist<.39&&(!top||Math.abs(top-at[2])<.27);
            data.path.push({want:[x,y,top],at,ok,stuck,travel});
            if(!ok){data.ok=false;break;}
        }
        let last=data.path.at(-1);
        console.log('ROUTE',name,data.ok?'OK':'STOP',last.at,'target',last.want,'obstacle',JSON.stringify(last.stuck?.slice(0,2)));
    }
    walk('classroom-stair',[-37.56,24.66,10.2],[[-31.58,24.65,12.3],[-31.58,26.68,12.3],[-37.46,26.68,14.4]]);
    walk('classroom-down',[-37.56,26.68,14.4],[[-31.58,26.68,12.3],[-31.58,24.65,12.3],[-37.46,24.65,10.2]]);
    walk('science-stair',[32.33,58.8,2.4],[[32.33,66.05,4.21],[30.11,66.10,4.21],[30.11,58.98,6]]);
    walk('gym-stair',[31.05,213.54,1.80],[[31.05,204.14,4.56],[28.39,204.14,4.56],[28.39,213.57,7.32],[26.54,213.57,7.32],[26.54,201.60,7.32]]);
    walk('dining-side',[22.39,288.6,1.62],[[22.39,295.65,4.59],[22.39,302.48,7.5],[25.52,302.48,7.5]]);
    walk('dining-east-return',[22.39,316.39,1.62],[[22.39,309.67,4.59],[22.39,302.48,7.5],[25.52,302.48,7.5]]);
    walk('dining-west',[73.61,288.61,1.62],[[73.61,295.41,4.59],[73.61,302.48,7.5],[70.59,302.48,7.5]]);
    walk('dining-west-return',[73.61,316.39,1.62],[[73.61,309.67,4.59],[73.61,302.48,7.5],[70.59,302.48,7.5]]);
    walk('dining-front',[53.65,267.61,1.62],[[60.67,267.61,4.56],[68.43,267.61,7.5],[68.43,270.17,7.5]]);
    walk('dining-back',[53.65,341.39,1.62],[[60.67,341.39,4.56],[68.43,341.39,7.5],[68.43,338.65,7.5]]);
    walk('dining-back-run',[53.65,341.39,1.62],[[60.67,341.39,4.56],[68.43,341.39,7.5],[68.43,338.65,7.5]],{run:true});
    walk('cross-2',[-17.58,81,6],[[16.69,81,6]],{run:true});
    walk('cross-3',[-17.58,130,10.2],[[16.69,130,10.2]],{run:true});
    walk('running-track',[84.7,151.21,1.67],[[84.7,242.11,1.67]],{run:true});
    let doors=sim.byType.door.filter(a=>Math.abs(a.p[2]-8.58)<.05&&a.p[0]<-41&&a.p[0]>-53&&Math.abs(a.p[1]-31.3)<3.45);
    let a=doors.find(d=>d.sign>0);
    const start=a.p[0]+a.sign*a.w*.5;
    sim.at(new V(start,29.61,10.2));turnTo(a.center);advance(.14);
    const targeted=sim.choose()===a;sim.use();advance(1.28);
    out.door={targeted,opened:a.t};console.log('DOOR',out.door);
    walk('enter-class',[start,29.61,10.2],[[start,32.15,10.2]]);
    sim.warp('football');let ball=sim.actionAt('football');
    sim.at(ball.center.clone().add(new V(0,-1.26,1.5)));sim.pitch=-.048;sim.yaw=0;advance(.16);
    let go=sim.kick();advance(1.66);out.kick={go,score:sim.score.football,end:r(ball.center)};console.log('KICK',out.kick);
    sim.warp('hoops');let hoop=sim.actionAt('hoop'),bb=sim.actionAt('basketball');
    let P=hoop.center.clone().add(new V(0,0,.7));bb.body.setTranslation(P,true);bb.body.setLinvel(new V(0,0,-.85),true);
    advance(1.21);console.log('RIM',sim.score.basketball,r(bb.center));out.score=sim.score;
};
