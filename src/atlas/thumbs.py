"""Small rectilinear directory covers sampled directly from the equirectangular files."""
import base64
import io
import json
import math
import sys

import numpy as np
from PIL import Image

W,H=280,164
xx,yy=np.meshgrid((np.arange(W)+.5-W/2)/(W/2),(H/2-np.arange(H)-.5)/(W/2))


def cover(record):
    with Image.open(record['file']) as im:
        im.draft('RGB',(850,420))
        data=np.asarray(im.convert('RGB'))
    h,w=data.shape[:2]
    th=math.tan(math.radians(max(35,min(record['fov'],100)))/2)
    pitch=record['pitch']
    x,y=xx*th,yy*th
    c,s=math.cos(pitch),math.sin(pitch)
    z=c-y*s
    u=(.5+np.arctan2(x,z)/(2*math.pi))*w-.5
    v=(.5-np.arctan2(s+y*c,np.hypot(x,z))/math.pi)*h-.5
    i,j=np.floor(u).astype(int),np.floor(v).astype(int)
    du,dv=(u-i)[...,None],(v-j)[...,None]
    def line(row):
        row=np.clip(row,0,h-1)
        return data[row,i%w]*(1-du)+data[row,(i+1)%w]*du
    pixels=line(j)*(1-dv)+line(j+1)*dv
    out=io.BytesIO()
    Image.fromarray(pixels.round().astype('uint8')).save(out,'JPEG',quality=82,optimize=True)
    return base64.b64encode(out.getvalue()).decode('ascii')


print(json.dumps([cover(record) for record in json.load(sys.stdin)]))
