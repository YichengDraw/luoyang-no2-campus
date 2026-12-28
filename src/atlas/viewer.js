import {
  WebGLRenderer, OrthographicCamera, Mesh, Scene, Texture, ShaderMaterial, PlaneGeometry,
  RepeatWrapping, LinearMipmapLinearFilter, SRGBColorSpace, Vector4, GLSL3
} from 'three';
import {PI} from './geometry.mjs';

function jpeg(encoded){
  if(typeof Uint8Array.fromBase64==='function')return new Blob([Uint8Array.fromBase64(encoded)],{type:'image/jpeg'});
  return legacyBlob(encoded);
}
function piece(id,signal,coalesce){
  return new Promise((resolve,reject)=>{
    const script=document.createElement('script');
    let delay;
    const abort=()=>finish(new DOMException('Superseded panorama','AbortError'));
    function finish(error,blob){
      clearTimeout(delay);
      signal.removeEventListener('abort',abort);
      script.onload=script.onerror=null;
      delete script.deliverPanorama;
      script.remove();
      if(error)reject(error);else resolve(blob);
    }
    if(signal.aborted)return abort();
    signal.addEventListener('abort',abort,{once:true});
    // Use a classic local script. Fetch, ES modules and XHR can all be blocked
    // between file: URLs. No service worker, cache API or persistent listener.
    script.async=true;
    script.src=new URL('全景数据/'+encodeURIComponent(id)+'.js',document.baseURI).href;
    script.onerror=()=>finish(new Error('Missing local panorama'));
    script.onload=()=>finish(new Error('Invalid panorama script'));
    script.deliverPanorama=(key,encoded)=>{
      if(key!==id||typeof encoded!=='string')return finish(new Error('Mismatched panorama'));
      try{finish(null,jpeg(encoded))}catch(err){finish(err)}
    };
    // Coalesce held arrow keys without introducing a delay for the initial view.
    const load=()=>document.head.append(script);
    if(coalesce)delay=setTimeout(load,62);else load();
  });
}
export async function decode(id,split,signal,coalesce){
  const url=URL.createObjectURL(split?await piece(id,signal,coalesce):jpeg(document.getElementById(id).textContent));
  const image=new Image();
  const abort=()=>image.removeAttribute('src');
  try{
    if(signal.aborted)throw new DOMException('Superseded panorama','AbortError');
    signal.addEventListener('abort',abort,{once:true});
    image.decoding='async';
    image.src=url;
    await image.decode();
    return image;
  }finally{
    signal.removeEventListener('abort',abort);
    URL.revokeObjectURL(url);
  }
}
function legacyBlob(data){
  const raw=atob(data),bytes=new Uint8Array(raw.length);
  for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i);
  return new Blob([bytes],{type:'image/jpeg'});
}
// Each pixel is an actual pinhole ray, rotated in yaw/pitch, then sampled from the
// original 2:1 panorama. A continuous u coordinate + RepeatWrapping avoids a seam.
const vert=[
  'out vec2 xy;',
  'void main(){xy=position.xy;gl_Position=vec4(position.xy,0.,1.);}'
].join('\n');
const frag=[
  'in vec2 xy; out vec4 result;',
  'uniform sampler2D photo, previous;',
  'uniform vec4 eye, prevEye;',
  'uniform float opacity;',
  // Nine bilinear reads reproduce a separable 4×4 Catmull-Rom filter when
  // zoomed in. Keep trilinear mip sampling for distant/minified pixels.
  'vec3 enlarge(sampler2D image, vec2 uv, vec2 size){',
  ' vec2 p=uv*size-.5, base=floor(p)+.5, f=fract(p);',
  ' vec2 w0=f*(-.5+f*(1.-.5*f));',
  ' vec2 w1=1.+f*f*(-2.5+1.5*f);',
  ' vec2 w2=f*(.5+f*(2.-1.5*f));',
  ' vec2 w3=.5*f*f*(f-1.);',
  ' vec2 m=w1+w2;',
  ' vec2 a=(base-1.)/size,b=(base+w2/m)/size,c=(base+2.)/size;',
  ' vec3 l=textureLod(image,a,0.).rgb*w0.x+textureLod(image,vec2(b.x,a.y),0.).rgb*m.x+textureLod(image,vec2(c.x,a.y),0.).rgb*w3.x;',
  ' vec3 k=textureLod(image,vec2(a.x,b.y),0.).rgb*w0.x+textureLod(image,b,0.).rgb*m.x+textureLod(image,vec2(c.x,b.y),0.).rgb*w3.x;',
  ' vec3 j=textureLod(image,vec2(a.x,c.y),0.).rgb*w0.x+textureLod(image,vec2(b.x,c.y),0.).rgb*m.x+textureLod(image,c,0.).rgb*w3.x;',
  ' return l*w0.y+k*m.y+j*w3.y;',
  '}',
  'vec3 perspective(sampler2D image,vec4 look){',
  ' vec2 ray=xy*look.zw;',
  ' float c=cos(look.y),s=sin(look.y);',
  ' vec3 v=vec3(ray.x,ray.y*c+s,c-ray.y*s);',
  ' vec2 uv=vec2(.5+(atan(v.x,v.z)+look.x)*.15915494309189535,.5-atan(v.y,length(v.xz))*.3183098861837907);',
  ' vec2 dx=dFdx(uv),dy=dFdy(uv);',
  ' dx.x-=floor(dx.x+.5);dy.x-=floor(dy.x+.5);',
  ' vec2 size=vec2(textureSize(image,0));',
  ' float stepSize=max(length(dx*size),length(dy*size));',
  ' vec3 nativeColor=textureGrad(image,uv,dx,dy).rgb;',
  ' if(stepSize>=1.05)return nativeColor;',
  ' vec3 detail=enlarge(image,uv,size)-nativeColor;',
  ' return clamp(nativeColor+clamp(detail,-.055,.055)*(1.-smoothstep(.7,1.05,stepSize)),0.,1.);',
  '}',
  'void main(){',
  ' vec3 color=perspective(photo,eye);',
  ' if(opacity<1.){vec3 old=perspective(previous,prevEye);',
  '   color=sqrt(mix(old*old,color*color,opacity));}',
  ' result=vec4(color,1.);',
  '}'
].join('\n');

function graphics(canvas,gl){
  const renderer=new WebGLRenderer({canvas,context:gl,antialias:false,alpha:false});
  renderer.outputColorSpace=SRGBColorSpace;
  const scene=new Scene(),camera=new OrthographicCamera(-1,1,1,-1,0,2);
  const uniforms={
    photo:{value:null},previous:{value:null},eye:{value:new Vector4()},
    prevEye:{value:new Vector4()},opacity:{value:1}
  };
  const material=new ShaderMaterial({uniforms,vertexShader:vert,fragmentShader:frag,
    depthTest:false,depthWrite:false,glslVersion:GLSL3});
  const mesh=new Mesh(new PlaneGeometry(2,2),material);mesh.frustumCulled=false;
  scene.add(mesh);
  const u=uniforms;
  return {
    type:'webgl2',
    resize(w,h){
      const ratio=Math.min(window.devicePixelRatio||1,2.5,Math.sqrt(10e6/(w*h)));
      renderer.setSize(Math.round(w*ratio),Math.round(h*ratio),false);
    },
    set(image){
      const tex=new Texture(image);
      // Input and output are both display-encoded. The shader keeps the tone mapping baked by Cycles.
      tex.flipY=false;tex.wrapS=RepeatWrapping;tex.minFilter=LinearMipmapLinearFilter;
      tex.anisotropy=Math.min(4,renderer.capabilities.getMaxAnisotropy());
      tex.needsUpdate=true;
      if(u.previous.value&&u.previous.value!==u.photo.value)u.previous.value.dispose();
      u.prevEye.value.copy(u.eye.value);
      u.previous.value=u.photo.value||tex;
      u.photo.value=tex;
    },
    draw(pose,alpha,relight){
      if(!u.photo.value)return;
      u.eye.value.fromArray(pose);
      if(relight)u.prevEye.value.copy(u.eye.value);
      u.opacity.value=alpha;
      if(alpha>=1&&u.previous.value!==u.photo.value){
        u.previous.value.dispose();
        u.previous.value=u.photo.value;
      }
      renderer.render(scene,camera);
    }
  };
}

// Offline fallback on devices with WebGL switched off. Cache the inverse projection
// across yaw changes, including the slow tour, so those frames only copy pixels.
function software(canvas){
  const ctx=canvas.getContext('2d',{alpha:false});
  const src=document.createElement('canvas');
  let tex,tw,th,frame,out,indices,key;
  return {
    type:'canvas2d',
    resize(w,h){
      const s=Math.min(1,Math.sqrt(440000/(w*h)));
      canvas.width=Math.max(1,Math.round(w*s));canvas.height=Math.max(1,Math.round(h*s));
      frame=ctx.createImageData(canvas.width,canvas.height);
      out=new Uint32Array(frame.data.buffer);indices=new Uint32Array(out.length);
      key='';
    },
    set(image){
      tw=src.width=Math.min(4096,image.naturalWidth);th=src.height=Math.round(tw/2);
      const buf=src.getContext('2d',{willReadFrequently:true});
      buf.drawImage(image,0,0,tw,th);
      tex=new Uint32Array(buf.getImageData(0,0,tw,th).data.buffer);
      src.width=src.height=1;
      key='';
    },
    draw([yaw,pitch,tx,ty]){
      if(!tex)return;
      const k=[pitch,tx,ty].map(x=>Math.round(x*1e5)).join(':');
      if(k!==key){
        const w=canvas.width,h=canvas.height,c=Math.cos(pitch),s=Math.sin(pitch);
        let n=0;
        for(let j=0;j<h;j++){
          const ry=(1-(2*j+1)/h)*ty,y=ry*c+s,z=c-ry*s;
          for(let i=0;i<w;i++){
            const x=((2*i+1)/w-1)*tx;
            const u=Math.floor((.5+Math.atan2(x,z)/(2*PI))*tw)%tw;
            const v=Math.min(th-1,Math.floor((.5-Math.atan2(y,Math.sqrt(x*x+z*z))/PI)*th));
            indices[n++]=v*tw+u;
          }
        }
        key=k;
      }
      const shift=(Math.round(yaw*tw/(2*PI))%tw+tw)%tw;
      for(let i=0;i<out.length;i++){
        const p=indices[i];
        out[i]=tex[p+shift-(p%tw+shift>=tw?tw:0)];
      }
      ctx.putImageData(frame,0,0);
    }
  };
}
export function createViewer(host,onRestore){
  const canvas=document.createElement('canvas');
  host.append(canvas);
  const gl=canvas.getContext('webgl2',{alpha:false,stencil:false,depth:false,antialias:false,powerPreference:'low-power'});
  const result=gl?graphics(canvas,gl):software(canvas);
  canvas.addEventListener('webglcontextrestored',onRestore);
  return result;
}
