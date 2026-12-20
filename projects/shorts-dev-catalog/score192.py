"""Physical ticks in the independent courtyard; editorial phases run 0..60."""
import bell192 as model

CUES=tuple(range(3,57))
VIEWS={i:i//3 for i in CUES}
KEYS=tuple((i,60) for i in CUES)
RUNS=('free','select','select','switch','snap','switch',
      'free','orbit','orbit','approach','switch','switch',
      'switch','switch','switch','switch','switch','orbit')
CLOCKS=((0,0,26,35),(0,10,29,30),(10,29,30,110),
        (0,10,20,29),(29,30,45,60),(29,30,45,60),
        (0,0,60,60),(0,20,40,60),(60,60,85,120),(0,20,65,80),
        (29,60,80,100),(20,29,30,30),(20,29,30,45),
        (20,30,45,60),(20,29,30,30),(0,29,30,50),
        (60,80,99,100),(0,20,40,60))
EXTRA={4:(15,45),8:(29,31),10:(29,31),11:(43,44,45,46,54),
       14:(29,31),15:(29,31),19:(10,20,40,50),20:(15,45),
       22:(5,15,25,35,45,55),24:(15,45),25:(15,45),26:(15,45),
       28:(1,15,45),29:(15,45),30:(15,45,59),31:(19,21,40,59),
       33:(1,15,31,45),34:(15,45),35:(15,45),37:(29,31),40:(29,31),
       46:(29,31),48:(29,31),51:(15,45),53:(29,31),
       55:(15,45),56:(15,)}
INPUTS=('idle','right','left','forward','back')
PAD=(744,166,1036,282)
LOW=(44,562,358,898)
HIGH=(44,166,320,366)


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Unknown cue or phase')
    v=VIEWS[i]
    a,b=CLOCKS[v-1][i%3:i%3+2]
    clock=(a*(60-tick)+b*tick+30)//60
    # 0 deliberately hidden, 1 neutral, 2 color + shape, 3 shape alone.
    mark=0 if v==12 or v==4 and (i<14 or tick<30) else 1 if v<=13 else 3 if v==16 else 2
    return dict(id=i,tick=tick,view=v,run=model.CASES.index(RUNS[v-1]),clock=clock,mark=mark)


def poses():
    return [pose(i,t) for i in CUES for t in sorted({0,30,60,*EXTRA.get(i,())})]


def frame(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Unbound courtyard pose')
    return model.frame(model.CASES[row['run']],row['clock'])


def map_point(row,x,z):
    return ([88+.43*x,203-.43*z] if row['run']>=4 else [86+.57*x,626-.57*z])


def badge(row,f):
    if not row['mark'] or not f['focus']:
        return 0
    return 11 if row['mark']==1 else 12 if f['focus']=='A' else 13
