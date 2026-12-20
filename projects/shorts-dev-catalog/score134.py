"""Printer cue time is local to a spoken line. Clock is actual model time at 60 Hz."""
from functools import lru_cache
import dots134 as m

MODEL = m.report()
CUES = tuple(tuple(range(j,j+3)) for j in (3,6,9,12,15,18,22,25,28,31,34,37,40,44,47,50,53))
VIEWS = {i:v for v,cues in enumerate(CUES,1) for i in cues}


@lru_cache(None)
def page(case,sheet):
    return m.trial(case,sheet)


def u(mm):
    return round(1000*mm)


def pose(i,tick):
    """Use integer micrometres so the same marks survive Unity JSON round trips."""
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a demo cue and an integer tick in [0,60]')
    v=VIEWS[i]
    def motion(a,b):
        return a+round((b-a)*max(0,min(tick-5,45))/45)

    case='fixed0'
    s,t=0,0
    scale,origin=13,171
    # Replay completed sheets in sequence. The counter is cumulative, but
    # the upper view shows only the current sheet, including its own jitter.
    def sequence(a,b,name=case):
        end=m.duration(page(name,0))
        time=motion(a*end,b*end)
        j=min((time-1)//end,4) if time else 0
        return j,time-j*end
    if v in (1,17):
        s=int(i in (5,54,55))
        t=0 if i==3 else 5 if i in (53,55) else motion(0,5)
        scale,origin=66,335
    elif v==2:
        t={6:motion(0,35),7:motion(35,130),8:motion(130,200)}[i]
    elif v==3:
        s,t=sequence(1,2) if i==9 else sequence(2,5) if i==10 else (4,200)
    elif v==4 or i==15:
        scale,origin=5,335
        if i==12 or (i==13 and tick<22):
            s,t=4,200
        else:
            case='changed0'
            s,t=(0,200) if i==13 else sequence(1,5) if i==14 else (4,200)
    elif v in (5,6):
        scale,origin=4,402
        if i==16:
            t=motion(0,200)
        else:
            case='fixed100' if i==17 else 'changed100' if i<=19 else 'recalibrated'
            s,t=sequence(0,5) if i in (17,20) else (1,motion(0,115)) if i==18 else sequence(2,5)
            if i==19 and tick<20:
                s,t=1,115+round(85*tick/19)
            elif i==19:
                # Start the remaining three sheets after the second finishes.
                time=400+round(600*(min(tick,55)-20)/35)
                s=min(4,(time-1)//200)
                t=time-s*200
    elif v in (7,8):
        scale,origin=27,259
        t={22:motion(0,25),23:25,24:motion(25,35),25:motion(35,45),
           26:motion(45,55),27:55}[i]
    elif 9<=v<=13:
        scale,origin=13,171
        if i<=30:
            s,t=sequence(0,2) if i==28 else sequence(2,5) if i==29 else (4,200)
        elif i<=33:
            case='fixed75'
            s,t=sequence(0,1) if i==31 else sequence(1,5) if i==32 else (4,200)
        elif i<=39:
            case='fixed100'
            s,t=sequence(0,1) if i==34 else sequence(1,5) if i==35 else (4,200)
            if i>=38:
                scale,origin=(motion(13,66),motion(171,335)) if i==38 else (66,335)
        else:
            scale,origin=66,335
            case='noSpread100' if i<42 or tick<22 else 'fixed100'
            s,t=sequence(0,5) if i==40 else (4,200)
    elif v in (14,15,16):
        scale,origin=(16,183) if v==16 else (22,335)
        case='short' if v==14 or i==50 else 'full'
        if i<=49:
            t={44:motion(0,35),45:motion(35,50),46:motion(50,51),
               47:motion(0,35),48:motion(35,68),49:motion(68,69)}[i]
        else:
            s,t=sequence(0,5,case) if i<=51 else (4,m.duration(page(case,4)))

    state=m.frame(page(case,s),t)
    counts=[(1 if v in (1,17) else m.DOTS)]*s+[state['total']]+[0]*(4-s)
    marks=[d for j,n in enumerate(counts) if n for d in page(case,j)[:n]]
    small=i==37 and tick>=22 or 38<=i<=42
    return dict(id=i,view=v,tick=tick,clock=t,caseName=case,sheet=s,counts=counts,
                xs=[u(d['x']) for d in marks],zs=[u(d['z']) for d in marks],
                centersX=[u(d['center'][0]) for d in marks],
                centersZ=[u(d['center'][1]) for d in marks],
                x=u(state['x']),y=u(state['y']),z=u(state['z']),
                rawX=u(state['drift'][0]),rawZ=u(state['drift'][1]),
                stamp=state['contact'] or 0,scale=scale,origin=origin,
                ring=1200 if small else 6000,reach=int(24<=i<=27),
                path=int(7<=i<=20),cross=int(i<36 or i>=44),
                correction=int(i in (17,18,19,20,32,33,34,35)))


def hits(p):
    return [x*x+z*z<=p['ring']**2 for x,z in zip(p['xs'],p['zs'],strict=True)]


_EXTRA = {4:(24,),5:(24,),6:(12,24),7:(16,),10:(20,35),
          13:(21,22),14:(16,27,39),17:(14,23),
          18:(10,20),19:(19,20,44),20:(14,23),
          24:(15,),25:(42,),26:(16,32,41,48,50),
          28:(13,),29:(20,),31:(19,),32:(16,27,39),
          34:(13,45),35:(16,27,39),37:(21,22),38:(15,45),40:(14,32,42),
          42:(21,22),44:(12,24,38),45:(35,44,50),46:(27,28),
          47:(12,24,38),48:(19,26,35,43,50),49:(27,28),50:(14,32),51:(14,32)}
KEYS = ((3,0),(4,60),(5,60),(6,60),(7,30),(8,60),(9,60),(10,60),
        (12,60),(13,60),(14,60),(16,30),(17,60),(18,30),(19,60),(20,60),
        (23,60),(24,60),(25,60),(26,30),(26,60),(27,60),(28,30),(30,60),
        (31,30),(32,30),(33,60),(34,30),(36,60),(37,60),(39,60),(40,30),
        (41,60),(42,60),(44,60),(45,60),(46,60),(47,60),(48,60),(49,60),
        (50,60),(52,60),(53,60),(55,60))


def poses():
    return [pose(i,t) for i in VIEWS for t in sorted({0,30,60,*_EXTRA.get(i,())})]
