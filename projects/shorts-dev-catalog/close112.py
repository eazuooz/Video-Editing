"""Native second look at the restored wall in cue 55. The map stays at the original scale."""
from pathlib import Path
import json
import math

from PIL import ImageDraw
import checks112 as checks
import guide112_v2 as guide
import score112 as score
import take112 as take
from series import P, Q, sha, read

PLAN='b692a9b9a87200125c1265049882f2717ddfb5cf9d096fe5487a569c2235428c'
NOTES='290f869da9e74aaae2c19461ce61d15ce06f39f1ff6a5d6b6fae5bebb9f62a19'
SHA='20a95d6ed9d24ec7932d4125f816baf916815280182a1b3a9c8ade5b782a87cb'
# A camera cue can follow a cutaway without replaying the miner's trip.
# The simulation is already in the last restored state of cue 52.
RESTORED=score.pose(52,60)
FINAL={'ko':('우리 광산  ·  구리 한 칸을 캔 자리','읽어 둔 세 구역  ·  A   B   C'),
       'en':('Our mine  ·  One copper block removed','Three loaded chunks  ·  A   B   C')}


def camera(original):
    source=original.decode()
    changes=(
        ('public int id,tick,view,mode,op,active,fall;', 'public int id,tick,view,mode,op,active,fall,closing;'),
        ('public int frame,id,tick,view,op,panel,', 'public int closing,frame,id,tick,view,op,panel,'),
        ('new Trace{frame=frame,','new Trace{closing=s.closing,frame=frame,'),
        ('Q q=Q.LookRotation(dir,Y);', '''if(s.closing!=0){
            if(s.id!=52 || s.tick!=60 || s.op!=14 || s.closing<1 || s.closing>61 ||
               t.resident!="ABC" || t.cells[6]!=0)throw new InvalidDataException("Closing state");
            if(t.panel==0){
                float t01=Mathf.SmoothStep(0,1,(s.closing-1)/60f);
                size=9.5f-2*t01;
                centre+=X*(.2f+.35f*t01);
            }
        }
        Q q=Q.LookRotation(dir,Y);'''))
    for old,new in changes:
        if source.count(old)!=1:
            raise ValueError('Recheck Unity camera '+old)
        source=source.replace(old,new)
    return source.encode()


def rows():
    yield from take.samples()
    for sample in range(1,62):
        yield dict(RESTORED,closing=sample)


def key(row):
    if 'closing' not in row:
        return row['id'],row['tick']
    step=row['closing']
    if type(step)!=int or not 1<=step<=61 or row!=dict(RESTORED,closing=step):
        raise ValueError('Expected exact B return state')
    return 55,step-1


def framing(tick):
    if type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Invalid camera tick')
    u=score.smooth(tick/60)
    return 9.5-2*u,.2+.35*u


def native_pixel(x,y,tick):
    width,shift=framing(tick)
    return 540+(x-540-90*shift)*12/width,270+(y-270)*12/width


def match(row, frame, pair, previous):
    """Keep both raw traces. Independently verify every new projected coordinate."""
    cue,tick=key(row)
    if len(pair)!=2 or any(log['closing']!=row.get('closing',0) for log in pair):
        raise ValueError('Camera index mismatch')
    if cue!=55:
        return checks.match(row,frame,pair,previous)
    if previous!=(RESTORED if tick==0 else dict(RESTORED,closing=tick)):
        raise ValueError('Camera must continue from completed trip')
    base=checks.anchors(RESTORED,0)
    top=pair[0]
    for name,values in base.items():
        target=[c for x,y in zip(values[::2],values[1::2],strict=True) for c in native_pixel(x,y,tick)]
        if any(not math.isclose(a,b,rel_tol=0,abs_tol=.035) for a,b in zip(target,top[name],strict=True)):
            raise ValueError(('Check closing viewpoint',tick,name))
    # Non-camera fields and lower map must still match the independently
    # simulated return. Its journal must not contain another load or save.
    state=checks.match(RESTORED,frame,[dict(top,**base),pair[1]],RESTORED)
    if state['events'] or state['resident']!='ABC' or state['cells'][-1]!=0:
        raise ValueError('Restored opening must remain visible')
    return dict(state,cue=cue,cameraTick=tick)


def panel(rgb,row,pair,lang='ko'):
    cue,tick=key(row)
    if cue!=55:
        return guide.panel(rgb,row,pair,lang)
    if any(log['closing']!=tick+1 for log in pair):
        raise ValueError('Wrong closing camera')
    # Use actual positions from the two camera logs for the ore ring and map.
    result=guide.panel(rgb,RESTORED,pair,lang)
    for y,text in zip((0,492),FINAL[lang]):
        result.paste(guide.original.INK,(0,y,984,y+60))
        guide.original.label(ImageDraw.Draw(result),(492,y+28),text,36)
    return result


def prepare():
    plan=P/'plans/112.json'
    study=P/'trials/112-observation-v2.json'
    if sha(plan)!=PLAN or sha(study)!=NOTES or sha(P/'take112.py')!=SHA:
        raise ValueError('Recheck the mine lesson')
    spec=read(plan)
    if (spec['lines']!=read(study)['lines'] or spec['visualStudy']!=NOTES or
            {r['id']:int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')}
            !={**score.VIEWS,55:12}):
        raise ValueError('Wrong cameras for the locked script')
    for titles in FINAL.values():
        for title in titles:
            guide.validate(title)
    original,source,before=take.prepare()
    code=camera(source)
    data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows()).encode()
    if not data.startswith(before) or len(data.splitlines())!=original['count']+61:
        raise ValueError('Initial mine samples changed')
    info=dict(original=original,driver=sha(Path(__file__)),plan=PLAN,observation=NOTES,
              count=original['count']+61,source=take.pilot.digest(code),poses=take.pilot.digest(data))
    return info,code,data


if __name__=='__main__':
    info,_,_=prepare()
    print(info['count'],info['source'],info['poses'])
