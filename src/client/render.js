import {Photometer} from './photometer.mjs';
import {pitchLayer,attachFloodHalos} from './fieldlamps.js';
import {Weather} from './weather.js';
import {RoomProbe} from './interreflections.js';
import {ViewVisibility} from './visibility.js';
import {FloorReflection} from './polish.js';
import {ContactLight} from './contact.js';
import {GlassReflection} from './glazing.js';
import * as T from 'three';
import {Lens} from './optics.js';
import * as sh from './shaders.js';
import {Foliage,treePalette} from './foliage.js';
import {makeCampus,makeMaterialTable} from './geometry.js';
const {Vector3:V,Matrix4:M,Vector2:V2,Vector4:V4}=T;
T.Object3D.DEFAULT_UP.set(0,0,1);
export const seasons={
    day:{sky:'day',label:'晴昼',elevation:44,azimuth:-31,color:[1.50,1.452,1.356],mist:[.594,.718,.863],skyScale:1.20,daylight:.91,lamp:0,haze:.00055,ev:1.09},
    gold:{sky:'gold',label:'斜阳',elevation:15,azimuth:-17,color:[1.82,1.09,.58],mist:[.684,.456,.343],skyScale:1.27,daylight:.65,lamp:.49,haze:.00098,ev:1.18},
    blue:{sky:'blue',label:'暮蓝',elevation:35,azimuth:-92,color:[.023,.031,.068],mist:[.041,.069,.154],skyScale:.39,daylight:.084,lamp:1,haze:.00168,ev:1.57},
    rain:{sky:'rain',label:'阵雨',elevation:64,azimuth:128,color:[.084,.092,.11],mist:[.307,.369,.459],skyScale:.492,daylight:.52,lamp:.63,haze:.0051,ev:1.37}
};
const vec=(a)=>new V().fromArray(a);
const unit=(a,b)=>new V(Math.cos(a)*Math.cos(b),Math.sin(a)*Math.cos(b),Math.sin(b));
const inv=1/180*Math.PI;
const block=(uniforms)=>Object.fromEntries(Object.entries(uniforms).map(([k,v])=>[k,{value:v}]));
const level=[
    {label:'流畅',cap:1120,aa:0,cull:[8000,55,19,6.4],near:1024,far:2048,dynamic:768},
    {label:'标准',cap:1580,aa:2,cull:[8000,80,30,11],near:2048,far:3072,dynamic:1024},
    {label:'精细',cap:2460,aa:4,cull:[8000,139,55,22],near:3072,far:4096,dynamic:1536},
    {label:'极致',cap:3840,aa:4,cull:[8000,205,80,34],near:4096,far:6144,dynamic:2048}
];
function screen(w,h,samples=0){
    const target=new T.WebGLRenderTarget(w,h,{depthTexture:new T.DepthTexture(w,h,T.UnsignedIntType),samples,stencilBuffer:false});
    target.texture.generateMipmaps=false;target.depthTexture.minFilter=target.depthTexture.magFilter=T.NearestFilter;
    return target;
}
function projection(side,size,z){
    let ca=new T.OrthographicCamera(-side*.5,side*.5,side*.5,-side*.5,.1,z*2);
    ca.up.set(0,0,1);
    const buf=screen(size,size);buf.texture.minFilter=buf.texture.magFilter=T.NearestFilter;
    // Comparison sampling interpolates visibility, not raw depth. Keep the camera depth unfiltered.
    const depth=buf.depthTexture;
    depth.minFilter=depth.magFilter=T.LinearFilter;depth.compareFunction=T.LessEqualCompare;
    return {ca,buf,z,matrix:new M(),last:new V(-1000,-1000,-1000)};
}
export class CampusRenderer {
    constructor(canvas,data,quality=1){
        this.canvas=canvas;
        let r=this.r=new T.WebGLRenderer({canvas,alpha:false,antialias:false,powerPreference:'high-performance',preserveDrawingBuffer:false});
        r.autoClear=true;r.setPixelRatio(1);r.info.autoReset=false;r.outputColorSpace=T.LinearSRGBColorSpace;
        this.deviceMax=r.capabilities.maxTextureSize;
        this.data=data;this.photometer=new Photometer(data);
        this.pond=new V(0,12.76,.087);this.proxy=new T.PerspectiveCamera(60,1,.064,4260);
        this.mirrorLast=new V();this.mirrorDir=new T.Quaternion();
        this.scene=new T.Scene();this.camera=new T.PerspectiveCamera(60,1,.054,4280);
        this.camera.rotation.order='ZXY';
        let {S,patterns,patternNames,probes,probeData,foliage,labels,sky}=data;
        treePalette(S,data.branches.meta);
        const table=makeMaterialTable(S,patternNames);this.table=table;
        let {size,scale,origin}=probeData;
        const u=this.u=block({
            solarArc:-1,solarMix:0,skyGold:sky.gold,solarGain:1,insideEV:0,sunLow:0,hasBounce:data.daylightField?1:0,bounceField:data.daylightField||probes,
            facePages:data.indirect?.atlas||null,firstPage:data.indirect?.layers||0,luxMix:1,pitchLayer:pitchLayer(patterns),
            grade:quality,player:new V(),branchDistance:30,materials:table.tex,foliage,labels,patterns,probes,corner:vec(origin),extent:vec(scale).multiply(vec(size)),
            sunRadius:.00465,sunPhase:0,nearCaster:null,sunPass:0,nearDepth:null,farDepth:null,objectDepth:null,nearShadow:new M(),farShadow:new M(),objectShadow:new M(),
            depthStep:new V(),sunDir:new V(),sunColor:new V(),fogColor:new V(),skyMap:sky.day,
            daylight:1,lampFactor:0,azimuth:0,skyScale:1,uTime:0,wind:.75,wet:0,sea:1,haze:.0021,
            netPush:new V4(0,0,0,0),netAnchor:new V(),panePlane:new V4(0,0,0,0),paneCoords:new M(),paneShift:new V(),paneMap:null,roomMap:null,roomOrigin:new V4(),mirrorMat:new M(),mirrorTex:null,hasMirror:0,mirrorX:0,carried:new V(),clk:new V4(),localLamp:Array.from({length:6},()=>new V4(0,0,0,0))
        });
        this.baseDay=seasons.day;this.weather=new Weather(this,data.windData);delete data.windData;
        this.screen=new T.Scene();this.quadCamera=new T.OrthographicCamera(-1,1,1,-1,0,1);
        this.post=block({frame:null,distances:null,res:new V2(1,1),clipN:this.camera.near,clipF:this.camera.far,scale:.001,quality,blink:0,focus:new V2()});
        const post=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({vertexShader:sh.quadVert,fragmentShader:sh.composite,uniforms:this.post,depthTest:false,depthWrite:false}));
        post.frustumCulled=false;this.screen.add(post);this.lens=new Lens(this);
        this.sky=new T.Mesh(new T.BoxGeometry(2,2,2),new T.ShaderMaterial({vertexShader:sh.skyVert,fragmentShader:sh.skyFrag,uniforms:u,side:T.BackSide,depthWrite:false}));
        this.sky.frustumCulled=false;this.sky.renderOrder=200;
        this.scene.add(this.sky);
        this.effects=new T.Group();this.scene.add(this.effects);
        this.fieldHalos=attachFloodHalos(this,S.lights);
        this.programs={};this.lamps=new Map();this.frame=0;this.lastCull=new V(-900,-900,-900);this.time=0;this.sea=1;this.moved=true;
        this.staticPass=new T.Scene();this.activePass=new T.Scene();
        this.panes=new GlassReflection(this);this.contact=new ContactLight(this);this.floors=new FloorReflection(this);this.roomProbe=new RoomProbe(this);
        this.setQuality(quality);
        this.period('day');
        this.campus=makeCampus(S,table,data.plantData,this);
        this.foliage=new Foliage(data,this);this.frameCost=[];this.fov=78;
        this.visibility=new ViewVisibility(this);
        this.setFov(78);
        window.addEventListener('resize',()=>{if(!this.captureOpen)this.resize();});
    }
    shaded(g,batch,alpha,opts={}){
        const model=(depth)=>{
            let key=[batch,alpha,depth,JSON.stringify(opts)].join('');
            if(!this.programs[key]){
                const material=this.programs[key]=new T.ShaderMaterial({defines:batch?{BATCH:1,...opts}:opts,uniforms:this.u,vertexShader:sh.vertex,fragmentShader:depth?sh.depthFrag:sh.frag,
                    transparent:alpha&&!depth,depthWrite:!alpha||depth,side:T.DoubleSide,colorWrite:!depth,forceSinglePass:true});
                // Resolve the transition inside the multisample target, before temporal accumulation.
                material.alphaToCoverage=!depth&&!!(opts.BRANCHES||opts.SPRITE);
                material.forceSinglePass=true;
            }
            return this.programs[key];
        };
        let mesh=new T.Mesh(g,model(false));
        mesh.userData.face=mesh.material;mesh.userData.shadow=model(true);
        mesh.userData.alpha=alpha;
        return mesh;
    }
    addCampus(statics,moving){
        this.statics=statics;this.moving=moving;
        this.scene.add(statics,moving);
    }
    setQuality(k){
        this.panes.dispose();this.contact.clear();
        const q=this.quality=level[this.grade=k];
        let {near,far,dynamic}=q;far=Math.min(this.deviceMax,far);
        if(this.cascades)for(let c of this.cascades)c.buf.dispose();
        if(this.main)this.main.dispose();
        if(this.reflectedImage)this.reflectedImage.dispose();
        this.reflectedImage=new T.WebGLRenderTarget(8,8,{minFilter:T.LinearMipmapLinearFilter,generateMipmaps:true});
        this.reflectedImage.texture.generateMipmaps=true;this.reflected=false;
        this.main=screen(2,2,q.aa);
        const u=this.u;u.branchDistance.value=[17,28,42,55][k];
        this.cascades=[projection(55,near,132),projection(495,far,415),projection(31,dynamic,91)];
        const [a,b,c]=this.cascades;u.depthStep.value.set(1/near,1/far,1/dynamic);
        a.buf.texture.magFilter=a.buf.texture.minFilter=T.LinearFilter;
        u.nearCaster.value=a.buf.texture;
        u.nearDepth.value=a.buf.depthTexture;u.farDepth.value=b.buf.depthTexture;u.objectDepth.value=c.buf.depthTexture;
        u.nearShadow.value=a.matrix;u.farShadow.value=b.matrix;u.objectShadow.value=c.matrix;
        this.u.grade.value=k;this.post.quality.value=k;this.post.frame.value=this.main.texture;this.post.distances.value=this.main.depthTexture;
        this.lastCull.setScalar(-1e5);this.invalidate();this.resize();
    }
    resize(){
        const {innerWidth:w,innerHeight:h}=window,k=Math.min(devicePixelRatio||1,this.quality.cap/Math.max(w,h));
        const x=Math.max(2,Math.round(w*k)),y=Math.max(2,Math.round(h*k));
        this.r.setSize(x,y,false);this.main.setSize(x,y);this.post.res.value.set(x,y);this.camera.aspect=w/h;
        const side=[.37,.512,.64,.74][this.grade];
        this.reflectedImage.setSize(Math.max(8,Math.round(x*side)),Math.max(8,Math.round(y*side)));
        this.reflected=false;this.setFov(this.fov||78);
    }
    setFov(degrees){
        this.fov=degrees;
        const C=this.camera;
        C.fov=2*Math.atan(Math.tan(degrees*inv*.5)/Math.max(C.aspect,1.21))/inv;
        C.updateProjectionMatrix();this.post.scale.value=2*Math.tan(C.fov*inv/2)/this.main.height;
    }
    period(id,solar=null){
        this.mode=id;const p=this.preset=solar||seasons[id],u=this.u;
        u.solarArc.value=solar?p.elevation*inv:-1;
        u.solarMix.value=solar?p.solarBlend:0;
        u.sunDir.value.copy(unit(p.azimuth*inv,p.elevation*inv));u.sunColor.value.fromArray(p.color);
        u.fogColor.value.fromArray(p.mist);u.daylight.value=p.daylight;u.lampFactor.value=p.lamp;
        u.azimuth.value=(-36-p.azimuth)*inv;u.skyScale.value=p.skyScale;u.skyMap.value=this.data.sky[p.sky];
        u.sunLow.value=solar?1-p.solarBlend:id==='gold'?1:0;
        // Sunset and afternoon fields cannot resolve reflected morning rays.
        // Attenuate that term when the selected sun is far from the baked sun.
        u.solarGain.value=solar?Math.max(.14,Math.pow(Math.max(0,u.sunDir.value.dot(unit((-17-14*p.solarBlend)*inv,(15+29*p.solarBlend)*inv))),3)):1;
        this.weather.period(id,solar);
        this.invalidate();
    }
    invalidate(){this.fullUpdate=true;this.moved=true;}
    probe(x,y,z,channel=0){
        const {grid,probeData:p}=this.data;let i=Math.floor((x-p.origin[0])/p.scale[0]),j=Math.floor((y-p.origin[1])/p.scale[1]),k=Math.floor((z-p.origin[2])/p.scale[2]);
        if(i<0||j<0||k<0||i>=p.size[0]||j>=p.size[1]||k>=p.size[2])return channel===0?1:0;
        return grid[4*(i+p.size[0]*(j+p.size[1]*k))+channel]/255;
    }
    cast(layer,center,isMoving){
        const {ca,z,buf,matrix,last}=layer;
        ca.position.copy(this.u.sunDir.value).multiplyScalar(z).add(center);ca.lookAt(center);ca.updateMatrixWorld();
        // Rebuilding a local shadow map must not move the world-space texel lattice.
        // Quantize its two light-space translations before frustum culling and drawing.
        const view=ca.matrixWorldInverse.elements,step=(ca.right-ca.left)/buf.width;
        const dx=view[12]-Math.round(view[12]/step)*step,dy=view[13]-Math.round(view[13]/step)*step;
        ca.position.x+=view[0]*dx+view[1]*dy;
        ca.position.y+=view[4]*dx+view[5]*dy;
        ca.position.z+=view[8]*dx+view[9]*dy;
        ca.updateMatrixWorld();
        matrix.multiplyMatrices(ca.projectionMatrix,ca.matrixWorldInverse);last.copy(center);
        const r=this.r,far=layer===this.cascades[1];
        const recordSun=!isMoving&&!far&&this.grade>1&&this.u.daylight.value>.54&&this.u.sunRadius.value>0;
        if(recordSun)this.u.sunPhase.value=this.u.uTime.value;
        const set=this.statics,dyn=this.moving,cam=this.camera;
        this.sky.visible=this.effects.visible=false;set.visible=!isMoving;dyn.visible=isMoving;
        let changed=[];
        if(!isMoving){
            for(let mesh of set.children){
                const dat=mesh.userData,d=dat.d;
                let visible=!dat.alpha;
                if(far)visible=visible&&d<1;
                else{
                    let sp=mesh.geometry.boundingSphere;
                    visible=visible&&d<=2&&sp.center.distanceTo(center)<sp.radius+(d===0?105:d===1?58:22);
                }
                if(dat.branches)visible=!far&&mesh.count>0;
                if(mesh.visible!==visible){changed.push(mesh);mesh.visible=visible;}
                if(visible){mesh.material=dat.shadow;mesh.material.colorWrite=recordSun;}
            }
        }else{
            for(let o of dyn.children){
                let visible=o.position.distanceToSquared(center)<1560;
                if(o.visible!==visible){changed.push(o);o.visible=visible;}
                if(visible)for(let mesh of o.children){mesh.material=mesh.userData.shadow;mesh.material.colorWrite=false;}
            }
        }
        this.u.sunPass.value=far?2:1;
        r.setRenderTarget(buf);r.render(this.scene,ca);
        this.u.sunPass.value=0;
        if(!isMoving){
            for(let mesh of set.children)if(mesh.visible)mesh.material=mesh.userData.face;
        }else{
            for(let o of dyn.children)if(o.visible)for(let mesh of o.children)mesh.material=mesh.userData.face;
        }
        for(let o of changed)o.visible=!o.visible;
        this.sky.visible=this.effects.visible=set.visible=dyn.visible=true;
    }
    cull(pos){
        const ranges=this.quality.cull;
        for(let m of this.statics.children){
            if(m.userData.branches)continue;
            const d=m.userData.d,s=m.geometry.boundingSphere,rad=ranges[d]+s.radius;
            m.visible=!d||s.center.distanceToSquared(pos)<rad*rad;
        }
        for(let o of this.moving.children){
            const k=o.userData.kind,r=k==='slide'?780:k==='door'?ranges[1]*1.6:k==='bicycle'?130:k==='book'?ranges[2]:ranges[1];
            o.visible=o.position.distanceToSquared(pos)<r*r;
        }
        this.lastCull.copy(pos);
    }
    reflection(instant){
        const {camera:C,r,u,scene}=this,p=C.position;
        const water=p.distanceToSquared(this.pond)<27*27&&(!this.basin||this.basin.inView(C));
        const liveJet=water&&this.basin?.fx.jet.visible&&p.distanceToSquared(this.pond)<14*14&&this.grade>=2;
        const rain=this.u.wet.value>.22&&p.z<38;
        let wall;
        if(!this.reflectionFrustum){this.reflectionFrustum=new T.Frustum();this.frustumMatrix=new T.Matrix4();}
        let local=false;
        for(const panel of this.campus.mirrors){
            if(p.x<=panel.min.x||p.x>panel.min.x+12||p.z>panel.max.z+.76||p.z<panel.min.z-.6||
                p.y<panel.min.y-4.7||p.y>panel.max.y+4.7)continue;
            if(!local){
                C.updateMatrixWorld();local=true;
                this.reflectionFrustum.setFromProjectionMatrix(this.frustumMatrix.multiplyMatrices(C.projectionMatrix,C.matrixWorldInverse));
            }
            if(this.reflectionFrustum.intersectsBox(panel)){wall=panel.min.x;break;}
        }
        if(wall==null&&(!water||this.indoor>.52)&&(!rain||this.indoor>.33)){
            const floor=this.floors.select();
            if(floor!=null&&this.floors.draw(floor,instant))return;
        }
        const plane=wall==null?1:2;
        const enabled=plane===2||(this.grade>0&&(rain||water)&&p.z>.173);
        if(!enabled){
            u.hasMirror.value=0;
            this.reflected=false;
            return;
        }
        const moved=this.mirrorLast.distanceToSquared(p)>.0004||Math.abs(this.mirrorDir.dot(C.quaternion))<.9999994;
        if(plane===1&&u.hasMirror.value===1&&this.reflected&&!instant&&!moved&&this.frame%(liveJet?4:10)!==0)return;
        C.updateMatrixWorld();
        const M=this.proxy,dir=C.getWorldDirection(new V());
        const z=water&&p.distanceToSquared(this.pond)<9*9?.0865:.011;
        M.position.copy(p);M.up.set(0,1,0).applyQuaternion(C.quaternion);
        if(plane===2){u.mirrorX.value=wall;M.position.x=2*wall-p.x;dir.x*=-1;M.up.x*=-1;}
        else{M.position.z=2*z-p.z;dir.z*=-1;M.up.z*=-1;}
        M.lookAt(M.position.clone().add(dir));M.projectionMatrix.copy(C.projectionMatrix);
        M.projectionMatrixInverse.copy(C.projectionMatrixInverse);M.updateMatrixWorld();
        u.mirrorMat.value.multiplyMatrices(M.projectionMatrix,M.matrixWorldInverse);
        u.hasMirror.value=-plane;u.mirrorTex.value=null;
        this.effects.visible=plane===2||!!liveJet;
        const hidden=[];
        if(liveJet&&plane===1)for(let item of this.effects.children){
            if(item.visible&&item!==this.basin.fx.jet){hidden.push(item);item.visible=false;}
        }
        r.setRenderTarget(this.reflectedImage);r.render(scene,M);
        for(let item of hidden)item.visible=true;
        r.setRenderTarget(null);
        this.effects.visible=true;
        u.hasMirror.value=plane;u.mirrorTex.value=this.reflectedImage.texture;
        this.mirrorLast.copy(p);this.mirrorDir.copy(C.quaternion);this.reflected=true;
    }
    display(dt,instant=false){
        const r=this.r,C=this.camera,pos=C.position,u=this.u;
        // At aerial height a 54 mm eye clip wastes the depth buffer on the
        // empty air above campus. Reserve near precision for the 2–10 mm thick
        // track markings and grass layers. Keep the original lens below roof
        // level, including at the desk, keyboard, doors and staircase landings.
        let near=.054;
        if(pos.z>30){
            this.highBoxes??=this.statics.children.map(m=>m.geometry.boundingBox)
                .filter(b=>b&&b.max.z>29.5);
            let distance=pos.z-30;
            for(const box of this.highBoxes)distance=Math.min(distance,box.distanceToPoint(pos));
            near+=Math.max(0,distance-.24)*.18;
        }
        if(Math.abs(C.near-near)>.00001){
            C.near=near;C.updateProjectionMatrix();this.post.clipN.value=near;
        }
        r.info.reset();
        this.time+=dt;this.frame++;u.uTime.value=this.time;
        const sky=this.probe(pos.x,pos.y,pos.z),indoors=1-T.MathUtils.smoothstep(sky,.12,.86);
        this.indoor=indoors;
        C.updateMatrixWorld();
        const meter=this.photometer;
        meter.update(C,u.daylight.value,u.lampFactor.value,dt,instant);
        this.sea=this.weather.ev*meter.gain;
        u.sea.value=this.sea*(this.captureExposure??1);
        u.insideEV.value=meter.zone;
        u.player.value.copy(pos);this.foliage.update(pos,instant||this.fullUpdate);
        if(this.lastCull.distanceToSquared(pos)>.61||this.fullUpdate||instant||this.frame%46===0)this.cull(pos);
        const [a,b,c]=this.cascades;
        if(this.fullUpdate)this.cast(b,new V(28,170,6),false);
        if(this.fullUpdate||a.last.distanceToSquared(pos)>58)this.cast(a,pos,false);
        if(this.fullUpdate||this.moved||c.last.distanceToSquared(pos)>21||(this.frame%11===1&&this.grade>=1))this.cast(c,pos,true);
        if(this.fieldHalos)this.fieldHalos.visible=u.lampFactor.value>.002&&pos.x>51&&pos.x<207&&pos.y>59&&pos.y<326&&pos.z<30;
        this.contact.draw(instant||this.fullUpdate);
        this.panes.clear();
        this.roomProbe.draw(this.fullUpdate);
        this.reflection(instant||this.fullUpdate);
        this.studio?.draw(instant||this.fullUpdate);
        this.panes.draw(instant||this.fullUpdate);
        this.visibility.draw(instant||this.fullUpdate);
        this.fullUpdate=false;this.moved=false;
        this.drawCalls=r.info.render.calls;this.triangles=r.info.render.triangles;
    }
}
