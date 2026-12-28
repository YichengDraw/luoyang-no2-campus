from pathlib import Path
import re,json
here=Path(__file__).resolve().parent
def style(dest):
    outlines=json.loads((here.parent/'src/model/entrance-outline.json').read_text())
    path=''.join('M'+' '.join(f'{x},{y}' for x,y in contour)+'Z' for contour in outlines if min(x for x,y in contour)<1490)
    mark=f'<svg class="signature" viewBox="0 38 1458 163" role="img" aria-label="洛阳市第二高级中学"><path fill="currentColor" stroke="#fbfaf7" stroke-width="3.4" stroke-linejoin="round" fill-rule="evenodd" d="{path}"/></svg><small class="edition">非官方三维校园</small>'
    css=(here/'school.css').read_text()
    for key in ('index.html','打开校园.html','建模依据.html'):
        f=dest/key
        s=f.read_text()
        s=re.sub(r'(<a class="identity"[^>]*>).*?</a>',lambda m:m[1]+mark+'</a>',s,count=1,flags=re.S)
        s=s.replace('洛阳市第二高级中学　 /　 三维重建','厚德求真　向善臻美').replace('>互动</a>','>漫游</a>').replace('>建模依据</a></nav>','>建模依据</a><a href="#resources">下载</a></nav>')
        s=s.replace('<footer><div class="folio">','<footer id="resources"><div class="folio">')
        s=s.replace('丰北路　/　北门上空','北门上空　·　切换天色')
        s=s.replace('class="watch" href="#film"','class="watch" href="#film" id="filmNow"')
        s=s.replace("$(\x27start\x27).onclick=()=>watch();","$('start').onclick=()=>watch(); $('filmNow').onclick=e=>{e.preventDefault();movie.scrollIntoView({block:'center'});watch()};") if "id=\"filmNow\"" in s else s
        s=re.sub(r'<style id="campus-theme">.*?</style>', '',s,flags=re.S)
        s=s.replace('</head>','<style id="campus-theme">'+css+'</style></head>',1)
        if 'property="og:title"' not in s:
            s=s.replace('</head>', '<meta name="description" content="走进洛阳市第二高级中学丰李校区。看校园短片，沿连桥漫游，切换四种天色，探索教室、科技馆和田径场。非官方三维重建。"><meta property="og:title" content="风过丰李 · 洛阳二高三维校园"><meta property="og:image" content="https://yichengdraw.github.io/luoyang-no2-campus/校园图集/预览/cover-gate_wide-gold.webp"></head>')
        f.write_text(s)
if __name__=='__main__':style(here.parent/'docs')
