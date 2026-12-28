"""Interleave the new room studies without renumbering the master render jobs."""
import json,os,sys
from pathlib import Path
from sequence import Take,shots as base,timeline as base_timeline,D,A,B,FPS
RAIN='rain'
# Cut after each named main shot. Anchors make shot selection reproducible.
insertions=[
 ('spring',Take('bike',3.5,D,65,(-.164,-.542,-.942),(-.023,.739,-.825),(.054,-.131,-.165),(-.031,.094,-.179),.826,4.8,(2.08,1.74),cue='springfar',arch=(.086,.019,.039))),
 ('circuit',Take('biology',3,D,43.5,(31.218,75.797,1.402),(30.272,75.683,1.262),(30.658,76.505,1.122),(30.522,76.537,1.116),1.10,6.3,(.973,.897),cue='room',absolute=True,arch=(0,-.119,.036))),
 ('biology',Take('computer',4,D,66,(.06,.021,-.075),(.461,-1.11,.092),(-.04,.07,-.02),(.15,.44,-.12),.958,6.3,(6.19,4.3),cue='room',arch=(.0,-.04,.07))),
 ('reading',Take('stackstair',4,D,75,(.029,-.117,-.19),(-1.141,.486,.025),(-.289,-1.03,-.217),(.031,1.012,.148),1.081,6.3,(5.8,5.4),cue='room')),
 ('dorm',Take('dorm_room',4,D,86,(.005,-.088,-.081),(.656,1.411,-.226),(.163,-.173,.021),(-1.796,.133,-.14),1.291,cue='room')),
 ('dorm_room',Take('dorm_wash',3,D,75,(-.008,.019,-.304),(.288,.411,-.17),(-.017,-.52,-.085),(.033,.52,.123),1.283,7.1,(2.72,3.13),cue='room')),
 ('food',Take('teach_open',4,RAIN,68,(.074,44.66,.345),(.28,49.68,.672),(1.20,74.55,4.33),(-1.69,81,6.92),1.273,cue='rain',absolute=True)),
 ('teach_open',Take('basket',3.5,RAIN,74,(-1.23,-.596,-1.322),(.749,.541,-1.249),(.52,.199,1.17),(.192,.071,1.433),1.114,cue='rain',arch=(.074,.107,-.063))),
 ('laboratory',Take('circuit',4.5,D,63,(-.075,.246,.008),(.037,-.098,-.013),(.002,.053,-.016),(.015,.006,.001),1.04,7.1,(1.16,.99),cue='room',arch=(-.021,-.027,.014)))
]
shots=[row[1] for row in insertions]
def timeline():
    start=0
    for k,s in enumerate(shots):
        yield k,s,start,start+s.count
        start+=s.count
def edit():
    # Preserve the original numbering in the audio cues and review sheets.
    by_anchor={n:s.name for n,s in insertions}
    extra={s.name:(k,s,x,y) for k,s,x,y in timeline()}
    t=0
    for k,s,x,y in base_timeline():
        yield k,s,t,t+s.count,Path('film/main'),x
        t+=s.count
        while s.name in by_anchor:
            j,s,x,y=extra[by_anchor[s.name]]
            yield 100+j,s,t,t+s.count,Path('film/cutaways'),x
            t+=s.count
def master():
    for k,s,x,y,_,_ in edit():yield k,s,x,y
def export():
    final=os.getenv('FINAL_RIG')=='1'
    if final:
        from flight import edit as with_flight
        cuts=list(with_flight())
        assert (len(cuts),cuts[-1][3])==(58,5760)
    else:cuts=list(edit())
    assert len({x.name for _,x,*rest in cuts})==len(cuts)
    assert all(t[3]==n[2] for t,n in zip(cuts,cuts[1:]))
    count=cuts[-1][3]
    names={'overall':'丰李校区','gate_drone':'北门','spring':'校训与水景','director':'录播与教研','piano':'艺术与阅读','teach_match':'教学楼','museum':'科技馆','laboratory':'实验与阅读','dorm':'日常起居','teach_open':'雨后','gym':'体育馆','track':'田径场','class_south':'暮色'}
    chapter=[dict(name=names[s.name],time=x/FPS) for i,s,x,y,_,_ in cuts if s.name in names]
    Path('film/chapters.json').write_text(json.dumps(chapter,ensure_ascii=False,indent=2))
    label=[';FFMETADATA1','title=丰李校园','comment=洛阳市第二高级中学 · 公开资料三维重建']
    for row,nxt in zip(chapter,chapter[1:]+[{'time':count/FPS}]):
        label+=['[CHAPTER]','TIMEBASE=1/1000','START='+str(round(row['time']*1000)),'END='+str(round(nxt['time']*1000)),'title='+row['name']]
    Path('film/chapters.txt').write_text('\n'.join(label)+'\n')
    data=[dict(name=s.name,index=i,start=t,stop=e,light=s.mode,source=str(d),first=start) for i,s,t,e,d,start in cuts]
    Path('film/edits.json').write_text(json.dumps(data,indent=1))
    print('Edit',len(cuts),'shots',count,'frames',count/FPS,'s')
    return cuts
def conform():
    cuts=export();dst=Path('film/cut');dst.mkdir(exist_ok=True,parents=True)
    for k,s,x,y,source,start in cuts:
        for j in range(y-x):
            raw=source/(f'{start+j:06d}.jpg')
            final=dst/(f'{x+j:06d}.jpg')
            if final.exists() and final.samefile(raw):continue
            tmp=final.with_suffix('.tmp')
            tmp.unlink(missing_ok=True)
            try:os.link(raw,tmp)
            except OSError:tmp.symlink_to(raw.resolve())
            tmp.replace(final)
    print('Cut ready',cuts[-1][3])
if __name__=='__main__':
    if '--conform' in sys.argv:conform()
    else:export()
