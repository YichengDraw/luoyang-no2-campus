/* Bundle via src/tests/check.sh with FAST=1 WALK=1, or set WALK to
   comma-separated view ids. Optional WALK_FROM overrides the north gate.
   Only the initial placement uses sim.warp.
   All travel goes through the normal controller, keyboard and door prompts. */
const {CampusNavigation, NAV_DESTINATIONS}=require('../client/navigation.js');
const selected='class_front,museum,prep,sancai,reading,gym_high,food,dorm_room,track';
const tidy=n=>Math.round(n*100)/100;
const point=p=>[tidy(p.x),tidy(p.y),tidy(p.z)];
const horizontal=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);

module.exports=async({sim,advance,turnTo,out})=>{
    const raw=process.env.WALK||'1';
    const ids=raw==='all'?Object.keys(NAV_DESTINATIONS)
        :(raw==='1'?selected:raw).split(/[ ,]+/).filter(Boolean);
    const nav=new CampusNavigation(), result=out.walk={};
    const feet=()=>({x:sim.position.x,y:sim.position.y,z:sim.position.z-.864});
    function blocking() {
        const hits=[],controller=sim.controller;
        for(let j=0;j<controller.numComputedCollisions();j++) {
            const hit=controller.computedCollision(j), c=hit.collider;
            if(!c||hit.normal1.z>.76) continue;
            const thing=sim.objects.get(c.handle);
            const label=thing?.kind||sim.solids.get(c.handle)?.m||'wall';
            hits.push([label,point(c.translation())]);
            if(hits.length===2) break;
        }
        return hits;
    }
    function nearDoor() {
        const p=feet(),pts=nav.route.points;
        // The aligned approach can include a turn immediately in front of
        // the door, before the crossing vertex becomes the active target.
        for(let i=nav.index;i<Math.min(pts.length,nav.index+5);i++) {
            const q=pts[i];
            if(horizontal(p,q)>2.27 || Math.abs(q.z-p.z)>1.05) break;
            if(q.door) return q;
        }
        return null;
    }
    function interact(q) {
        // Aim as a user would. use() has no argument: all line-of-sight,
        // prompt priority and reach limits are those of the live game.
        const candidates=sim.byType.door.filter(a=>{
            if(a.goalFraction>.46||Math.abs(a.p[2]-q.z)>.98)return false;
            const dx=q.x-a.p[0],dy=q.y-a.p[1],c=Math.cos(a.rz),s=Math.sin(a.rz);
            const along=(dx*c+dy*s)*a.sign;
            return Math.abs(dy*c-dx*s)<.13 && along>-.31 && along<a.w+.31;
        }).sort((a,b)=>horizontal(q,a.center)-horizontal(q,b.center));
        if(!candidates.length) return false;
        sim.keys={};
        for(const door of candidates) {
            turnTo(door.center);
            if(sim.choose()!==door) continue;
            sim.use();
            if(door.goalFraction>.46) {
                advance(.9);
                return true;
            }
        }
        return false;
    }
    for(const id of ids) {
        sim.warp(process.env.WALK_FROM||'arrival');advance(.21);
        const route=nav.start(feet(),id);
        const data=result[id]={ok:false,metres:tidy(route?.distance||0),opened:0};
        const start=sim.time, limit=route?route.distance*.91+29:0;
        let waiting=false,last=feet(),progress=sim.time,best=Infinity,turnIndex=-1;
        let frame,reason=route?'deadline':'no route',recheck=0;
        while(route&&sim.time-start<limit) {
            const p=feet();
            frame=nav.update(p,sim.yaw,{flying:sim.flying});
            if(!frame) {reason='route cancelled';break;}
            if(frame.done) {data.ok=true;break;}
            if(sim.flying) {reason='floor';break;}
            if(!waiting && Math.abs(p.y)<3.93 && p.x> -8.2 && p.x<2.62) {
                waiting=true;
                // Proximity opens the sliding gate. Allow time for the
                // stacked leaves to move out of the way before continuing.
                advance(2.64); progress=sim.time; continue;
            }
            if(frame.toTurn<2.28&&sim.time>=recheck) {
                const q=nearDoor(); recheck=sim.time+.13;
                if(q&&interact(q)) {
                    ++data.opened;progress=sim.time;continue;
                }
            }
            if(frame.distance<best-.14 || horizontal(last,p)>.38) {
                if(frame.distance<best-.14) {best=frame.distance;progress=sim.time;}
                last=p;
            }
            if(sim.time-progress>2.5) {reason='blocked';break;}
            if(nav.index!==turnIndex&&Math.abs(frame.turn)>1.09&&sim.speed>1) {
                advance(.09);turnIndex=nav.index;continue;
            }
            turnIndex=nav.index;
            sim.yaw-=frame.turn;
            sim.pitch=frame.next.step?-.29:-.08;
            sim.keys={KeyW:true,ShiftLeft:process.env.WALK_RUN==='1'&&!frame.next.step&&frame.toTurn>9};
            sim.frame(frame.toTurn>5?1/24:1/60);
        }
        sim.keys={};
        data.seconds=tidy(sim.time-start);data.at=point(feet());
        if(!data.ok) {
            Object.assign(data,{reason,leg:nav.index,
                from:nav.route&&point(nav.route.points[nav.index-1]),
                next:frame&&point(frame.next),obstacle:blocking()});
            console.log('WALK STOP',id,JSON.stringify(data));
        } else {
            console.log('WALK OK',id,data.metres+'m',data.seconds+'s',data.opened+' doors');
        }
        nav.cancel();
    }
    console.log('WALK',Object.values(result).filter(r=>r.ok).length+'/'+ids.length);
};

