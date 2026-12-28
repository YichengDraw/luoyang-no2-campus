// Animated world-space teaching screens. Every curve, symbol and graphic is
// drawn locally. No media files, timers, browser overlays or network calls.
import * as T from 'three';

const TAU=2*Math.PI, H=560, DEG=Math.PI/180;
const {sin,cos,hypot,sqrt,atan2,acos,PI}=Math;
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
const ease=v=>(v=clamp(v),v*v*(3-2*v));
const pad=n=>String(n).padStart(2,'0');
const sans='"PingFang SC","Microsoft YaHei","Noto Sans CJK SC","Source Han Sans SC","Heiti SC","Heiti TC","Arial",sans-serif';
const numerals='"Avenir Next","Arial","Noto Sans CJK SC",sans-serif';
const eq='"Cambria Math","Times New Roman","Noto Serif CJK SC",serif';
const colors={
    slate:['#0c2c36','#113f42','#ffcf7c','#74ebcc','#c8ddd6'],
    blue:['#0a2440','#183959','#ffbc71','#7ae0f0','#c2dae8'],
    space:['#070e23','#132752','#ffd88c','#7fe6fb','#c5d8f4'],
    amber:['#2b1c33','#523147','#ffc776','#f89fa1','#edccd5'],
    green:['#0e3033','#17453d','#ffe497','#9be4b0','#c9e3d9'],
    gym:['#11223c','#203c58','#ffad62','#8be5dd','#d2e1ed']
};
const white='#f7faf3', faint='rgba(228,245,255,.22)';
function text(c,s,x,y,size,col=white,weight=560,align='left',family=sans,maxW=Infinity){
    c.fillStyle=col;c.textAlign=align;c.textBaseline='middle';
    c.font=Math.round(weight/100)*100+' '+size+'px '+family;
    if(Number.isFinite(maxW))c.fillText(String(s),x,y,maxW);
    else c.fillText(String(s),x,y);
}
function line(c,x,y,u,v,col,w=2,dash){
    c.beginPath();c.moveTo(x,y);c.lineTo(u,v);
    c.strokeStyle=col;c.lineWidth=w;
    if(dash)c.setLineDash(dash);
    c.stroke();if(dash)c.setLineDash([]);
}
function poly(c,points,stroke,width=2,fill=null,closed=false){
    c.beginPath();c.moveTo(...points[0]);
    for(let j=1;j<points.length;j++)c.lineTo(...points[j]);
    if(closed)c.closePath();
    if(fill){c.fillStyle=fill;c.fill();}
    if(stroke){c.lineWidth=width;c.strokeStyle=stroke;c.stroke();}
}
function rect(c,x,y,w,h,fill){c.fillStyle=fill;c.fillRect(x,y,w,h);}
function dot(c,x,y,r,fill,edge=null,size=2){
    c.beginPath();c.arc(x,y,r,0,TAU);
    if(fill){c.fillStyle=fill;c.fill();}
    if(edge){c.lineWidth=size;c.strokeStyle=edge;c.stroke();}
}
function arc(c,x,y,r,a,b,col,w=2,ccw=false){
    c.beginPath();c.arc(x,y,r,a,b,ccw);
    c.strokeStyle=col;c.lineWidth=w;c.stroke();
}
function arrow(c,x,y,u,v,col,w=3,l=12){
    const a=atan2(v-y,u-x),dx=cos(a)*l,dy=sin(a)*l;
    line(c,x,y,u-dx*.76,v-dy*.76,col,w);
    poly(c,[[u,v],[u-dx-dy*.43,v-dy+dx*.43],[u-dx+dy*.43,v-dy-dx*.43]],null,0,col,true);
}
function glow(c,x,y,r,col){
    const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,col);g.addColorStop(1,'rgba(0,0,0,0)');
    rect(c,x-r,y-r,2*r,2*r,g);
}
function trace(c,count,fn,col,thick=3){
    c.beginPath();
    for(let j=0;j<=count;j++){
        const p=fn(j/count);
        if(!j)c.moveTo(...p);else c.lineTo(...p);
    }
    c.lineWidth=thick;c.strokeStyle=col;c.stroke();
}
function sketchGrid(c,x,y,w,h,nx,ny){
    for(let i=0;i<=nx;i++)line(c,x+w*i/nx,y,x+w*i/nx,y+h,'rgba(201,233,238,.115)',1);
    for(let i=0;i<=ny;i++)line(c,x,y+h*i/ny,x+w,y+h*i/ny,'rgba(201,233,238,.115)',1);
}
function metric(d,x,y,label,value,color,width){
    text(d.c,label,x,y,21,d.muted,500);
    text(d.c,value,x,y+40,37,color,640,'left',numerals,width);
}
function formula(d,s,x,y,size=39,col=d.gold,max=d.w-x-31){
    // Position indices explicitly so the formulas are also legible with a
    // minimal Linux CJK font installation that lacks subscript glyphs.
    const c=d.c,sub={'₆':'6','ₙ':'n','₀':'0','ⁿ':'n','²':'2'};
    if(!/[₆ₙ₀ⁿ²]/.test(s))return text(c,s,x,y,size,col,500,'left',eq,max);
    const parts=s.split(/([₆ₙ₀ⁿ²])/).filter(Boolean).map(value=>{
        const adjusted=sub[value],v=adjusted||value,n=adjusted?size*.67:size;
        c.font='500 '+n+'px '+eq;
        return {v,n,w:c.measureText(v).width,dy:adjusted?size*('ⁿ²'.includes(value)?-.35:.27):0};
    });
    c.save();c.translate(x,y);c.scale(Math.min(1,max/parts.reduce((sum,p)=>sum+p.w,0)),1);
    let left=0;
    for(const item of parts){
        text(c,item.v,left,item.dy,item.n,col,500,'left',eq);
        left+=item.w;
    }
    c.restore();
}
function detail(d,s,x,y,size=23,color=d.muted){
    text(d.c,s,x,y,size,color,520,'left',sans,d.w-x-29);
}
function finish(d,s,note=''){
    const {c,w,accent,muted}=d;
    line(c,37,490,w-37,490,'rgba(216,245,245,.23)',1.4);
    rect(c,37,510,4,24,accent);
    text(c,s,54,522,23,white,550,'left',sans,note?w-305:w-85);
    if(note)text(c,note,w-37,523,17,muted,520,'right',sans,232);
}
function frame(c,w,deck,index,t){
    const [base,mid,gold,accent,muted]=colors[deck.theme];
    const g=c.createLinearGradient(0,H,w,0);
    g.addColorStop(0,mid);g.addColorStop(.91,base);
    rect(c,0,0,w,H,g);
    c.lineCap='round';c.lineJoin='round';
    const space=deck.theme==='space';
    if(space){
        glow(c,.27*w,284,285,'rgba(37,115,214,.23)');
        for(let j=1;j<=142;j++){
            const x=w*((sin(j*23.41)*8123.1)%1+1)%w;
            const y=H*((cos(j*12.77)*4911.2)%1+1)%H;
            c.globalAlpha=.23+.25*Math.abs(sin(.53*t+j));
            dot(c,x,y,j%17===0?1.83:.91,white);
        }
        c.globalAlpha=1;
    }else if(deck.theme==='gym'){
        c.save();c.globalAlpha=.028;
        for(let x=w+100;x>w-260;x-=43)poly(c,[[x,0],[x+20,0],[x-180,H],[x-200,H]],null,0,white,true);
        c.restore();
    }else{
        for(let k=0;k<6;k++)line(c,20+k*11,138,20+k*11,139,'rgba(236,255,241,.22)',2);
    }
    const title=deck.pages[index][0],count=deck.pages.length;
    rect(c,37,28,27,4,accent);
    text(c,deck.subject,78,31,19,accent,620);
    text(c,title,35,85,46,white,720,'left',sans,w-324);
    text(c,'洛阳市第二高级中学',w-37,34,18,muted,510,'right');
    text(c,pad(index+1),w-108,84,27,gold,640,'right',numerals);
    text(c,'/  '+pad(count),w-37,84,22,muted,500,'right',numerals);
    for(let j=0;j<count;j++)rect(c,w-38-(count-j)*32,108,24,3,j===index?gold:faint);
    return {c,w,h:H,t,accent,gold,muted,base};
}
function paint(c,width,height,deck,page,t){
    const w=H*width/height;
    c.save();
    c.setTransform(height/H,0,0,height/H,0,0);
    const d=deck.theme==='paper'||deck.theme==='civics'
        ?paperFrame(c,w,deck,page,t):frame(c,w,deck,page,t);
    deck.pages[page][1](d);
    c.restore();
}

// The exemplar classroom has a circular-motion blackboard on both sides
// of the physical display. Use its formulas with a worked numerical example.
function circleMotion(d){
    const {c,w,t,accent,gold,muted}=d;
    const cx=w*.276,cy=300,r=112,a=.63+TAU*t/8;
    const x=cx+r*cos(a),y=cy-r*sin(a);
    sketchGrid(c,cx-160,140,320,320,8,8);
    line(c,cx-180,cy,cx+180,cy,faint,1.7);
    line(c,cx,cy-154,cx,cy+154,faint,1.7);
    dot(c,cx,cy,r,null,'rgba(207,255,240,.42)',2.4);
    arc(c,cx,cy,r,-a,-a+1.3,accent,4);
    for(let i=0;i<12;i++)dot(c,cx+r*cos(i*PI/6),cy-r*sin(i*PI/6),2.3,muted);
    line(c,cx,cy,x,y,muted,2,[6,5]);
    dot(c,cx,cy,5,white);
    text(c,'O',cx-14,cy+16,20,white,530,'center',eq);
    const vx=-sin(a)*76,vy=-cos(a)*76;
    arrow(c,x,y,x+vx,y+vy,gold,4,15);
    arrow(c,x,y,x-.62*r*cos(a),y+.62*r*sin(a),accent,4,14);
    glow(c,x,y,22,'rgba(237,243,185,.48)');dot(c,x,y,7,white);
    text(c,'v',x+vx*1.17,y+vy*1.18,27,gold,650,'center',eq);
    text(c,'a',x-.54*r*cos(a)+14*sin(a),y+.54*r*sin(a)+14*cos(a),25,accent,620,'center',eq);
    const sx=w*.531;
    detail(d,'半径 2 m     周期 8 s',sx,167,24);
    formula(d,'v = 2πr / T',sx,225,42);
    detail(d,'速度沿切线，大小保持不变',sx,269,24,white);
    formula(d,'a = v² / r',sx,332,42,accent);
    detail(d,'加速度始终指向圆心',sx,374,24,white);
    line(c,sx,404,w-43,404,faint,1);
    detail(d,'v ≈ 1.57 m/s       a ≈ 1.23 m/s²',sx,440,23);
    finish(d,'速率相同，速度方向为什么一直在变？','观察两支箭头');
}
function projection(d){
    const {c,w,t,gold,accent,muted}=d;
    const cx=192,cy=293,r=113,left=393,len=w-left-52;
    const a=TAU*(t/8+.115),u=cx+r*cos(a),v=cy-r*sin(a);
    sketchGrid(c,left,cy-r,len,r*2,8,4);
    dot(c,cx,cy,r,null,'rgba(223,250,244,.61)',2);
    line(c,cx-r-28,cy,cx+r+28,cy,faint,1.6);line(c,cx,cy-r-24,cx,cy+r+24,faint,1.6);
    line(c,cx,cy,u,v,white,2.5);
    line(c,u,v,left,v,gold,2.3,[7,5]);
    line(c,left,cy,left+len,cy,muted,1.8);
    line(c,left,cy-r-16,left,cy+r+16,muted,1.7);
    const shifts=['此刻','2 s 前','4 s 前','6 s 前','8 s 前'];
    for(let j=0;j<5;j++)text(c,shifts[j],left+len*j/4,444,17,muted,530,'center');
    for(const [z,s] of [[cy-r,'+r'],[cy,'0'],[cy+r,'−r']])text(c,s,left-14,z,20,muted,540,'right',eq);
    trace(c,132,q=>[left+len*q,cy-r*sin(a-TAU*q)],accent,4.8);
    dot(c,u,v,7.9,gold);dot(c,left,v,7.9,gold);
    formula(d,'y = r sin(ωt + φ)',w*.56,144,31,gold);
    finish(d,'圆周上一点的纵坐标随时间作正弦变化','横轴向右回看过去');
}
function inscribed(d){
    const {c,w,t,gold,accent,muted}=d;
    const x=w*.267,y=301,r=137,a=PI*.51+.69*sin(.61*t);
    const at=t=>[x+r*cos(t),y-r*sin(t)],A=at(a),B=at(PI*1.22),C=at(PI*1.88);
    dot(c,x,y,r,null,muted,2);
    poly(c,[A,B,C],white,3,'rgba(98,214,216,.065)',true);
    const A0=atan2(C[1]-A[1],C[0]-A[0]),A1=atan2(B[1]-A[1],B[0]-A[0]);
    arc(c,...A,38,A0,A1,gold,4);
    line(c,...B,...C,gold,4);
    line(c,x,y,...A,accent,2,[5,5]);dot(c,x,y,4,accent);
    text(c,'R',(A[0]+x)/2+16,(A[1]+y)/2,24,accent,570,'center',eq);
    text(c,'a',(B[0]+C[0])/2,(B[1]+C[1])/2+19,25,gold,640,'center',eq);
    for(const [p,s] of [[A,'A'],[B,'B'],[C,'C']]){
        dot(c,...p,6,white);
        text(c,s,x+(p[0]-x)*1.16,y+(p[1]-y)*1.16,25,white,630,'center',eq);
    }
    const sx=w*.52;
    detail(d,'圆上移动的点 A',sx,160,25,accent);
    detail(d,'固定弦 BC 所对的圆周角不变。',sx,215,22,white);
    formula(d,'a = 2R sin A',sx,281,44);
    formula(d,'a / sin A = b / sin B',sx,351,31,white);
    formula(d,'= c / sin C = 2R',sx+44,400,31,white);
    finish(d,'a、b、c 分别是角 A、B、C 的对边','R 为外接圆半径');
}
function series(d){
    const {c,w,t,gold,accent}=d,x=61,y=446,h=21,g=(w*.46-26)/6;
    const phase=(t+1.93)%7.8,blend=ease(phase/2.5)*(1-ease((phase-6.4)/1.4));
    for(let i=0;i<6;i++){
        const a=1+i*2,b=12-a,u=x+g*i;
        rect(c,u,y-a*h,g-9,a*h,accent);
        text(c,String(a),u+(g-9)/2,y-a*h/2,19,'#0b3740',700,'center',numerals);
        c.globalAlpha=.12+.88*blend;
        const v=y-12*h-(1-blend)*(25+5*(5-i));
        rect(c,u,v,g-9,b*h-3,gold);
        if(blend>.35)text(c,String(b),u+(g-9)/2,v+b*h/2,19,'#623d1b',700,'center',numerals);
        c.globalAlpha=1;
    }
    line(c,x-12,y+2,x+g*6+3,y+2,white,2);
    const sx=.56*w;
    detail(d,'先把同一列数倒过来排列',sx,165,23,white);
    formula(d,'1 + 11 = 3 + 9 = 12',sx,228,32,gold);
    detail(d,'上下两项相加，每列都是 12。',sx,286,22);
    formula(d,'2 S₆ = 6 × 12',sx,352,38,white);
    formula(d,'S₆ = 36',sx,420,43,accent);
    finish(d,'首项加末项，再乘项数，结果除以 2','等差数列前 n 项和');
}
function halves(d){
    const {c,w,t,gold,accent}=d;
    const x=92,y=148,L=302;
    let l=x,u=y,a=L,b=L;
    const q=(t+3.1)%10,n=Math.min(8,1+Math.floor(q));
    for(let i=0;i<n;i++){
        if(i%2===0)a/=2;else b/=2;
        c.globalAlpha=.94-i*.056;
        rect(c,l+1,u+1,a-3,b-3,i%2?gold:accent);
        c.globalAlpha=1;
        if(i<4)text(c,'1/'+2**(i+1),l+.5*a,u+.5*b,26-i*2,'#103138',640,'center',numerals);
        if(i%2===0)l+=a;else u+=b;
    }
    rect(c,l+1,u+1,a-3,b-3,'rgba(248,255,250,.185)');
    const sx=.50*w;
    detail(d,'每一步，取出剩余面积的一半。',sx,168,23,white);
    formula(d,'Sₙ = 1 − (1/2)ⁿ',sx,231,42,gold);
    metric(d,sx,305,'第 '+n+' 步的面积总和',(1-2**-n).toFixed(5),accent);
    metric(d,sx+w*.253,305,'剩余面积','1 / '+2**n,white);
    detail(d,'分割次数越多，面积和越接近 1。',sx,429,22);
    finish(d,'有限次相加后，仍有一小块面积留在右下角','正方形总面积为 1');
}


// Stylised globe and satellite drawn as vector artwork. The live line of
// sight uses the exact tangent plane at the ground station.
function globe(c,x,y,r){
    glow(c,x,y,r*1.62,'rgba(89,193,255,.65)');
    c.save();c.translate(x,y);c.scale(r/100,r/100);
    let g=c.createRadialGradient(39,-42,6,8,0,111);
    g.addColorStop(0,'#4eb8dc');g.addColorStop(.71,'#216398');g.addColorStop(1,'#112a5d');
    dot(c,0,0,100,g,'#9ae4fa',2.4);c.clip();
    c.rotate(-.29);
    for(const land of [
        [[-87,-56],[-66,-69],[-54,-62],[-53,-72],[-24,-74],[-10,-52],[-29,-46],[-32,-33],[-20,-32],[-45,-18],[-42,-5],[-54,-7],[-80,-22]],
        [[-52,-5],[-38,-3],[-22,10],[-6,17],[-13,37],[-26,57],[-43,79],[-45,37],[-60,19]],
        [[-6,-47],[13,-63],[29,-54],[38,-66],[61,-64],[77,-73],[109,-38],[80,-26],[82,-7],[56,-12],[52,7],[44,4],[30,-15],[22,-24],[7,-23],[5,-33],[-13,-23]],
        [[1,-18],[17,-20],[27,-7],[42,3],[31,17],[33,36],[18,60],[8,58],[3,32],[-15,12],[-9,1]],
        [[60,36],[90,27],[96,54],[72,62],[58,48]]
    ])poly(c,land,null,0,'rgba(102,197,177,.81)',true);
    for(const radius of [34,67,91]){
        c.beginPath();c.ellipse(0,0,radius,100,0,0,TAU);
        c.lineWidth=.8;c.strokeStyle='rgba(228,255,255,.27)';c.stroke();
    }
    for(const z of [-87,-63,-32,0,32,63,87])line(c,-99,z,99,z,'rgba(228,255,255,.23)',.78);
    const shade=c.createLinearGradient(-88,14,65,-30);
    shade.addColorStop(0,'rgba(1,8,36,.77)');shade.addColorStop(.8,'rgba(1,8,36,0)');
    rect(c,-101,-101,202,202,shade);
    arc(c,0,0,98,-1.56,.51,'rgba(216,252,255,.61)',2.38);
    c.restore();
}
function satellite(c,x,y,a,sz=1){
    c.save();c.translate(x,y);c.rotate(a);c.scale(sz,sz);
    line(c,-41,0,41,0,'#b9d9ec',2.5);
    for(const s of [-1,1]){
        const u=s<0?-41:14;
        rect(c,u,-8,27,16,'#80bdde');
        for(let i=0;i<4;i++)for(let j=0;j<2;j++)rect(c,u+1+6.5*i,-7+7.5*j,5.4,6.4,'#214274');
    }
    poly(c,[[-10,-11],[6,-11],[11,-6],[11,8],[6,12],[-10,12]],'#ffeda8',1.2,'#ebac4b',true);
    rect(c,-8,-8,4,16,'#ffda89');rect(c,4,-9,3,17,'#b57244');
    line(c,0,12,0,18,'#e7edf0',1.5);
    c.beginPath();c.arc(0,22,8,PI,TAU);c.fillStyle='#e2ecf0';c.fill();
    dot(c,0,23,1.7,'#ffd079');
    c.restore();
}
function orbit(d){
    const {c,w,t,accent,gold,muted}=d,x=w*.276,y=298,R=96,r=151;
    const a=.87+t*TAU/17,p=x+r*cos(a),q=y-r*sin(a);
    dot(c,x,y,r,null,'rgba(171,226,255,.39)',2);
    arc(c,x,y,r,-a,-a+.95,accent,3.5);
    globe(c,x,y,R);
    line(c,x,y,p,q,white,1.55,[5,5]);dot(c,x,y,4.2,white);
    const vx=-sin(a),vy=-cos(a);
    arrow(c,p+22*vx,q+22*vy,p+83*vx,q+83*vy,gold,3.8,13);
    arrow(c,p-12*cos(a),q+12*sin(a),p-66*cos(a),q+66*sin(a),accent,3.8,13);
    satellite(c,p,q,-a-PI/2,.72);
    const sx=w*.54;
    detail(d,'圆轨道模型',sx,164,24,accent);
    formula(d,'v = √(GM / r)',sx,223,42,gold);
    detail(d,'轨道越高，所需的速度越小。',sx,272,22,white);
    formula(d,'T = 2πr / v',sx,337,42,accent);
    detail(d,'绕行一周需要更长时间。',sx,390,22,white);
    detail(d,'r 是卫星到地心的距离',sx,442,20,muted);
    finish(d,'地球引力持续改变卫星的速度方向','示意比例 · 时间加快');
}
function contact(d){
    const {c,w,t,accent,gold,muted}=d,x=.269*w,y=302,R=93,r=146;
    const a=.16+TAU*t/13,angle=.635,S=[x+r*cos(a),y-r*sin(a)],fx=cos(angle),fy=-sin(angle);
    const V=[x+R*fx,y+R*fy],dx=S[0]-V[0],dy=S[1]-V[1],alt=dx*fx+dy*fy;
    const elevation=Math.asin(clamp(alt/hypot(dx,dy),-1,1))/DEG,up=alt>=0;
    const spread=acos(R/r);
    dot(c,x,y,r,null,'rgba(198,229,255,.43)',2);
    arc(c,x,y,r,-angle-spread,-angle+spread,gold,5);
    if(up){
        const a=atan2(dy,dx);
        poly(c,[V,[S[0]+11*sin(a),S[1]-11*cos(a)],[S[0]-11*sin(a),S[1]+11*cos(a)]],
            null,0,'rgba(137,233,251,.30)',true);
        line(c,...V,...S,accent,2.4);
        for(let k=0;k<3;k++){
            const frac=(t*.72+k/3)%1;
            dot(c,V[0]+dx*frac,V[1]+dy*frac,3.1,white);
        }
    }
    globe(c,x,y,R);
    line(c,V[0]+132*fy,V[1]-132*fx,V[0]-183*fy,V[1]+183*fx,muted,1.53,[7,5]);
    dot(c,...V,6.2,gold,'#fbf4cf',1.8);
    satellite(c,...S,-a-PI/2,.78);
    const sx=w*.543;
    text(c,'地面站仰角',sx,164,23,muted);
    text(c,(elevation>=0?'+':'−')+Math.abs(elevation).toFixed(1)+'°',sx,231,66,up?accent:gold,650,'left',numerals);
    line(c,sx,291,w-55,291,faint,4);
    const x0=(sx+w-55)/2;
    line(c,x0,281,x0,301,white,2);
    dot(c,x0+elevation*(w-55-sx)/180,291,7.2,up?accent:gold);
    text(c,'−90°',sx,318,17,muted);text(c,'0°',x0,318,17,muted,500,'center');
    text(c,'90°',w-55,318,17,muted,500,'right');
    detail(d,up?'卫星已在地平线上方':'卫星位于地平线下方',sx,381,29,white);
    detail(d,up?'此时两点间有直接视线。':'这段时间地球挡住了直达信号。',sx,432,21,muted);
    finish(d,'黄弧标出这座地面站可以看见卫星的区间','假设地面站静止');
}
function moon(c,x,y,R,a){
    dot(c,x,y,R,'#23315c','#7485a2',1.2);
    const side=sin(a)<0?-1:1;
    c.beginPath();
    for(let j=0;j<=66;j++){
        const t=PI*(j/66-.5);
        c.lineTo(x+side*R*cos(t),y+R*sin(t));
    }
    for(let j=66;j>=0;j--){
        const t=PI*(j/66-.5);
        c.lineTo(x+side*R*cos(t)*cos(a),y+R*sin(t));
    }
    c.closePath();c.fillStyle='#fbebc6';c.fill();
    c.save();c.clip();
    for(const [u,v,q] of [[-.38,-.09,.23],[.31,.26,.14],[.41,-.29,.27],[-.26,.51,.15],[-.56,.31,.08],[.61,.52,.07]]){
        dot(c,x+u*R,y+v*R,q*R,'rgba(121,108,92,.125)');
    }
    c.restore();
}
function lunar(d){
    const {c,w,t,accent,gold,muted}=d,x=w*.251,y=293,r=130;
    const a=TAU*((t+4.4)%22)/22,p=x+r*cos(a),q=y-r*sin(a);
    dot(c,x,y,r,null,'rgba(187,217,251,.48)',1.8);
    globe(c,x,y,49);
    dot(c,p,q,16,'#192749','#94a3bf',1);
    c.beginPath();c.arc(p,q,16,-PI/2,PI/2);c.closePath();c.fillStyle='#f7e7c0';c.fill();
    line(c,x,y,p,q,'rgba(219,241,255,.43)',1.7,[4,6]);
    for(const delta of [-48,0,48])arrow(c,w*.541,y+delta,w*.455,y+delta,gold,2.4,11);
    text(c,'阳光',w*.499,y+91,20,gold,630,'center');
    const sx=w*.752;
    moon(c,sx,263,111,a);
    const section=a/TAU*4,near=Math.round(section);
    const i=Math.abs(section-near)<.066?(2*near)%8:Math.floor(section)*2+1;
    const name=['新月','蛾眉月','上弦月','盈凸月','满月','亏凸月','下弦月','残月'][i];
    text(c,name+(i%2?'':'附近'),sx,416,29,white,620,'center');
    text(c,'亮面占比  '+((1-cos(a))*50).toFixed(0)+'%',sx,456,20,accent,550,'center');
    finish(d,'月球总有一半朝阳，地球上能看到的亮面比例在变','北半球示意 · 忽略月食');
}
function sunPanel(d){
    const {c,w,t,accent,gold,muted}=d;
    const x=.264*w,y=327,a=(.5+.5*sin(t*.57))*.5*PI;
    const beam=cos(a),left=.563*w,len=w-left-64;
    for(let j=-4;j<=4;j++){
        const u=x+j*32;
        arrow(c,u,152,u,217+(j%2)*12,gold,2.6,10);
    }
    c.save();c.translate(x,y);c.rotate(a);
    rect(c,-124,-13,248,26,'#bcdaeb');
    for(let i=0;i<12;i++)rect(c,-122+i*20.4,-10,18,20,'#285a9e');
    arrow(c,0,-16,0,-96,accent,3.4,12);
    c.restore();
    line(c,x,y-118,x,y-21,white,1.4,[6,5]);
    arc(c,x,y,58,-PI/2,-PI/2+a,white,2.4);
    line(c,x-123*beam,y+142,x+123*beam,y+142,gold,4);
    metric(d,left,174,'入射角 θ',(a/DEG).toFixed(0)+'°',white);
    metric(d,left+.208*w,174,'相对功率',(100*beam).toFixed(0)+'%',accent);
    rect(c,left,267,len,14,'rgba(255,255,255,.14)');rect(c,left,267,beam*len,14,gold);
    formula(d,'P / P₀ = cos θ',left,345,39,white);
    detail(d,'θ 是光线与板面法线的夹角。',left,398,21,muted);
    detail(d,'垂直照射时，接收功率最大。',left,444,21,muted);
    finish(d,'转动太阳翼，观察它朝向阳光的有效面积','理想平面 · 光照强度恒定');
}


// Geometry, idealised matter models and electric circuit demonstrations.
function microscope(d){
    const {c,w,t,accent,gold}=d;
    const r=125,cy=281,cx=w*.245,ox=cx+w*.492;
    for(const [x,m] of [[cx,1],[ox,2]]){
        const s=34*m,dx=cos(t*.6)*s*.36,dy=sin(t*.65)*s*.37;
        dot(c,x,cy,r,'#113f42',accent,2.5);c.save();c.clip();
        for(let j=-5;j<=5;j++)for(let k=-5;k<=5;k++){
            const u=x+s*j+dx,v=cy+s*k+dy;
            rect(c,u-s*.48,v-s*.48,s*.96,s*.96,(j+k)%2?'#245a55':'#1d504d');
            if(Math.abs(j)+Math.abs(k)===0){
                rect(c,u-s*.48,v-s*.48,s*.96,s*.96,gold);
                dot(c,u,v,3*m,'#553e27');
            }
        }
        c.restore();
    }
    c.setLineDash([5,7]);dot(c,cx,cy,r/2,null,gold,2.3);c.setLineDash([]);
    arrow(c,cx+r+25,cy,ox-r-23,cy,gold,3.8,14);
    text(c,'2 倍',w*.492,cy-35,24,gold,600,'center');
    text(c,'原视野',cx,443,24,white,600,'center');
    text(c,'视野直径减半',ox,443,24,white,600,'center');
    finish(d,'放大倍数变为原来的 2 倍，可见面积约为原来的 1/4','方格边长保持不变');
}
function lens(d){
    const {c,w,t,accent,gold,muted}=d;
    const x=w*.295,y=295,f=61,u=143+36*sin(.81*t),v=f*u/(u-f);
    const left=x-u,right=x+v,h=71;
    line(c,37,y,w*.566,y,muted,1.5);
    c.beginPath();c.ellipse(x,y,15,132,0,0,TAU);c.fillStyle='rgba(130,228,222,.24)';c.fill();
    c.strokeStyle=accent;c.lineWidth=2;c.stroke();
    for(const s of [-1,1]){
        const px=x+f*s;
        dot(c,px,y,4,white);text(c,'F',px,y+23,20,white,550,'center',eq);
    }
    arrow(c,left,y,left,y-h,gold,5,15);
    arrow(c,right,y,right,y+h*v/u,accent,5,15);
    line(c,left,y-h,x,y-h,gold,2.1);
    line(c,x,y-h,right,y+h*v/u,gold,2.1);
    line(c,left,y-h,right,y+h*v/u,white,1.88);
    dot(c,x,y,4,white);
    text(c,'物',left,y-h-26,21,gold,580,'center');
    text(c,'像',right,y+h*v/u+30,21,accent,580,'center');
    const sx=w*.599;
    detail(d,'凸透镜的焦距为 6 cm',sx,165,23);
    formula(d,'1 / f  =  1 / u  +  1 / v',sx,227,31,white);
    metric(d,sx,301,'物距 u',(6*u/f).toFixed(1)+' cm',gold);
    metric(d,sx+w*.2,301,'像距 v',(6*v/f).toFixed(1)+' cm',accent);
    detail(d,Math.abs(v-u)<.5?'倒立、等大的实像':v>u?'倒立、放大的实像':'倒立、缩小的实像',sx,422,26,white);
    finish(d,'物体从远处靠近焦点时，实像逐渐远离透镜','近轴光线示意');
}
function boxParticles(d,x,y,width,height,mode,speed=1){
    const {c,t,gold,accent}=d;
    rect(c,x,y,width,height,'rgba(5,26,31,.34)');
    poly(c,[[x,y],[x,y+height],[x+width,y+height],[x+width,y]],faint,2.4,null,true);
    const fold=a=>1-Math.abs((a%2+2)%2-1);
    for(let j=0;j<24;j++){
        const row=Math.floor(j/6),col=j%6,tt=t*speed;
        let u,v;
        if(mode===0){
            u=width*(.18+.128*col)+sin(j*37+tt*10)*1.45;
            v=height*(.326+row*.181)+sin(j*19+tt*9)*1.45;
        }else if(mode===1){
            u=width*(.113+.154*col)+sin(1.5*tt+j*33)*8;
            v=height*(.50+.132*row)+sin(1.73*tt+j*19)*8;
        }else{
            const a=2.39996*j,L=69+8*cos(j);
            u=11+(width-22)*fold((col+.5+.27*cos(87*j))/6+L*tt*cos(a)/(width-22));
            v=11+(height-22)*fold((row+.5+.30*sin(73*j))/4+L*tt*sin(a)/(height-22));
        }
        dot(c,x+u,y+v,7.39,mode===2?gold:accent);
        dot(c,x+u-2,y+v-2,2.15,'rgba(255,255,255,.62)');
    }
}
function phases(d){
    const {c,w,gold,muted}=d;
    const a=(w-122)/3;
    for(let i=0;i<3;i++){
        const left=41+(a+20)*i;
        boxParticles(d,left,177,a,202,i);
        text(c,['固态','液态','气态'][i],left+a*.5,145,25,gold,610,'center');
        text(c,['在平衡位置附近振动','邻近粒子不断换位','运动范围扩展到容器'][i],
            left+a*.5,422,21,muted,500,'center');
    }
    finish(d,'物质的状态会影响粒子之间的距离和运动方式','粒子示意 · 疏密未按比例');
}
function temperature(d){
    const {c,w,gold,muted}=d,sw=(w-128)/2;
    for(let k=0;k<2;k++){
        const x=k?86+sw:42;
        boxParticles(d,x,158,sw,200,2,1+k);
        text(c,'绝对温度  '+(k?'4T':'T'),x+sw/2,399,24,white,580,'center');
        text(c,k?'方均根速率为 2v':'方均根速率为 v',x+sw/2,443,24,k?gold:muted,550,'center');
    }
    finish(d,'同一种理想气体，分子方均根速率与绝对温度的平方根成正比','简化示意');
}
function particlesOnPath(c,points,t,rate,col){
    let total=0;const spans=[];
    for(let j=1;j<points.length;j++){
        const [x,y]=points[j-1], [u,v]=points[j],len=hypot(u-x,v-y);
        spans.push([x,y,u,v,total,len]);total+=len;
    }
    const gap=41;
    for(let at=(t*rate)%gap;at<total;at+=gap){
        for(const [x,y,u,v,start,len] of spans){
            if(at<start||at>start+len)continue;
            const q=(at-start)/len;
            dot(c,x+(u-x)*q,y+(v-y)*q,4.06,col);break;
        }
    }
}
function electric(d,parallel){
    const {c,w,t,gold,accent,muted}=d;
    const x=71,X=w*.482,y=303,A=212,B=397,mid=(x+X)/2;
    const r0=3,r1=6,V=6,total=parallel?2:9,I=V/total;
    const path=(points,rate)=>{poly(c,points,white,2.4);particlesOnPath(c,points,t,rate,gold);};
    function resistor(u,v,r){
        rect(c,u-42,v-13,84,26,'#123d44');
        poly(c,[[u-42,v-13],[u+42,v-13],[u+42,v+13],[u-42,v+13]],accent,3,null,true);
        text(c,r+' Ω',u,v-38,23,accent,600,'center');
    }
    line(c,x-19,y-7,x+19,y-7,white,4);line(c,x-9,y+7,x+9,y+7,white,4);
    text(c,'+',x-25,y-26,25,gold,610,'center');text(c,'−',x-25,y+25,25,gold,610,'center');
    text(c,'6 V',x+35,y,23,white,620);
    if(parallel){
        const lx=x+100,rx=X-45;
        path([[x,y-8],[x,A],[lx,A]],108);
        path([[lx,A],[rx,A]],72);path([[lx,A],[lx,y+22],[rx,y+22],[rx,A]],36);
        path([[rx,A],[X,A],[X,B],[x,B],[x,y+8]],108);
        for(const h of [lx,rx])dot(c,h,A,5,white);
        resistor(mid+30,A,r0);resistor(mid+30,y+22,r1);
        text(c,'2 A',lx+31,A-27,18,gold,580,'center');
        text(c,'1 A',lx+31,y-7,18,gold,580,'center');
    }else{
        path([[x,y-8],[x,A],[X,A],[X,B],[x,B],[x,y+8]],24);
        resistor(mid,A,r0);resistor(mid,B,r1);
        arrow(c,X,y-23,X,y+23,gold,3.8,12);
    }
    const sx=w*.547;
    detail(d,parallel?'两支路并联，电压相同':'两电阻串联，电流相同',sx,169,25,white);
    formula(d,parallel?'1 / R = 1 / 3 + 1 / 6':'R = 3 + 6',sx,236,36);
    metric(d,sx,309,'等效电阻',total+' Ω',accent);
    metric(d,sx+w*.225,309,'总电流',(parallel?I.toFixed(0):I.toFixed(2))+' A',gold);
    detail(d,parallel?'总电流等于两支路电流之和。':'电阻越大，分得的电压越高。',sx,429,22,muted);
    finish(d,'亮点沿约定的电流方向移动','理想直流电路');
}
function dataDots(d,spread){
    const {c,w,t,gold,accent,muted}=d,x=68,L=w*.534,range=spread?12:18;
    const vals=spread?[-3,-2,-1,0,1,2,3].map(k=>6+k*(1+.87*sin(t*.76))):
        [2,3,4,5,6,7,8+9*(.5+.5*sin(t*.76))];
    const mean=vals.reduce((a,b)=>a+b,0)/vals.length;
    const sd=sqrt(vals.reduce((s,n)=>s+(n-mean)**2,0)/vals.length);
    const screen=v=>x+L*v/range;
    line(c,x,324,x+L,324,white,2);
    for(let i=0;i<=range;i+=2){
        line(c,screen(i),318,screen(i),333,muted,2);
        text(c,i,screen(i),356,17,muted,500,'center');
    }
    for(let i=0;i<vals.length;i++){
        const u=screen(vals[i]),v=285-34*(i%2);
        line(c,u,v,u,320,faint,1.5);
        dot(c,u,v,9.5,!spread&&i===6?gold:accent);
        if(!spread&&i===6)text(c,vals[i].toFixed(1),u,v-31,22,gold,620,'center');
    }
    line(c,screen(mean),201,screen(mean),325,gold,2.5,[5,6]);
    text(c,'均值',screen(mean),174,22,gold,600,'center');
    if(spread){
        line(c,screen(mean-sd),408,screen(mean+sd),408,accent,3);
        for(let s of [-1,1]){
            const u=screen(mean+s*sd);
            line(c,u,397,u,419,accent,3);
        }
        text(c,'均值两侧各一个标准差',screen(mean),446,20,muted,530,'center');
    }else{
        const m=screen(vals[3]);
        poly(c,[[m-9,394],[m+9,394],[m,381]],null,0,accent,true);
        text(c,'中位数',m,425,22,accent,600,'center');
    }
    const sx=w*.669;
    metric(d,sx,180,spread?'总体均值':'样本均值',mean.toFixed(2),gold);
    metric(d,sx,291,spread?'总体标准差':'样本中位数',spread?sd.toFixed(2):vals[3].toFixed(2),accent);
    detail(d,'数据点数   7',sx,424,23);
    finish(d,spread?'均值保持不变时，标准差仍可描述数据的分散程度。':'只移动最大的一个数，中位数保持不变。','模拟数据');
}

// These are silent diagrams of periodic waves, with two independently
// varying overtones. Both signals complete three cycles across the grid.
function waves(d){
    const {c,w,t,gold,accent,muted}=d;
    const x=52,W=w*.625-x,sx=w*.687,phase=t*1.7;
    const f=.32+.26*cos(t*.79),g=.24+.21*sin(t*.98);
    const hue=[gold,accent,'#e9cfef'];
    sketchGrid(c,x,160,W,292,12,8);
    for(let k=0;k<2;k++){
        const y=221+151*k;
        line(c,x,y,x+W,y,faint,1.67);
        const wave=q=>{
            const v=q*TAU*3-phase;
            const amplitude=k?(sin(v)+f*sin(2*v)+g*sin(3*v))/1.45:sin(v);
            return [x+W*q,y-52*amplitude];
        };
        trace(c,260,wave,hue[k],3.55);
        dot(c,...wave(.5),6.4,hue[k]);
    }
    line(c,x+W*.5,153,x+W*.5,451,'rgba(243,239,253,.56)',1.77,[5,8]);
    detail(d,'纯音',sx,173,26,gold);
    detail(d,'只有基频成分',sx,218,22,muted);
    detail(d,'复合音',sx,285,26,accent);
    const names=['基频','二次谐波','三次谐波'];
    [1,f,g].forEach((value,j)=>{
        const y=335+j*45;
        text(c,names[j],sx,y,20,muted);
        rect(c,sx+102,y-6,w-sx-146,12,'rgba(255,249,255,.15)');
        rect(c,sx+102,y-6,(w-sx-146)*value,12,hue[j]);
    });
    finish(d,'两种声音的基频相同，谐波成分改变了波形与音色。','横轴为时间');
}
function perspective(d){
    const {c,w,t,gold,accent,muted}=d,x=42,y=153,W=.578*w,H=292,sx=.676*w;
    const px=x+W*(.5+.22*sin(t*.516)),py=y+H*(.46+.115*sin(t*.77));
    const at=(u,v,z)=>[px+(x+W*u-px)*z,py+(y+H*v-py)*z];
    const corners=[[0,0],[1,0],[1,1],[0,1]];
    rect(c,x,y,W,H,'#995569');
    poly(c,[[x,y],[x+W,y],[px,py]],null,0,'#b67c80',true);
    poly(c,[[x,y+H],[x+W,y+H],[px,py]],null,0,'#6c455e',true);
    for(const [u,v] of corners)line(c,...at(u,v,1),px,py,gold,2.4);
    for(let j=1;j<=5;j++)line(c,...at(j/6,1,1),px,py,'rgba(247,224,227,.59)',1.36);
    for(let j=0;j<10;j++){
        const z=1/(1+j*.36),z2=1/(1+(j+.72)*.36);
        line(c,...at(0,1,z),...at(1,1,z),'rgba(255,227,216,.6)',1.6);
        for(const side of [0,1]){
            poly(c,[at(side,.23,z),at(side,.23,z2),at(side,1,z2),at(side,1,z)],'#ebb39c',1.24,
                j%2?'#733e59':'#633c55',true);
            poly(c,[at(side,.33,z),at(side,.33,z2),at(side,.55,z2),at(side,.55,z)],null,0,'rgba(253,211,158,.41)',true);
        }
        poly(c,[at(.37,0,z),at(.63,0,z),at(.63,0,z2),at(.37,0,z2)],null,0,'#ffdebb',true);
    }
    line(c,x,py,x+W,py,accent,2,[7,4]);
    dot(c,px,py,7,white,'#4b243e',2.2);
    dot(c,px,py,12+(1+cos(3.1*t))*4,null,white,1.7);
    detail(d,'消失点',sx,169,28,gold);
    detail(d,'向远处延伸的平行线',sx,216,22,muted);
    detail(d,'在画中会聚于一点。',sx,252,22,muted);
    detail(d,'视平线',sx,328,28,accent);
    detail(d,'虚线与观察者的眼睛',sx,374,22,muted);
    detail(d,'处于同一高度。',sx,410,22,muted);
    finish(d,'改变观察位置，留意走廊的边线怎样向消失点汇聚。','一点透视');
}

// A trajectory constrained to pass through the rim at exactly 1.2 s.
// A little hang time between examples makes the two phases easy to see.
function basketShot(d){
    const {c,w,t,gold,accent,muted}=d;
    const vx=5,g=9.8,rim=3.05,vy=(rim-2)/1.2+.6*g;
    const t0=Math.min((t*.36)%1.82,1.31),height=s=>2+vy*s-.5*g*s*s;
    const x=111,y=439,S=61,P=s=>[x+vx*s*S,y-height(s)*S];
    const hx=x+6*S,hy=y-rim*S,sx=w*.572;
    const floorEnd=x+S*8.1;
    sketchGrid(c,x,y-5*S,S*8,S*5,8,5);
    line(c,x-20,y,floorEnd+22,y,muted,3);
    for(const h of [0,1,2,3,4,5])text(c,h+' m',x-17,y-h*S,17,muted,500,'right',numerals);
    line(c,hx,hy+10,hx,y,accent,2,[5,5]);
    line(c,hx+18,hy-67,hx+18,hy+6,white,5);
    line(c,hx+20,hy-38,hx+66,hy-38,muted,5);
    line(c,hx+66,hy-38,hx+66,y,muted,5);
    line(c,hx+37,y,hx+84,y,muted,6);
    for(let j=-2;j<=2;j++)line(c,hx+7.1*j,hy,hx+4*j,hy+22,white,1.75);
    for(const z of [7,14,21])line(c,hx-14+.25*z,hy+z,hx+14-.25*z,hy+z,white,1.25);
    line(c,hx-16,hy,hx+18,hy,'#ff8151',4.6);
    text(c,'3.05 m',hx-14,hy+53,20,accent,600,'right',numerals);
    arrow(c,x+6,465,hx,465,muted,2,9);
    rect(c,(x+hx)/2-33,450,66,29,'#18334f');
    text(c,'6 m',(x+hx)/2,465,20,white,650,'center',numerals);
    for(let i=0;i<=39;i++)dot(c,...P(1.31*i/39),2.36,'rgba(255,213,169,.59)');
    trace(c,60,q=>P(t0*q),gold,2.8);
    const [p,q]=P(t0);
    c.save();c.translate(p,q);c.rotate(-7*t0);
    dot(c,0,0,10.3,'#ff913b','#623523',1.66);
    line(c,0,-10,0,10,'#623523',1.31);line(c,-10,0,10,0,'#623523',1.31);
    for(const s of [-1,1])trace(c,10,k=>[s*(6.6-2.85*sin(k*PI)),k*14-7],'#623523',1.17);
    c.restore();
    detail(d,'投篮的飞行轨迹',sx,158,26,white);
    formula(d,'x = 5t',sx,221,37,gold);
    formula(d,'h = 2 + 6.755t − 4.9t²',sx,275,34,accent);
    metric(d,sx,355,'飞行时间',t0.toFixed(2)+' s',gold);
    metric(d,sx+.213*w,355,'离地高度',height(t0).toFixed(2)+' m',accent);
    finish(d,'球在水平方向匀速前进，在竖直方向受重力影响。','忽略空气阻力 · 慢放示意');
}
function pace(d){
    const {c,w,t,accent,gold,muted}=d;
    // Two straights and arcs form a 400 m circuit in the model.
    const x=.304*w,y=294,R=36.8,L=200-PI*R,S=2.83;
    const A=L*S/2,B=R*S;
    function path(m,r=B){
        m=(m+400)%400;
        const half=m<200?1:-1;
        m%=200;
        if(m<L)return [x-half*(A-S*m),y+half*r];
        const angle=(m-L)/R;
        return [x+half*(A+r*sin(angle)),y+half*r*cos(angle)];
    }
    for(let j=0;j<=6;j++)trace(c,182,q=>path(400*q,B+5.6*j),j%6?'rgba(142,207,233,.44)':muted,1.52);
    for(let j=0;j<4;j++){
        line(c,...path(100*j),...path(100*j,B+34),white,2.27);
        const [p,q]=path(100*j,B-28);
        text(c,j?j*100+' m':'起点',p,q,19,muted,550,'center');
    }
    const time=(t*5)%80,dist=time*5;
    trace(c,175,q=>path(dist*q,B+3),gold,5.5);
    dot(c,...path(dist,B+3),10,gold,'#683d1d',1.8);
    text(c,'400 m',x,y-17,37,white,650,'center',numerals);
    text(c,'匀速跑示意',x,y+23,20,accent,540,'center');
    const sx=w*.58;
    detail(d,'速率保持在 5 m/s',sx,172,26,white);
    metric(d,sx,251,'已用时间',time.toFixed(1)+' s',gold);
    metric(d,sx+w*.19,251,'已跑路程',dist.toFixed(1)+' m',accent);
    formula(d,'t = 400 / 5 = 80 s',sx,377,36,white);
    detail(d,'每 100 米用时 20 秒。',sx,437,22,muted);
    finish(d,'一圈用时 1 分 20 秒。若提速到 6 m/s，一圈可以快多少？','按 5 倍速度演示');
}
function eco(d){
    const {c,w,t,gold,accent,muted}=d;
    const x=.3*w,sx=.585*w;
    const layers=[['生产者','1 000',1,'#2a7761'],['初级消费者','180',.71,'#357578'],['次级消费者','27',.53,'#6d6351']];
    for(let j=0;j<3;j++){
        const [name,value,size,bg]=layers[j],y=425-119*j,W=w*.464*size;
        rect(c,x-W/2,y-34,W,68,bg);
        text(c,name,x-9,y,22,white,580,'right');
        text(c,value,x+18,y,28,j===0?accent:gold,660,'left',numerals);
        if(j===2)continue;
        for(let k=-1;k<=1;k++){
            const p=x+38*k;
            arrow(c,p,y-39,p,y-80,muted,1.9,8);
            dot(c,p,y-43-31*((t*.62+j*.5)%1),4,gold);
        }
    }
    detail(d,'相邻营养级的传递效率',sx,160,24,white);
    formula(d,'180 / 1 000 = 18%',sx,221,37,accent);
    formula(d,'27 / 180 = 15%',sx,280,37,gold);
    detail(d,'从生产者到次级消费者',sx,357,24,white);
    formula(d,'18% × 15% = 2.7%',sx,415,36,gold);
    finish(d,'食物链上的能量逐级传递，每一级都会消耗一部分能量。','示例数据 · 能量单位相同');
}


// The two bright displays below take their colours from the idle panels in
// the reading club and preparation room. The lessons are original examples.
const literary='"Songti SC","STSong","Noto Serif CJK SC","SimSun",'+sans;
function softBand(c,w,fn,fill){
    const a=[[0,H]];
    for(let i=0;i<=96;i++)a.push([w*i/96,fn(i/96)]);
    a.push([w,H]);poly(c,a,null,0,fill,true);
}
function paperFrame(c,w,deck,page,t){
    const club=deck.theme==='paper', ink=club?'#3b2427':'#272b3a';
    const accent=club?'#903c3d':'#a6202d', muted=club?'#784b48':'#545e70';
    const wash=c.createLinearGradient(0,0,w,H);
    wash.addColorStop(0,club?'#fff9ee':'#fffefe');
    wash.addColorStop(1,club?'#efcfc6':'#edeff8');
    rect(c,0,0,w,H,wash);
    c.lineCap='round';c.lineJoin='round';
    if(club){
        for(let i=0;i<92;i++){
            const k=i*31.378;
            line(c,0,i*7.68,w,i*7.68+2*sin(k),'rgba(104,65,44,.026)',.9);
        }
        ['#ead0c2','#e1b8af','#bf9086'].forEach((col,j)=>{
            softBand(c,w,u=>505+18*j-36*Math.abs(2*u-1)**2+
                7*sin(26*u+j*1.8)+3*sin(44*u-1.9*j)+2.2*sin(91*u+j),col);
        });
        // Nested pages, echoing the book on the rolling display.
        ['#6e4142','#f6ded5','#bd8985','#fff3e6'].forEach((col,j)=>{
            softBand(c,w,u=>552-15*(1-Math.exp(-14*Math.abs(u-.5)))+
                8*(2*u-1)**2-2.8*j,col);
        });
        rect(c,39,29,62,35,accent);
        text(c,'共 读',70,46,19,'#fff1df',650,'center',literary);
    }else{
        ['#ebbe68','#dd593b','#a6202d'].forEach((col,j)=>{
            softBand(c,w,u=>532+9*j+20*sin(2.82*u+.55)-29*u*u,col);
        });
        rect(c,38,30,6,27,accent);
    }
    text(c,deck.subject,club?116:58,45,21,muted,590);
    text(c,club?'唐  ·  柳宗元':'第三备课室',w-142,45,19,muted,520,'right');
    line(c,w-122,34,w-122,56,'#b9a59c',1.15);
    text(c,pad(page+1)+' / '+pad(deck.pages.length),w-37,45,19,accent,630,'right',numerals);
    text(c,deck.pages[page][0],36,108,club?46:42,club?ink:accent,700,'left',club?literary:sans,w-70);
    return {c,w,h:H,t,ink,accent,muted};
}
function bamboo(c,x,y,scale,slant,col,phase) {
    c.save();c.translate(x,y);c.scale(scale,scale);c.rotate(slant);
    for(let j=0;j<5;j++){
        const a=-j*66;
        line(c,0,a,0,a-62,col,6.7-j*.7);
        line(c,-3,a-62,3,a-62,col,2.8);
        const sign=j%2?1:-1;
        const k=sin(phase+j)*2;
        line(c,0,a-43,sign*58,a-81+k,col,1.6);
        for(let i=1;i<=4;i++){
            const u=sign*i*12,v=a-43-i*7.65+k;
            const b=i%2?-1:1, q=sign*(21+i*4);
            poly(c,[[u,v],[u+.38*q,v+b*7-4],[u+q,v+b*22+k],
                [u+.46*q,v+b*13+4]],null,0,col,true);
        }
    }
    c.restore();
}
function inkFish(c,x,y,angle,scale,t,col){
    c.save();c.translate(x,y);c.rotate(angle);c.scale(scale,scale);
    const sway=sin(4.1*t);
    const pts=[[22,0],[18,-4],[9,-5.85],[-1,-5],[-13,-2],[-16,sway*2.1],
        [-29,-7+sway*5],[-25,sway*5],[-29,7+sway*5],[-16,1.15+sway*2.1],
        [-13,2],[-1,5],[9,5.85],[18,4]];
    poly(c,pts,null,0,col,true);
    poly(c,[[9,1],[1,10],[-4,9],[0,2]],null,0,col,true);
    dot(c,15,-2,1.2,'#fce3bd');c.restore();
}
function pond(d,scene) {
    const {c,w,t}=d, x=w*.758,y=302,r=Math.min(.19*w,173);
    c.save();c.translate(x,y);c.scale(r/173,r/173);
    dot(c,0,0,177,null,'#bc8b7c',1.2);
    dot(c,0,0,172,'#f8e3cf');
    c.clip();
    const sky=c.createLinearGradient(0,-174,0,174);
    sky.addColorStop(0,scene===2?'#ccc4bc':'#fae9db');
    sky.addColorStop(.57,scene===2?'#d9c0b1':'#f8d9c0');
    sky.addColorStop(1,'#cddbd0');
    rect(c,-178,-178,356,356,sky);
    dot(c,52,-93,24,scene===2?'#f7e5cb':'#be644d');
    const layers=['#cdaba0','#b88f81','#836a65'];
    for(let j=0;j<3;j++){
        const pts=[[-180,52]];
        for(let i=0;i<=80;i++){
            const u=i/80,v=-180+360*u;
            pts.push([v,-47+26*j-27*Math.abs(2*u-1)+17*sin(u*9.6+j*1.43)+
                7*sin(u*23+1.4*j)+3*sin(u*55-j)]);
        }
        pts.push([180,52]);poly(c,pts,null,0,layers[j],true);
    }
    const water=c.createLinearGradient(0,4,0,176);
    water.addColorStop(0,'#f8e8d7');water.addColorStop(1,scene===2?'#81999a':'#9dbbb0');
    rect(c,-180,4,360,175,water);
    for(let i=0;i<19;i++){
        const v=10+i*7.9,u=52-19*sin(i*6.82+t*.64);
        line(c,u-14,v,u+28,v,'rgba(255,248,218,.68)',1.6);
        const x=-132+96*cos(i*12.87+t*.29);
        line(c,x,v+5,x+46,v+5,'rgba(97,125,123,.4)',1.15);
    }
    for(let i=0;i<7;i++){
        const u=-150+i*47,v=141+22*sin(i*7.9),a=11+9*(1+cos(i*5.48));
        poly(c,[[u-a,v+6],[u-a*.68,v-a*.46],[u,v-a*.75],[u+a*.55,v-a*.54],
            [u+a,v+3],[u+a*.42,v+11],[u-a*.8,v+9]],null,0,'#93a49b',true);
        line(c,u-a*.48,v-a*.46,u-.2*a,v-a*.62,'#dce4d3',2);
    }
    const shoal=scene===1?4:2;
    for(let i=0;i<shoal;i++){
        const z=t*.29+i*1.31;
        const u=73*sin(z)+19*cos(z*2.31),v=50+15*i+7*cos(z*2);
        const a=atan2(-14*sin(2*z),73*cos(z)-43.89*sin(z*2.31));
        const s=.67+.09*i;
        inkFish(c,u+13,v+22,a,s,t+i,'rgba(42,79,82,.23)');
        inkFish(c,u,v,a,s,t+i,i===1?'#ab523c':'#364d48');
    }
    c.save();c.translate(2,scene===1?69:33);c.scale(1,.25);
    for(let j=0;j<3;j++){
        const t0=(t*.32+j/3)%1;
        arc(c,0,0,125*t0+2,0,TAU,'rgba(255,252,225,'+(1-t0)*.75+')',2);
    }
    c.restore();
    bamboo(c,-145,41,.86,.22,'#56665c',t*.97);
    bamboo(c,-126,28,.71,.51+.015*sin(.67*t),'#59685a',t*.85);
    if(scene===2)bamboo(c,146,64,.97,-.29+.014*sin(.74*t),'#4b5a55',t);
    c.restore();
}
function literature(d,page){
    const {c,t,w,ink,accent,muted}=d;
    const groups=[
        [['隔篁竹，闻水声','先听到水响，竹丛仍挡着视线。'],
         ['伐竹取道，下见小潭','“下”点出从高处往低处走。']],
        [['皆若空游无所依','鱼儿好像悬在空中，水清得看不见。'],
         ['影布石上','石上有鱼影，潭底的光线也清楚可见。']],
        [['水尤清冽','“清”写眼前的潭水，清澈而微凉。'],
         ['以其境过清，不可久居','“清”写四周的环境，寂静得令人难留。']]
    ];
    const questions=['试着把“闻”和“见”换个顺序，开头会少了什么？',
        '如果只留“水很清”，你眼前会少哪些画面？','重读两处“清”，哪一句更适合放慢语速？'];
    const f=t*.22,active=Math.floor(f)%2;
    for(let i=0;i<2;i++){
        const [quote,note]=groups[page][i], y=190+i*128, chosen=i===active;
        const l=Math.min(w*.455,quote.length*36);
        if(chosen) {
            const a=ease((f%1)*2.1);
            line(c,44,y+28,44+l*a,y+28,'#b86355',3.1);
            dot(c,44+l*a,y+28,3.7,accent);
        }
        text(c,quote,41,y,36,chosen?accent:ink,680,'left',literary,w*.456);
        text(c,note,43,y+62,23,muted,510,'left',sans,w*.466);
    }
    pond(d,page);
    rect(c,43,438,4,26,accent);
    text(c,questions[page],59,451,22,ink,560,'left',sans,w*.505);
}
function prepFooter(d,s){
    const {c,w,accent}=d;
    rect(c,39,454,6,27,accent);
    text(c,s,58,468,25,accent,620,'left',sans,w-102);
}
function seatRotation(d){
    const {c,w,t,ink,accent,muted}=d;
    const z=t*.31,day=Math.floor(z)%3,skip=[2,0,1][day];
    const names=['甲','乙','丙'], colours=['#983641','#325985','#976534'];
    const step=Math.min(.037*w,36);
    text(c,'60 人报名，每天有 40 个座位。',39,170,26,ink,580);
    text(c,'分成三组，每组各 20 人',39,214,21,muted,530);
    for(let j=0;j<3;j++){
        const y=260+j*65, on=j!==skip;
        text(c,names[j]+'组',40,y+11,23,on?colours[j]:muted,650);
        for(let i=0;i<20;i++){
            const x=116+(i%10)*step,v=y+25*(i>=10);
            rect(c,x-9.5,v-8.5,19,14,on?colours[j]:'#d2d5da');
            line(c,x-8,v+9,x+8,v+9,on?colours[j]:'#c0c4cc',2.35);
        }
    }
    const x=w*.55;
    line(c,x-24,166,x-24,424,'#cfced4',1.2);
    text(c,'三天轮换方案',x,170,25,ink,640);
    for(let j=0;j<3;j++){
        const y=235+j*57,active=day===j;
        if(active) {
            rect(c,x-8,y-21,w-x-40,44,'#f6e6e4');
            rect(c,x-8,y-21,4,44,accent);
        }
        text(c,'第'+('一二三'[j])+'天',x+10,y,22,active?accent:muted,560);
        text(c,['甲组  +  乙组','乙组  +  丙组','丙组  +  甲组'][j],x+141,y,24,active?accent:ink,640);
    }
    text(c,'三天共 120 人次，每人两次。',x,410,23,ink,610,'left',sans,w-x-35);
    prepFooter(d,'如果有人临时缺席，空出的座位怎样分配？');
}
function survey(d){
    const {c,w,t,ink,accent,muted}=d;
    const x=40,width=w-83;
    text(c,'60 人报名，45 人回了问卷。36 人赞成，9 人反对。',x,170,25,ink,570,'left',sans,width);
    const g=ease(.5-.61*cos(t*.74));
    const colours=['#a6202d','#40566b','#d39a52'];
    for(let i=0;i<60;i++){
        const p=x+i*width/60,y=216,h=56;
        rect(c,p,y,width/60-2,h,colours[i<36?0:i<45?1:2]);
        if(i>=45)rect(c,p+3,y+h*(1-g),width/60-8,h*g,colours[0]);
    }
    for(const [i,name,p] of [[0,'赞成 36 人',.0],[1,'反对 9 人',.385],[2,'未答 15 人',.71]]){
        rect(c,x+width*p,299,13,13,colours[i]);
        text(c,name,x+width*p+23,305,22,muted,550);
    }
    const v=.54*w;
    text(c,'答卷中的赞成比例',x,363,21,muted,560);
    text(c,'36 ÷ 45 = 80%',x,407,35,ink,700);
    text(c,'全体报名者的赞成比例可能为',v,363,21,muted,560);
    text(c,'60% 至 85%',v,407,36,accent,700);
    prepFooter(d,'15 人还没回答。怎样听到他们的意见？');
}
function preparation(d){
    const {c,w,t,ink,accent,muted}=d;
    const rows=[
        ['教学内容','比较三种分座办法','先到先得、随机抽签、分组轮换。'],
        ['学情分析','听听不同同学的理由','谁更难提前到场？谁只能在某一天来？'],
        ['课堂设计','试行后再评议','一周后公开空座数，收集意见，再改规则。']
    ];
    const j=Math.floor(t*.24)%3;
    line(c,64,196,64,398,'#d0bcc0',2);
    rows.forEach(([label,lead,body],i)=>{
        const y=199+96*i,active=j===i;
        dot(c,64,y,20,active?accent:'#f1eced',active?accent:'#c3a9a9',1.3);
        text(c,pad(i+1),64,y,17,active?white:muted,620,'center',numerals);
        text(c,label,105,y,24,active?accent:muted,615);
        text(c,lead,261,y-10,26,ink,640);
        text(c,body,261,y+27,22,muted,530,'left',sans,w-310);
    });
    prepFooter(d,'写下你支持的方案，再回应一条反对意见。');
}

const DECKS={
    reading:{subject:'洛阳二高   /   读书会',theme:'paper',pages:[
        ['小石潭记 · 先闻声，再见潭',d=>literature(d,0)],
        ['小石潭记 · 看鱼，也看水',d=>literature(d,1)],
        ['小石潭记 · 两处“清”',d=>literature(d,2)]]},
    preparation:{subject:'政治组大教研   /   课堂设计示例',theme:'civics',pages:[
        ['午间阅览室怎样分座？',seatRotation],
        ['有多少人赞成轮换？',survey],
        ['怎样让大家参与制定规则？',preparation]]},
    motion:{subject:'高中物理   /   曲线运动',theme:'slate',pages:[
        ['匀速圆周运动',circleMotion],['圆周运动的投影',projection]]},
    trig:{subject:'高中数学   /   三角函数',theme:'blue',pages:[
        ['正弦定理',inscribed],['圆周运动的投影',projection]]},
    sums:{subject:'高中数学   /   数列与求和',theme:'slate',pages:[
        ['等差数列的倒序相加法',series],['把正方形一直分下去',halves]]},
    earth:{subject:'高中物理   /   万有引力',theme:'space',pages:[
        ['近地卫星的圆轨道',orbit],['星地通信窗口',contact]]},
    maker:{subject:'陈冬科技馆   /   卫星工程',theme:'space',pages:[
        ['星地通信窗口',contact],['太阳翼与发电功率',sunPanel],['近地卫星的圆轨道',orbit]]},
    space:{subject:'航天科普进校园   /   科学与梦想',theme:'space',pages:[
        ['为什么会有月相？',lunar],['近地卫星的圆轨道',orbit],['星地通信窗口',contact]]},
    optics:{subject:'科学实验   /   显微观察',theme:'green',pages:[
        ['放大倍数与视野',microscope],['凸透镜怎样成像？',lens]]},
    states:{subject:'科学实验   /   物质与结构',theme:'green',pages:[
        ['物质的三种状态',phases],['气体温度与分子运动',temperature]]},
    current:{subject:'科学实验   /   直流电路',theme:'blue',pages:[
        ['串联电路中的电流',d=>electric(d,false)],['并联电路中的电流',d=>electric(d,true)]]},
    stats:{subject:'高中数学   /   数据分析',theme:'blue',pages:[
        ['平均数与中位数',d=>dataDots(d,false)],['标准差与数据分布',d=>dataDots(d,true)]]},
    art:{subject:'艺术鉴赏   /   音色与空间',theme:'amber',pages:[
        ['音色与波形',waves],['走廊里的一点透视',perspective]]},
    talks:{subject:'河洛名师说   /   高中生物',theme:'green',pages:[
        ['生态系统中的能量传递',eco],['标准差与数据分布',d=>dataDots(d,true)]]},
    sports:{subject:'体育与健康   /   运动中的科学',theme:'gym',pages:[
        ['篮球的抛物线',basketShot],['跑道上的配速',pace]]}
};
function deckFor(a){
    const [x,y,z]=a.p,area=a.area||'';
    if(area.includes('读书会'))return DECKS.reading;
    if(a.slide==='prep'||area.includes('备课室'))return DECKS.preparation;
    if(a.w>12)return DECKS.sports;
    if(a.w>7)return y>255?DECKS.space:DECKS.talks;
    if(area.includes('艺术楼')||a.w>4)return DECKS.art;
    if(area.includes('科技馆')||(a.w>3&&a.slide==='stars'))return DECKS.maker;
    if(area.includes('实验区')||(a.w>3&&Math.abs(y-75.37)<1))
        return x<40?DECKS.optics:Math.abs(z-6.24)<1?DECKS.states:DECKS.current;
    if(a.w>2)return DECKS.stats;
    // Same classroom bay, storey and lesson assignment as teaching.py.
    const row=Math.round((y-35.25)/49),level=Math.round((z-6.096)/4.2)+2,bay=Math.round((x+87.719)/9.2);
    if(row===0&&level===3&&bay===5)return DECKS.motion;
    if(a.slide==='stars')return DECKS.earth;
    const subject=(row*4+level*3+bay*2)%6;
    return [DECKS.trig,DECKS.sums,DECKS.earth,DECKS.stats,DECKS.motion,DECKS.states][subject]||DECKS.motion;
}

export class Lessons{
    constructor(renderer,actions){
        this.renderer=renderer;
        this.actions=actions;
        this.active=new Map();
        this.forward=new T.Vector3();
        this.delta=new T.Vector3();
    }
    _mount(s){
        const {a,normal}=s;
        const canvas=document.createElement('canvas');
        canvas.height=a.w>7?756:a.w>2?672:608;
        canvas.width=Math.round(canvas.height*a.w/a.h);
        s.ctx=canvas.getContext('2d',{alpha:false});
        const map=new T.CanvasTexture(canvas);
        // The campus shader already writes display values to a linear target.
        // Keep the canvas bytes in the same space, including the post pass.
        map.colorSpace=T.NoColorSpace;
        map.minFilter=T.LinearMipmapLinearFilter;
        map.magFilter=T.LinearFilter;
        map.anisotropy=2;
        const mat=new T.MeshBasicMaterial({map,side:T.FrontSide,toneMapped:false,fog:false});
        const mesh=s.mesh=new T.Mesh(new T.PlaneGeometry(a.w,a.h),mat);
        mesh.name='课件 · '+(a.area||'教学屏');
        mesh.position.copy(s.center).addScaledVector(normal,.003);
        mesh.rotation.set(PI/2,0,a.rz||0,'ZXY');
        mesh.updateMatrix();
        mesh.matrixAutoUpdate=false;
        this.renderer.effects.add(mesh);
        this._light(s);
    }
    _light(s){
        const mode=s.mode=this.renderer.mode;
        s.mesh.material.color.setScalar(mode==='blue'?.84:mode==='rain'?.92:mode==='gold'?.94:.97);
    }
    _release(s){
        if(!s.mesh)return;
        this.renderer.effects.remove(s.mesh);
        s.mesh.geometry.dispose();
        s.mesh.material.map.dispose();
        s.mesh.material.dispose();
        s.ctx.canvas.width=s.ctx.canvas.height=1;
        s.mesh=s.ctx=null;
    }
    _draw(s){
        if(!s.mesh)this._mount(s);
        const {width,height}=s.ctx.canvas;
        paint(s.ctx,width,height,s.deck,s.page,s.time);
        s.mesh.material.map.needsUpdate=true;
        s.sinceDraw=0;
    }
    toggle(action){
        const a=typeof action==='number'?this.actions[action]:action;
        if(!a||a.kind!=='screen')return '';
        const key=a.p.join(',');
        let s=this.active.get(key);
        if(!s){
            const rz=a.rz||0;
            s={a,deck:deckFor(a),center:new T.Vector3().fromArray(a.p),radius:hypot(a.w,a.h)*.5,
                normal:new T.Vector3(sin(rz),-cos(rz),0),page:0};
            this.active.set(key,s);
        }else if(++s.page>=s.deck.pages.length){
            this._release(s);
            this.active.delete(key);
            return '屏幕已关闭';
        }
        s.time=s.sleep=0;
        this._draw(s);
        return s.deck.pages[s.page][0]+(s.page+1<s.deck.pages.length?' · 再按 E 换页':' · 再按 E 关闭');
    }
    update(dt,elapsed){
        if(!this.active.size)return;
        const camera=this.renderer.camera;
        camera.getWorldDirection(this.forward);
        const tanY=Math.tan(camera.fov*DEG*.5),tanD=tanY*hypot(1,camera.aspect);
        for(const s of this.active.values()){
            s.time+=dt;
            s.sinceDraw+=dt;
            const v=this.delta.subVectors(s.center,camera.position);
            const distance=v.length(),p=this.forward.dot(v);
            const hidden=v.dot(s.normal)>=0||p<-s.radius||
                (distance>12&&sqrt(Math.max(0,distance*distance-p*p))>Math.max(0,p)*tanD+s.radius*(1+tanD));
            if(hidden||distance>Math.max(38,s.a.w*9)){
                // Preserve the page and playback clock as the viewer walks away.
                // Release distant canvas and GPU storage after the turn settles.
                s.sleep+=dt;
                if(s.mesh&&s.sleep>6&&distance>18)this._release(s);
                continue;
            }
            s.sleep=0;
            if(s.mesh&&s.mode!==this.renderer.mode)this._light(s);
            const size=s.a.w/Math.max(1,distance);
            const rate=size>.45?30:size>.19?20:size>.08?10:3;
            if(!s.mesh||s.sinceDraw+.0001>=1/rate)this._draw(s);
        }
    }
    dispose(){
        for(const s of this.active.values())this._release(s);
        this.active.clear();
    }
}
