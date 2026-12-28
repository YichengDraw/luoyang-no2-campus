"""Make contact sheets from takes, with frame/time references."""
from pathlib import Path
from PIL import Image,ImageDraw
import argparse
p=argparse.ArgumentParser();p.add_argument('folder');p.add_argument('name');p.add_argument('rows',type=int,default=4,nargs='?');p.add_argument('cols',type=int,default=3,nargs='?');p.add_argument('w',type=int,default=428,nargs='?')
opt=p.parse_args();out=Path('tests')/opt.name;out.mkdir(exist_ok=True,parents=True)
f=sorted(x for x in Path(opt.folder).glob('*.jpg') if not x.name.startswith('.'))
n=opt.rows*opt.cols
for start in range(0,len(f),n):
 sel=f[start:start+n]
 w=opt.w;h=round(w*9/16)+17
 dest=Image.new('RGB',(w*opt.cols,h*((len(sel)+opt.cols-1)//opt.cols)),(14,21,24))
 draw=ImageDraw.Draw(dest)
 for j,file in enumerate(sel):
    im=Image.open(file);im.thumbnail((w,h-17),Image.Resampling.LANCZOS)
    x,y=j%opt.cols*w,j//opt.cols*h;dest.paste(im,(x,y))
    draw.text((x+8,y+h-15),file.stem,(247,246,242))
 dest.save(out/(sel[0].stem[:2]+'.jpg'),quality=94)
