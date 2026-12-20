"""Two rig tracks. The one-point cap is a separate, explicitly labelled trial."""
import pulse189 as model

MODEL=model.report()
BASE=(345,735)
VIEWS={i:i//3 for i in range(3,57)}
TRIALS=('hide:none hide:none','hide:shelter walk:shelter','hide:trigger remote:trigger',
        'remote:trigger advance:trigger','remote:touch advance:touch','walk:touch advance:touch',
        'short:touch advance:touch','advance:counter late:counter',
        'advance:counter advance:counter','advance:counter late:counter',
        'advance:counter late:counter','remote:counter advance:counter',
        'advance:touch delay:touch','advance:touch delay:touch',
        'hide:none walk:none','hide:none walk:none','remote:trigger advance:touch',
        'advance:touch delay:touch')
CLOCK=((0,0,0,12),(0,20,45,60),(0,30,55,60),(0,30,60,68),(0,20,55,60),
       (0,48,60,66),(58,59,60,67),(0,12,30,44),(44,50,59,60),(0,10,30,59),
       (59,60,61,70),(0,40,60,65),(0,20,36,45),(45,55,60,105),
       (0,45,60,80),(80,81,110,120),(0,30,60,72),(45,60,105,120))
KEYS=tuple((i,t) for i in VIEWS for t in ((0,60) if i in (4,21,30,33,39,48)
                                        else (53,60) if i==41 else (55,60) if i==50 else (60,)))
# Upper and lower health cells, horizontally aligned over the test track.
HPX=(333,391,449,507,565)
FILL,GAIN,LOSS,EMPTY=0x5ff2bd,0xc1ff6a,0xff963e,0x36516a
EYE=0xffeca5


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a robot cue and integer progress 0..60')
    v=VIEWS[i]
    a,b=CLOCK[v-1][i%3:i%3+2]
    k=a+((b-a)*tick+30)//60
    return dict(id=i,view=v,tick=tick,clock=k,trials=TRIALS[v-1].split())


def added_trial(view,j):
    return view==9 and j==1 or view in (10,11,12)


def state(row,j):
    v,t=row['view'],row['clock']
    route,rule=row['trials'][j].split(':')
    kind='spark' if v in (13,14,18) else 'shrink' if v in (15,16) else 'steady'
    f=model.frame(route,rule,t,kind)
    env=f['field']
    before=row['id']==3
    limit=1 if added_trial(v,j) else model.LOSS
    raw=model.CAP if before else f['hp']
    paid=min(f['healed'],limit)
    hp=raw-f['healed']+paid
    # Orange means health lost at the opening impact, not a promise to repay
    # both points. Unpaid slots turn slate on success or at expiry.
    orange=0 if before or paid or t>60 or f['penalty'] else 2
    return dict(route=route,rule=rule,pressure=kind,before=before,x=f['x'],
                moving=f['moving'],covered=f['covered'],gap=f['gap'],off=f['off'],
                command=f['command'],beam=-1 if f['beam'] is None else f['beam'],
                radius=env['radius'] or 0.,inside=env['inside'],pulse=env['pulse'],
                hit=not before and (t==0 or bool(env['loss'])),penalty=f['penalty'],
                rawHp=raw,maxAward=limit,rawGain=f['healed'],gain=paid,hp=hp,orange=orange,
                age=-1 if f['rewardAge'] is None else f['rewardAge'],
                remaining=f['remaining'],eligible=rule=='counter' and f['windowOpen'])


def cells(r):
    return [FILL]*(r['hp']-r['gain'])+[GAIN]*r['gain']+[LOSS]*r['orange']+[
        EMPTY]*(model.CAP-r['hp']-r['orange'])


def camera(row):
    # Exact horizontal projection. The elevated angle preserves the tangent.
    return (705.,400.,3.25) if row['view']==7 else (412.,141.,0.)


def project(row,j,x,y=.6,z=0.):
    center,scale,origin=camera(row)
    return center+scale*(x-origin),BASE[j]+20-scale*(.94*(y-.6)+.34117444*z)


def poses():
    rows=[]
    for i in VIEWS:
        previous=None
        for t in range(61):
            row=pose(i,t)
            k=row['clock']
            dense=(k<=6 or 42<=k<=47 or 56<=k<=66 or 78<=k<=82 or 102<=k<=108 or k>=117)
            if (k!=previous and (dense or k%3==0)) or t in (0,30,60) or (i,t) in KEYS:
                rows.append(row)
            previous=k
    return rows
