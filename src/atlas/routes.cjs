// Titles/poses always come from views.json. These IDs only define the route through them.
// Every route automatically drops missing viewpoints, including in the smaller offline edition.
const chapters=[
  ['gate','入校','北门与中轴','从丰北路进校，穿过迎宾广场，沿树荫走到连桥。','gate_drone gate_wide car wall name gate scoot arrival motto spring houde_plaza bike axis bridge'],
  ['teaching','教学','教学楼与课堂','从求真楼入口走进教室，看讲台、课桌和窗外的庭院。','purpose teach_ground teach_terrace teach_corridor classcard vinyl lesson_light class_front class_review lesson_book class_desk class_notes lesson chalk class_teacher class_podium class_window sash teach_steps teach_open teach_bridge teach_loggia teach_court class_south affairs recording director'],
  ['science','科技','厚德楼与科技馆','穿过厚德楼门厅，走进航天展厅和创客教室。','houde growth sandplay relax meeting seminar prep faculty admin commons tea lab_entry museum globe orbit vitrines gallery cradle gear magnet satellite maker workshop laboratory circuit chemistry biology scope computer'],
  ['arts','艺文','阅览室与艺术楼','从内院走进阅览室，再去画室、音乐教室和报告厅。','art_court reading stacks stackstair stackcafe atelier sancai music piano lecture_one lecture lectern'],
  ['sport','运动','球馆与操场','经过篮球场和体育馆，从二层窗厅到室外跑道。','basket love gym gym_door hoops arena assembly commencement gym_high pingpong track stand_match field_wide football field_match'],
  ['life','生活','餐厅与公寓','从学生餐厅外廊到公寓楼前，最后参观六人间样板。','dining food dine upstairs yaxian staff_room dorm dorm_room dorm_wash'],
  ['sky','鸟瞰','高处看校园','从南侧回望教学楼与连桥，再看整个丰李校区。','returning teach_match teach_oblique aerial_axis roofs overall']
];
const tours=[
  ['essentials','精选','第一次来二高','校门、课堂、展厅和操场。','gate_drone arrival axis class_front teach_court museum atelier lecture hoops track dine overall'],
  ['schoolday','一日','校园一日','从骑车进校到晚间回宿舍。','arrival bike teach_ground teach_steps class_front class_notes dining food reading stacks stackstair stackcafe laboratory basket track dorm dorm_room'],
  ['architecture','建筑','从连桥看建筑','看转角、长窗、连桥与庭院。','gate_drone wall axis bridge teach_terrace teach_bridge teach_court lab_entry art_court gym_high dining yaxian returning overall']
];
module.exports=function organize(views){
  const source=new Map(views.map(v=>[v.id,v])), ordered=[],groups=[];
  function addChapter([id,short,title,description,sequence]){
    const items=[];
    for(const key of sequence.split(' ')){
      const v=source.get(key);
      if(!v)continue;
      items.push(ordered.length);
      ordered.push({...v,chapter:title});
      source.delete(key);
    }
    if(!items.length)return;
    groups.push({id,short,title,description,items,type:'chapter'});
  }
  for(const row of chapters)addChapter(row);
  // Future cameras stay reachable without having to change the packer first.
  if(source.size){
    const items=[];
    for(const v of source.values()){items.push(ordered.length);ordered.push({...v,chapter:'其他机位'})}
    groups.push({id:'more',short:'其他',title:'其他机位',items,type:'chapter'});
  }
  const indices=new Map(ordered.map((v,i)=>[v.id,i]));
  const all={id:'all',short:'全校',title:'全校漫游',type:'all',items:ordered.map((_,i)=>i)};
  const featured=tours.map(([id,short,title,description,sequence])=>({
    id,short,title,description,type:'tour',
    items:sequence.split(' ').filter(k=>indices.has(k)).map(k=>indices.get(k))
  })).filter(r=>r.items.length>=3&&r.items.length<ordered.length);
  return {views:ordered,routes:[all,...featured,...groups]};
};
