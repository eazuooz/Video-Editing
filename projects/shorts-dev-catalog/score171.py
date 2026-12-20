"""A fixed real-time clock. Pauses and repeats change presentation, not the tests."""
import dodge171 as model

CUES=tuple(range(3,57))
VIEWS={i:i//3 for i in CUES}
KEYS=tuple((i,60) for i in CUES)
WINDOWS=(
    ('counter',68,72,81,90),('idle',48,54,60,64),('empty',48,54,56,58),
    ('empty',54,55,56,73),('empty',56,58,60,61),('empty',55,56,60,72),
    ('near',48,53,57,61),('near',61,62,64,66),('ready',55,59,60,62),
    ('ready',55,56,59,60),('ready',60,61,65,71),('counter',71,72,85,90),
    ('expired',60,70,83,84),('early',54,55,56,59),('early',59,60,60,62),
    ('early',62,65,71,75),('early',60,60,60,60),('ready',56,60,65,74))
EXTRA={3:(71,),4:(73,78),5:(87,89),7:(58,59),8:(61,63),14:(57,59,60,61,72),
       23:(58,60),25:(63,),26:(65,),27:(56,58),29:(61,),31:(57,58),
       34:(62,63,64),35:(66,),37:(73,75,78,81,84),38:(87,89),40:(81,82),
       44:(57,58),47:(61,),48:(63,64),49:(66,),50:(72,73,74),56:(66,73)}


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or tick not in range(61):
        raise ValueError('Unknown light gate cue or clock')
    v=VIEWS[i]
    name,*times=WINDOWS[v-1]
    a,b=times[i%3:i%3+2]
    t=(a*(60-tick)+b*tick+30)//60
    if i==53 and tick>=30:
        name='ready'
    z,dodge,tap=model.SETUPS[name]
    return dict(id=i,view=v,tick=tick,clock=t,scene=model.CASES.index(name),
                start=z,dodge=dodge or -1,tap=tap or -1,light=int(name!='empty'),
                inset=int(v in (7,8,9,11,15,16) and (61 if name=='near' else 60)<=t<=66))


def poses():
    out=[]
    for i in CUES:
        ts={0,30,60}
        if i==53:
            ts.update((29,31))
        for t in EXTRA.get(i,()):
            ts.add(next(k for k in range(61) if pose(i,k)['clock']==t))
        out.extend(pose(i,k) for k in sorted(ts))
    return out


def frame(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Clock or input mismatch')
    return model.frame(model.CASES[row['scene']],row['clock'])


def expected(row):
    f=frame(row)
    def val(k):
        return -1 if f[k] is None else int(f[k])
    fields=('firstHalo','damageAt','awardedAt','firedAt','age','protect','bonusWindow',
            'canPress','attackPress','replyLeft','body','halo','blocked')
    return dict(z=f['beaconCm'][2],gapMm=round(f['bodyGapCm']*10) if f['ringCm'] else 9999,
                angle=val('angle'),pulse=int(f['pulseCm'] is not None),**{k:val(k) for k in fields})


def project(x,y,z):
    return (540+1.12*x,378.72+.896*z-.672*(y-40))


def cell(tick):
    return 122+44*(tick-55)
