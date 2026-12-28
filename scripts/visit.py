from pathlib import Path
import re
here=Path(__file__).resolve().parent
places=dict(line.split(' ',1) for line in (here/'places.txt').read_text().splitlines())
def edit(dest):
    for name in ('index.html','打开校园.html','全景校园/全景校园.html','自由漫游.html'):
        p=dest/name
        s=p.read_text()
        s,n=re.subn(r'("id":\s*"([\w]+)"[^{}]{0,600}?"note":\s*)"[^"]*"',lambda m:m[1]+'"'+places[m[2]]+'"',s)
        assert n==111
        s=s.replace('南侧实景视角','南侧').replace('六人间样板','六人间').replace('宿舍样板间','宿舍')
        if name in ('index.html','打开校园.html'):
            s=re.sub(r'<a href="建模依据.html">建模依据</a>(<a href="#resources">下载</a>)?', '<a href="全景校园/全景校园.html">全景</a>',s)
            s=re.sub(r'下载 4K 原片后，.*?<!--WATEREND-->', '', s)
            s=re.sub(r'<footer id="resources">.*?</footer>', '''<footer id="resources"><div class="folio"><div class="foot"><span>洛阳市第二高级中学　·　丰李校区</span><a href="https://github.com/YichengDraw/luoyang-no2-campus">GitHub ↗</a><a href="#top">回到顶部 ↑</a></div></div></footer>''',s,flags=re.S)
            s=re.sub(r'<a id="vSource".*?</a>|\$\(\x27vSource\x27\).href=[^;]*;', '',s)
            s=re.sub(r'<p><strong>本地打开.*?</p>', '',s)
            s=re.sub('复制当前视角的本机地址。.*?</p>','复制链接，分享眼前的校园。</p>',s)
            s=re.sub('线条长度为便于观察.*?</p>','</p>',s)
            s=s.replace('04:00　 /　 720p　 /　 24 fps','04:00').replace('720p 三维短片','校园短片').replace('画面为预览，进场后按所选风力模拟。','选好风向，去池边看看水花。').replace('两侧用同一台相机，按 2026 年洛阳的太阳位置模拟。','').replace('方位和建筑尺寸有估算。','').replace('室内暂未模拟通风。','').replace('，成绩取场景中的模拟时间','').replace('保存模拟观察图','保存观察图').replace('最长边可选 3840 像素。','').replace('111 个取景位置，241 张 1600 像素宽 渲染图。点开照片放大细节，有多种天色的地方可以切换对照。','点开画面，看看同一个角落在晴昼、斜阳、暮蓝和雨后的样子。').replace('浏览 444 幅 2.5K 全景','进入全景校园').replace('请把校园图集和本页一起保留。','请稍后重试。')
        elif name.startswith('全景'):
            s=re.sub('<h3>重建依据</h3>.*?</p>', '<h3>沿途看点</h3>',s,flags=re.S)
            s=re.sub('Blender Cycles .*?拖动可从固定机位环视','拖动画面环视',s)
            s=re.sub(r'\+\(It\?"当前浏览器采用软件绘制.*?:""\)','',s)
            s=s.replace('360° 三维重建','360° 全景').replace('机位与重建说明','沿途看点').replace('重建说明 · 操作指南','沿途看点 · 操作指南').replace('本机地址','链接').replace('离线全景','全景')
        else:
            s=re.sub('据公开影像与校园图重建.*?为估计','厚德求真　向善臻美',s)
            s=re.sub('<p class="foot">以公开平面图.*?</p>','',s)
            s=s.replace('完整场景约 83 MB　','').replace('先看轻量全景','先看全景')
        if name.startswith('全景'):
            s=re.sub(r'function xl\(i\)\{return\(\(\{arrival:.*?\}function cg', 'function xl(i){return i.note||""}function cg',s)
            s=re.sub(r'bi.split\?"请把网页.*?另一个机位。"', '"请重试，或从目录选择另一个地点。"',s)
            s=s.replace('bi.split?"全景数据 / "+t+".js":""','""').replace('可在本机浏览器收藏当前视角','收藏或分享当前视角')
        if name.startswith('自由'):
            s=s.replace('室内通风未建模','室内').replace('北京时间 · 日照估算','北京时间').replace('读取校园模型','正在走进校园').replace('房号取自公开考场图。班牌样式和课程安排为场景示例。','下课后，别忘了看看下一节课。').replace('一周示例课表','一周课表').replace('本周示例课表','本周课表').replace('三维复原图','全景').replace('模拟视野','视野').replace('模拟目镜图像','目镜图像').replace('模拟观察','显微观察')
        s=s.replace('示例课表','课表')
        p.write_text(s)
if __name__=='__main__':edit(here.parent/'docs')
