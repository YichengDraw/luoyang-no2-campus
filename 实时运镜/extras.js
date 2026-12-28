// The remaining 12 shots can also be generated independently of Cycles.
// Animation data belongs to the project's 90 Hz simulated shot and 24 Hz lab switch.
const startActors=window.beginFilm,showActors=window.actFilm;
window.beginFilm=(game,c)=>{
    startActors(game,c);
    const s=game.sim;
    if(c.name==='hoops'){
        const {hoop}=window.movieBall;
        const d=a=>Math.hypot(...a.p.map((n,i)=>hoop[i]-n));
        const nearest=list=>list.reduce((a,b)=>d(a)<d(b)?a:b);
        c.ball=nearest(s.byType.basketball);
        c.hoop=s.nets.units.find(u=>u.a===nearest(s.byType.hoop));
        if(!c.ball||!c.hoop)throw Error('Missing shot rig');
        c.rotation=c.ball.obj.quaternion.clone();
        c.index=0;
    }
};
window.actFilm=(game,c,j,dt)=>{
    showActors(game,c,j,dt);
    const {sim:s,R}=game;
    if(c.name==='hoops'){
        const {fps,frames}=window.movieBall;
        const i=j/24*fps,p=Math.floor(i),f=i-p;
        const a=c.ball;
        while(c.index<p){
            const h=frames[c.index++],k=frames[c.index];
            a.before.fromArray(h);
            const cur={x:k[0],y:k[1],z:k[2]};
            a.body.setLinvel({x:(k[0]-h[0])*fps,y:(k[1]-h[1])*fps,z:(k[2]-h[2])*fps},true);
            c.hoop.balls.length=0;
            c.hoop.consider(a,cur,1/fps);
            if(c.hoop.balls.length||c.hoop.live)c.hoop.step(s,1/fps);
        }
        s.nets.draw();
        const u=frames[p],v=frames[p+1];
        a.center.fromArray(u).lerp(a.before.fromArray(v),f);
        a.obj.position.copy(a.center);
        a.obj.quaternion.set(u[4],u[5],u[6],u[3]).slerp(c.rotation.set(v[4],v[5],v[6],v[3]),f);
        R.moved=true;
    }
    if(c.name==='circuit'){
        const k=Math.floor(j),a=window.movieSwitch.frames[k+1],b=window.movieSwitch.frames[k+2]||a;
        const [pitch,angle,light]=a.map((v,i)=>v+(b[i]-v)*(j-k));
        for(const a of s.byType.circuit||[]){
            const v=a.circuit;
            v.root.visible=true;a.obj.rotation.y=pitch;v.needle.rotation.y=angle-a.sweep;
            v.light.visible=light>.001;v.hot.opacity=light;v.halo.opacity=.69*light;v.spill.opacity=.32*light;
        }
        R.moved=true;
    }
};
