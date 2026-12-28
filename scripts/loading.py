"""Show honest download milestones while the browser parses each bundled asset."""
from pathlib import Path
import re
def prepare(dest):
    f=dest/'自由漫游.html'
    s=f.read_bytes()
    if b'campusStream' in s:return
    controls=b'<div class="begin">'
    pos=s.index(controls)
    prefix="""<aside id="campusStream" style="margin-top:4vh;max-width:395px;font-size:14px;line-height:2">
<div style="display:flex;justify-content:space-between"><span>正在加载校园</span><span id="campusPercent">1%</span></div>
<progress style="width:100%;height:5px;accent-color:#ffe0ac" id="campusBar" value="1" max="100"></progress>
<div style="margin-top:8px;font-size:13px">完整场景约 83 MB　<a style="color:#fff;text-decoration:underline" href="全景校园/全景校园.html">先看轻量全景 ↗</a></div>
</aside><style>#campusStream~.begin{display:none!important}</style>""".encode()
    original=s
    last=1
    def step(m):
        nonlocal last
        pct=int(100*m.end()/len(original))
        if pct<=last:return m.group()
        last=pct
        return m.group()+f"""<script>document.getElementById('campusBar').value={pct};document.getElementById('campusPercent').textContent='{pct}%'</script>""".encode()
    s=re.sub(rb'<script type="application/octet-stream"[^>]*>[^<]*</script>',step,s)
    s=s[:pos]+prefix+s[pos:]
    i=s.rfind(b'</body>')
    s=s[:i]+b"<script>document.getElementById('campusStream').remove()</script>"+s[i:]
    f.write_bytes(s)
if __name__=='__main__':prepare(Path(__file__).resolve().parents[1]/'docs')
