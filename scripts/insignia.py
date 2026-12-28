from pathlib import Path
from urllib.parse import quote
import json,re
here=Path(__file__).resolve().parent
def render(web):
    touch=here.parent/'docs/touch.png'
    if (web/'touch.png').resolve()!=touch.resolve():(web/'touch.png').write_bytes(touch.read_bytes())
    svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">'
    core='<circle cx="157" cy="123" r="20" fill="#cb2339"/><path fill="#154880" d="M183 88 Q265 202 166 273 Q317 226 183 88 M103 278 Q199 281 297 275 Q239 306 133 291Z"/>'
    icon=svg+'<circle cx="200" cy="200" r="198" fill="#fff"/><g transform="translate(-112 -108) scale(1.55)">'+core+'</g></svg>'
    paths=json.loads((here.parent/'src/model/entrance-outline.json').read_text())
    seal=svg+'''<circle cx="200" cy="200" r="199" fill="white"/><g fill="#163f70"><circle cx="200" cy="200" r="194"/><circle cx="200" cy="200" r="188" fill="white"/><circle cx="200" cy="200" r="139"/><circle cx="200" cy="200" r="135" fill="white"/>
    <path id="rim" fill="none" d="M45 200a155 155 0 0 1 310 0"/><text font-family="Arial,Helvetica,sans-serif" font-size="26" font-weight="700" letter-spacing="2.8"><textPath href="#rim" startOffset="50%" text-anchor="middle">LUOYANG NO.2 HIGH SCHOOL</textPath></text>'''
    for k,(a,b) in enumerate(zip([0,190,360,525,665,825,975,1160,1315],[190,360,525,665,825,975,1160,1315,1490])):
        contours=[p for p in paths if a<=min(x for x,y in p)<b]
        xy=sum(contours,[])
        x,y=[(min(t)+max(t))/2 for t in zip(*xy)]
        d=''.join('M'+' '.join(f'{i},{j}' for i,j in p)+'Z' for p in contours)
        seal+=f'<path transform="rotate({(4-k)*16} 200 200) translate(200 362) scale(.23) translate({-x} {-y})" fill-rule="evenodd" stroke="#163f70" stroke-width="3" d="{d}"/>'
    seal+='</g><circle cx="42" cy="234" r="5" fill="#cb2339"/><circle cx="358" cy="234" r="5" fill="#cb2339"/>'+core+'</svg>'
    (web/'school.svg').write_text(seal)
    (web/'sun.svg').write_text(icon)
    for file in ('index.html','打开校园.html','全景校园/全景校园.html','自由漫游.html'):
        f=web/file
        s=f.read_text()
        base='../' if '/' in file else ''
        s=re.sub('<link rel="(?:icon|apple-touch-icon)"[^>]*>','',s)
        href='data:image/svg+xml,'+quote(icon) if base else 'sun.svg'
        s=s.replace('</head>',f'<link rel="icon" type="image/svg+xml" href="{href}"><link rel="apple-touch-icon" href="{base}touch.png"></head>')
        s=re.sub('<meta name="theme-color" content="[^"]+">','<meta name="theme-color" content="#132e45">',s)
        if file.startswith('自由'):
            s=s.replace('<svg class="crest"><use href="#ic-crest"/></svg>','<img class="crest" src="school.svg" alt="洛阳二高校徽">')
            s=re.sub('<symbol id="ic-crest".*?</symbol>','',s,flags=re.S)
            s=s.replace('洛阳市第二高级中学<span> · </span>新校区','洛阳市第二高级中学<span> · </span>丰李校区')
        elif base:
            s=re.sub('<svg class="stamp".*?</svg>','<img class="stamp" alt="洛阳二高校徽" src="../school.svg">',s,flags=re.S)
            s=s.replace('img-src data: blob:',"img-src 'self' data: blob:")
        else:
            title=re.search('<svg class="signature".*?</svg>',s)[0]
            mark=f'<img class="roundel" src="school.svg" alt=""><span class="names">{title}<span class="english">LUOYANG NO.2 HIGH SCHOOL</span></span>'
            s=re.sub('<a class="identity".*?</a>',f'<button class="identity" type="button" aria-label="洛阳市第二高级中学 · 查看校徽" aria-haspopup="dialog" title="查看校徽" onclick="document.getElementById(\'insignia\').showModal()">{mark}</button>',s,count=1,flags=re.S)
            s=re.sub('<footer id="resources">.*?</footer>', '''<footer id="resources"><div class="folio"><div class="foot">
            <button class="memory" onclick="document.getElementById('insignia').showModal()" aria-haspopup="dialog"><img src="school.svg" alt="校徽" width="60" height="60"><span>厚德求真　向善臻美<small>洛阳二高　·　始建于 1955 年</small></span></button>
            <a href="https://github.com/YichengDraw/luoyang-no2-campus">GitHub ↗</a><a href="#top">回到顶部 ↑</a></div></div></footer>''',s,flags=re.S)
            s=re.sub('<!--insignia-->.*?<!--end-insignia-->','',s,flags=re.S)
            s=s.replace('</body>','''<!--insignia--><dialog id="insignia" aria-label="洛阳二高校徽与校园" onclick="if(event.target===this)this.close()"><article><form method="dialog"><button aria-label="关闭" autofocus>×</button></form>
            <img src="school.svg" alt="洛阳二高校徽，红日与蓝帆" width="176" height="176">
            '''+title+'''<p>厚德求真　向善臻美</p><div class="years">1955 年建校　·　2023 年迁入丰李校区</div>
            <div class="visits"><a href="全景校园/全景校园.html#motto/day">校门题字</a><a href="全景校园/全景校园.html#museum/day">陈冬科技馆</a><a href="全景校园/全景校园.html#commencement/day">毕业讲台</a></div></article></dialog><!--end-insignia--></body>''')
            s=re.sub('<style id="insignia-css">.*?</style>','',s,flags=re.S)
            s=s.replace('</head>','<style id="insignia-css">'+(here/'insignia.css').read_text()+'</style></head>')
        f.write_text(s)
if __name__=='__main__':render(here.parent/'docs')
