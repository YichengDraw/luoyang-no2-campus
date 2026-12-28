import {NAV_DESTINATIONS} from './navigation.js';
const $=id=>document.getElementById(id);
export const icon=id=>'<svg aria-hidden="true"><use href="#ic-'+id+'"/></svg>';
export const chapters=[
 ['精选','gate_drone name arrival axis class_front chalk lesson_book lesson lesson_light museum globe cradle lecture gym_high pingpong hoops track football food dorm_room roofs'],
 ['校门与中轴','gate name wall arrival motto spring houde_plaza axis bridge gate_wide gate_drone aerial_axis overall roofs returning'],
 ['教学楼','purpose teach_open class_front class_desk class_notes class_review class_podium lesson_book lesson_light lesson chalk class_teacher sash class_window teach_corridor classcard vinyl teach_steps teach_loggia class_south affairs teach_match teach_bridge teach_terrace teach_ground teach_court teach_oblique'],
 ['录播','recording director'],
 ['科技与艺术','houde meeting seminar prep faculty admin commons tea gallery lab_entry maker museum vitrines orbit workshop globe cradle gear magnet satellite art_court music piano laboratory circuit chemistry biology scope computer reading stacks stackstair stackcafe atelier sancai'],
 ['报告厅与成长中心','lecture lectern lecture_one growth sandplay relax'],
 ['体育','gym gym_door gym_high pingpong hoops arena assembly commencement track football field_wide stand_match field_match basket'],
 ['生活区','bike love dining food dine upstairs dorm dorm_room dorm_wash yaxian staff_room']
].map(([name,ids])=>[name,ids.split(' ')]);
export const places=[
 ['正门','gate_drone arrival name gate gate_wide wall motto spring',-5.6,-4.8],
 ['中轴','axis bridge aerial_axis bike',.0,33.7],
 ['求真楼','class_front class_desk class_notes class_review class_podium lesson_book lesson_light lesson chalk class_teacher sash class_window teach_steps teach_corridor classcard teach_open purpose',-54.1,33.2],
 ['向善楼','vinyl teach_loggia teach_bridge',-57,83],
 ['臻美楼','class_south affairs teach_match teach_oblique',-60,131],
 ['录播教室','recording director',-73.1,153.4],
 ['教学连廊','teach_terrace teach_ground teach_court',-19.98,63],
 ['厚德楼','houde houde_plaza meeting seminar prep faculty admin commons tea',38.,24],
 ['陈冬科技馆','museum globe cradle gear magnet satellite workshop maker vitrines gallery orbit lab_entry',48.,54],
 ['艺术庭院','art_court music piano atelier sancai',23.7,107.4],
 ['理化实验室','laboratory circuit chemistry',54.92,79],
 ['生物实验室','biology scope',25.01,76.1],
 ['机房','computer',24.64,137.49],
 ['读书会','reading',37.86,115.04],
 ['报告厅','lecture lectern lecture_one',.7,243.7],
 ['成长中心','growth sandplay relax',0,297.8],
 ['教工公寓','staff_room',-61.666,319.473],
 ['学生公寓','dorm dorm_room dorm_wash',-60,205.3],
 ['公寓外廊','yaxian',-61.4,311.1],
 ['体育馆','gym gym_door gym_high pingpong hoops arena assembly commencement love',48.1,221.6],
 ['餐厅','food dining dine upstairs',46.8,300.8],
 ['田径场','track field_wide stand_match field_match football',126,200],
 ['篮球场','basket',104.4,87.4],
 ['全校鸟瞰','overall roofs returning',-109.,368.7],
 ['阅览区','stacks stackstair stackcafe',47.78,137.42]
].map(([name,s,x,y])=>({name,ids:s.split(' '),x,y}));
export const spelling={'gate_drone':'校门全景','class_notes':'课桌笔记','class_teacher':'讲台与黑板','aerial_axis':'中轴与连桥','wall':'门廊与檐口'};
export const title=v=>spelling[v.id]||v.title;
export const pad=n=>String(n).padStart(2,'0');
export const u=x=>100*(x+142)/360+'%',v=y=>100*(390-y)/428+'%';
export class Guide{
    constructor(views,open){
        this.views=views;this.index=Object.fromEntries(views.map((v,i)=>[v.id,{...v,i}]));
        this.open=open;
        $('minimapImg').src=$('atlasImg').src;
        $('count').textContent='丰李校区　/　'+views.length+' 个视角';
        this.markers=places.map((p,i)=>{
            let b=document.createElement('button');b.className='mark';b.title=p.name;
            b.style.left=u(p.x);b.style.top=v(p.y);b.textContent=i+1;
            b.setAttribute('aria-label',p.name);
            b.onclick=()=>{
                if(p.ids.length===1)this.open(p.ids[0]);
                else this.show(-1,i);
            };
            $('markers').appendChild(b);return b;
        });
        let allids=chapters.flatMap(([name,ids])=>ids);
        let missing=views.filter(v=>!allids.includes(v.id));
        if(missing.length)chapters.push(['更多',missing.map(x=>x.id)]);
        this.tabs=chapters.map(([name,ids],i)=>{
            let b=document.createElement('button');b.textContent=name;b.onclick=()=>this.show(i);
            $('categories').appendChild(b);return b;
        });
        this.show(0);
    }
    highlight(i){
        this.markers.forEach((b,n)=>b.classList.toggle('selected',i===n));
    }
    show(i,group=-1){
        this.highlight(group);this.grp=group;this.category=i;
        this.tabs.forEach((b,j)=>b.classList.toggle('selected',i===j));
        const ids=group<0?chapters[i][1]:places[group].ids;
        const list=$('directory');list.textContent='';
        for(let key of ids){
            const it=this.index[key];if(!it)continue;
            const mark=places.findIndex(p=>p.ids.includes(key));
            const place=document.createElement('button');
            place.className='place';place.dataset.view=key;
            place.innerHTML='<i>'+ (mark<0?'·':pad(mark+1))+'</i><div><b>'+title(it)+'</b><small>'+it.area+'　·　'+(it.mode==='fly'?'空中视角':'步行视角')+'</small></div>'+icon('arrow');
            place.onmouseenter=()=>this.highlight(mark);place.onfocus=()=>this.highlight(mark);
            place.onmouseleave=()=>this.highlight(group);
            place.onclick=()=>this.open(key);
            const row=document.createElement('div');row.className='way';
            row.appendChild(place);
            if(NAV_DESTINATIONS[key]){
                const walk=document.createElement('button');
                walk.className='here';walk.dataset.walk=key;
                walk.title='步行至'+title(it);walk.setAttribute('aria-label',walk.title);
                walk.innerHTML=icon('shoe')+'步行';
                walk.onclick=()=>this.walkTo?.(key);
                walk.onpointerenter=walk.onfocus=()=>this.preview?.(key);
                walk.onpointerleave=walk.onblur=()=>this.preview?.(null);
                row.appendChild(walk);
            }
            list.appendChild(row);
        }
        list.scrollTop=0;
    }
    locate(p,yaw){
        let x=+p.x,y=+p.y;
        const onMap=x>-142&&x<218&&y>-38&&y<390;
        const me=$('mapMe');
        me.hidden=!onMap;me.style.left=u(x);me.style.top=v(y);
        me.style.transform='translate(-50%,-50%) rotate('+(-yaw)+'rad)';
        $('me').style.transform=me.style.transform;
        $('minimapImg').style.transform='translate3d(calc(-'+parseFloat(u(x))+'% + '+$('minimap').clientWidth*.5+'px),calc(-'+parseFloat(v(y))+'% + '+$('minimap').clientHeight*.5+'px),0)';
        $('miniRoute').style.transform=$('minimapImg').style.transform;
        $('minimap').style.visibility=onMap?'visible':'hidden';
        let current=null,distance=1e6;
        for(let t of this.views){
            if(t.mode==='fly')continue;
            let range=(x-t.eye[0])**2+(y-t.eye[1])**2+(p.z-t.eye[2])**2*8;
            if(range<distance){distance=range;current=t;}
        }
        let loc=p.z>28?'校园上空':(y<1?'丰北路 · 北门':distance>3600?'丰李校区':current?.area||'丰李校区');
        if(y>0&&Math.abs(x)<12&&y<157&&p.z<13)loc=p.z>7?'三层连桥':p.z>3?'二层连桥':'校园中轴';
        if(y>183&&y<254&&x>25&&x<69&&p.z<16)loc=p.z>6.9&&y<205?'体育馆二层':'体育馆';
        if(y>263&&y<346&&x>21&&x<75&&p.z<14)loc='学生餐厅';
        if(y>122&&y<278&&x>78&&p.z<10)loc=(x>91&&x<161&&y>145&&y<255)?'足球场':'田径场';
        $('area').textContent=loc;
    }
}
export const itinerary=[
    'gate_drone','name','motto','axis','teach_terrace','teach_corridor','class_front','class_review','class_window','museum','globe','cradle','art_court','sancai','reading','lecture','gym','hoops','pingpong','field_wide','track','dorm','dorm_room','food','aerial_axis','roofs'
];
