// A close reading of the electronic signs. The model supplies room numbers,
// exact screen positions and the same sample lessons as the physical signs.
import R from '@dimforge/rapier3d-compat';

const HUMAN=0x0002ffff;
const el=(name,cls,parent,txt='')=>{
    const node=document.createElement(name);
    if(cls)node.className=cls;
    node.textContent=txt;
    parent.appendChild(node);
    return node;
};

export class ClassCards {
    constructor(sim,register,popup){
        this.sim=sim;
        this.data=register;
        this.popup=popup;
        this.active=false;
    }

    // All signs occupy the -Y face of a classroom wall. Ignore guesses from
    // the generic proximity picker: a visible piece of the door itself, or
    // any other solid in front of the glass, still takes priority.
    pick(){
        const s=this.sim;
        if(!this.data||this.active||s.flying||s.riding||s.seated||s.holding||s.inspecting)return;
        const p=s.eye,d=s.forward;
        if(d.y<.29)return;
        for(const group of this.data.groups){
            const first=group.cards[0];
            const t=(first.y-p.y)/d.y;
            if(t<.085||t>1.86||Math.abs(p.z+t*d.z-first.z)>.173)continue;
            const x=p.x+t*d.x;
            const card=group.cards.find(b=>Math.abs(x-b.x)<.28);
            if(!card)continue;
            if(s.world.castRay(new R.Ray(p,d),t-.023,true,undefined,HUMAN,s.col,s.body))return;
            return {group,card};
        }
    }

    prompt(){return this.pick()?'查看班牌':'';}

    enter(){
        const target=this.pick();if(!target)return false;
        this.fill(target);
        this.popup('classcard');
        return true;
    }

    show(visible){
        if(!this.node)return;
        this.node.hidden=!visible;
        this.active=visible;
        if(visible){
            this.body.scrollTop=0;
            this.close.focus({preventScroll:true});
        }
    }

    create(){
        const panel=this.node=el('section','',document.getElementById('popup'));
        panel.id='classCard';
        panel.hidden=true;
        panel.setAttribute('role','dialog');
        panel.setAttribute('aria-modal','true');
        panel.setAttribute('aria-labelledby','ccRoom');
        const bar=el('div','cc-head',panel);
        const heading=el('div','cc-heading',bar);
        this.floor=el('p','',heading);
        this.code=el('h2','',heading);
        this.code.id='ccRoom';
        const close=this.close=el('button','cc-close',bar,'关闭');
        close.setAttribute('aria-label','关闭电子班牌');
        close.insertAdjacentHTML('afterbegin','<svg aria-hidden="true"><use href="#ic-close"/></svg>');
        close.onclick=e=>{e.preventDefault();e.stopPropagation();this.popup();};
        panel.addEventListener('keydown',e=>{
            if(e.key==='Tab'){e.preventDefault();close.focus({preventScroll:true});}
            if(['ArrowDown','ArrowUp','PageDown','PageUp'].includes(e.code)){
                e.preventDefault();
                const delta=e.code.startsWith('Page')?this.body.clientHeight*.78:58;
                this.body.scrollTop+=e.code.endsWith('Up')?-delta:delta;
            }
        });
        this.body=el('div','cc-body',panel);
        const top=el('div','cc-title',this.body);
        el('h3','',top,'课程表');
        el('span','',top,'示例');
        const table=el('table','cc-schedule',this.body);
        table.setAttribute('aria-label','一周示例课表');
        const tr=table.createTHead().insertRow();
        for(const d of ['节次','周一','周二','周三','周四','周五']){
            const th=el('th','',tr,d);th.scope='col';
        }
        this.tbody=table.createTBody();
        const bottom=el('div','cc-floor',this.body);
        el('h3','',bottom,'本层教室');
        el('span','',bottom,'面向班牌，从左到右');
        this.order=el('ol','cc-order',this.body);
        el('p','cc-note',this.body,'房号取自公开考场图。班牌样式和课程安排为场景示例。');
    }

    fill({card,group}){
        if(!this.node)this.create();
        this.code.textContent=card.code;
        this.floor.textContent=group.name+'　'+group.floor+'　·　电子班牌';
        const days=this.data.charts[card.chart];
        this.tbody.replaceChildren();
        for(let i=0;i<days[0].length;i++){
            const row=this.tbody.insertRow();
            el('th','',row,String(i+1)).scope='row';
            for(const day of days)row.insertCell().textContent=day[i];
        }
        this.order.replaceChildren();
        for(const b of group.cards){
            const li=el('li','',this.order,b.code);
            if(b===card)li.setAttribute('aria-current','location');
        }
    }
}
