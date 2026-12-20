"""Compare independently scheduled Unity motion, camera and visible surface tags to turns132."""
from math import hypot, isfinite

import score132 as score
import turns132 as model


def mask(ids):
    return sum(1<<i for i in ids)


def expected(row):
    if row!=score.pose(row['id'],row['tick']) or any(type(v)!=int for v in row.values()):
        raise ValueError('Unexpected drill shot')
    mode,k=row['mode'],row['clock']
    summary=model.CASES[score.CASES[mode]]
    turns=score.schedule(mode)
    order=[s['id'] for s in turns]
    sorted_turns=sorted(turns,key=lambda t:t['id'])
    state=score.snapshot(mode,k)
    robots=state['robots']
    cells=score.meter(row)
    badge=[score.project(r['x'],1.16,r['z']) for r in robots]
    pads=[score.project(r['tipX'],.58,r['tipZ']) for r in robots]
    contact=[r['id'] for r in robots if abs(hypot(r['tipX'],r['tipZ'])-model.PAD)<1e-5]
    return dict(mode=mode,clock=k,slots=summary.get('slots',0),budget=summary.get('budget',0),
                spent=state['spent'],total=state['total'],points=state['points'],end=model.duration(turns),
                permits=mask(state['holders']),queue=mask(state['queue']),hits=mask(state['hits']),
                grants=mask(state['grants']),releases=mask(state['releases']),contacts=mask(contact),
                interrupted=mask(t['id'] for t in turns if t['interrupted'] and t['end']<=k),
                order=order,starts=[t['start'] for t in sorted_turns],ends=[t['end'] for t in sorted_turns],
                hitTimes=[t['hit'] if t['hit'] is not None else -1 for t in sorted_turns],
                cells=[max(-1,x) for x in cells],
                x=[r['x'] for r in robots],z=[r['z'] for r in robots],
                arms=[r['extension'] for r in robots],
                tipX=[r['tipX'] for r in robots],tipZ=[r['tipZ'] for r in robots],
                badgeX=[p[0] for p in badge],badgeY=[p[1] for p in badge],
                padX=[p[0] for p in pads],padY=[p[1] for p in pads])


def lanes(row):
    result=score.summary_rows(row)
    chart=score.chart(row['view'])
    for lane in result:
        hits=[t for t in score.schedule(lane['mode']) if 0<=t['hit']<=row['clock']]
        length=0. if chart==3 else lane['points']*600./(75 if chart==1 else 125)
        lane.update(ids=[r['id'] for r in hits]+[0]*(8-len(hits)),
                    times=[r['hit'] for r in hits]+[0]*(8-len(hits)),length=length)
    return result


def compare(actual,want,key):
    if isinstance(want,list):
        if not isinstance(actual,list) or len(actual)!=len(want):
            raise ValueError((key,'length'))
        for j,(a,b) in enumerate(zip(actual,want)):
            compare(a,b,f'{key}[{j}]')
    elif isinstance(want,dict):
        if not isinstance(actual,dict) or set(actual)!=set(want):
            raise ValueError((key,'fields'))
        for field,value in want.items():
            compare(actual[field],value,key+'.'+field)
    elif type(want) is float:
        if type(actual) not in (int,float) or not isfinite(actual) or abs(actual-want)>.001:
            raise ValueError((key,actual,want))
    elif type(actual)!=type(want) or actual!=want:
        raise ValueError((key,actual,want))


def assess(row,i,trace,report):
    if report['hz']!=60 or report['robotCount']!=8 or report['targetRadius']!=model.PAD:
        raise ValueError('Wrong reference model')
    compare(trace['pose'],row,'pose')
    compare(trace['frame'],i,'frame')
    board=score.chart(row['view'])
    compare(trace['chart'],board,'chart')
    want=expected(row)
    compare(trace['drill'],want,'drill')
    compare(trace['lanes'],lanes(row),'board')
    pixels,safe=trace['pixels'],trace['safe']
    if (trace['orientation'] not in (-1,1) or len(pixels)!=80 or len(safe)!=80
            or sum(pixels)!=1080**2 or sum(safe)!=1024*780
            or any(type(a)!=int or type(b)!=int or not 0<=a<=b for a,b in zip(safe,pixels))):
        raise ValueError('Invalid native coverage')
    flags=[]
    def check(accepted,reason):
        if not accepted:
            flags.append([i,row['view'],reason])
    if board:
        for n,lane in enumerate(trace['lanes']):
            check(safe[75+n]>4500,f'Missing comparison {n}')
            check(pixels[75+n]==safe[75+n],f'Clipped chart {n}')
        check(safe[78]>=600,'Missing axis')
    else:
        check(safe[2]>360,'Missing imported marker')
        check(safe[3]>350,'Target hidden')
        check(min(safe[4],safe[5])>600,'Robot body missing')
        for n in range(8):
            active=bool(want['permits']&(1<<n))
            contact=bool(want['contacts']&(1<<n))
            check(safe[16+n]>=450 and pixels[16+n]==safe[16+n],f'Robot number {n+1}')
            check(safe[40+n]>=3500,f'Request order {n+1}')
            check((safe[24+n]>=300) if active else safe[24+n]==0,f'Permit {n+1}')
            check((safe[32+n]>=210) if contact else safe[32+n]==0,f'Contact {n+1}')
            if contact:
                check(safe[8 if model.kind(n)=='heavy' else 7]>80,'Striker hidden')
        owners=score.meter(row)
        for j in range(9):
            tags=[48+j,57+j,66+j]
            owner=owners[j] if j<len(owners) else None
            chosen=None if owner is None else tags[0 if owner>=0 else 1 if owner==-1 else 2]
            check(all((safe[t]>=3000 and safe[t]==pixels[t]) if t==chosen else pixels[t]==0
                      for t in tags),f'Wrong capacity display {j+1}')
    return dict(frame=i,id=row['id'],view=row['view'],clock=row['clock'],
                case=score.CASES[row['mode']],held=want['permits'],contact=want['contacts'],
                hits=want['hits'],spent=want['spent'],score=want['points'],total=want['total'],
                pillarPixels=safe[2],rosterPixels=safe[40:48],lanes=trace['lanes']),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Orientation changed')
    def read(i,t):
        return trace[ids[i,t]]['drill']
    for a,b,reason in [((6,60),(7,60),'simultaneous impact'),((13,60),(14,60),'handoff'),
                       ((19,60),(20,60),'last permit'),((26,60),(29,60),'different first three'),
                       ((33,30),(34,30),'preview of 2 and 5 slots'),((39,60),(40,60),'returned capacity'),
                       ((52,30),(57,30),'first two seconds and finish'),
                       ((61,55),(61,60),'cancellation'),((64,60),(65,60),'replacement')]:
        if hashes[f'{ids[a]:05}.png']==hashes[f'{ids[b]:05}.png']:
            flags.append([a,b,reason])
    def values(i):
        return [lane['points'] for lane in trace[ids[i,30]]['lanes']]
    measured=dict(firstHit=values(31),twoSeconds=values(52),all=values(57),
                  completionTicks=[x['end'] for x in trace[ids[57,30]]['lanes']],
                  maxWait=read(20,60)['starts'][7],release=read(61,60)['releases'],
                  handoff=read(61,60)['grants'],replacement=read(65,60)['points'])
    compare(measured,dict(firstHit=[30,75],twoSeconds=[45,70,90],all=[125,125,125],
            completionTicks=[360,240,180],maxWait=420,release=1,handoff=2,replacement=10),'comparison')
    return measured
