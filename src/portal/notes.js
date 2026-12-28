'use strict';
const $=x=>document.getElementById(x), all=C.views, byId=Object.fromEntries(all.map(v=>[v.id,v])),sources=C.sources;
const bank=Object.fromEntries(sources.map((r,i)=>[r.key,{...r,n:i+1}]));
const el=(name,text,c)=>{const d=document.createElement(name);if(c)d.className=c;if(text)d.textContent=text;return d};
const route=(id,k='day')=>'打开校园.html#view/'+id+'/'+k;
const link=(title,url,alien=false,c='')=>{let a=el('a',title,c);a.href=url;if(alien){a.target='_blank';a.rel='noopener noreferrer'}return a};
const linkRef=(s,short)=>link(short||s.title,s.url,true);
for(const v of all){
 let op=el('option',String(v.n).padStart(2,'0')+'　'+v.title);op.value=v.id;$('pick').append(op);
}
function onPick(id,scroll=false){
 let v=byId[id]||all[0];
 if(shownFit&&C.projections[v.id])displayFit(v.id);
 $('pick').value=v.id;$('pName').textContent=v.title;$('pText').textContent=v.note;
 const links=sources.filter(s=>s.ids.includes(v.id));let box=$('pLinks');box.replaceChildren();
 box.append(link('去这里漫游','自由漫游.html?go='+v.id));
 if(Object.keys(v.file).length)box.append(link('看渲染图',route(v.id,Object.keys(v.file)[0])));
 if(C.spheres[v.id]?.length)box.append(link('转到全景','全景校园/全景校园.html#'+v.id+'/'+C.spheres[v.id][0]));
 for(let s of links.length?links:[bank.p0])box.append(linkRef(s));
 if(!links.length)$('pText').textContent+=' 该机位的具体摆设由建模补足，平面图可查所在区域。';
 if(scroll)$('find').scrollIntoView({behavior:'instant'});
}
function hashRead(){let id=location.hash.slice(1);if(byId[id])onPick(id,true);else if(!$('pText').textContent)onPick('gate_drone')}
$('pick').onchange=()=>{const id=$('pick').value;onPick(id);history.replaceState(null,'','#'+id)};
window.addEventListener('hashchange',hashRead);
const comparisons=[
 ['wall','01　校名墙和挑檐','认一认校门的字','把校名近照的透视拉正，再沿九个字的笔画勾出轮廓。照片里还能看到斜撑、圆形檐灯、花带和石球。','早期高位照片里的场地还在施工，模型补上了使用期的草坪与花带。字的厚度、金属表面和地灯亮度按画面估计。',[['m0','校园图集'],['m1','2024 年招生稿']]],
 ['aerial_axis','02　架空层与双层连桥','从中轴看三组桥','近处和远处各有两层桥面，左边通向三栋教学楼，右边通向资源中心。两侧树列沿着中轴往南延伸。','桥柱、栏杆和层高按画面比例估算。低处喷泉做成三行三列，喷头数量和喷水高度参考高位照片。',[['m4','开学航拍'],['p0','平面示意图']]],
 ['class_front','03　求真楼','看向讲台','从后排看过去，中央大屏两边是黑板，顶部有时钟和成排吊灯。课桌的浅色木纹和圆角参考了教学活动的近照。','桌上课本、复习笔记、板书和课件按课堂场景创作。第三备课室的拼桌和网背椅另有教研照片可查。',[['m4','教室实拍'],['e2','课桌近照'],['e0','教研活动']]],
 ['museum','04　陈冬科技馆','顺着立柱看展厅','蓝白色柱子、六角灯和悬吊模型是中庭的主要参照物。地球仪按地轴倾角转动，桌上小卫星按体验活动照片绘制。','力学实验区加入可操作的牛顿摆。展品之间的距离、展台背面和展板内容按场地补足。',[['i0','科技馆活动'],['i2','中庭另一个视角']]],
 ['computer','05　资源中心','计算机教室里的四排座位','后排照片能对上窗帘、裸露的梁板、灯条、前墙和对坐的电脑桌。设备清单列出一体机与有线键鼠。','按七校 28 间教室共 1,568 个学生位的平均数，模型布置了 56 台学生机。实际教室的座位数与楼层仍待核实。',[['pc','活动实拍'],['p21','智慧校园设备清单']]],
 ['reading','06　图书与阅览','从书架看到窗边','读书会照片可以对照银色圆柱、错层书架、藤编椅、木格屏风和活动标牌。','书架背面、藏书和房间位置按室内空间补足。阅览家具与实验台另参考丰李学校的采购技术清单。',[['i8','读书会画面'],['i26','阅览家具清单'],['p1','建筑方案']]],
 ['arena','07　体育馆','场地为什么是蓝色','竣工验收照片里能看到橙色地面。2025 届毕业典礼照片显示蓝色场地、黄白标线、红幕大屏和木护墙。模型以这组较晚的实景为准。','场地按篮球规则布置，篮圈上沿约 3.05 米。窗帘和侧篮架的位置按活动照片估算。',[['i15','毕业典礼'],['i16','竣工照片'],['p18','球场规格']]],
 ['field_match','08　操场','从餐厅望向球场','近处角球区、远处中圈和蓝色分道线是对准机位的三个参照。不同照片中面层有灰蓝与深蓝之分。模型取蓝色，保留白色分道线。','八条跑道按田径场规则布线，模拟计时使用虚拟跑道的长度。远处塔吊和土坡保留了拍照时的轮廓。',[['m0','校内照片'],['p15','田径场手册']]],
 ['dine','09　学生餐厅','档口与成排长桌','白色圆柱、条形灯、吊扇、蓝白档口、桌面和黄橙色连排座椅均能在餐厅报道照片里找到。','公开照片只覆盖一部分餐区。后厨、楼上陈设、窗口数量及屏幕菜名按用餐场景补全。',[['i14','餐厅实拍']]],
 ['dorm_wash','10　学生公寓','一间六人寝室','实拍里可以对照双台盆、镜面、毛巾钩、粉色帘子与盆架。报到须知给出单张床铺的尺寸为 1.90 × 0.90 米，并列出床下鞋柜和个人铁皮柜。','按六人间布置三组上下铺。样板间设在首层，床柜和盥洗区的位置按空间推估。',[['m3','新生须知'],['m4','盥洗区照片'],['m1','住宿说明'],['p26','宿舍采购文件']]],
 ['circuit','11　物理实验室','桌上的串联电路','三类实验室的数量和上方管线参考设备采购文件。桌上这套电源、刀闸和指针表为漫游中的课堂演示。','演示用 6 伏电源和两只各 10 欧姆的灯泡串联，按额定电阻计算电流。指针的回摆和灯丝的亮起速度由程序模拟。',[['i27','实验室采购清单']]],
 ['scope','12　生物实验室','从印刷字到织物纤维','镜筒、三档物镜、压片夹和光源参考通用教学显微镜。目镜按十倍设置，搭配 4 倍、10 倍和 40 倍物镜。','目镜里的倒像、离焦、滑动玻片时的反向移动由程序模拟。两张玻片为原创演示，实际机型和标本待核实。',[['i27','生物实验室清单'],['i28','参考仪器']]],
 ['director','13　录播教室','隔窗看讲台和全班','采购清单中有三套录播设备、六台观摩屏和三台预览屏。模型配了三间录播教室，教师和学生两个机位分别对准讲台和座位。','教室所在楼层、观摩隔窗、声学处理和座位排布按空间推测。漫游中的屏幕实时显示三维教室，静帧配同一间教室的离线画面。',[['p21','第 125–126 页 · 录播设备']]],
 ['seminar','14　厚德楼','小会议室的长桌','家具表列了三张长五米的会议桌和五十四把椅子，设备清单列了三台 86 英寸会议平板。','按每间十八把椅子分配。会议室的位置、屏幕内容和桌面物品为推测与创作。',[['i25','会议室家具'],['p21','会议平板']]],
 ['gear','15　陈冬科技馆','透明罩里的钢球和齿轮','活动照片里能看见相邻的两部展具。模型保留橘红色外圈、内侧的白色齿圈、偏心笔和金属碗。','齿数和转速按演示效果设定。磁盘带动钢球的过程用简化的磁吸与滚动阻力计算。',[['i0','展台照片']]],
 ['satellite','16　卫星课堂','光照到桌上的太阳能板','校内科技活动画面和展品介绍提供小卫星、电池板、底座和标牌的参考。','手电和蓝色叶片是新设计的课堂演示，照在各片电池上的光量会影响模拟电机的转速。',[['i0','活动与展具']]],
 ['classcard','17　求真楼','在教室门外看班牌','校区设备清单列有数字班牌。模型为三栋教学楼的 66 个示范教室配了班牌和一周课表。','课表与授课内容为示例。走廊里的职业树和梦想地图依据公开报道设计。',[['p21','数字班牌清单'],['e3','生涯教育报道']]],
 ['affairs','18　臻美楼','教务处的咨询桌','招生咨询说明提到了简章、笔记本和签字笔。桌柜和扶手椅参照办公家具采购图。','具体房间位置和办公桌方向按楼内空间估计，桌上印刷品为模拟样张。',[['e5','招生咨询'],['e9','办公家具']]],
 ['staff_room','19　教工公寓','床头柜与双床','四校的教工公寓家具清单中列有两种宽度的床。房间采用配图中的并排摆法，分别配衣柜和床头柜。','寝具颜色和房间尺寸按空间估计。共建了三间样板间。',[['p29','教工公寓家具'],['p27','验收公告']]],
 ['commons','20　厚德楼','矮书柜和阅览桌','开放阅览区清单列出了八张阅读桌、三十二把黑白座椅、六个双面矮书架和八组高书柜。','隔壁办公室和教研室也参照采购尺寸。楼层、摆放位置和藏书按模型空间安排。',[['p28','阅览家具'],['p30','办公家具']]],
 ['vinyl','21　向善楼','从门口看新旧地面','2024 年采购结果提及三栋楼，2025 年走廊地面维修公告再次列出两栋楼的四五层。模型按公告中的卷材宽度与收边做法补上三栋楼的三至五层内廊。','楼号与楼名的对应、实际完工时间和地面颜色按资料推定。',[['earlyfloor0','地板采购'],['vinyl0','地面维修']]],
 ['tea','22　教师发展中心','木台阶旁的水吧','2025 年采购公告列出首层木地板、电视背景墙、水吧台和挂柜。模型把阅读、取水和看屏幕安排到同一个休息区。','具体楼层位置、家具颜色和完工状态仍待实景核对。',[['fac0','教师发展中心采购']]],
 ['piano','23　艺术楼','一座推测的琴台','2023 年 8 月校园文化工程列出艺术中心大厅的背景墙和钢琴地台。公告里另有校门前的校训立体字，在新校区照片中可见。','公告写的是涧西区，时间又接近搬迁。模型借用这条设计线索，在音乐教室搭了一座琴台。三角钢琴的式样、摆位和声学装饰为设计推测。',[['art0','文化工程公告'],['art1','校舍交接报道'],['m1','校训照片']]],
 ['stand_match','24　主看台','从直跑道看旗台和挑檐','活动照片里的电子屏、柱子和旗杆底座能对上同一个视角。看台顶端有一排浅色挂板，下面露出深色横窗。','台阶的尺寸和材质按比例估计。这里呈现日常训练时的场地，照片中的临时庆典道具只用于参考。',[['stand','看台实拍']]],
 ['houde_plaza','25　厚德楼前','台座的金字与白石书','楼角、天桥与金色楼名确定了这处装置的位置。根据照片勾出金色字、红色折板和卷纹，按照石材缝线拼出弯曲的书页。','石书的刻字很小，模型根据采购项目的主题补写。台座背面、石凳比例和树距按单张照片估计。',[['hou0','楼前照片'],['art0','文化项目成交公告']]],
 ['sandplay','26　学生成长中心','沙箱里的桥与村庄','《中国教师报》的探访提到沙盘室和一楼心理自助读物。木质沙桌、分层玩具陈列柜参照河南另一所学校的器材清单制作。','木桥、房屋、河道、树木和人物属于示例摆法。房间所在楼层和家具摆放为推测。',[['i31','《中国教师报》'],['i33','周口同类器材']]],
 ['relax','27　学生成长中心','两种姿态的放松椅','校访资料提到音乐放松室。模型用两张座椅展示收起与展开的差别，分别带有小屏、眼罩及控制器。','设备尺寸参照周口同类学校的采购清单。座椅数量、墙面配色和位置为推测。',[['i31','探访报道'],['i32','校访记录'],['i33','同类器材']]]
];
for(let [id,meta,title,note,extra,refs] of comparisons){
 let v=byId[id];if(!v)continue;
 const tint=Object.keys(v.file)[0],box=el('article','','comparison'),picture=link('',tint?route(id,tint):'自由漫游.html?go='+v.id),img=el('img');
 img.alt=v.title+'渲染图';img.loading='lazy';img.width=838;img.height=559;if(tint){img.src='校园图集/预览/'+id+'-'+tint+'.webp';picture.append(img)}else{picture.textContent='前往「'+v.title+'」看三维场景 ↗'}
 const col=el('div'),links=el('div','','references');
 for(const [k,label] of refs)if(bank[k])links.append(linkRef(bank[k],label));
 if(C.spheres[id]?.length)links.append(link('同位置全景','全景校园/全景校园.html#'+id+'/'+C.spheres[id][0]));
 links.append(link('自由漫游','自由漫游.html?go='+id));
 col.append(el('div',meta,'label'),el('h3',title),el('p',note),el('p',extra),links);box.append(picture,col);$('samples').append(box)
}
const sections=new Map();
for(const r of sources){if(!sections.has(r.section))sections.set(r.section,[]);sections.get(r.section).push(r)}
for(const [section,records] of sections){
 let d=el('details'),summary=el('summary'),label=el('span',section);
 label.append(el('small',String(records.length).padStart(2,'0')));summary.append(label);
 let ol=el('ol','','referencesList');
 for(const s of records){
    const a=el('li'),c=el('div'),content=el('div');c.append(link(s.title,s.url,true,'source'));
    content.append(el('p',s.used),el('p',s.limit));
    if(s.more?.length){let more=el('div','','more');for(const item of s.more)more.append(el('p',item.used+' '+item.limit));content.append(more)}
    a.append(el('span',String(bank[s.key].n).padStart(2,'0'),'refid'),c,content);ol.append(a)
 }
 d.append(summary,ol);$('list').append(d)
}
const available=Object.keys(C.projections);
const proj=$('projection'),ref=$('referencePhoto'),split=$('split'),refInfo=$('refInfo');
let shownFit='',localImage='',sampleSeq=0;
function clearReference(){
    ++sampleSeq;
    ref.hidden=$('splitLine').hidden=$('fitSlide').hidden=true;
    ref.removeAttribute('src');
    proj.classList.remove('hasPhoto');
    if(localImage)URL.revokeObjectURL(localImage);
    localImage='';$('localFile').value='';
    refInfo.textContent='可把对应的实拍图拖到画面上。照片仅在本机显示。';
}
function moveCut(v){
    split.value=String(Math.min(100,Math.max(0,v)));
    proj.style.setProperty('--cut',split.value+'%');
}
async function loadPhoto(file){
    if(!file)return;
    clearReference();
    const seq=sampleSeq,k=shownFit,a=C.projections[k];
    if(!/^image\/(jpeg|png|webp|avif)$/.test(file.type)){refInfo.textContent='请选择 JPG、PNG、WebP 或 AVIF 图片。';return}
    localImage=URL.createObjectURL(file);
    ref.src=localImage;
    try{await ref.decode()}catch{if(seq===sampleSeq){clearReference();refInfo.textContent='图片读取失败，请换一张照片。'}return}
    if(seq!==sampleSeq||k!==shownFit)return;
    ref.hidden=$('splitLine').hidden=$('fitSlide').hidden=false;
    proj.classList.add('hasPhoto');moveCut(50);
    refInfo.textContent=Math.abs((ref.naturalWidth/ref.naturalHeight)/(a.w/a.h)-1)>.008?'所选照片的宽高比与参考图不同，已等比例居中显示。':'左右拖动画面或滑杆，比较实拍和模型。';
}
$('loadPhoto').onclick=()=>$('localFile').click();
$('localFile').onchange=e=>loadPhoto(e.target.files[0]);
$('removePhoto').onclick=clearReference;
split.oninput=()=>moveCut(+split.value);
proj.ondragover=e=>{e.preventDefault();proj.classList.add('dropping')};
proj.ondragleave=()=>proj.classList.remove('dropping');
proj.ondrop=e=>{e.preventDefault();proj.classList.remove('dropping');loadPhoto(e.dataTransfer.files[0])};
function pointerCut(e){
    const b=proj.getBoundingClientRect();
    moveCut(100*(e.clientX-b.left)/b.width);
}
proj.onpointerdown=e=>{if(ref.hidden||e.button!==0)return;proj.setPointerCapture(e.pointerId);pointerCut(e)};
proj.onpointermove=e=>{if(!ref.hidden&&proj.hasPointerCapture(e.pointerId))pointerCut(e)};
proj.ondragstart=e=>e.preventDefault();
function displayFit(k){
    if(shownFit===k)return;
    shownFit=k;
    clearReference();
    const a=C.projections[k];
    const img=$('fitImg');
    img.alt=a.name+'实景机位渲染图';
    img.style.aspectRatio=a.w+' / '+a.h;
    img.src=a.image;
    $('fitLarge').href=a.full;
    $('fitLarge').textContent='看渲染原图　'+a.size.join(' × ')+' ↗';
    let e=$('dots');
    e.setAttribute('viewBox','0 0 '+a.w+' '+a.h);
    const r=a.w/254;
    e.innerHTML=a.marks.map(([x,y,u,v])=>'<g><title>画面距离 '+Math.hypot(x-u,y-v).toFixed(1)+' 像素</title><path d="M'+x+' '+y+'L'+u+' '+v+'" stroke="#351e0e" stroke-width="'+r*.72+'"/><circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="#f74c2b" stroke="white" stroke-width="'+r*.23+'"/><circle cx="'+u+'" cy="'+v+'" r="'+r*.7+'" fill="#048ccf" stroke="white" stroke-width="'+r*.2+'"/></g>').join('');
    $('stat').textContent='在 '+a.w+' × '+a.h+' 的参考图中，选择'+a.detail+'共 '+a.marks.length+' 处。实拍点与模型投影点之间的距离中位数为 '+a.med+' 像素，最远 '+a.worst+' 像素。';
    $('paper').href=a.url;
    for(const button of $('fitTabs').children)button.setAttribute('aria-pressed',String(button.dataset.k===k))
}
for(const k of available){let b=el('button',C.projections[k].name);b.dataset.k=k;b.onclick=()=>displayFit(k);$('fitTabs').append(b)}
if(available.length)displayFit(available.includes(location.hash.slice(1))?location.hash.slice(1):available[0]);else $('align').hidden=true;
$('markers').onclick=()=>{
    const on=$('markers').getAttribute('aria-pressed')!=='true';$('dots').style.visibility=on?'visible':'hidden';$('markers').setAttribute('aria-pressed',String(on));$('markers').textContent=on?'隐藏标记':'显示标记'
};
hashRead();
