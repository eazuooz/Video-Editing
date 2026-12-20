"""Physical ticks to sample. GPU brush history must include the ticks between them."""
import mow183 as model

CUES=tuple(range(3,57))
VIEWS={i:i//3 for i in CUES}
KEYS=tuple((i,60) for i in CUES)
CLOCKS=((0,62,126,187),(0,10,20,29),(29,30,62,126),(29,47,52,102),
        (102,115,126,136),(29,62,72,126),(62,72,126,187),(187,222,252,284),
        (284,299,316,330),(0,62,126,188),(188,228,284,330),
        (0,15,29,30),(30,40,55,60),(60,70,78,89),(89,90,120,150),
        (150,180,204,222),(222,240,262,300),(30,126,188,284))
EXTRA={3:(15,45),4:(20,40),5:(1,32),9:(29,),10:(15,43),11:(20,40),
       12:(56,),13:(29,),14:(1,23,46),18:(43,56),19:(53,),20:(22,44),21:(53,),
       22:(18,40),23:(1,32),24:(2,16,45),25:(15,42),26:(15,45),27:(4,),28:(35,),
       30:(29,54),31:(35,),32:(59,),33:(10,45),34:(20,47),35:(10,43),
       38:(29,),39:(6,),40:(10,50),41:(48,),45:(29,),46:(15,58),47:(15,58),
       48:(15,58),50:(4,56),51:(4,),54:(13,47),55:(1,31,59),56:(13,40,55)}
BENT=((90,74),(90,86),(90,90))


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Unknown cue or phase')
    v=VIEWS[i]
    a,b=CLOCKS[v-1][i%3:i%3+2]
    scene=2 if 12<=v<=17 else int(v==6)
    return dict(id=i,tick=tick,view=v,scene=scene,clock=(a*(60-tick)+b*tick+30)//60,
                feed=int(v==18),bent=int(v==5))


def poses():
    return [pose(i,t) for i in CUES for t in sorted({0,30,60,*EXTRA.get(i,())})]


def frame(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Unbound lawn pose')
    return model.frame(model.CASES[row['scene']],row['clock'])


def probes(row):
    return model.SNOW_PROBES[2::-1] if row['scene']==2 else BENT if row['bent'] else model.PROBES


def readings(row):
    m=frame(row)['mask']
    read=model.depression_cm if row['scene']==2 else model.grass_cm
    return [int(read(m,x,z)) for x,z in probes(row)]


def project(x,y,z):
    return [156+x*3,700-1.8*(z-96)-2.4*y]


def monitor(x,z):
    return [62+x,412-z]
