"""201. Coupled clock, lane geometry and planted-foot rig for each named test."""
import math
import aisle201 as model

MODEL=model.report()
VIEWS={i:i//3 for i in range(3,57)}
CASES=('ordinary','ordinary','ordinary','ordinary','haul','haul','haul','stop','stop',
       'queue','gather','return','walkthrough','walkthrough','wall','air','air','haul')
CLOCK=((0,10,20,30),(30,50,65,70),(70,75,84,92),(92,96,100,106),
       (0,28,55,70),(70,71,80,84),(84,98,124,168),(70,80,83,84),(84,85,94,98),
       (0,32,52,56),(0,56,84,168),(0,56,84,168),
       (56,75,76,104),(104,131,132,188),(0,40,63,69),
       (0,35,70,84),(84,90,96,102),(84,84,84,105))
KEYS=tuple((i,t) for i in VIEWS for t in ((0,60) if i in (18,21,26,27,34,37,40,43,47,50) else (60,)))
CYAN,GOLD,GUARD=0x55f0ed,0xffc54c,0xdba6ff
SCALE=176
ROW=798
SIGNS=(204,265)


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected warehouse cue and progress 0..60')
    v=VIEWS[i]
    begin,end=CLOCK[v-1][i%3:i%3+2]
    k=begin+((end-begin)*tick+30)//60
    return dict(id=i,view=v,tick=tick,clock=k,scene='ordinary' if i==54 else CASES[v-1])


def gait(distance,settle):
    """Grid steps along the facing direction. During stance, local displacement
    cancels centre travel. A stop lands the remaining foot without sliding it.
    """
    out=[]
    for side in range(2):
        phase=(distance+10*side)%20
        t=max(0.,(phase-10)/10)
        forward=(5-phase+20*t*t*(3-2*t))/40
        lift=.075*math.sin(math.pi*t)**2*min(1.,max(0.,settle/3))
        out.extend([forward,lift])
    return out


def unit(scene,k,r):
    j,kind,x=r['id'],r['kind'],r['xyz'][0]
    facing=-1 if j or scene=='return' else 1
    n=round(x*40)
    travel=84+n*facing
    until=dict(ordinary=70,stop=98,queue=56,wall=64).get(scene,168)-k
    if scene=='walkthrough':
        until=56-k if k<76 else min(k-76,188-k)
    feet=gait(travel,until) if kind=='worker' else [0.]*4
    return dict(kind=kind,job=r['order'],x=x,vx=r['vx'],height=r['xyz'][1],facing=facing,
                cargo=r.get('cargo',False),ignore=r.get('ignoresUnits',False),
                rgb=GUARD if kind=='guard' else CYAN if facing==1 else GOLD,feet=feet)


def state(row):
    case,k=row['scene'],row['clock']
    f=model.frame(case,k)
    air=case=='air'
    units=[unit(case,k,u) for u in f['units']]
    return dict(units=units,air=air,wall=case=='wall',test=f['testUnits'],
                block=f.get('block','none'),gap=-1. if f.get('gap') is None else f['gap'],
                overlap=f.get('overlapping',False),recovering=f.get('recovering',False),
                targets=f.get('targets',[]),aligned=len(units)>1 and units[0]['x']==units[1]['x'])


def poses():
    rows=[]
    for i in VIEWS:
        seen=set()
        for t in range(61):
            r=pose(i,t)
            k=r['clock']
            dense=(55<=k<=57 or 63<=k<=65 or 69<=k<=71 or 75<=k<=77 or 83<=k<=85 or
                   97<=k<=99 or 103<=k<=105 or 131<=k<=133 or 167<=k<=168)
            if t in (0,30,60) or k not in seen and (dense or k%4==0):
                rows.append(r)
            seen.add(k)
    return rows
