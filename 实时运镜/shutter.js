// A centered shutter, with camera, wind, tracked objects and moving highlights evaluated
// at each sample. The browser stays online for the whole pass and only the composite is read out.
window.runShutter = (game,draw,count,width,fps) => {
    const {R}=game,{r,lens:L,camera:C}=R,N=Math.max(2,count|0);
    const render=L.render.bind(L);
    const target=L.buffers[0].clone();
    target.texture.generateMipmaps=false;target.texture.minFilter=1006;
    target.setSize(R.main.width,R.main.height);
    const stack=target.clone();stack.texture.type=1016;
    const mat=(fragmentShader,options={})=>new L.finish.constructor({vertexShader:L.finish.vertexShader,fragmentShader,
        uniforms:{image:{value:null},weight:{value:1}},depthTest:false,depthWrite:false,...options});
    // Three.js r180, custom blending with source alpha and inverse source alpha.
    const mix=mat('varying vec2 coord;uniform sampler2D image;uniform float weight;void main(){vec3 c=texture2D(image,coord).rgb;gl_FragColor=vec4(pow(c,vec3(2.2)),weight);}',
        {transparent:true,blending:5,blendEquation:100,blendSrc:204,blendDst:205});
    const present=mat('varying vec2 coord;uniform sampler2D image;void main(){gl_FragColor=vec4(pow(texture2D(image,coord).rgb,vec3(1./2.2)),1.);}');
    function pass(shader,from,to,clear){
        const before=L.pass.material,prev=r.autoClear;
        L.pass.material=shader;shader.uniforms.image.value=from.texture;
        r.autoClear=clear;r.setRenderTarget(to);r.render(R.screen,R.quadCamera);
        L.pass.material=before;r.autoClear=prev;
    }
    function radical(n,b){
        let j=1,u=0;
        while(n){j/=b;u+=j*(n%b);n=Math.floor(n/b)}
        return u;
    }
    let sample=-1;
    // Each shutter instant has a different subpixel offset. Disable the
    // in-game history pass and MSAA to avoid carrying over the previous instant.
    R.main.dispose();R.main.samples=0;
    L.render=(cut,output=null,phase=0)=>{
        if(sample<0)return render(cut,output,phase);
        const m=C.projectionMatrix.elements,x=m[8],y=m[9];
        m[8]=x+(radical(sample+1,2)-.5)*1.87/R.main.width;
        m[9]=y+(radical(sample+1,3)-.5)*1.87/R.main.height;
        C.projectionMatrixInverse.copy(C.projectionMatrix).invert();
        render(true,target,sample);
        m[8]=x;m[9]=y;
        C.projectionMatrixInverse.copy(C.projectionMatrix).invert();
        mix.uniforms.weight.value=1/(1+sample);
        pass(mix,target,stack,sample===0);
        if(sample===N-1)pass(present,stack,null,true);
    };
    return (c,j)=>{
        for(sample=0;sample<N;sample++){
            const offset=((sample+.5)/N-.5)*width;
            const tick=Math.min(c.frames.length-1,Math.max(0,j+offset));
            const cur=Math.floor(tick),next=Math.min(cur+1,c.frames.length-1);
            const pose=c.frames[cur].map((v,i)=>v+(c.frames[next][i]-v)*(tick-cur));
            let dt=width/N;
            if(sample===0)dt=1.-(N-1)*width/N;
            draw(c,j,dt/fps,false,pose,tick);
        }
        sample=-1;
    };
};
