"""Check the supplied shot-frame contract and locate any dark, still or jumped frames."""
import os,json,subprocess,sys
from pathlib import Path
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
import numpy as np
data=json.loads(subprocess.check_output([sys.executable,str(Path(__file__).with_name('paths.py'))]))
skip={int(k) for k in os.getenv('SKIP','').split(',') if k}
out=Path(os.environ.get('OUT','out/frames'))
wanted=set(filter(None,os.getenv('TAKES','').split(',')))
cuts=[c for c in data['cuts'] if c['key'] not in skip and (not wanted or c['name'] in wanted)]
def one(j):
 f=out/f'{j:06d}.jpg'
 if not f.is_file():return None
 with Image.open(f) as im:
  assert im.size==(int(os.getenv('W',1920)),int(os.getenv('H',1080))) and im.format=='JPEG',(j,im.size)
  im.draft('L',(150,90))
  gray=im.resize((144,81))
  return np.asarray(gray,dtype='f')
def summarize(v):
 return [round(float(k),3) for k in np.percentile(v,[0,5,50,95,100])]
result=[]
with ThreadPoolExecutor(max_workers=4) as ex:
 for c in cuts:
  js=range(c['start'],c['end'])
  arr=list(ex.map(one,js))
  missing=[j for j,x in zip(js,arr) if x is None]
  row=dict(key=c['key'],name=c['name'],start=c['start'],stop=c['end'],n=len(js),missing=missing)
  if not missing:
   arr=np.asarray(arr)
   changes=np.mean(abs(arr[1:]-arr[:-1]),axis=(1,2))
   row.update(luma=summarize(arr.mean(axis=(1,2))),delta=summarize(changes),still=int((changes<=.012).sum()),
              peakframe=c['start']+1+int(np.argmax(changes)),net=round(float(np.mean(abs(arr[-1]-arr[0]))),4))
  result.append(row)
  print(row['name'],len(missing),row.get('luma',[]),row.get('delta',[]),row.get('still',0),flush=True)
report=Path(os.getenv('REPORT','logs/review.json'));report.parent.mkdir(parents=True,exist_ok=True);report.write_text(json.dumps(result,indent=2))
n=sum(r['n'] for r in result); dropped=sum(len(r['missing']) for r in result)
print(len(cuts),'shots',n,'frames',dropped,'missing',sum(r.get('still',0) for r in result),'held')
assert dropped==0
