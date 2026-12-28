from pathlib import Path
from PIL import Image,ImageFilter
import json,numpy as np,cv2,gzip
D=Path('maps');w=Path('web/assets');w.mkdir(parents=True,exist_ok=True)
s=D/'sprites'
def sprites():
    a=json.load(open(s/'index.json'))
    # Premultiplied atlas pages with edge dilation for mip generation.
    SZ=384;cols=6
    field=Image.new('RGBA',(SZ*cols,SZ*6))
    for i,k in enumerate(a):
        for j in range(3):
            src=np.array(Image.open(s/(k+str(j)+'.png')).convert('RGBA').resize((SZ,SZ),Image.Resampling.LANCZOS))
            rgb=src[:,:,:3].copy()
            rgb[src[:,:,3]<14]=0
            orig=src[:,:,3]>23
            for _ in range(3):
                rgb[~orig]=cv2.dilate(rgb,np.ones((3,3),'uint8'))[~orig]
            src[:,:,:3]=rgb
            field.paste(Image.fromarray(src),(SZ*((3*i+j)%cols),SZ*((3*i+j)//cols)))
    field.save(w/'flora.webp',quality=87,method=5,alpha_quality=80)
    field.thumbnail((900,900));field.save('tests/flora.png')
    (w/'flora.json').write_text(json.dumps(a))
def textures():
    kinds=[p.name[:-6] for p in sorted(D.glob('*_n.jpg'))]
    (w/'texture.json').write_text(json.dumps(kinds))
    out=[]
    for i,k in enumerate(kinds):
        albedo=Image.open(D/(k+'.jpg')).convert('L').resize((512,512),Image.Resampling.LANCZOS)
        n=Image.open(D/(k+'_n.jpg')).convert('RGB').resize((512,512),Image.Resampling.LANCZOS)
        r=Image.open(D/(k+'_r.jpg')).convert('L').resize((512,512),Image.Resampling.LANCZOS)
        data=np.dstack((np.array(albedo),np.array(n)[:,:,:2],np.array(r)))
        data[:,:,0]=np.rint(data[:,:,0]/3)*3
        data[:,:,1:3]=np.rint(data[:,:,1:3]/4)*4
        data[:,:,3]=np.rint(data[:,:,3]/12)*12
        out.append(data)
    # Channels R = neutral detail, GB = normals, A = residual roughness
    (w/'material.gz').write_bytes(gzip.compress(np.stack(out,0).tobytes(),6,mtime=0))
    print(kinds,'gzip', (w/'material.gz').stat().st_size)
    for k in ('day','blue','gold','rain'):Image.open(D/(k+'.jpg')).save(w/(k+'.webp'),quality=93)
if __name__=='__main__':
    textures()
    if (s/'index.json').exists():sprites()
