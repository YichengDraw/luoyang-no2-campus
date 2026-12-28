import * as T from 'three';
import {AirField,WINDS,WNAME,compass,drops} from './airfield.mjs';
const {min,max,round,exp,log1p,sin,cos,hypot}=Math;
const clip=(x,lo,hi)=>min(hi,max(lo,x)),damp=(a,b,w)=>a+(b-a)*w;
const V=T.Vector3,V2=T.Vector2,V4=T.Vector4;
// Cloud obscuration, photometric visibility at ground (m), liquid equivalent
// precipitation (mm/h), temperature (C), wind grade, gust fraction, wet and snow.
const table={
    clear:['晴朗',0,0,0,22,2,.16,0,0],
    broken:['多云',.46,5700,0,20,3,.21,0,0],
    grey:['阴天',.96,2900,0,14,3,.19,0,0],
    mist:['晨雾',.78,135,0,8,1,.09,.18,0],
    drizzle:['细雨',.91,1140,.8,15,2,.12,.62,0],
    shower:['阵雨',1,650,10,18,4,.29,1,0],
    heavy:['大雨',1,300,28,16,5,.31,1,0],
    storm:['暴雨',1,150,68,19,7,.41,1,0],
    after:['雨霁',.28,4500,0,20,2,.13,.96,0],
    flurry:['小雪',.87,1210,.6,-1,2,.17,.12,.24],
    snow:['大雪',.985,420,3.2,-4,3,.21,.08,.73],
    blizzard:['风雪',1,95,8,-8,7,.40,0,.94]
};
export const climates=Object.keys(table);
export const skyName=k=>table[k]?.[0]||'晴朗';
export const isSnow=k=>!!table[k]?.[8];
const defaultBearing=342;
export class Weather{
    constructor(R,data){
        this.R=R;
        this.air=new AirField(data);
        const a=this.air;
        const wind=new T.Data3DTexture(a.texels,a.x,a.y,a.z);
        wind.format=T.RGBAFormat;wind.type=T.UnsignedByteType;wind.magFilter=wind.minFilter=T.LinearFilter;
        wind.unpackAlignment=1;wind.needsUpdate=true;
        const u=R.u;
        for(let [key,val] of Object.entries({
            uFlow:wind,flowOrigin:new V4(a.x0,a.y0,a.dx,1/a.q),
            windRef:new V4(),localAir:new V(),basinAir:new V(),jetAir:new V(),
            overcast:0,obscure:0,visibilityM:10000,skyTexShift:new V2(),cloudUV:new V2(),cloudShade:0,
            rainRate:0,groundIce:0,snowRate:0,snowTint:0,stormLevel:0,taAir:0,sleetDrift:new V(),
            timeDrift:new V4(),fogTime:0,dropSlope:2.8,skyGlare:1
        }))u[key]={value:val};
        this.time=0;this.custom=false;this.userWind=false;
        this.userBearing=false;this.angle=defaultBearing;
        this.gust=.16;this.level=2;this.ref=WINDS[this.level];
        this.set('clear',true);
    }
    set(id,init=false){
        if(!climates.includes(id))return;
        const [name,cloud,visibility,rate,temp,grade,gust,wet,snow]=table[id];
        Object.assign(this,{id,name,cloud,visibility,rate,temp,wet,snow});
        this.rain=snow>0?0:rate;this.flakes=snow>0?rate:0;this.dropLaw=drops(this.rain);
        this.custom=!init;this.sight=0;
        if(!this.userWind){this.level=grade;this.gust=gust;}
        this.setWind(this.level,this.angle,this.gust,false);
        if(this.R.preset)this.light();
    }
    period(id,solar){
        if(!solar){
            if(id==='rain')this.set('shower',true);
            else if(!this.custom)this.set('clear',true);
        }
        this.light();
    }
    setWind(level,bearing=this.angle,gust=this.gust,manual=true){
        const r=this.R,u=r.u;
        this.level=clip(round(level),0,17);this.ref=WINDS[this.level];
        this.angle=((round(bearing)%360)+360)%360;this.gust=clip(gust,0,.65);
        if(manual)this.userWind=true;
        if(this.air.set(this.angle))u.uFlow.value.needsUpdate=true;
        u.windRef.value.set(this.air.ex,this.air.ey,this.ref,this.gust);
        u.wind.value=this.ref?min(7,Math.pow(this.ref/3.65,.84)):0;
        this.update(0,r.camera.position);
        r.invalidate();
    }
    setRate(rate){
        if(table[this.id][3]===0&&rate>0)this.set('shower');
        const ice=isSnow(this.id);
        this.rate=clip(rate,0,ice?15:120);
        this.flakes=ice?this.rate:0;this.rain=ice?0:this.rate;
        this.dropLaw=drops(this.rain);
        this.light();
    }
    light(){
        const R=this.R,u=R.u,p=R.preset;
        const t=table[this.id],cloud=this.cloud;
        const dark=R.mode==='blue',rainPreset=R.mode==='rain'&&this.id==='shower';
        const base=R.mode==='rain'&&!rainPreset?R.baseDay:p;
        const heavy=clip((this.rain-6)/74,0,1),frost=isSnow(this.id);
        const fog=this.id==='mist',v=1.0-(rainPreset?0:cloud);
        const mist=dark?[.055,.075,.133]:fog?[.692,.751,.788]:frost?[.61,.668,.721]:[.325,.387,.455];
        const dim=dark?.29:1;
        const intensity=dark?.083:fog?.62:frost?.72:.543-.252*heavy;
        const haze=this.sight?this.sight:t[2]?t[2]*((this.rate>0&&t[3]>0)?clip(Math.pow(t[3]/this.rate,.59),.4,3.64):1):0;
        const s=rainPreset?0:cloud;
        u.wet.value=this.wet;u.rainRate.value=this.rain;u.snowRate.value=this.flakes;
        u.dropSlope.value=this.dropLaw.lambda;
        u.taAir.value=this.temp;u.groundIce.value=this.snow;
        u.obscure.value=fog?1:frost?.7:this.rain?.46:0;
        u.overcast.value=rainPreset?0:cloud;u.stormLevel.value=heavy;
        u.visibilityM.value=haze||3.912/base.haze;
        u.sunColor.value.fromArray(base.color).multiplyScalar(.046+.954*Math.pow(max(0,1-s),1.61));
        const l=damp(base.daylight,intensity,s);
        u.daylight.value=l;
        u.lampFactor.value=dark?1:Math.max(base.lamp,.51*cloud+(fog?.19:0)+heavy*.29);
        u.fogColor.value.fromArray(base.mist).lerp(new V(...mist).multiplyScalar(1-.492*heavy),s);
        if(rainPreset)u.fogColor.value.multiplyScalar(1-heavy*.46);
        if(R.mode==='gold'&&!dark&&s>0)u.fogColor.value.lerp(new V(...p.mist),.32*(1-s));
        u.skyMap.value=R.data.sky[base.sky];
        if(s&&u.solarArc.value>=0&&u.solarMix.value<.5)u.skyMap.value=R.data.sky.gold;
        u.skyGold.value=s?R.data.sky.rain:R.data.sky.gold;
        u.skyScale.value=base.skyScale;
        u.skyGlare.value=rainPreset?.035:Math.pow(1-s,3);
        u.snowTint.value=frost?1:0;
        u.cloudShade.value=this.id==='broken'?.36:this.id==='after'?.158:0;
        u.haze.value=haze?3.912/haze:base.haze;
        this.ev=damp(base.ev,dark?1.7:frost?1.12:fog?1.07:1.376+heavy*.23,s);
        u.timeDrift.value.w=dim;
        R.invalidate();
    }
    sample(out,x,y,z,t=this.time){
        return this.air.sample(out,x,y,z,t,this.ref,this.gust);
    }
    update(dt,pos){
        this.time+=dt;
        const u=this.R.u,t=this.time;
        const wind=this.sample(u.localAir.value,pos.x,pos.y,pos.z);
        this.sample(u.basinAir.value,0,12.76,.14);
        this.sample(u.jetAir.value,0,12.76,.94);
        u.fogTime.value=t;
        const ref=this.ref;
        const sky=u.skyTexShift.value,cloud=u.cloudUV.value;
        const gain=dt*ref*(1.47+.13*sin(.072*t));
        sky.x+=this.air.ex*gain*.00022;sky.y+=this.air.ey*gain*.00022;
        cloud.x+=this.air.ex*gain;cloud.y+=this.air.ey*gain;
        // Integrate velocity: a gust changes the slope; previously fallen
        // droplets keep their world position at the instant the wind changes.
        const tr=u.sleetDrift.value;
        const drift=1-exp(-dt*(this.flakes?5.7:3.4));
        tr.x+=(wind.x-tr.x)*drift;tr.y+=(wind.y-tr.y)*drift;tr.z+=(wind.z-tr.z)*drift;
        const path=u.timeDrift.value;
        path.x+=tr.x*dt;path.y+=tr.y*dt;path.z+=tr.z*dt;
        if(dt>0){
            // Water-equivalent precipitation to thin surface film. The presets
            // start after some exposure. Rain ceasing leaves the pavement wet.
            const evap=(1+ref*.054)*max(0,this.temp+2)*.000011;
            if(this.rain>0)this.wet=min(1,this.wet+dt*this.rain/2190);
            else if(!isSnow(this.id))this.wet=max(0,this.wet-dt*evap);
            if(this.flakes>0)this.snow=min(1,this.snow+dt*this.flakes/14000);
            u.wet.value=this.wet;u.groundIce.value=this.snow;
        }
    }
}
