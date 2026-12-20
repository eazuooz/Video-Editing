"""Double-check screen lookup, fixed geometry, framing, and recovery on real data."""
import math
import re
import shard176 as model

import score176 as score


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
        raise ValueError('Different clock model')
    return [score.state(row,j) for j in range(2)]


def validate_pose(row):
    compare(row,score.pose(row['id'],row['tick']))
    for j,base in enumerate(score.BASE):
        assert base-180>=150 and base+180<=930
        assert 271<score.LEFT and score.LEFT+model.W<=1052
        view='side' if row['trials'][j]=='side' else 'front'
        for point in model.geometry()['vertices']+list(model.MARKS.values()):
            x,y,d=model.project(point,view)
            assert 0<x<model.W and 0<y<model.H and d>.2
        assert model.project(model.MARKS['clock'],view)[1]<model.project(model.MARKS['door'],view)[1]
        for x,y in score.PIXELS:
            assert 0<=x<model.W and 0<=y<model.H


def _channels(c):
    assert type(c)==int and 0<=c<=0xffffff
    return [c>>16,(c>>8)&255,c&255]


def _error(actual,want):
    return max(abs(x-y) for x,y in zip(_channels(actual),_channels(want)))


def assess(row,i,trace,report):
    validate_pose(row)
    compare(trace['pose'],row)
    compare(trace['state'],expected(row,report))
    assert trace['frame']==i and trace['orientation'] in (-1,1) and trace['invert'] in (0,1)
    assert trace['crates']==1 and trace['corners']>42 and trace['corners']%3==0
    compare(trace['seconds'],row['clock']/model.HZ)
    area=model.W*model.H
    assert trace['pixels']==[1080**2-2*area,area,area]
    assert len(trace['panel'])==2 and len(trace['rgb'])==len(trace['predicted'])==32
    assert all(re.fullmatch('[0-9a-f]{64}',s) for s in [trace['front'],trace['side'],*trace['panel']])
    assert trace['front']!=trace['side']
    flags=[]
    for camera in ('front','side'):
        counts=trace[camera+'Counts']
        assert len(counts)==8 and sum(counts)==area and min(counts)>=0
        # Sky, town, tower, 12 and 6 ticks, copper plaque, door and actual FBX.
        for tag,minimum in enumerate((3000,10000,7000,26,26,21,1500,100)):
            if counts[tag]<minimum:
                flags.append([i,camera,'Obscured surface',tag,counts[tag]])
    panels=[]
    for j,state in enumerate(trace['state']):
        camera=state['viewName']
        rgb=trace['rgb'][16*j:16*j+16]
        predicted=trace['predicted'][16*j:16*j+16]
        errors=[_error(a,b) for a,b in zip(rgb,predicted)]
        if max(errors)>3:
            flags.append([i,j,'Shader disagrees with linear source samples',errors])
        same=trace[camera]==trace['panel'][j]
        fx=state['fx']
        if (not any(fx) and not same) or (max(fx)>.05 and same):
            flags.append([i,j,'Source identity',same])
        if camera=='front' and not any(fx):
            if rgb[:2]!=[0xffffff]*2 or rgb[4]!=0xcc6633 or rgb[7]!=0x11876d:
                flags.append([i,j,'Front clock, plaque or door missing',rgb[:8]])
        if fx==[1,0,0,0,0,0,0] and _error(rgb[4],0x787878)>1:
            flags.append([i,j,'Copper luminance',rgb[4]])
        if fx[0]==1 and any(len(set(_channels(c)))!=1 for c in rgb):
            flags.append([i,j,'Color remains in monochrome'])
        if fx[1]==fx[5]==fx[6]==0 and fx[2]==1:
            if rgb[3]!=0xffffff or (fx[3]==1 and rgb[2]!=0xffffff):
                flags.append([i,j,'Displaced white ticks missing',rgb[:4]])
        if fx[4]==1 and rgb[5]!=0:
            flags.append([i,j,'Missing dark seam',rgb[5]])
        panels.append(dict(camera=camera,name=state['name'],sourceMatch=same,
                           fx=fx,maxChannelError=max(errors),clockRead=rgb[:4]))
    return dict(frame=i,id=row['id'],view=row['view'],tick=row['tick'],
                clock=row['clock'],panels=panels),flags


def comparisons(ids,trace,hashes,flags):
    for field in ('orientation','invert','front','side','corners'):
        assert len({r[field] for r in trace})==1,field
    for field in ('frontCounts','sideCounts'):
        assert all(r[field]==trace[0][field] for r in trace)
    def record(i):
        return trace[ids[i,60]]
    def screen(i):
        return hashes[f'{ids[i,60]:05}.png']
    def lower(i):
        return record(i)['state'][1]
    # Revisited states are the same clean capture, before review labels.
    for a,b in ((3,9),(11,14),(11,38),(17,18),(20,23),
                (29,33),(35,36),(35,56),(41,44),(47,50),(53,54)):
        if screen(a)!=screen(b):
            flags.append([a,b,'Different render on identical setup'])
    for a,b in ((4,5),(9,10),(15,16),(18,19),(24,25),(26,29),(29,30),
                (33,34),(36,38),(39,41),(42,43),(46,47),(52,53),(54,55)):
        if screen(a)==screen(b):
            flags.append([a,b,'Missing transition'])
    assert record(8)['panel'][1]==record(32)['panel'][0]==trace[0]['side']
    assert record(32)['panel'][1]==record(29)['panel'][1]
    assert record(35)['panel']==record(56)['panel']==[trace[0]['front']]*2
    compare(lower(23)['samples'][8:16],[360.5,106.5,0.,0.,360.5,182.5,0.,0.])
    assert lower(29)['parts'][9:16]==score.MODEL['visibleRegions']
    compare(lower(41)['samples'][64:66],score.MODEL['lensAt432'])
    compare(lower(50)['samples'][71::4],score.MODEL['blurAtDistances'])
    for v in (3,5,6,8,9,11,13,15,17,18):
        samples={trace[i]['pose']['clock']:trace[i]['panel'][1] for i in ids.values()
                 if trace[i]['pose']['view']==v}
        a,b=score.CLOCK[v-1][0],score.CLOCK[v-1][-1]
        assert set(samples)==set(range(a,b+1))
        if len(set(samples.values()))<b-a:
            flags.append([v,'Insufficient distinct motion samples',len(set(samples.values()))])
    return dict(source=[trace[0]['front'],trace[0]['side']],regions=lower(29)['parts'][9:16],
                horizontalGap=score.PIXELS[2][0]-score.PIXELS[3][0],
                readAt432=lower(41)['samples'][64:66],blurSpacing=lower(50)['samples'][71::4],
                recovered=[35,56],depthBlur=False)
