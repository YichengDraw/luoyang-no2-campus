"""Select cameras and exposures in stops. Run at project root with PROD=..."""
import json,os
from pathlib import Path
indoor=set('sandplay relax piano tea satellite vinyl admin commons classcard affairs faculty gear magnet staff_room commencement seminar recording director circuit computer chalk chemistry biology scope stackcafe stackstair workshop sash class_front class_desk class_teacher class_notes class_review class_podium class_window class_south lesson lesson_light lesson_book globe cradle orbit museum gallery houde maker vitrines art_room meeting growth lab gallery lecture_one lecture lectern food dine upstairs atelier laboratory reading stacks prep sancai music gym_high hoops arena assembly pingpong door dorm_room dorm_wash labs'.split())
shade=set('houde_plaza axis arrival bridge motto dining lab_entry gate wall teach_bridge teach_steps teach_corridor teach_open teach_loggia gym_door courtyard underpool han'.split())
def exposure(v,mode):
    sun={'day':.65,'gold':.80,'blue':1.233,'rain':1.114}.get(mode,.65)
    if v['id'] in indoor:
        return {'day':1.16,'gold':1.38,'blue':1.39,'rain':1.336}[mode]+{
        'piano':-.05,'satellite':-.319,'vinyl':.61,'affairs':.128,'classcard':.18,'gear':-.587,'magnet':-.57,'staff_room':-.31,'class_front':-.24 if mode in ('day','rain') else -.15,'class_desk':-.22,'class_teacher':-.21,'class_notes':-.16,'class_review':-.12,'class_podium':-.16,'computer':-.25,'class_window':-.28,'class_south':-.12,'meeting':.08,
        'lecture':.12,'lectern':.12,'lecture_one':.12,'museum':.08,'dorm_room':.16,
        'dorm_wash':.14,'reading':-.22,'prep':-.09,'sancai':-.23,'pingpong':.02,'globe':.03,
        'atelier':0,'upstairs':.11,'dine':.01,'food':.12}.get(v['id'],0)
    if v['id'] in ['track','stand_match','field_wide','football','field_match','basket'] and mode=='blue':return 1.025
    if v['id'] in shade:return sun+(.118 if v['id'] in ('wall','motto','dining') else .21)
    return sun
def shotlist(vs,mode):
    return ','.join(v['id']+':'+str(round(exposure(v,mode),2)) for v in vs)
if __name__=='__main__':
    e=os.environ
    vs=json.loads((Path(e.get('PROD','run17'))/'views.json').read_text())
    ids=e.get('PICKS','').split(',')
    if ids[0]:
        d={v['id']:v for v in vs};vs=[d[k] for k in ids]
    vs=vs[int(e.get('SHARD',0))::int(e.get('GROUP',1))]
    print(shotlist(vs,e.get('PERIOD','day').split(',')[0]))
