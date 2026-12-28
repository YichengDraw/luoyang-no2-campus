"""Build the vector campus plan with 'python3 src/bake/map_svg.py'.
SVG coordinates are translated so 1 unit = 1 metre.
"""
from pathlib import Path
import math,json,html,random,ast
ROOT=Path(__file__).resolve().parents[1]
SITE=json.loads((ROOT/'model/site.json').read_text())
DEST=ROOT/'client/map.svg'
r=random.Random(184262)
out=[]
add=out.append
def n(v):return ('%.3f'%v).rstrip('0').rstrip('.')
def cls(c):return f' class="m-{c}"' if c else ''
def poly(p,c,attr=''):
    add('<polygon points="'+' '.join(n(x)+','+n(y) for x,y in p)+'"'+cls(c)+attr+'/>')
def path(d,c,attr=''):add('<path d="'+d+'"'+cls(c)+attr+'/>')
def rect(x,y,w,h,c,radius=0,attr=''):
    add(f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"'+
        (f' rx="{n(radius)}"' if radius else '')+cls(c)+attr+'/>')
def line(ax,ay,bx,by,c,attr=''):
    path(f'M{n(ax)} {n(ay)}L{n(bx)} {n(by)}',c,attr)
def ellipse(x,y,w,h,c):
    add(f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(w)}" ry="{n(h)}"'+cls(c)+'/>')
def group(id):add(f'<g id="map-{id}">')
def end():add('</g>')
def use(name,x,y,scale=1,rot=0):
    trans=f'translate({n(x)} {n(y)})'+(f' rotate({n(rot)})' if rot else '')+(f' scale({n(scale)})' if scale!=1 else '')
    add(f'<use xlink:href="#m-{name}" transform="{trans}"/>')
def text(s,x,y,size=5.8,c='name',angle=0):
    trans=f'translate({n(x)} {n(y)}) scale(1 -1)'+(f' rotate({n(angle)})' if angle else '')
    add(f'<text transform="{trans}" y=".333em" font-size="{n(size)}" class="m-{c}">{html.escape(s)}</text>')
def vertical(s,x,y,size=5.6,c='name'):
    for k,ch in enumerate(s):text(ch,x,y+((len(s)-1)/2-k)*size*1.09,size,c)
def road(points,w,lanes):
    d='M'+'L'.join(n(x)+' '+n(y) for x,y in points)
    for c,u in [('kerb',w+.54),('road',w),('divider',.67)]:
        path(d,c,f' stroke-width="{n(u)}"')
    for i in range(1,lanes):
        if 2*i==lanes:continue
        offset=w*(i/lanes-.5)
        for a,b in zip(points,points[1:]):
            dx=(a[1]-b[1])*offset/math.dist(a,b)
            dy=(b[0]-a[0])*offset/math.dist(a,b)
            line(a[0]+dx,a[1]+dy,b[0]+dx,b[1]+dy,'lane',' stroke-width=".18"')
def walk(points,w):
    d='M'+'L'.join(n(x)+' '+n(y) for x,y in points)
    path(d,'walkedge',f' stroke-width="{n(w+.65)}"')
    path(d,'walk',f' stroke-width="{n(w)}"')
def tree(x,y,k=1):
    use('tree'+str(r.randrange(3)),x,y,k)
def lawn(x,y,a,b,num=0):
    rect(x,y,a-x,b-y,'grass',.58)
    for i in range(num):
        w=r.uniform(.69,1.42)
        tree(r.uniform(x+1.55,a-1.55),r.uniform(y+1.56,b-1.56),w)
def roof(x0,y0,x1,y1,kind='mass',r=.49):
    x=x0;y=y0;w=x1-x0;h=y1-y0
    rect(x+.56,y-.95,w+.57,h+.71,'shadow',r+.10)
    rect(x,y,w,h,kind,r)
    if w>6.8 and h>6.8:
        rect(x+.89,y+.89,w-1.78,h-1.78,'parapet',r*.7)
def location(s,x,y,size=5.7):
    w=size*(len(s)+.8)
    rect(x-w*.5,y-size*.755,w,size*1.51,'capsule',size*.29)
    text(s,x,y,size,'place')
def gate(s,x,y):
    w=14.5
    rect(x-w*.5,y-4.39,w,8.78,'gate',1.5)
    text(s,x,y,5.43,'gate-name')
add('''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 360 428" role="img" aria-labelledby="map-title map-desc" xml:lang="zh-CN">
<title id="map-title">洛阳市第二高级中学新校区导览</title>
<desc id="map-desc">从下方丰北路北门沿中轴进入，左侧为三栋教学楼和学生公寓，右侧为资源中心、体育馆、餐厅和运动场。图中楼栋和道路按公开资料估算。北门坐标 142,390。每单位一米。校园轮廓及道路据 OpenStreetMap 贡献者数据绘制，ODbL 1.0，https://www.openstreetmap.org/copyright 。</desc>
<defs>
<style>
text{font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans CJK SC","Source Han Sans SC",sans-serif;text-anchor:middle;font-weight:650;letter-spacing:.015em}
path,polygon,rect{stroke-linejoin:round;stroke-linecap:round}
.m-out{fill:#f3efe4}
.m-boundary{stroke:#82998a;stroke-width:.81;fill:#f9f5eb}
.m-verge{stroke:#cddaca;stroke-width:3.6;fill:none}
.m-kerb{fill:none;stroke:#d0d0c4}
.m-road{fill:none;stroke:#e5e3da}
.m-divider{fill:none;stroke:#f9f4e6}
.m-lane{fill:none;stroke:#fffefa;stroke-dasharray:5,4}
.m-walkedge{fill:none;stroke:#e9e5da}
.m-walk{fill:none;stroke:#fffdf6}
.m-path{fill:none;stroke:#ded9ce;stroke-width:.32}
.m-court{fill:#ece8db;stroke:#ded8cb;stroke-width:.23}
.m-grass{fill:#d7e5d2;stroke:#bacdbd;stroke-width:.22}
.m-meadow{fill:#dfe9d8}
.m-leaf0{fill:#a4c9af}
.m-leaf1{fill:#bad4b8}
.m-leaf2{fill:#90b69e}
.m-shadow{fill:#6e6559;opacity:.145}
.m-mass{fill:#e7ceab;stroke:#ba9979;stroke-width:.5}
.m-low{fill:#eadcc4;stroke:#c7af91;stroke-width:.45}
.m-bridge{fill:#e4d6be;stroke:#c7ab8c;stroke-width:.43}
.m-stone{fill:#d6aa87;stroke:#b88762;stroke-width:.42}
.m-parapet{fill:none;stroke:#f4e6cc;stroke-width:.45}
.m-roofline{fill:none;stroke:#c6ac8d;stroke-width:.29}
.m-step{fill:none;stroke:#beae94;stroke-width:.38}
.m-pool{fill:#aed7d3;stroke:#79aea9;stroke-width:.34}
.m-run{fill:#6dacae;stroke:#548f93;stroke-width:.32}
.m-runline{fill:none;stroke:#ddefea;stroke-width:.195}
.m-apron{fill:#accec0}
.m-green{fill:#8db997}
.m-stripe{fill:#9cc5a3}
.m-paint{stroke:#eff7e7;stroke-width:.49;fill:none}
.m-corner{stroke:#f1f6e8;stroke-width:.31;fill:none}
.m-hard{fill:#82b5b3;stroke:#649995;stroke-width:.38}
.m-key{fill:#d6c18c}
.m-name{fill:#3b443c;stroke:#e7ceab;stroke-width:.82;paint-order:stroke}
.m-secondary{fill:#48524b;stroke:#f7f2e6;stroke-width:.63;paint-order:stroke;font-weight:530}
.m-street{fill:#747b72;font-weight:540;letter-spacing:.29em;stroke:#f3efe4;stroke-width:.65;paint-order:stroke}
.m-capsule{fill:#f6f4e9;opacity:.93}
.m-place{fill:#255e58}
.m-gate{fill:#b06748;stroke:#fcf7ea;stroke-width:.65}
.m-gate-name{fill:#fffdf6}
.m-compass{fill:#2e615a}
.m-stem{fill:none;stroke:#2e615a;stroke-width:.69}
.m-credit{fill:#57645d;stroke:#f3efe4;stroke-width:.51;paint-order:stroke;font-size:2.87px;font-weight:450;letter-spacing:.012em}
</style>
<clipPath id="m-bounds"><rect x="-142" y="-38" width="360" height="428"/></clipPath>
<pattern id="m-grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="#ddd8c8" stroke-width=".25" opacity=".66"/></pattern>
<g id="m-tree0"><circle cx=".18" cy="-.26" r="1.55" fill="#7e9f84" opacity=".23"/><circle r="1.53" class="m-leaf0"/><circle cx="-.49" cy=".43" r=".85" class="m-leaf1"/></g>
<g id="m-tree1"><circle cx=".12" cy="-.15" r="1.41" class="m-leaf2"/><circle cx="-.12" cy=".23" r="1.38" class="m-leaf0"/></g>
<g id="m-tree2"><circle r="1.47" class="m-leaf1"/><circle cx=".4" cy="-.22" r="1.02" class="m-leaf0"/></g>
<g id="m-basket">
  <rect x="-7.5" y="-14" width="15" height="28" rx=".2" class="m-key"/>
  <path d="M-6.6 -14v3A6.75 6.75 0 0 0 6.6 -11v-3ZM-6.6 14v-3A6.75 6.75 0 0 1 6.6 11v3Z" class="m-hard"/>
  <path d="M-7.5 -14h15v28h-15ZM-7.5 0h15M-2.45 -14v5.8h4.9V-14M-2.45 14v-5.8h4.9V14" class="m-corner"/>
  <circle r="1.8" class="m-corner"/>
</g>
<g id="m-volley">
  <rect x="-4.5" y="-9" width="9" height="18" class="m-key"/>
  <path d="M-4.5 -9h9V9h-9ZM-4.5 -3h9M-4.5 3h9M-5.3 0h10.6" class="m-corner"/>
</g>
</defs>
<rect width="360" height="428" class="m-out"/>
<rect width="360" height="428" fill="url(#m-grid)"/>
<g transform="translate(142 390) scale(1 -1)" clip-path="url(#m-bounds)">''')
group('roads')
# Read the same carriageway widths and centre lines as the 3D scene.
context=ast.parse((ROOT/'model/context.py').read_text())
primary=next(ast.literal_eval(a.value) for a in context.body if isinstance(a,ast.Assign)
             and isinstance(a.targets[0],ast.Name) and a.targets[0].id=='PRIMARY')
for (points,w),lanes in zip(primary,(6,8,4,6)):
    road(points,w,lanes)
for i in range(39):
    x=-115+i*7.85
    if not -31<x<21:tree(x,-7.31-max(0,x-10.0)*.073,r.uniform(.85,1.19))
for i in range(37):
    y=7+i*9.6
    if not 154<y<194:tree(-131.6,y,r.uniform(.92,1.29))
    if y<281:tree(168.26+y*.122,y,r.uniform(.87,1.25))
end()
group('grounds')
poly(SITE['boundary'],'verge')
poly(SITE['boundary'],'boundary')
for x,y,a,b in [(-122,3.1,-31.8,10.2),(-119,-10.6,-25,.25),(19.44,-10.9,117.,-3.71)]:
    lawn(x,y,a,b,round((a-x)*.205))
for dx in (-5.85,5.85):
    for p,q in [(21.4,49.85),(54.,76.),(86.,107.),(111.,125.1),(135.,154.)]:
        lawn(dx-1.45,p,dx+1.45,q)
        for y in range(round(p+2.7),round(q),7):tree(dx,y,.676)
for x0,y0,x1,y1 in SITE['landscaping_recommendations']:
    if x0 in (74,84,139):continue
    lawn(x0,y0,x1,y1,round(.015*(x1-x0)*(y1-y0)))
for p in [(-105.,168.,-73.7,179.31),(-61.,168.,-28.4,179.32),(-17.,168.,-1.3,179.31),(3.91,168.,17.31,179.3),(37.42,169.42,66.73,180.77),(-25.,315.,-14.4,345.),(1.413,315.0,12.84,345.),(111.9,345.34,124.21,355.62),(19.,180.9,31.5,185.55),(79.,20.,96.,62.),(101.,20.,118.,62.)]:
    lawn(*p,round((p[2]-p[0])*(p[3]-p[1])*.020))
for yy in (56.5,105.5):
    for x0,x1 in [(-94.32,-67.54),(-61.56,-43.46)]:
        for ya,yb in [(yy-11.83,yy-2.41),(yy+2.41,yy+11.83)]:
            lawn(x0,ya,x1,yb,4)
for xs,ys in [((-109,-101),range(223,257,8)),((-64,-68),range(223,257,8))]:
    for x in xs:
        for y in ys:tree(x+r.uniform(-1.38,.79),y+r.uniform(-1.27,1.22),r.uniform(.91,1.46))
for x in range(-101,-40,9):
    tree(x,291.91,1.16);tree(x,297.14,1.34)
for y in range(277,341,9):tree(81,y,1.16)
for y in range(16,270,8):tree(160+.141*(y-13),y,1.01)
for x in range(-97,81,8):tree(x,357+.077*x,1.09)
for x in range(-100,66,8):
    if not -4<x<5:tree(x,188.11,1.02)
for x in [28,36,44,52,60,68]:
    for y in (10.63,15):tree(x,y,.989)
for y in range(23,342,10):
    if not 154<y<192:tree(-121.03,y,1.09)
end()
group('paths')
walk([(-117,13.3),(-117,342),(-111,348.7),(75,348.7)],4.72)
walk([(-33.8,161.3),(-33.8,348.7)],4.72)
# Follow open space around the hall, grandstand and canteen steps.
walk([(18.2,145),(18.2,171.1),(16.5,194),(16.5,226),(18.2,234.7),(18.2,348.7)],4.19)
walk([(74.85,13.3),(74.85,178),(79.8,187),(79.8,259),(78.9,268),(78.9,344),(75,348.7)],3.2)
for y in (165.9,186.45):
    walk([(-117,y),(79.8,y)],6.6)
walk([(-117,257.9),(-61.5,257.9)],4.61)
walk([(-33.8,246),(17.5,246),(17.5,257.9),(79.8,257.9)],4.18)
walk([(-114.,5.35),(140,5.35)],5.4)
walk([(-136,178.3),(-111.5,178.3),(-111.5,166.0)],8.4)
walk([(-2,372),(-2,313.6)],7)
walk([(-116.74,302.5),(-33.8,302.5)],4.4)
walk([(-117,289.4),(-33.8,288.68)],4.7)
walk([(-110,239.2),(-62.5,239.2)],2.74)
walk([(-86.5,220.1),(-86.5,260.1)],2.74)
walk([(86,68.95),(149,68.95)],3.07)
rect(-13.45,6.66,26.9,12.12,'court',.39)
for x in (-3.67,3.67):line(x,20.8,x,159.72,'path')
for j in range(7):line(-3.67,28+j*19,3.67,28+j*19,'path')
rect(-2.36,11.1,4.72,3.3,'pool',.34)
for x in (-1.4,0,1.4):ellipse(x,12.72,.38,.38,'paint')
rect(-5.62,8.27,11.24,1.85,'grass',.29)
for x in [-3.99,-2.51,-1.12,.24,1.63,2.94,4.32]:ellipse(x,9.15,.449,.449,'stone')
end()


group('athletics')
A=84.39/2;R=36.5
rect(126-R-10.99,200-A-R-10.99,2*R+21.98,2*A+2*R+21.98,'apron',R+10.99)
rect(79.74,140.9,9.76,128.5,'run',.12)
rect(79.74,111.545,92.52,176.91,'run',46.26)
for i in range(1,8):
    rad=36.5+1.22*i
    rect(126-rad,200-A-rad,2*rad,2*(A+rad),'runline',rad)
    line(126-rad,141.,126-rad,269.,'runline')
for y in (157.805,257.805,267.805):
    line(79.74,y,89.5,y,'corner')
rect(89.5,121.305,73,157.39,'apron',36.5)
poly([(91.67,146),(160.33,146),(160.9,150),(160.9,250),(160.33,254),(91.67,254),(91.1,250),(91.1,150)],'green')
for i in range(13):rect(91.1,150+i*8,69.8,4,'stripe')
rect(92,147.5,68,105,'paint')
line(92,200,160,200,'paint')
ellipse(126,200,9.15,9.15,'paint')
for s in (-1,1):
    y=200+s*52.5
    rect(105.84,min(y,y-s*16.5),40.32,16.5,'paint')
    rect(116.84,min(y,y-s*5.5),18.32,5.5,'paint')
    rect(122.34,min(y,y+s*2.04),7.32,2.04,'corner')
    sy=y-16.5*s;flag=1 if s<0 else 0
    path(f'M118.68 {n(sy)}a9.15 9.15 0 0 {flag} 14.64 0','corner')
    ellipse(126,y-11*s,.26,.26,'corner')
    for dy in (-22,3,27):rect(125.4+s*34.82,198.5+dy,1.14,3,'corner')
    rect(122.7+24.5*s,136.74,6.6,2.92,'key')
    ellipse(126+29.2*s,258.55,1.12,1.12,'corner')
line(102.5,138.2,149.5,138.2,'corner')
for x0,y0,x1,y1 in ((69.1,196,77,244),(175.4,163,179.2,236)):
    rect(x0,y0,x1-x0,y1-y0,'court')
    for k in range(1,8 if x0<100 else 4):line(x0+k,y0,x0+k,y1,'step')
for xx,yy,ww,hh in [(91.5,73,70,34),(125,15,33,52),(86,287,20,68)]:
    rect(xx,yy,ww,hh,'hard',.31)
for j in range(4):use('basket',100.25+j*17.5,90)
for y in (304,338):use('basket',96,y)
for x in (133.25,149.75):
    for y in (28,54):use('volley',x,y)
end()
group('architecture')
# Teaching blocks and lowered gallery roofs around the courtyards.
for x0,x1 in ((-111,-99),(-30,-15)):roof(x0,17,x1,161,'low')
for y in (53.395,102.395):
    roof(-41.236,y-10.780,-30,y+13.181,'low')
    rect(-37.88,y-4.065,4.20,8.13,'shadow',.07)
    rect(-37.53,y-3.72,3.51,7.44,'grass',.09)
roof(-103.6,13.34,-34.01,18.32,'low')
roof(-37.91,17,-30,21.55,'low')
roof(-99,139,-30,148,'low')
for i,y in enumerate((32,81,130)):
    roof(-15,y-2.4,15,y+2.4,'bridge',.14)
    for s in (-1,1):line(-14.6,y+1.76*s,14.6,y+1.76*s,'roofline')
    roof(-99.52,y-8.95,-29.47,y+8.51)
    for x in (-94.31,-67.5,-34.45):
        rect(x-1.52,y+4.81,3.04,2.1,'parapet')
    for x in (-105.03,-22.41):
        rect(x-3.72,y-4.64,7.44,9.28,'parapet')
        for j in range(8):line(x-2.61,y-3.34+j*.931,x+2.61,y-3.34+j*.931,'step')
# Resource centre and interior courts.
rect(31.2,85.1,37.79,44.98,'court',.49)
for y in (87.5,98.5,112.1,121.5):line(31,y,69,y,'path')
for x in (46,49,58.29):line(x,85,x,124,'path')
for x in (53,62):
    for y in (91,117):
        rect(x-2.91,y-2.56,5.82,5.12,'grass',.33)
        tree(x,y,1.15)
for x,y in ((40,92.75),(37.63,106.2)):
    rect(x-2.43,y-2.8,4.86,5.61,'grass',.33)
    tree(x,y,.84)
roof(15,20,69,35)
roof(25,35,69,72)
for k in range(4):
    rect(29.09+k*9.91,64.73,7.73,3.19,'parapet')
    line(29.95+k*9.91,66.37,36.11+k*9.91,66.37,'roofline')
roof(15,72,31,143)
roof(31,72,64.95,85)
roof(31,124,69,143)
roof(31,109.72,44.70,124,'low')
roof(65.06,85.1,68.95,123.94,'bridge')
# U-shaped dormitory, staff block, public rooms and large hall roofs.
roof(-113,196,-39,216)
roof(-113,262,-39,282)
roof(-59,216,-39,262)
roof(-100,308,-36,324)
for y in (196,262):
    for x in (-104,-61):rect(x,y+12.73,5.66,2.16,'parapet',.18)
for y in range(221,256,8):rect(-43.41,y,2.02,5.14,'parapet',.15)
roof(-14,223,10,241)
roof(-15,251,6,273)
roof(-15,273,6,304,'low')
rect(-10.1,282.42,11.22,8.45,'pool',.41)
for x in range(-9,1,2):line(x,282.42,x,290.87,'parapet')
roof(25,191,69,251)
for i in range(8):
    line(28.17,194.45+2.01*i,65.34,194.45+2.01*i,'parapet')
    line(28.17,232.91+2.01*i,65.34,232.91+2.01*i,'parapet')
rect(40.29,210.67,13.66,20.81,'parapet',.5)
roof(24,269,72,340)
for x in (27.2,62):
    for y in (275.81,329.34):rect(x,y,6.64,3.74,'parapet',.22)
for j in range(10):
    y=280.37+1.08*j
    line(24.46,y,27.39,y,'step')
# Public entrances.
roof(-22.59,-1.87,21.96,3.07,'bridge',.12)
rect(-27.8,-1.29,14.7,.67,'stone')
roof(11.3,-.974,18.61,3.53,'mass',.13)
rect(-124.75,170.52,1.96,15.46,'bridge',.11)
rect(-9.33,359.71,15.35,1.97,'bridge',.18,' transform="rotate(4.5 -2 360.52)"')
rect(-20.19,206.71,13.94,5.79,'grass',.51,' transform="rotate(21.54 -13.26 209.8)"')
ellipse(-13.26,209.8,4.24,1.11,'stone')
for x,y in ((-24.71,202.84),(-22.46,205.27),(-19.68,207.17),(-8.63,214.52)):tree(x,y,.944)
end()
group('labels')
for name,x,y in [('求真楼',-64.5,31.98),('向善楼',-64.5,80.98),('臻美楼',-64.5,129.98),
                 ('厚德楼',42,27.4),('致远楼',-78,206),('雅娴楼',-78,272),
                 ('教工公寓',-68,316),('体育馆',47,221),('学生餐厅',48,304.47)]:
    text(name,x,y,6.27)
text('陈冬科技馆',47,53.13,5.74)
vertical('艺术楼',23,107.52,5.81)
text('实验区',48.23,78.62,4.82)
text('阅览室',50.12,133.68,4.82)
text('资源中心',52.34,104.32,4.67,'secondary')
for name,x,y in [('二号',-2,232),('一号',-4.5,262)]:
    text(name,x,y+2.437,4.36);text('报告厅',x,y-2.773,4.617)
text('学生成长',-4.5,298.95,4.13)
text('中心',-4.5,294.16,4.44)
text('题字石',-13.28,202.647,4.06,'secondary')
location('足球场',126,200,6.16)
location('田径场',126,269.91,5.02)
location('篮球场',126.5,90,5.62)
location('排球场',141.5,41,4.89)
location('篮球场',96,321,4.42)
vertical('看台',73.314,220,4.17,'secondary')
gate('南门',-2,360.67)
gate('东门',-114.42,178.14)
gate('北门',0,-4.91)
text('丰北路',-1.2,-23.92,5.19,'street')
text('伊洛西路',-73.27,378.51,4.65,'street',-4.64)
vertical('龙山大道',-132.33,118,4.73,'street')
text('东坡路',202.09,164.1,4.77,'street',83.07)
end()
group('orientation')
add('<g transform="translate(177 345)">')
ellipse(0,0,12.72,12.72,'stem')
add('<g transform="rotate(151.7)">')
path('M0 10.32L-4.74 -6.99 0 -3.84 4.74 -6.99Z','compass')
path('M0 10.32V-3.84L4.74 -6.99Z',None,' fill="#87b0a0"')
end();end()
text('北',168.7,329.37,5.91,'place')
path('M-116 -32v2.3h50v-2.3M-91 -32v2.3','stem')
text('0',-116,-26.88,3.63,'secondary')
text('25',-91,-26.88,3.63,'secondary')
text('50 m',-66,-26.88,3.63,'secondary')
text('© OpenStreetMap contributors · ODbL',41,-33.62,2.86,'credit')
end()
end()
add('</svg>')
DEST.write_text('\n'.join(out)+'\n')
print('Wrote',DEST,DEST.stat().st_size)


