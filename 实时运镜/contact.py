"""Check move coverage on one midpoint per take. Tiles read only archived JPEGs."""
import os,json,subprocess,sys
from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
data=json.loads(subprocess.check_output([sys.executable,str(Path(__file__).with_name('paths.py'))]))
if os.getenv('SNAPSHOT')=='1':
 views=json.loads((Path(__file__).parent/'film/titles.json').read_text())
else:
 views={v['id']:v['title'] for v in json.loads((Path(os.getenv('PROD','run85'))/'views.json').read_text())}
out=Path(os.getenv('OUT','out/frames'));dest=Path(os.getenv('SHEETS','screens/middle'));dest.mkdir(parents=True,exist_ok=True)
headings=['北门与中轴','教学楼与科技馆','实验与阅读','学生生活与雨景','体育馆与晚景']
def font(size,weight='Regular'):
 p=Path('assets/fonts/opentype/noto/NotoSansCJK-'+weight+'.ttc')
 return ImageFont.truetype(str(p),size,index=2) if p.exists() else ImageFont.load_default()
regular=font(21);small=font(17);heading=font(28,'Bold')
special={'glassfall':'窗玻璃上的雨滴','distant':'暮色远景','cascade':'喷泉微距'}
labels={'day':'白天','gold':'斜阳','blue':'暮蓝','rain':'阵雨'}
w=560;h=315;gap=18;head=82;desc=53
for g in range(5):
 cuts=data['cuts'][g*12:(g+1)*12]
 board=Image.new('RGB',(3*w+4*gap,head+4*(h+desc)+gap),(21,31,35))
 d=ImageDraw.Draw(board)
 d.text((gap,20),'洛阳二高 · '+headings[g],font=heading,fill=(233,234,222))
 d.text((board.width-gap-280,27),f'24 帧/秒     第 {g+1} 组 · 共 5 组',font=regular,fill=(140,190,193))
 for i,s in enumerate(cuts):
  x=(i%3)*(w+gap)+gap;y=head+i//3*(h+desc);mid=(s['start']+s['end'])//2
  name=special.get(s['name'],views[s['id']])
  im=Image.open(out/f'{mid:06d}.jpg');im.draft('RGB',(w,h));im=im.resize((w,h),Image.Resampling.LANCZOS)
  board.paste(im,(x,y));ms=round(s['start']*1000/24)
  d.text((x,y+h+7),f'{s["slot"]+1:02}    {name}',font=regular,fill=(237,239,231))
  d.text((x+w-7,y+h+22),f'{ms//60000:02}:{(ms//1000)%60:02}.{ms%1000:03}    {labels[s["mode"]]}   {mid:06d}',font=small,fill=(147,190,193),anchor='rm')
 path=dest/f'{g+1:02d}.jpg';board.save(path,quality=94,subsampling=0);print(path)
