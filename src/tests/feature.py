"""Inspect the encoded programme at head, midpoint and tail plus compression continuity."""
import sys,json,cv2 as c,numpy as np
from pathlib import Path as P
c.setNumThreads(1)
src=P(sys.argv[1]);loc=P(sys.argv[2]);loc.mkdir(parents=True,exist_ok=True)
board=json.loads(P('film/edits.json').read_text())
assert len(board)==58
reader=c.VideoCapture(str(src),c.CAP_FFMPEG,[c.CAP_PROP_N_THREADS,14])
assert reader.isOpened() and reader.get(c.CAP_PROP_FPS)==24
W,H=336,189
out=[]
for x in ('in','mid','out'):
    out.append([np.full((5*(H+19),W*4,3),19,np.uint8) for k in range(3)])
for n,v in enumerate(board):
    j=n%20;i=n//20;x=j%4*W;y=j//4*(H+19)
    start=v['start'];stop=v['stop'];prev=None;delta=[];means=[]
    for fi in range(start,stop):
        ok,im=reader.read();assert ok and im.shape[:2]==(2160,3840)
        l=c.cvtColor(c.resize(im,(144,81),interpolation=c.INTER_NEAREST),c.COLOR_BGR2GRAY)
        if prev is not None:delta.append(round(c.mean(c.absdiff(prev,l))[0],4))
        means.append(round(c.mean(l)[0],3));prev=l
        for idx in [0,1,2]:
            if fi==[start,(start+stop)//2,stop-1][idx]:
                tile=out[idx][i]
                tile[y:y+H,x:x+W]=c.resize(im,(W,H),interpolation=c.INTER_AREA)
                c.putText(tile,'%02d  %s    %s'%(n+1,v['name'],fi),(x+8,y+H+14),c.FONT_HERSHEY_SIMPLEX,.42,(228,226,207),1,c.LINE_AA)
    v.update(median=float(np.median(delta)),peak=max(delta),top=delta.index(max(delta))+start+1,same=sum(t==0 for t in delta),mean=float(np.mean(means)),low=min(means),bright=max(means))
    if v['peak']>max(14,4.5*v['median']) or v['same']>=3:print('review',v['name'],v['median'],v['peak'],v['top'],v['same'],flush=True)
    if not n%16:print('decoded',stop,flush=True)
assert not reader.read()[0]
for prefix,sets in zip(('in','mid','out'),out):
 for j,image in enumerate(sets):c.imwrite(str(loc/(prefix+str(j)+'.jpg')),image,[c.IMWRITE_JPEG_QUALITY,92])
(loc/'cuts.json').write_text(json.dumps(board,indent=1))
print('decoded 5760 frames UHD; 58 complete takes')
