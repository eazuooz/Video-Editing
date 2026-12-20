"""Cross-check the game-independent car rig, projection, masks and event edges."""
import math

import blend144 as model
import score144 as score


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
        assert type(actual) in (float,int) and math.isclose(actual,want,abs_tol=0.00001),(field,actual,want)
    else:
        assert type(want)==type(actual) and want==actual,(field,actual,want)


def validate_pose(row):
    compare(row,score.pose(row['id'],row['tick']))
    cx,scale=score.camera(row['view'])
    for j,base in enumerate(score.BASE):
        x=score.centre(row,j)
        kind,start,end=score.measure(row,j)
        left=score.project(row,j,x-.30)[0]
        right=score.project(row,j,x+.30)[0]
        assert 250<=left<right<=1028
        assert 150<base-115 and base+96<930
        assert (right-left)*375/1080>46
        if kind==7:
            assert score.project(row,j,start-.37)[0]>250
            assert start<=x-.3
        if kind in range(1,7):
            assert all(250<score.project(row,j,p)[0]<1028 for p in (start,end))
        if kind in (5,6):
            assert abs(end-x-.30)<1e-7
            if kind==6:
                assert score.project(row,j,start+.134)[0]<1028
                assert end<=start
        elif kind in (2,3,4):
            assert x==end


def expected(row,report):
    if report!=score.MODEL:
        raise ValueError('Changed model')
    out=[]
    k=row['clock']
    for j in range(3):
        f,c=score.road(row,j)
        trial=row['trials'][int(j==2)]
        ref=f['reference']
        prev=score.state(trial,max(0,k-1))['reference']['x']
        kind,start,end=score.measure(row,j)
        actual=score.centre(row,j)
        out.append(dict(lane=j,trial=trial,role=0 if j==2 and row['bothA'] else j,
            age=f['packet']['age'] if c and f['packet'] else -1,meter=kind,
            x=actual,front=c['front'] if c else ref['front'],
            simulation=c['simulationX'] if c else actual,vx=c['simulationVx'] if c else ref['vx'],
            step=(c['displayStep'] or 0.) if c else actual-prev,
            offset=c['remainingOffset'] if c else 0.,
            correction=c['simulationCorrection'] if c else 0.,alpha=f['blend'] if c else 0.,
            to=end,received=bool(c and f['received']),finished=bool(c and f['finished']),
            gateSeen=c['gateInPicture'] if c else ref['gateOn'],
            wallSeen=c['wallInPicture'] if c else ref['atWall'],
            gateOn=bool(j==1 and ref['gateOn']),gateNow=bool(j==1 and ref['gateNow']),
            atWall=bool(j==1 and ref['atWall']),wallNow=bool(j==1 and ref['wallNow']),
            **{'from':start}))
    return out


def assess(row,i,trace,report):
    validate_pose(row)
    compare(trace['pose'],row)
    compare(trace['state'],expected(row,report))
    assert trace['frame']==i and trace['orientation'] in (-1,1) and trace['crates']==3
    cx,scale=score.camera(row['view'])
    compare([trace[k] for k in ('cx','scale','seconds')],[cx,float(scale),row['clock']/model.HZ])
    assert all(len(trace[k])==48 for k in ('pixels','safe','clear','left','right','top','bottom'))
    pixels,safe,clear=[trace[k] for k in ('pixels','safe','clear')]
    assert all(0<=c<=s<=p for c,s,p in zip(clear,safe,pixels))
    assert sum(pixels)==1080**2 and sum(safe)==1024*780 and not any(pixels[44:])
    flags=[]
    panels=[]
    for j,state in enumerate(trace['state']):
        base=2+j*14
        y=score.BASE[j]
        def need(part,minimum,show=True):
            tag=base+part
            if show:
                if clear[tag]<minimum or clear[tag]!=pixels[tag]:
                    flags.append([i,j,'Area',part,minimum,clear[tag],pixels[tag]])
            elif pixels[tag]:
                flags.append([i,j,'Unexpected',part,pixels[tag]])
        def horizontal(part,x,tolerance=1.,edge=None):
            tag=base+part
            a,b=trace['left'][tag],trace['right'][tag]+1
            observed={'left':a,'right':b,None:(a+b)*.5}[edge]
            predicted=score.project(row,j,x)[0]
            if abs(observed-predicted)>tolerance:
                flags.append([i,j,'X',part,edge,observed,round(predicted,2)])
        for part in range(14):
            tag=base+part
            if pixels[tag] and not (y-114<=trace['top'][tag]<=trace['bottom'][tag]<=y+96):
                flags.append([i,j,'Lane or vertical inversion',part,trace['top'][tag],trace['bottom'][tag]])
        need(0,1300)
        need(1,500)
        need(2,160)
        need(3,160)
        need(4,380)
        horizontal(1,state['x'],9)
        horizontal(2,state['x']-.30,edge='left')
        horizontal(3,state['front'],edge='right')
        a,b=state['from'],state['to']
        kind=state['meter']
        need(5,850,kind==7)
        if kind==7:
            horizontal(5,a,edge='right')
        bar=kind in (1,2,3,4)
        delta=abs(a-b)*scale
        if bar and delta>=3:
            need(6,max(8,int(delta*4)))
        elif not bar or delta<1:
            need(6,0,False)
        need(7,115,bar)
        if bar:
            horizontal(7,a)
        if kind not in (5,6):
            need(8,155)
            horizontal(8,b if bar else state['x'])
        else:
            need(8,0,False)
        sensor=kind==5
        need(9,200,sensor)
        if sensor:
            horizontal(9,2.3,1.25)
        lamp=sensor and j==1
        need(10,660,lamp and not state['gateOn'])
        need(11,660,lamp and state['gateOn'])
        if lamp:
            horizontal(11 if state['gateOn'] else 10,2.30,1.5)
        need(12,1600,kind==6)
        if kind==6:
            horizontal(12,8.30,edge='left')
        flash=(kind==7 and row['clock']==12 or sensor and state['gateNow']
               or kind==6 and state['wallNow'])
        need(13,70,flash)
        panels.append(dict(lane=j,role=state['role'],x=state['x'],front=state['front'],
            projectedFront=trace['right'][base+3]+1,
            visible=clear[base:base+14],kind=kind,gateSeen=state['gateSeen'],
            gateNow=state['gateNow'],wallNow=state['wallNow']))
    return dict(frame=i,id=row['id'],view=row['view'],tick=row['tick'],
                clock=row['clock'],panels=panels),flags


def comparisons(ids,trace,hashes,flags):
    assert len({x['orientation'] for x in trace})==1
    def rows(i,t=60):
        return trace[ids[i,t]]['state']
    def positions(i,t=60):
        return [r['x'] for r in rows(i,t)]
    for i,a in ((7,8),(8,9),(10,11),(13,14),(15,17),(19,20),(22,23),(24,26),
                (28,29),(30,31),(33,35),(36,38),(40,41),(42,44),(47,48),(49,50),
                (50,51),(53,54),(54,55)):
        if hashes[f'{ids[i,60]:05}.png']==hashes[f'{ids[a,60]:05}.png']:
            flags.append([i,a,'Missing change'])
    compare(positions(8),[0.,0.,0.])
    compare([x['vx'] for x in rows(8)],[6.,4.,2.])
    compare(positions(11),[.60,.40,.20])
    compare(positions(14),[1.80,1.20,.60])
    compare([x['simulation'] for x in rows(14)],[1.20]*3)
    compare(positions(22)[0],1.7)
    compare(positions(23),[1.2]*3)
    compare(positions(24),positions(14))
    compare(positions(28),[2.3,2.,1.7])
    compare(positions(29),[2.8]*3)
    compare([x['step'] for x in rows(30)],[-.50,4/60,.10])
    compare(positions(35),[4.8,3.2,3.2])
    compare(positions(42),[4.8,4.8,5.6])
    compare(positions(44),[6.4]*3)
    compare(positions(54),[8.]*3)
    compare([r['vx'] for r in rows(54)],[0.]*3)
    # Preview holds repeat a clock. Count onset ticks once, never once per image.
    def path(v):
        return {r['pose']['clock']:r['state'] for r in trace if r['pose']['view'] in v}
    tracks=path((13,))
    retreat=range(66,80)
    assert all(tracks[k][0]['step']<0<tracks[k][2]['step'] for k in retreat)
    back=tracks[65][0]['x']-tracks[79][0]['x']
    compare(back,.30787037)
    gates=path((15,16,17))
    found=[min(k for k,states in gates.items() if states[j]['gateSeen']) for j in range(3)]
    assert found==[34,42,45]
    assert [(t,j) for t,s in gates.items() for j,r in enumerate(s) if r['gateNow']]==[(42,1)]
    walls=path((18,))
    assert [(t,j) for t,s in walls.items() for j,r in enumerate(s) if r['wallNow']]==[(132,1)]
    assert all(not a['wallSeen'] for a in walls[131]) and all(a['wallSeen'] for a in walls[132])
    return dict(onArrival=positions(14),instantStep=rows(23)[0]['step'],
                midpoint=positions(28),finish=positions(29),retreat=back,
                reversalSteps=len(retreat),visibleGate=found,gate=42,wall=132)
