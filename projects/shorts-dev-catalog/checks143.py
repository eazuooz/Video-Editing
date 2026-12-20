"""Physical toe contact, camera projections and traced cells, checked separately."""
from functools import lru_cache

import trace143 as m
import score143 as score


def controlled():
    """Measure last contact, apex and landing, including the one-frame substitution."""
    runs=[]
    for kind in ('keys','swap','missed'):
        path=[score.rig(kind,t) for t in range(61)]
        air=[t for t,q in enumerate(path) if min(q['nearToe'][1],q['farToe'][1])>4]
        runs.append((air[0]-1,max(range(61),key=lambda t:path[t]['hip'][1]),air[-1]+1))
    return dict(original=list(m.KEYS),oneChange=list(score.SWAP),threeChanges=list(m.MISSED),
                **{k:list(r) for k,r in zip(('lastContact','apex','landing'),zip(*runs))})


def validate_pose(row):
    assert row==score.pose(row['id'],row['tick'])
    assert all(type(n)==int for v in row.values() for n in (v if type(v)==list else [v]))
    assert len(row['upper'])==len(row['lower'])==57
    assert len(row['pin'])==2 and row['clock'] in range(61)
    assert row['b']!=2
    if 2<=row['lens']<=4:
        assert len(row['marksA'])==len(row['marksB'])==7
        assert row['marksB']==list(m.KEYS)
    assert not row['align'] or row['b'] in (4,5)


@lru_cache(None)
def cells(kind,t):
    f=m.frame(kind,t)
    original=m._silhouette(m._kind(kind),t)
    strong=sum(value>=128 for value in m.faint_sheet(original).values())
    spans=f['spans']
    return dict(offsetX=f['sheetOffset'][0],offsetY=f['sheetOffset'][1],
                white=f['white'],body=len(original),strong=strong,
                restored=f['white']-strong if kind=='restored' else 0,
                noise=0,endColumn=spans[-1][2]-1,floorWhite=f['floorPixels'],
                spans=[(y<<16)|(a<<8)|b for y,a,b in spans])


def expected(row,model):
    assert model['sheet']==dict(width=128,height=96,cmPerCell=2,floor=88,left=-76,pin=[10,8])
    t=row['clock']
    a,b=[score.KINDS[row[k]] for k in ('a','b')]
    exp=dict(cells(b,t))
    exp['spans']=exp['spans'][:]
    for kind,tag in [(a,'A'),(b,'B')]:
        j=score.rig(kind,t)
        exp['hip'+tag]=round(j['hip'][1]*score.UNIT)
        exp['sole'+tag]=round((j['nearToe'][1]-4)*score.UNIT)
    assert not row['align'] or exp['endColumn']==47+exp['offsetX']
    return exp


def lens(row,lane):
    k=row['lens']
    if k>=6 or lane not in (0,1) or lane and k not in (2,3,4):
        raise ValueError('No mechanical view at that position')
    floorOffset=lane*384
    return ((358,818,4.1),(485,775,14),(500,462+floorOffset,14),
            (462,501+floorOffset,1.82),(-585,478+floorOffset,12.5),
            (273-row['upper'][0]*3.5/score.UNIT,804,3.5))[k]


def foot(row,lane):
    x,floor,scale=lens(row,lane)
    rig=score.rig(score.KINDS[row['a' if lane==0 else 'b']],row['clock'])
    u,v,_=rig['nearToe']
    return dict(right=x+(u+4)*scale,bottom=floor-(v-4)*scale,floor=floor,
                edge=x+(64 if row['lens']==4 or rig['hip'][0]>=45 else 26)*scale)


def visible(row,exp):
    k=row['lens']
    need={7:70}
    if k<=5:
        for lane in range(2 if k in (2,3,4) else 1):
            scale=lens(row,lane)[2]
            need[1+2*lane]=400 if k in (1,2,4) else 800
            need[2+2*lane]=int(78*scale*scale)
            need[18+lane]=int(42*scale*scale)
            need[5+lane]=700
            if k!=5:
                need[15+lane]=230
        if k in (2,3):
            need[8]=6500
        if row['ruler']:
            need[17]=1300
        if row['measure'] and exp['soleA']>0:
            need[12]=250
    if k>=5:
        need[9]=5000
        if row['refill']:
            need[10]=900
        if row['faint']:
            need[11]=600
        if row['align']:
            need[13]=800
        if row['showSpeck']:
            need[14]=130
        if row['id']==35 or k==6 and row['b']==6 and not row['faint']:
            need[12]=290
    return need


def same(a,b):
    if isinstance(b,dict):
        return type(a)==dict and set(a)==set(b) and all(same(a[k],v) for k,v in b.items())
    if isinstance(b,list):
        return type(a)==list and len(a)==len(b) and all(same(q,r) for q,r in zip(a,b))
    return type(a)==type(b) and a==b


def assess(row,i,trace,report_model):
    validate_pose(row)
    exp=expected(row,report_model)
    issues=[]
    for key,value in dict(frame=i,pose=row,**exp).items():
        if not same(trace.get(key),value):
            issues.append([i,'Measurement mismatch',key])
    if trace.get('orientation') not in (-1,1):
        issues.append([i,'Uncalibrated orientation'])
    bounds={}
    pixels,safe=trace['pixels'],trace['safe']
    arrays=[trace[k] for k in ('left','top','right','bottom')]
    if (any(len(a)!=20 or any(type(q)!=int for q in a) for a in [pixels,safe,*arrays])
            or sum(pixels)!=1080**2 or sum(safe)!=1024*780 or min(pixels+safe)<0
            or pixels[1:]!=safe[1:]):
        issues.append([i,'Invalid masks or overlap with guide'])
        return exp,issues
    need=visible(row,exp)
    allowed=set(need)
    # Matched views may show one or both platform edges on each side of
    # the split, depending on horizontal pan. The print bench uses one lip.
    if row['lens']==5:
        allowed.update((6,15,16))
    if row['lens']==6:
        allowed.update((6,16))
    for tag in range(1,20):
        if safe[tag]<need.get(tag,0) or tag not in allowed and safe[tag]:
            issues.append([i,'Visibility',tag,safe[tag],need.get(tag,0)])
        if safe[tag]:
            x,y,r,b=bounds[tag]=[a[tag] for a in arrays]
            if not (28<=x<=r<1052 and 150<=y<=b<930 and (r-x+1)*(b-y+1)>=safe[tag]):
                issues.append([i,'Bad bounds',tag,bounds[tag]])
    k=row['lens']
    if k<=5:
        for lane in range(2 if k in (2,3,4) else 1):
            tag=2+2*lane
            pos=foot(row,lane)
            if tag in bounds:
                x,y,r,b=bounds[tag]
                if abs(b+1-pos['bottom'])>1.5 or abs(r+1-pos['right'])>1.5:
                    issues.append([i,'Toe position',tag,bounds[tag],pos])
            if k in (1,2,4) and 15+lane in bounds:
                x,y,r,b=bounds[15+lane]
                if abs(y-pos['floor'])>1 or abs((x if k==4 else r+1)-pos['edge'])>1:
                    issues.append([i,'Ledge position',lane,bounds[15+lane],pos])
    if k in (5,7):
        # Integer-scale 7x7 cells, no filtering or alpha blending. Hidden
        # contours are counted only when actually displayed in the preview.
        for tag,count in ((9,exp['strong'] if row['refill'] else exp['white']),
                          (10,exp['restored'] if row['refill'] else 0),
                          (11,exp['body']-exp['strong'] if row['faint'] else 0),
                          (14,3*row['showSpeck'])):
            if safe[tag]!=count*49:
                issues.append([i,'Visible cell count',tag,safe[tag],count*49])
    if k==6:
        tags=[j for j in (9,10) if j in bounds]
        if tags:
            y=max(bounds[j][3] for j in tags)+1
            target=740+26*(exp['offsetY']-(row['b']==6))
            if abs(y-target)>1.5:
                issues.append([i,'Bottom paper row',y,target])
    return dict(id=row['id'],tick=row['tick'],bounds=bounds,**{k:v for k,v in exp.items() if k!='spans'}),issues


def comparisons(ids,trace,hashes,flags):
    def at(i,t=60):
        return trace[ids[i,t]]
    groups={
        'start':[3,4,5],'firstAir':[6,7,8],'sampling':[12,13,14],
        'oneSwap':[15,16,17],'samePeak':[18,19,20],'threeSwaps':[21,22,23],
        'landing':[24,25,26],'trace':[27,28,29],'faint':[30,31],
        'recover':[32,33,34],'speck':[(35,23),(35,24)],
        'count':[37,(38,30),38],'match':[39,40,41],'drift':[42,43,44],
        'registration':[(45,23),45,46,47],'repair':[48,49,50],'payoff':[51,52,53]}
    frames={}
    for name,lines in groups.items():
        indices=[ids[k if type(k)==tuple else (k,60)] for k in lines]
        if len({hashes[f'{i:05}.png'] for i in indices})!=len(indices):
            flags.append(['Repeated trial',name,indices])
        frames[name]=indices
    if len({r['orientation'] for r in trace})!=1:
        flags.append(['Vertical orientation changed'])
    if [at(i)['soleA'] for i in (7,17,49)]!=[0,6666667,0] or at(17)['soleB']!=0:
        flags.append(['One changed pose failed'])
    if at(19)['hipA']!=at(19)['hipB'] or at(19)['hipA']!=96000000:
        flags.append(['Peak changed with first sample'])
    if at(23)['soleA']<=0 or at(23)['soleB'] or at(26)['soleA']:
        flags.append(['Late landing not shown'])
    if [at(i)['endColumn'] for i in (43,44,45,47)]!=[50,44,47,47]:
        flags.append(['Lost registration'])
    if [at(i)['floorWhite'] for i in (32,34,51,52,53)]!=[0,18,18,0,18]:
        flags.append(['Floor contact does not match'])
    if [at(i)['white'] for i in (37,38)]!=[519,760] or at(38)['noise']:
        flags.append(['Contour recovery failed'])
    return frames
