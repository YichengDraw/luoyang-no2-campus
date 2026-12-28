// node src/tests/netfield.mjs. No renderer or rigid engine required.
import assert from 'node:assert/strict';
import {netTemplate,NetField,knotPositions} from '../client/netfield.mjs';
const {abs,hypot,max,min,sin,cos,PI}=Math,dt=1/90;
const near=(a,b,e=1e-7)=>assert(abs(a-b)<e,a+' vs '+b);
const ball=(t,q={})=>({x:0,y:t.hoop?0:.15,z:t.hoop?.08:t.h*.48,vx:0,vy:t.hoop?0:16.31,
    vz:t.hoop?-5.4:0,wx:0,wy:0,wz:0,m:t.hoop?.625:.432,r:t.hoop?.12:.1099,...q});
const samples=[];
function flight(kind,q={},scale=1){
    const t=netTemplate(kind,scale),f=new NetField(t),b=ball(t,q),inbound=hypot(b.vx,b.vy,b.vz);
    let first=0,last=0,J=0,speed=0,recovered=0,exit=0,pull=0,drift=0,turn=0,peakY=-100;
    let idx=0;
    for(let i=1;i<196;i++){
        const s=i*dt;
        b.vz-=9.80665*dt;
        // Floor reaction is normally supplied by Rapier. A non-bouncing floor
        // isolates cord forces in this small numerical test.
        if(!t.hoop&&b.z+b.vz*dt<b.r)b.vz=(b.r-b.z)/dt;
        const old=f.peak;
        const hit=f.advance(dt,[b]);
        if(hit){
            if(!first)first=s;
            last=s;J+=b.impulse;
        }
        if(t.hoop&&b.z<-.58&&!exit)exit=s;
        for(let j=0;j<f.pos.length;j+=3){
            if(!t.inv[j]){
                assert(f.pos[j]===t.rest[j]&&f.pos[j+1]===t.rest[j+1]&&f.pos[j+2]===t.rest[j+2]);
            }else if(f.peak>old){
                const dy=f.pos[j+1]-t.rest[j+1];
                if(abs(dy)>abs(pull)){pull=dy;idx=j;}
            }
        }
        if(first){
            const motion=f.pos[idx+1]-t.rest[idx+1];
            if(pull*motion<0)turn=max(turn,abs(motion));
            if(f.quiet>.08){recovered=s;break;}
        }
        if(b.z>b.r)peakY=max(peakY,b.y);
        if(!exit)speed=max(speed,hypot(b.vx,b.vy,b.vz));
        drift=max(drift,abs(b.x));
    }
    assert(first>0&&J>.01&&recovered>last&&recovered<2.16,JSON.stringify({kind,q,recovered,last,J}));
    assert(f.peak>.001&&f.peak<.8,'peak '+f.peak);
    assert(Number.isFinite(b.wx+b.wy+b.wz+speed+f.offset));
    if(t.hoop)assert(exit>first&&exit<.52,'swish exit '+exit);
    else assert(speed<inbound+3.5,'unphysical speed '+speed);
    samples.push([kind,scale,+first.toFixed(3),+f.peak.toFixed(3),+recovered.toFixed(3)]);
    return {b,f,first,last,J,exit,pull,drift,turn,peakY};
}
for(const kind of ['goal','practice','hoop','indoor']){
    const t=netTemplate(kind),f=new NetField(t),v=knotPositions(t);
    assert(v.every(Number.isFinite));
    assert(t.strands.length>0&&t.strands.every(j=>j>=0&&j+2<v.length));
    for(let i=0;i<t.strands.length;i+=2){
        const a=t.strands[i],b=t.strands[i+1];
        assert(hypot(v[a]-v[b],v[a+1]-v[b+1],v[a+2]-v[b+2])>.012);
    }
    for(let i=0;i<4;i++)assert.equal(f.advance(dt,[]),false);
    near(f.offset,0);near(f.speed,0);
    const miss=ball(t,{x:8,y:1,z:1,vy:5});
    assert(!f.advance(dt,[miss]));
    near(miss.y,1+5*dt);near(miss.vy,5);near(miss.impulse,0);
    const anchor=t.hoop?12*3+2:3*(28+3)+2;
    f.pos[anchor]+=.042;
    const z=f.pos[anchor];
    f.advance(dt,[]);
    assert(f.pos[anchor]<z,'raised cord did not fall');
    f.reset();assert.deepEqual(f.pos,t.rest);
}
for(const kind of ['hoop','indoor']){
    const swish=flight(kind);
    assert(swish.drift<.008&&swish.J>.085&&swish.f.peak>.018);
    for(const yaw of [.11,1.42,PI,4.6]){
        const v=3.6;
        const q=flight(kind,{x:sin(yaw)*.05,y:-cos(yaw)*.05,vx:-sin(yaw)*v,vy:cos(yaw)*v,
            wx:cos(yaw)*8.94,wy:sin(yaw)*8.94});
        assert(q.J>swish.J&&hypot(q.b.vx,q.b.vy)<v*.75);
        assert(q.f.peak>.09&&q.f.peak<.58);
    }
    flight(kind,{vz:-1.1});
}
const regular=flight('goal'),power=flight('goal',{vy:22.3});
assert(regular.pull>.16&&regular.turn>.002&&regular.drift<.12);
assert(regular.f.peak<power.f.peak&&power.f.peak<.65&&power.J>regular.J);
assert(power.peakY<2.32&&power.b.vy<0&&power.b.vy>-5);
const reverse=flight('goal',{y:2.5,vy:-13});
assert(reverse.pull<-.15&&reverse.b.vy>0);
flight('goal',{x:-.78,y:0,z:.56,vy:15.1,vz:-2.6,wx:-16.26});
flight('goal',{x:1.2,y:.6,z:3.4,vy:0,vz:-13});
for(const sign of [-1,1]){
    const side=flight('goal',{x:3*sign,vx:15*sign,vy:0,y:.8});
    assert(side.b.vx*sign<1);
}
for(const s of [1,.454,.45]){
    const junior=flight('practice',{vy:18},s);
    assert(junior.b.vy<0&&junior.f.peak<.55);
}
// Simultaneous contacts must move two different regions of the same field.
{
    const t=netTemplate('goal'),f=new NetField(t);
    const pair=[ball(t,{x:-1}),ball(t,{x:1})],J=[0,0];
    for(let j=0;j<27;j++){
        f.advance(dt,pair);
        pair.forEach((b,i)=>J[i]+=b.impulse);
    }
    assert(pair.every((b,i)=>b.vy<0&&J[i]>5));
    assert(abs(J[0]-J[1])<.45);
}
console.log('NetField OK',samples.length,'flights. Rows: net, scale, first contact (s), peak (m), recovery (s).');
console.log(JSON.stringify(samples.filter((_,i)=>[0,1,6,7,12,13,15,18,19,21].includes(i))));
