"""Panorama and still sequences in the remaining rooms and courtyards."""
import os
from production import cameras,still,sun
from supplement import run
def final_rooms():
    keys=[v['id'] for v in cameras[89:]]
    first=int(os.getenv('FIRST_PHOTO','89'))
    seq=keys[first-89:]
    for start in range(0,len(seq),6):
        group=seq[start:start+6]
        for mode in sun:
            yield still(mode,group,first+start+20,True)
            if mode=='day':
                yield still(mode,group,first+start+20,False)
            elif mode=='gold':
                extra=[k for k in group if k in ('tea','relax','piano','faculty','admin','houde_plaza','gear','stand_match','vinyl','recording','sandplay','staff_room')]
                if extra:yield still(mode,extra,first+start+20,False)
            elif mode=='blue':
                extra=[k for k in group if k in ('recording','piano','commencement','stand_match','satellite','director','lab_taps','seminar')]
                if extra:yield still(mode,extra,first+start+20,False)
            elif mode=='rain':
                extra=[k for k in group if k in ('houde_plaza','tea','stand_match','vinyl','classcard')]
                if extra:yield still(mode,extra,first+start+20,False)
if __name__=='__main__':run(final_rooms())
