import * as T from 'three';
import {gunzipSync,strFromU8} from 'fflate';
function asset(key){
    const node=document.getElementById('asset-'+key);
    if(!node)throw new Error('缺少资源 '+key);
    const text=node.textContent.trim();node.remove();return text;
}
function bytes(key){
    const str=asset(key);
    if(Uint8Array.fromBase64)return Uint8Array.fromBase64(str);
    const data=atob(str),out=new Uint8Array(data.length);
    for(let i=0;i<data.length;i++)out[i]=data.charCodeAt(i);
    return out;
}
const json=key=>JSON.parse(strFromU8(bytes(key)));
function picture(key,aniso=4){
    return new Promise((resolve,reject)=>{
        const src='data:image/'+key.split('.').pop()+';base64,'+asset(key);
        const img=new Image();
        img.onload=()=>{
            const tx=new T.Texture(img);
            tx.wrapS=T.RepeatWrapping;tx.anisotropy=aniso;tx.needsUpdate=true;resolve(tx);
        };
        img.onerror=()=>reject(new Error('图片无法解码 '+key));img.src=src;
    });
}
export const tick=()=>new Promise(r=>setTimeout(r,0));
export async function readAssets(status){
    const maps=Promise.all(['day.webp','gold.webp','blue.webp','rain.webp','flora.webp','labels.png'].map(key=>picture(key)));
    const patternNames=json('texture.json'),plantData=json('flora.json'),probeData=json('probes.json');
    const branches={meta:json('branches.json'),raw:gunzipSync(bytes('branches.gz'))};
    const {size}=probeData;
    const grid=gunzipSync(bytes('probes.bin.gz'));
    const probes=new T.Data3DTexture(grid,...size);
    probes.format=T.RGBAFormat;probes.type=T.UnsignedByteType;
    probes.magFilter=T.LinearFilter;probes.minFilter=T.LinearFilter;probes.needsUpdate=true;
    let daylightField=null;
    if(document.getElementById('asset-daylight.gz')){
        const bytesGI=gunzipSync(bytes('daylight.gz'));
        daylightField=new T.Data3DTexture(bytesGI,192,288,72);
        daylightField.format=T.RGBAFormat;daylightField.type=T.UnsignedByteType;
        daylightField.minFilter=daylightField.magFilter=T.LinearFilter;daylightField.needsUpdate=true;
    }
    let indirect=null;
    const mats=gunzipSync(bytes('material.gz'));
    let layerCount=patternNames.length,pixels=mats;
    if(document.getElementById('asset-indirect.gz')){
        // Address table is read only at vertices. Reuse the existing pattern
        // array to keep fragment samplers within WebGL2's portable limit.
        const blob=gunzipSync(bytes('indirect.gz'));
        const [magic,pages,entries,primitives,samples,patches]=new Uint32Array(blob.buffer,blob.byteOffset,6);
        const offset=24+entries*52;
        if(magic!==0x49524c31||blob.length!==offset+pages*1048576)throw Error('建筑照明数据异常');
        const indices=new Uint32Array(blob.buffer,blob.byteOffset+24,entries);
        const lookup=new Uint32Array(primitives);
        for(let k=0;k<entries;k++)lookup[indices[k]]=k+1;
        const height=Math.ceil(6*entries/1024);
        const table=new Uint32Array(1024*height*2);
        table.set(new Uint32Array(blob.buffer,blob.byteOffset+24+entries*4,entries*12));
        const atlas=new T.DataTexture(table,1024,height,T.RGIntegerFormat,T.UnsignedIntType);
        atlas.internalFormat='RG32UI';atlas.needsUpdate=true;
        indirect={lookup,atlas,layers:layerCount,pages,samples,patches,entries};
        layerCount+=pages;
        pixels=new Uint8Array(1048576*layerCount);pixels.set(mats);pixels.set(blob.subarray(offset),mats.length);
    }
    const patterns=new T.DataArrayTexture(pixels,512,512,layerCount);
    patterns.format=T.RGBAFormat;patterns.type=T.UnsignedByteType;
    patterns.wrapS=patterns.wrapT=T.RepeatWrapping;patterns.generateMipmaps=true;
    patterns.minFilter=T.LinearMipmapLinearFilter;patterns.magFilter=T.LinearFilter;patterns.anisotropy=4;patterns.needsUpdate=true;
    status(.32,'读取校园模型');await tick();
    const S=JSON.parse(strFromU8(gunzipSync(bytes('scene.gz'))));
    if(indirect){
        // Sliders replace individual panes and sinks add tap components
        // before instancing. Bind each static face to its source primitive
        // first, so these edits cannot shift the rest of a building.
        const binding=new WeakMap(),lookup=indirect.lookup;
        let index=0;
        const visit=items=>{
            for(const p of items){
                if(p[0]==='i'){visit(S.protos[p[1]]);continue;}
                const id=lookup[index++];
                if(p[0]!=='b'||Math.max(p[5]*p[6],p[5]*p[7],p[6]*p[7])<.078)continue;
                let a=binding.get(p);
                if(!a){a={i:0,list:[]};binding.set(p,a);}
                a.list.push(id);
            }
        };
        for(let parts of Object.values(S.parts))visit(parts);
        if(index!==lookup.length)throw Error('建筑版本不一致');
        indirect.binding=binding;delete indirect.lookup;
    }
    const [day,gold,blue,rain,foliage,labels]=await maps;
    const windData=document.getElementById('asset-air.gz')?gunzipSync(bytes('air.gz')):null;
    const waterData=document.getElementById('asset-hydro.gz')?gunzipSync(bytes('hydro.gz')):null;
    const crownData=document.getElementById('asset-crown.gz')?gunzipSync(bytes('crown.gz')):null;
    return {S,windData,waterData,crownData,branches,indirect,daylightField,sky:{day,gold,blue,rain},foliage,labels,probes,probeData,plantData,patterns,patternNames,grid};
}
