"""Vector outlines for architectural lettering and a packed atlas of small labels."""
import numpy as np, mapbox_earcut as earcut, cv2, math, json
from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
from functools import lru_cache
def font_path(s):
    p='assets/fonts/' if Path('assets/fonts').is_dir() else '/usr/share/fonts/'
    maps={
    'sans':('opentype/noto/NotoSansCJK-Regular.ttc',2),
    'bold':('opentype/noto/NotoSansCJK-Bold.ttc',2),
    'serif':('opentype/noto/NotoSerifCJK-Regular.ttc',2),
    'kai':('truetype/arphic-gkai00mp/gkai00mp.ttf',0),
    'mono':('truetype/dejavu/DejaVuSansMono.ttf',0)}
    if s=='brush' and Path('assets/MaShanZheng.ttf').exists():return 'assets/MaShanZheng.ttf',0
    a,b=maps.get(s,maps['kai']);return p+a,b
@lru_cache(64)
def font(s,size):
    p,i=font_path(s);return ImageFont.truetype(p,size,index=i)
def mask(t,s,size):
    f=font(s,size);x,y,r,b=f.getbbox(t);img=Image.new('L',(max(1,r-x)+8,max(1,b-y)+8))
    ImageDraw.Draw(img).text((4-x,4-y),t,font=f,fill=255)
    return img.crop(img.getbbox()) if img.getbbox() else img
@lru_cache(1)
def love_mark():
    p=Path(__file__).resolve().parents[1]/'model'/'love-outline.json'
    return json.loads(p.read_text(encoding='utf-8'))
def _bronze_rim(vec,lengths,depth,v,faces):
    # The original photographed outline remains the shoulder of the letter.
    # Two narrow facets catch the sky along the returned metal edge.
    pts=np.asarray(vec,float)
    inset=np.zeros_like(pts)
    for lo,hi in zip([0]+lengths[:-1],lengths):
        ring=pts[lo:hi]
        tangent=np.roll(ring,-1,axis=0)-ring
        size=np.linalg.norm(tangent,axis=1,keepdims=True)
        normal=np.stack([-tangent[:,1],tangent[:,0]],axis=1)/np.maximum(size,1e-10)
        previous=np.roll(normal,1,axis=0)
        miter=(normal+previous)/np.maximum(.82,1.+np.sum(normal*previous,axis=1,keepdims=True))
        inset[lo:hi]=miter*np.minimum(.0026,.18*np.minimum(size,np.roll(size,1,axis=0)))
    start=len(v);n=len(pts)
    for shape,y in ((pts+inset,-depth/2),(pts+inset*.293,-depth/2+.000763),
                    (pts,-depth/2+.0026),(pts,depth/2)):
        v.extend([(x,y,z) for x,z in shape])
    for shape,k,reverse in ((pts+inset,0,False),(pts,3,True)):
        triangles=earcut.triangulate_float64(shape,np.asarray(lengths,np.uint32)).reshape(-1,3)
        if reverse:triangles=triangles[:,::-1]
        faces.extend((triangles+start+k*n).tolist())
    for lo,hi in zip([0]+lengths[:-1],lengths):
        for i in range(lo,hi):
            for k in range(3):
                a=start+n*k+i;b=start+n*k+(i+1 if i+1<hi else lo)
                faces.append([a,a+n,b+n,b])

def outlines(t,s,w,h,depth,mat,det,*,slant=0,tilt=0,grow=0):
    if s=='northgate':
        paths=json.load(open('src/model/entrance-outline.json'))
        aa=np.zeros((256,1920),np.uint8)
        cv2.fillPoly(aa,[np.array(p,dtype=np.int32) for p in paths],255)
        # The measured dark silhouette includes the metal sides and cast
        # shadow. Subtract their estimated width to retain the bronze face.
        aa=cv2.GaussianBlur(aa,(7,7),1.53)
        aa=cv2.erode(aa,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,5)))
        aa=(aa>123).astype(np.uint8)*255
        # Split single-pixel diagonal contacts before forming a closed rim.
        aa=cv2.morphologyEx(aa,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)))
        xx,yy,ww,hh=cv2.boundingRect(aa)
        img=Image.fromarray(aa[yy:yy+hh,xx:xx+ww])
    elif s=='love-mark':
        # The white backing is measured in the same coordinate system as the red
        # face. Preserve both margins so all three white pieces stand on the base.
        data=love_mark()
        aa=np.zeros(data['size'][::-1],np.uint8)
        cv2.fillPoly(aa,[np.array(p,np.int32) for p in data['white' if mat=='white' else 'red']],255)
        img=Image.fromarray(aa)
    elif s=='event':img=mask(t,'bold',256);grow=2;slant=.172
    else:img=mask(t,s,256)
    W,H=img.size
    v=[];faces=[]
    a=np.pad(np.array(img),max(3,grow+1))
    if grow:a=cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(grow*2+1,grow*2+1)))
    cnt,hier=cv2.findContours(a,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
    if not cnt:return None
    for i,(nex,pre,child,parent) in enumerate(hier[0]):
        if parent!=-1:continue
        rings=[i]
        while child!=-1:rings.append(child);child=hier[0][child][0]
        vec=[];lengths=[]
        for j,k in enumerate(rings):
            pts=cv2.approxPolyDP(cnt[k],.95 if s!='brush' else .82,True).reshape(-1,2)
            if len(pts)<3:continue
            pp=pts.astype(float)
            pp[:,0]=(pp[:,0]-a.shape[1]/2)*w/W
            pp[:,1]=(a.shape[0]/2-pp[:,1])*h/H
            pp[:,0]+=slant*pp[:,1]
            if (cv2.contourArea(pp.astype('f'),oriented=True)<0)==(j==0):pp=pp[::-1]
            if s=='northgate':
                # Ease digitised corners by at most 7 mm in the 10 m inscription.
                d=np.roll(pp,-1,axis=0)-pp
                cut=d*np.minimum(.241,.007/np.maximum(1e-10,np.linalg.norm(d,axis=1,keepdims=True)))
                pp=np.stack([pp-np.roll(cut,1,axis=0),pp+cut],axis=1).reshape(-1,2)
            vec.extend(pp.tolist());lengths.append(len(vec))
        if not vec:continue
        if s=='northgate':
            _bronze_rim(vec,lengths,depth,v,faces)
            continue
        idx=earcut.triangulate_float64(np.array(vec),np.asarray(lengths,np.uint32)).astype(int).reshape(-1,3)
        b=len(v);n=len(vec)
        for y in [-depth*.50,depth*.50]:
            v.extend([(x,y+tilt*z,z) for x,z in vec])
        for f in (idx+b).tolist():faces += [f,[j+n for j in f[::-1]]]
        for r0,r1 in zip([0]+lengths[:-1],lengths):
            for j in range(r0,r1):
                l=b+j;r=b+(j+1 if j+1<r1 else r0)
                faces.append([l,l+n,r+n,r])
    return ['m',mat,0,0,0,1,1,1,0,0,0,det,0,0,v,faces,False,None]
def apply(S,folder):
    folder=Path(folder)
    labels={};big={}
    for ps in list(S['parts'].values())+list(S['protos'].values()):
        for i,p in enumerate(ps):
            if p[0]!='t':continue
            _,m,x,y,z,w,d,h,rz,_,rx,dt,_,_,t,s=p
            if d>=.035 or (h>=.33 and len(t)<24):
                key=(t,s,w,d,h,m,dt)
                if key not in big:
                    name='inscription-'+str(len(big))
                    big[key]=name
                    sl=.16 if t=='厚德求真向善臻美' else 0
                    tilt=.50 if sl else 0
                    depth=.014 if s=='love-mark' else d
                    item=outlines(t,s,w,h,depth,m,dt,slant=sl,tilt=tilt)
                    pieces=[item] if item else []
                    if sl:
                        b=outlines(t,s,w,h,.055,'chalk',dt,slant=sl,tilt=tilt)
                        b[3]=-d/2-.012;b[4]=.004
                        pieces.append(b)
                    if s=='love-mark':
                        # Thin enamel face over a full-depth white profile.
                        item[3]=-.5*d-.005
                        pieces.insert(0,outlines(t,s,w,h,d,'white',dt))
                    S['protos'][name]=pieces
                ps[i]=['i',big[key],x,y,z,1,1,1,rz,0,rx,dt,0,0]
            else:
                key=(t,s,m)
                px=max(35,min(144,h*375))
                bound=max(96,min(1450,int(w/max(h,.01)*px)))
                if key not in labels or bound>labels[key][0]:labels[key]=(bound,int(px),[])
    # Pack coloured signage at the dimensions actually required.
    W=4096;atlas=Image.new('RGBA',(W,W),(255,255,255,0));x0=y0=largest=0;rect={}
    for key,(w,h,_) in sorted(labels.items(),key=lambda kv:-kv[1][1]):
        t,s,m=key
        a=mask(t,s,min(230,h*2)).resize((w,h),Image.Resampling.LANCZOS)
        if x0+w+8>W:y0+=largest+8;x0=largest=0
        if y0+h+8>W:raise ValueError('label atlas full')
        x=x0+4;y=y0+4;largest=max(largest,h)
        col=Image.new('RGBA',(w,h),S['mats'][m][0]);col.putalpha(a);atlas.paste(col,(x,y))
        rect[key]=(x,y,w,h);x0+=w+8
    H=min(W,max(128,2**math.ceil(math.log2(y0+largest+8))))
    atlas=atlas.crop((0,0,W,H))
    atlas.save(folder/'labels.png')
    S['mats']['labels']=['#ffffff',.56,.02,'labels',1,0,1]
    for ps in list(S['parts'].values())+list(S['protos'].values()):
        for i,p in enumerate(ps):
            if p[0]!='t':continue
            _,m,x,y,z,w,d,h,rz,_,rx,dt,_,_,t,s=p
            a,b,c,e=rect[(t,s,m)]
            uv=[[a/W,1-(b+e)/H],[(a+c)/W,1-(b+e)/H],[(a+c)/W,1-b/H],[a/W,1-b/H]]
            vs=[[-w*.5,-d/2,-h*.5],[w*.5,-d/2,-h*.5],[w*.5,-d/2,h*.5],[-w*.5,-d/2,h*.5]]
            ps[i]=['m','labels',x,y,z,1,1,1,rz,0,rx,dt,0,0,vs,[[0,1,2,3]],False,uv]
    print('Legends',len(labels),W,H,'3D',len(big))
