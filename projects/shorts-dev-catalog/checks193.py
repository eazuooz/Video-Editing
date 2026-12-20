"""193. Calibrated surface readback before hull decorations and after overlays."""
import math
import raft193 as model
import score193 as score


def compare(actual,want,field='reading'):
    if isinstance(want,list):
        assert type(actual)==list and len(actual)==len(want),field
        for a,b in zip(actual,want):
            compare(a,b,field)
    elif isinstance(want,dict):
        assert type(actual)==dict and actual.keys()==want.keys(),field
        for k,v in want.items():
            compare(actual[k],v,k)
    elif type(want)==float:
        assert type(actual) in (float,int) and math.isclose(actual,want,abs_tol=.0002),(field,actual,want)
    else:
        assert type(want)==type(actual) and want==actual,(field,actual,want)


def expected(row,report):
    if report!=score.MODEL:
        raise ValueError('Different water experiment')
    return score.state(row)


def validate_pose(row):
    compare(row,score.pose(row['id'],row['tick']))
    s=score.state(row)
    assert len(s['profile'])==97 and s['profile'][48]==s['level']
    assert 170<=s['y']<=610 and 210<=s['sideX']<=695 and 778<=s['sideY']<=835
    if row['dots']:
        assert row['clock']==30 and row['slopeMilli']==500
    if s['panel']:
        assert math.isclose(s['distance']-s['panel'],s['delta'],abs_tol=1e-9)
    assert sum(int(s[k]) for k in ('visible','masked','blocked'))==1


def core(row,u,v):
    """Intersect a native pixel centre, distinct from the exact subpixel depth tie."""
    x=(math.floor(u)+.5-540)/score.SCALE
    slope=row['slopeMilli']/1000
    intercept=(score.BASE-math.floor(v)-.5)*math.hypot(1,slope)/score.SCALE
    water=(intercept-model.height(x,row['clock']))/slope
    hit=lambda z: abs(x)<=model.HALF and model.BOTTOM<=intercept-slope*z<=model.RIM
    wall=hit(model.BACK)
    hide=hit(model.FRONT) and (row['mode']==1 or row['mode']==2 and water>model.FRONT)
    if not hide and not (wall and water>=model.BACK):
        return 1
    if wall:
        return 2
    floor=(intercept-model.BOTTOM)/slope
    return 3 if abs(x)<=2 and model.FRONT<=floor<=model.BACK else 4


def dot_color(focus,group,visible):
    if focus!=1 and focus!=group:
        return 0x9ebac4
    return (0,0xfff4ce,score.PLATE,score.KEEP if visible else score.HIDE,score.WALL)[focus]


def assess(row,i,trace,report):
    validate_pose(row)
    compare(trace['pose'],row)
    s=expected(row,report)
    compare(trace['state'],s)
    assert trace['frame']==i and trace['orientation'] in (-1,1) and trace['crates']==1
    compare(trace['seconds'],row['clock']/model.HZ)
    assert all(len(trace[k])==48 for k in ('pixels','safe','clear','left','right','top','bottom'))
    pixels,safe,clear=[trace[k] for k in ('pixels','safe','clear')]
    assert all(0<=c<=s<=p for c,s,p in zip(clear,safe,pixels))
    assert sum(pixels)==1080**2 and sum(safe)==1024*780 and sum(clear)==1024*780-325*242
    flags=[]
    for part in range(1,48):
        if not pixels[part]:
            continue
        left,right,top,bottom=[trace[k][part] for k in ('left','right','top','bottom')]
        lo,hi=(154,645) if part<=10 else (654,925)
        if not (safe[part]==pixels[part] and 28<=left<=right<1052 and lo<=top<=bottom<=hi
                and pixels[part]<=(right-left+1)*(bottom-top+1) and (part==18 or clear[part]==pixels[part])):
            flags.append([i,'Cropped surface or label collision',part,left,right,top,bottom])
    for tag,minimum in ((1,75000),(2,16000),(5,2900),(6,1300),(7,1200),
                        (11,4500),(14,1550),(16,950),(18,85000)):
        if clear[tag]<minimum:
            flags.append([i,'Missing surface',tag,clear[tag],minimum])
    for tag,on,minimum in ((8,row['outline'],650),(9,not row['dots'],1300),
                           (10,row['dots'],9000),(13,row['id']>=12,410),
                           (15,row['ray'],600),(17,row['ray'],540)):
        if (clear[tag]<minimum if on else pixels[tag]!=0):
            flags.append([i,'Overlay',tag,clear[tag],minimum if on else 0])
    if trace['section']!=16:
        flags.append([i,'Side marker missing'])
    if not row['dots']:
        for tag,x,y in ((9,s['x'],s['y']),(16,s['sideX'],s['sideY'])):
            dx=trace['left'][tag]+trace['right'][tag]+1-2*x
            dy=trace['top'][tag]+trace['bottom'][tag]+1-2*y
            if max(abs(dx),abs(dy))>2.1:
                flags.append([i,'Marker projection',tag,x,y])
    slope=row['slopeMilli']/1000
    for label,z in (('target',row['zMilli']/1000),('front',-1.5),('inside',0.)):
        u,v=score.point(0,s['level'],z,slope)
        want=core(row,u,v)
        if trace[label]!=want:
            flags.append([i,'Water or revealed surface',label,want,trace[label]])
    if not row['outline'] and not row['dots'] and trace['scene']!=trace['target']:
        flags.append([i,'Hull hides selected point'])
    tags,dots=trace['sampleTags'],trace['dotRgb']
    assert len(tags)==len(dots)==(480 if row['dots'] else 0)
    counts=None
    if row['dots']:
        fixed=score.markers(row['mode'])
        bad=[n for n,(x,y,group,visible) in enumerate(fixed) if
             tags[n]!=core(row,x,y) or (tags[n]==1)!=visible or
             dots[n]!=dot_color(row['dots'],group,visible)]
        if bad:
            flags.append([i,'Fixed sample disagreement',len(bad),bad[:8]])
        counts=dict(total=len(tags),drawn=tags.count(1),
                    interior=sum(tag==1 and a[2]==2 for tag,a in zip(tags,fixed)),
                    foreMissing=sum(tag!=1 and a[2]==3 for tag,a in zip(tags,fixed)),
                    wall=sum(tag==2 and a[2]==4 for tag,a in zip(tags,fixed)),
                    highlights=sum(c!=0x9ebac4 for c in dots))
        g=report['grid'][model.MODES[row['mode']]]
        target=dict(total=480,drawn=g['drawn'],interior=g['insideDrawn'],foreMissing=g['frontLost'],
                    wall=g['wall'],highlights=(0,480,96,64,126)[row['dots']])
        if counts!=target:
            flags.append([i,'Different sample totals',counts,target])
    return dict(frame=i,id=row['id'],view=row['view'],tick=row['tick'],clock=row['clock'],
                mode=model.MODES[row['mode']],water=s['level'],delta=s['delta'],order=s['order'],
                drawn=s['visible'],wall=s['blocked'],actualTag=trace['target'],grid=counts),flags


def comparisons(ids,trace,hashes,flags):
    assert len({r['orientation'] for r in trace})==1
    def at(i,t=60):
        return trace[ids[i,t]]
    def image(i,t=60):
        return hashes[f'{ids[i,t]:05}.png']
    def probe(i):
        return at(i)['state']
    assert [probe(i)['order'] for i in (32,35,38)]==['behind','front','equal']
    assert [probe(i)['visible'] for i in (32,35,38)]==[False,True,True]
    assert [probe(i)['visible'] for i in (21,22)]==[True,False]
    assert [probe(i)['level'] for i in (21,22,32,35,38)]==[0.]*5
    assert probe(21)['distance']!=probe(22)['distance']
    for a,b in ((15,16),(31,32),(34,35),(46,47),(54,55),(55,56)):
        compare(probe(a)['profile'],probe(b)['profile'])
        if image(a)==image(b):
            flags.append([a,b,'Expected visible difference'])
    for a,b in ((16,18),(23,22),(45,46),(54,56)):
        if image(a)!=image(b):
            flags.append([a,b,'Changed repeated setup'])
    if image(51,0)!=image(53):
        flags.append([51,53,'Wave did not close'])
    counts=[at(i)['sampleTags'].count(1) for i in (44,46,47)]
    if counts!=[354,194,258]:
        flags.append(['Observed water sample counts',counts])
    if at(34)['front']==1 or at(35)['front']!=1 or at(35)['inside']==1:
        flags.append(['Restoration or holdout changed'])
    return dict(atTick=30,waterSampleCounts=counts,wall=126,
                ruleAtTie='draw',sightDelta=[probe(i)['delta'] for i in (35,38,32)],
                sameSurface=True,gameMechanicsInferred=False)
