"""Each cue samples an integer laboratory tick, separate from editorial phase."""

import wash196 as model

CUES=tuple(range(3,57))
VIEWS={i:i//3 for i in CUES}
KEYS=tuple((i,60) for i in CUES)
CLOCKS=((0,29,78,92),(0,16,29,30),(29,30,78,88),(78,78,78,78),
        (20,29,30,45),(0,10,60,60),(0,28,60,60),(60,60,60,60),
        (60,70,90,150),(0,8,16,29),(29,30,50,60),(60,90,96,105),
        (105,120,132,140),(140,150,155,160),(150,150,150,150),
        (160,180,195,237),(237,237,237,237),(269,282,291,330))
EXTRA={4:(1,10,20,40,50),8:(29,31),9:(29,31),10:(8,15,22,37,45,53),
       12:(29,31),14:(29,31),16:(29,31),19:(10,25,40,55),22:(15,45),
       24:(29,31),28:(14,15),29:(15,29,31,45),33:(29,31),35:(56,57),36:(57,59),
       39:(57,58),42:(56,57),45:(29,31),47:(15,45),49:(12,24,36,48),
       50:(8,20,44,54),51:(5,39),52:(12,45),54:(7,44),55:(17,50),56:(12,39,50)}


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Unknown cue or phase')
    v=VIEWS[i]
    a,b=CLOCKS[v-1][i%3:i%3+2]
    t=(a*(60-tick)+b*tick+30)//60
    if v<=5:
        mode=1 if v in (2,5) or v==4 and 30<=(i-12)*60+tick<150 else 2
    elif v<=9:
        mode=3 if v<=7 or i==24 and tick<30 else 4
    else:
        mode=0
    fine=v==15 and (i>45 or tick>=30) and not (i==47 and 15<=tick<45)
    triple=int(i==29 or i==28 and tick>=15)
    # One extra sweep over the wall after all 20 strips have already been cleared.
    repeat=((i-51)*60+tick)//9 if v==17 else 0
    brushes=[b for b in model.STAMPS.get(model.CASES[mode],()) if b.tick<=t]
    brushes.extend(model.RINSE[:repeat])
    ops=[[b.tick,int(b.surface==model.WALL),b.ink,b.x,b.v,b.rx,b.rv,b.degrees] for b in brushes]
    return dict(id=i,tick=tick,clock=t,view=v,run=mode,cell=5 if fine else 10,
                triple=triple,repeat=repeat,ops=[n for op in ops for n in op])


def poses():
    return [pose(i,t) for i in CUES for t in sorted({0,30,60,*EXTRA.get(i,())})]


def frame(r):
    if r!=pose(r['id'],r['tick']):
        raise ValueError('Unbound yard pose')
    return model.frame(model.CASES[r['run']],r['clock'],r['cell'])


def axis(r,f):
    if not r['triple']:
        return f['axis']
    gap=f['gapCm']
    centers=(100-gap,100,100+gap)
    return [int(sum(max(0,10-abs(x-c)/5) for c in centers)>=model.LIMIT-1e-10)
            for x in range(model.W+1)]


def sweep(r):
    if (not r['ops'] or r['ops'][-6] or
            not r['repeat'] and r['clock']-r['ops'][-8]>=3):
        return None
    wall=r['ops'][-7]==1
    return (r['ops'][-5],wall)


def diagram(r):
    return r['run']>=3
