// Runtime fittings. Preserve the modelled fixture centres, aperture and original
// action order. The lab troughs have a shallow insert above the existing case.
const {cos,sin,PI,hypot,abs}=Math;
const TAU=2*PI;
const fixed=(m,x,y,z,r,h,detail=2)=>['c',m,x,y,z,r,r,h,0,0,0,detail,0,0,16];
const box=(m,x,y,z,w,d,h)=>['b',m,x,y,z,w,d,h,0,0,0,1,0,.0015];
const mesh=(m,p,rz,d,verts,tris,soft=true)=>['m',m,...p,1,1,1,rz,0,0,d,0,0,verts,tris,soft,null];

function ringSurface(path,n){
    const verts=[],faces=[];
    for(let j=0;j<path.length;j++){
        for(let i=0;i<n;i++){
            verts.push(path[j](cos(TAU*i/n),sin(TAU*i/n)));
            if(j){
                const lo=(j-1)*n+i,hi=(j-1)*n+(i+1)%n;
                faces.push([lo,hi,hi+n,lo+n]);
            }
        }
    }
    return [verts,faces];
}
function lathe(p,rz,points,x=0,y=0,detail=1){
    const rows=points.map(([z,r])=>(c,s)=>[x+c*r,y+s*r,z]);
    return mesh('polishedFaucet',p,rz,detail,...ringSurface(rows,32));
}
function strainer(group,center,lab){
    const [x,y,z]=center,r=lab?.023:.0186,outer=lab?.036:.027;
    const rise=lab?.00136:.00198;
    const detail=lab?2:1;
    const metal=lab?'fnAluminium':'polishedFaucet';
    const profile=[[0,outer],[.0003,outer*.994],[.00068,outer*.96],[.00082,r*1.15],
        [.00058,r*1.067],[.00023,r*1.011],[.00004,r*.992]];
    const ring=profile.map(([h,b])=>(c,s)=>[b*c,b*s,h]);
    group.push(mesh(metal,center,0,detail,...ringSurface(ring,36)));
    // A dark recess behind two rings of radial perforations. Model the
    // remaining steel strips between slots instead of raised black plugs.
    group.push(fixed('ink',x,y,z+.00016,.998*r,.00026,detail));
    const points=[],faces=[],sectors=48;
    const radii=[.001,.196,.52,.603,.878,.955,.992];
    for(let k=0;k<radii.length;k++)for(let i=0;i<sectors;i++){
        const a=i*TAU/sectors;
        const a0=r*radii[k];
        points.push([a0*cos(a),a0*sin(a),rise-(k===radii.length-1?.00041:0)]);
        if(!k||k===2&&i%6>1||k===4&&i%4>0)continue;
        const a1=(k-1)*sectors+i,b1=(k-1)*sectors+(i+1)%sectors;
        faces.push([a1,a1+sectors,b1+sectors,b1]);
    }
    group.push(mesh(metal,center,0,detail,points,faces,false));
    group.push(fixed(metal,x,y,z+rise,.0022,.00045,detail));
}


function mixer(S,a){
    const group=S.parts[a.area],origin=a.p;
    if(!group)return;
    const rz=a.rz||0,SN=sin(rz),CS=cos(rz);
    const place=(p)=>{
        const [x,y,z]=p.slice(2,5);
        p[2]=origin[0]+x*CS-y*SN;p[3]=origin[1]+x*SN+y*CS;p[4]=origin[2]+z;p[8]+=rz;
        return p;
    };
    // Replace only the existing chrome spindle, outlet and two straight
    // pieces of the bend. Leave the tap action and basin geometry intact.
    const old=[];
    for(let i=0;i<group.length;i++){
        const p=group[i];
        if(p[0]!=='c'||p[1]!=='dr_chrome')continue;
        const dx=p[2]-origin[0],dy=p[3]-origin[1],dz=p[4]-origin[2];
        if(abs(dx*CS+dy*SN)>.0004)continue;
        const y=dy*CS-dx*SN;
        if(y<-.184||y>.001||dz<-.2||dz>-.011)continue;
        if([.043,.03,.02,.017,.025].some(r=>abs(r-p[5])<.0001))old.push(i);
    }
    if(old.length!==6)return;
    for(let i=old.length-1;i>=0;i--)group.splice(old[i],1);
    const drain=place(fixed('ink',0,-.244,-.363,.01,.001)).slice(2,5);
    for(let i=group.length-1;i>=0;i--){
        const p=group[i];
        if(p[0]!=='c'||abs(p[4]-drain[2])>.003||hypot(p[2]-drain[0],p[3]-drain[1])>.015)continue;
        if(['ink','dr_chrome','d_machine_grill'].includes(p[1]))group.splice(i,1);
    }
    strainer(group,drain,false);
    const nozzle=[];
    const row=(y,z,dy,dz,r)=>{
        const k=r/hypot(dy,dz);
        nozzle.push((c,s)=>[r*c,y+dz*s*k,z-dy*s*k]);
    };
    row(-.018,-.053,-1,.031,.0205);row(-.033,-.0525,-1,.031,.0202);
    row(-.131,-.0495,-1,.031,.0187);row(-.156,-.0488,-1,0,.0186);
    for(let i=1;i<=12;i++){
        const theta=PI*.5*i/12;
        row(-.156-.026*sin(theta),-.0748+.026*cos(theta),-cos(theta),-sin(theta),.0186-.00125*i/12);
    }
    row(-.182,-.078,0,-1,.01715);
    group.push(mesh('polishedFaucet',origin,rz,0,...ringSurface(nozzle,28)));
    group.push(lathe(origin,rz,[[-.2155,.039],[-.2146,.0418],[-.213,.0429],[-.209,.043],[-.203,.043],
        [-.201,.0426],[-.1982,.0395],[-.196,.031],[-.194,.0304],[-.192,.030],
        [-.027,.030],[-.0246,.0294],[-.0226,.027],[-.0222,.0245],[-.0143,.0245],[-.0117,.023],[-.0115,.0172]]));
    group.push(lathe(origin,rz,[[-.092,.0117],[-.0918,.0163],[-.0911,.0173],[-.0898,.01745],
        [-.0876,.01745],[-.0866,.0171],[-.0858,.0168],[-.0849,.0172],[-.084,.0174],
        [-.080,.0174],[-.0793,.0169],[-.0787,.0165],[-.078,.01715]],0,-.182,0));
    const rim=lathe(origin,rz,[[-.02208,.0247],[-.0207,.02473]],0,0,1);
    rim[1]='ink';group.push(rim);
    const seal=lathe(origin,rz,[[-.07939,.01698],[-.07795,.01702]],0,-.182,1);
    seal[1]='ink';group.push(seal);
    group.push(place(fixed('ink',0,0,-.21527,.0417,.0018,2)));
    // Recessed aerator mesh spans the opening on the underside.
    const verts=[],faces=[];
    for(let axis=0;axis<2;axis++)for(let i=-7;i<=7;i++){
        const u=.00146*i,len=Math.sqrt(.0114*.0114-u*u),idx=verts.length;
        for(const [a,b] of [[-len,u-.000104],[len,u-.000104],[len,u+.000104],[-len,u+.000104]])
            verts.push([axis?b:a,-.182+(axis?a:b),-.09212-.00005*axis]);
        faces.push([idx,idx+1,idx+2,idx+3]);
    }
    group.push(mesh('polishedFaucet',origin,rz,2,verts,faces,false));
}
function labTaps(S){
    const list=S.protos.fn_basin;
    if(!list||S.protos.sinkKnob)return;
    const knobs=list.filter(p=>p[0]==='c'&&(p[1]==='fnBlue'||p[1]==='fnSea')&&abs(p[2]-.485)<.001);
    if(knobs.length!==2)return;
    const lever=[];
    for(const p of knobs){
        list.splice(list.indexOf(p),1);
        const q=p.slice();q[2]=0;q[4]=0;q[11]=1;q[14]=24;lever.push(q);
        const side=Math.sign(p[3]);
        lever.push(box(p[1],-.009,side*.062,0,.060,.022,.018));
        lever.push(box('fnCream',-.022,side*.0737,0,.024,.0021,.006));
        const cap=fixed('fnAluminium',0,side*.073,.0002,.0068,.004,2);cap[10]=PI/2;
        lever.push(cap);
    }
    S.protos.sinkKnob=lever;
    // Adapt the existing flat support and drain cover. The actual 600 x 500
    // insert is preserved. From the downpipe to the wall the bed rises 18 mm.
    const vs=[],fs=[];
    for(const [s,z] of [[0,.522],[.92,.5302],[1,.5397],[1.014,.542]]){
        const k=vs.length;
        for(const [x,y] of [[-.135,-.209],[.315,-.209],[.315,.129],[-.135,.129]]){
            vs.push(s?[s*x,s*y,z]:[.0375*Math.sign(x),.0375*Math.sign(y),z]);
        }
        if(k)for(let i=0;i<4;i++){
            const a=k+i,b=k+(i+1)%4;
            fs.push([a-4,a,b,b-4]);
        }
    }
    fs.push([0,1,2,3]);
    list.push(mesh('fnCream',[.144,.04,0],0,1,vs,fs,false));
    for(let i=list.length-1;i>=0;i--){
        const p=list[i];
        if(p[0]==='c'&&abs(p[2]-.144)<.001&&abs(p[3]-.040)<.001)list.splice(i,1);
    }
    strainer(list,[.144,.04,.522],true);
    list.push(fixed('fnInk',.282,0,1.0171,.0104,.001,2));
    for(const [area,parts] of Object.entries(S.parts)){
        for(const p of parts){
            if(p[0]!=='i'||p[1]!=='fn_basin')continue;
            const rz=p[8],x=p[2]+.485*cos(rz),y=p[3]+.485*sin(rz);
            S.actions.push({kind:'tap',proto:'sinkKnob',lab:true,area,rz,p:[x,y,p[4]+.879],
                sink:[-.341,.040,-.357],spout:[-.203,0,.138]});
        }
    }
}
export function fitTaps(S){
    if(S.mats.polishedFaucet||!S.mats.dr_chrome)return;
    const base=S.mats.polishedFaucet=S.mats.dr_chrome.slice();
    base[1]=.146;base[2]=.936;base[3]='plain';
    if(S.protos.dr_tap){
        const cap=S.protos.dr_tap=S.protos.dr_tap.filter(p=>p[0]!=='b'||p[1]!=='dr_chrome');
        for(const p of cap)if(p[1]==='dr_chrome')p[1]='polishedFaucet';
        const curve=v=>Math.sign(v)*abs(v)**.53;
        const rows=[[.027,.0002,.0001],[.026,.014,.005],[.023,.0206,.008],[.018,.0247,.0098],
            [.008,.0265,.0104],[-.023,.0263,.01045],[-.043,.025,.01042],[-.057,.022,.0104],
            [-.067,.017,.0081],[-.074,.015,.0071],[-.109,.0153,.0069],[-.115,.0145,.0063],
            [-.119,.011,.0043],[-.120,.002,.001],[-.1201,.0001,.0001]];
        const path=rows.map(([y,w,h])=>(c,s)=>[w*curve(c),y,.021+h*curve(s)]);
        cap.push(mesh('polishedFaucet',[0,0,0],0,0,...ringSurface(path,26)));
    }
    for(const a of S.actions)if(a.kind==='tap'&&a.proto==='dr_tap')mixer(S,a);
    labTaps(S);
}

