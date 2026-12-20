"""140 calibration, independent measured dynamics and visible-area checks."""
import math
import climb140 as m
import score140 as score
import guide140 as guide

MODES=('free','reach','fixed','pull')


def seat(tip):
    x,y,z=tip
    return max(.063,x),min(2.937,y),z


def clearance(row,j,point):
    x,y=score.project(row,j,point)
    l,r=(28,1052) if len(row['trials'])==1 else ((28,532),(548,1052))[j]
    distance=min(x-l,r-x,y-150,930-y)
    for a,b,c,d in guide.plaques(row):
        distance=min(distance,math.hypot(max(a-x,x-c,0),max(b-y,y-d,0)))
    return distance


def validate_pose(row):
    assert row==score.pose(row['id'],row['tick'])
    scale=score.camera(row['view'])[2]
    for panel,trial in enumerate(row['trials']):
        f=score.state(trial,row['clock'])
        assert f['supports'] and len(f['modules'])==5
        for link in f['modules']:
            assert clearance(row,panel,link['center'])>.11*scale,(row,panel,link)
        for arm in f['arms']:
            if arm['fixed']>=0:
                assert arm['tip']==m.plate(arm['fixed'])['point']
                assert not (trial==1 and arm['fixed']==m.TEST)
            assert clearance(row,panel,seat(arm['tip']))>.075*scale
            assert all(clearance(row,panel,p)>.02*scale for p in arm['cable'])
        if panel==1 and row['view'] in (10,11):
            assert clearance(row,panel,f['arms'][0]['equilibrium'])>.105*scale
        assert clearance(row,panel,(.96,1.60,.48))>.18*scale


def expected(row,report_model):
    if report_model!=score.MODEL:
        raise ValueError('Different robot dynamics')
    readings=[]
    for trial in row['trials']:
        f=score.state(trial,row['clock'])
        arms=f['arms']
        links=f['modules']
        readings.append(dict(trial=trial,step=f['step'],anchor=f['anchor'],
            support=sum(1<<j for j in f['supports']),
            departed=sum(1<<j for j,p in enumerate(links) if p['s']>-j*m.GAP+1e-8),
            yaw=score.camera(row['view'])[3],
            pads=[a['fixed'] for a in arms],mode=[MODES.index(a['mode']) for a in arms],
            command=f['command'] if f['command'] is not None else -1.,
            centres=[x for p in links for x in p['center']],angles=[p['heading'] for p in links],
            links=[p['link'] for p in links],lengths=[p['length'] for p in arms],
            velocity=[x for a in arms for x in a['velocity']],
            cable=[x for a in arms for p in a['cable'] for x in p]))
    return readings


def compare(actual,want,key='desk'):
    if isinstance(want,list):
        assert type(actual)==list and len(actual)==len(want),key
        for a,b in zip(actual,want):
            compare(a,b,key)
    elif isinstance(want,dict):
        assert type(actual)==dict and actual.keys()==want.keys(),key
        for k,v in want.items():
            compare(actual[k],v,k)
    elif type(want)==float:
        assert type(actual) in (int,float) and math.isclose(actual,want,abs_tol=.00002),(key,actual,want)
    else:
        assert type(actual)==type(want) and actual==want,(key,actual,want)


def assess(row,i,trace,report_model):
    validate_pose(row)
    compare(trace['pose'],row)
    states=expected(row,report_model)
    compare(trace['state'],states)
    assert trace['frame']==i and trace['orientation'] in (-1,1)
    assert trace['drums']==len(states)
    x,y,scale,_,elevation=score.camera(row['view'])
    compare([trace[k] for k in ('cx','cy','scale','elevation','seconds')],
            [x,y,scale,elevation,row['clock']/m.HZ])
    pix,safe,clear=[trace[k] for k in ('pixels','safe','clear')]
    assert all(len(trace[k])==48 for k in ('left','right','top','bottom','pixels','safe','clear'))
    assert sum(pix)==1080**2 and sum(safe)==1024*780
    assert all(0<=u<=s<=p for u,s,p in zip(clear,safe,pix))
    issues=[]
    panels=[]
    for j,state in enumerate(states):
        base=24*j
        def need(t,area,on=True,contained=True):
            tag=t+base
            if on:
                if clear[tag]<area or (contained and clear[tag]!=pix[tag]):
                    issues.append([i,j,'Visible pixels',t,area,clear[tag],pix[tag]])
            elif pix[tag]:
                issues.append([i,j,'Unexpected object',t,pix[tag]])
        def position(t,pt,limit):
            tag=t+base
            cx=(trace['left'][tag]+trace['right'][tag]+1)*.5
            cy=(trace['top'][tag]+trace['bottom'][tag]+1)*.5
            ex,ey=score.project(row,j,pt)
            if max(abs(cx-ex),abs(cy-ey))>limit:
                issues.append([i,j,'Projection',t,cx,cy,round(ex,2),round(ey,2)])
        if len(states)>1:
            for tag in range(base+1,base+24):
                if pix[tag] and ((j==0 and trace['right'][tag]>=532) or
                                 (j==1 and trace['left'][tag]<548)):
                    issues.append([i,j,'Cross-panel leak',tag])
        need(2,580)
        need(3,1300,contained=False)
        for n in range(5):
            need(4+n,230)
            position(4+n,state['centres'][3*n:3*n+3],.077*scale)
        for n in range(2):
            attached=state['pads'][n]>=0
            pulling=state['mode'][n]==3
            # Free wires can coil behind the head. Count both tip pucks,
            # and always require the loaded wire and contact plate.
            if attached:
                need(9+n,150 if pulling else 105)
            need(11+n,240 if attached else 60)
            tip=state['cable'][21*n+18:21*n+21]
            position(11+n,seat(tip),.072*scale)
            need(13+n,110,attached)
        need(16,85,state['trial']==1)
        target=j==1 and row['view'] in (10,11)
        need(17,130,target)
        if target:
            position(17,score.state(3,row['clock'])['arms'][0]['equilibrium'],.045*scale)
        panels.append(dict(trial=m.CASES[state['trial']],pads=state['pads'],
                           visible=clear[base+2:base+18],lengths=state['lengths'],
                           head=state['centres'][:3],angles=state['angles'],
                           tips=[state['cable'][18:21],state['cable'][39:42]]))
    if len(states)==1:
        assert not any(pix[24:])
    return dict(frame=i,id=row['id'],view=row['view'],tick=row['tick'],clock=row['clock'],
                panels=panels),issues


def comparisons(ids,trace,hashes,flags):
    assert len({r['orientation'] for r in trace})==1
    def sample(i,t=60,j=0):
        return trace[ids[i,t]]['state'][j]
    for i,t,a,b in ((6,0,7,60),(7,60,8,60),(8,60,11,60),(17,0,17,60),
                    (19,60,20,60),(21,0,23,60),(28,60,29,60),(30,60,31,60),
                    (31,60,32,60),(36,60,37,0),(39,60,41,60),(41,60,44,60),
                    (45,0,47,60),(49,60,50,60),(52,60,53,60)):
        if hashes[f'{ids[i,t]:05}.png']==hashes[f'{ids[a,b]:05}.png']:
            flags.append([i,t,a,b,'Missing change'])
    # The two chambers differ by exactly one physical plate at the cut.
    compare(sample(36)['centres'],sample(37,0)['centres'])
    compare(sample(36)['cable'],sample(37,0)['cable'])
    compare(sample(38)['cable'],sample(38,j=1)['cable'])
    for i in range(27,36):
        compare(sample(i)['centres'][:3],sample(i,j=1)['centres'][:3])
    values=dict(overlap=[sample(i)['support'] for i in (17,18,19,20)],
                winding=[sample(21,0)['lengths'][1],sample(23)['lengths'][1]],
                still=[sample(29,j=j)['support'] for j in (0,1)],
                offset=[sample(i,j=1)['cable'][18]-.38 for i in (31,32,33)],
                contact=[sample(38,j=j)['pads'] for j in (0,1)],
                heights=[sample(43,j=j)['centres'][1] for j in (0,1)],
                angles=sample(50)['angles'],last=sample(53)['centres'][:3])
    compare(values,dict(overlap=[3,3,3,2],winding=[.992472,.360555],still=[3,2],
                        offset=[.208784,-.114414,.062711],contact=[[2,3],[2,-1]],
                        heights=[2.7,2.25],angles=[0.]*5,last=[2.55,2.7,0.]))
    return values
