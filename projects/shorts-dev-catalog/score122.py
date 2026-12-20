"""The 122 railway laboratory. All work times are illustrative, never profiler data."""
from math import floor
import platform122 as model

CUES = ((4,5),(6,9),(10,12),(13,16),(17,20),(21,24),(25,26),(27,31),(32,35),
        (36,38),(39,41),(42,45),(46,49),(50,53),(56,58),(59,61),(62,65),(66,68))
VIEWS = {i:v for v,(a,b) in enumerate(CUES,1) for i in range(a,b+1)}
MODES = ('','route','route','allAtOnce','base','placing','spread','cold','cold','warm',
         'singleLine','singleLine','twoLines','destroy','reuse','long','long','short','corrected')
RUNS = model.report()
# Clock indices advance independently of the rendered frame rate.
RANGES = {36:(0,0),37:(1,1),38:(2,2),39:(0,2),40:(2,6),41:(6,7),
          42:(0,0),43:(1,1),44:(1,2),45:(2,7),56:(0,0),57:(0,0),58:(0,0),
          59:(0,3),60:(3,8),61:(8,9),62:(0,3),63:(3,5),64:(5,5),65:(5,5),
          66:(-2,0),67:(0,4),68:(4,5)}
EXTRA = {4:(0,60),5:(0,60),7:(0,29,30,60),8:(0,30,60),10:(0,60),11:(0,13,14,20,27,28,29,60),
         14:(0,60),17:(0,60),19:(0,12,24,36,48,60),22:(0,29,30,60),23:(0,60),
         25:(0,60),26:(0,29,30,60),27:(0,60),29:(0,60),33:(0,60),
         34:(0,29,30,60),35:(0,60),45:(54,59),50:(0,29,30,60),
         51:(0,15,29,30,45,60),53:(0,29,30,60)}
KEYS = ((4,0),(7,60),(11,27),(11,29),(16,30),(18,30),(19,60),(22,30),
        (24,30),(25,30),(28,30),(31,30),(33,30),(35,30),(39,30),(41,60),
        (45,48),(45,60),(49,30),(50,30),(51,0),(52,30),(53,30),(57,30),
        (60,36),(60,60),(61,60),(63,30),(64,30),(66,60),(67,60),(68,60))


def pose(i,tick):
    if type(i) is not int or type(tick) is not int or i not in VIEWS or not 0<=tick<=60:
        raise ValueError('Expected railway cue and integer tick in 0..60')
    v,t = VIEWS[i],tick/60
    mode = MODES[v]
    a,b = RANGES.get(i,(0,0))
    index = floor(a+(b-a)*t+.5)
    hidden = 8 if v in (15,16) else 4 if v>=17 else 0
    early = 2 if v==18 else 0
    route = (-14+3*t if i==4 else -11+t if i==5 else -10 if i==6 else
             -10+8*t if i==7 else -2+4*t if i==8 else 2.)
    ms = 10*t if i==10 else 10+30*t if i==11 else 40.
    if v==5:
        index = int(t>=.5) if i==17 else 1 if i==18 else 1+floor(5*t+.5) if i==19 else 6
    if v==6:
        index = 0 if i==21 else int(t>=.5) if i==22 else 1+int(t>=.5) if i==23 else 2
    if v==7:
        index = 0 if i==25 else 1+int(t>=.5)
    if v==9:
        index = 0 if i<=33 else 1+int(t>=.5) if i==34 else 3
    if v==13:
        index = i-46
    if v==14:
        index = 0 if i==50 else 1+int(t>=.5) if i==51 else 3
    return dict(id=i,tick=tick,view=v,mode=mode,index=index,route=route,ms=ms,
                stow=i in (50,53) and tick>=30,hidden=hidden,early=early)


def pilot():
    for i in VIEWS:
        ticks = {30,*EXTRA.get(i,())}
        a,b = RANGES.get(i,(0,0))
        if b>a:
            ticks.update(round(60*k/(b-a)) for k in range(b-a+1))
        for tick in sorted(ticks):
            yield pose(i,tick)


def expected(r):
    if r!=pose(r['id'],r['tick']):
        raise ValueError('Unknown railway pose')
    i,v,k,m = r['id'],r['view'],r['index'],r['mode']
    x = -4.
    lag = 0.
    built=base=placements=mesh=changes=created=reused=stored=done=missing=0
    covered=show=active=False
    ids=[]
    if v<=2:
        x = r['route']
        built = 6 if x>=-10 else 0
        show = x>=-6
    elif v==3:
        # Stretch one illustrative hitch in time. Never discard a real frame.
        ms=r['ms']
        lag=ms-float(model.FRAME_MS) if float(model.FRAME_MS)<=ms<24 else 0.
        x = -6+(ms-lag)*.24
        built = 6 if ms>=24 else 0
        base,placements=12,6
    elif v in (4,5):
        base=12 if i>=16 else 0
        built=placements=k
    elif 6<=v<=9:
        w=RUNS[m][k]
        built,placements,mesh=w['built'],len(w['placed']),w['mesh']
        base=w['ms']-2*placements-mesh
        x=-9+3*w['frame']
    elif 10<=v<=12:
        path=RUNS[m][:k+1]
        active=path[-1]['active']
        x=-path[-1]['distance']
        changes=sum(p['changed'] for p in path)
        built=6 if active else 0
    elif v in (13,14):
        visit=RUNS[m][k]
        created,reused=visit['created'],visit['reused']
        ids=visit['ids']
        built,stored=(0,6) if r['stow'] else (6,0)
        x=7 if stored else -3+6*r['tick']/60
    else:
        step=RUNS[m][k+r['early']]
        done=step['completed']
        covered,show,missing=step['underCover'],step['showNext'],step['missingAtExit']
        x=(k-.5)*16/r['hidden']
    total=base+2*placements+mesh
    return dict(front=x,reference=x+lag*.24,lateMs=lag,trees=built,base=base,placed=placements,
                mesh=mesh,total=total,late=total>model.FRAME_MS,active=active,changes=changes,
                created=created,reused=reused,stored=stored,ids=ids,completed=done,covered=covered,
                showNext=show,missing=missing,zone='A' if x<-6 else 'B' if x<6 else 'C')


def map_x(r,position):
    center,width = (9,43) if r['view']>=15 else (-2,40) if r['view']<=2 else (-4,36)
    return 540+(position-center)*1080/width


def map_marks(r,q):
    return [map_x(r,x) for x in (q['front'],q['reference'],0,-10,-12,-6,6,16,-8)]
