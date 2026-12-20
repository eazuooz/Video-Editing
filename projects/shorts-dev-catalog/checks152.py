"""Check screen coverage, both physical lifts and sampled status light IDs."""
from base64 import b64decode
from math import isclose
import score152 as score


def expected(row):
    return score.expected(row)


def assess(row,i,trace,report_model):
    assert trace['pose']==row and trace['frame']==i and report_model['pair']['output']==3
    state=expected(row)
    assert trace['state']==state
    assert trace['orientation'] in (-1,1) and trace['parcels']==2
    assert [trace[k] for k in ('cx','cz','span','elevation')]==[0,0,1080,55]
    assert isclose(trace['seconds'],row['clock']/60,abs_tol=1e-5)
    pix,inside=trace['pixels'],trace['safe']
    assert len(pix)==len(inside)==32 and sum(pix)==1080**2 and sum(inside)==1024*780
    assert all(0<=a<=b for a,b in zip(inside,pix))
    lamps=b64decode(trace['lamps'],validate=True)
    assert len(lamps)==2
    flags=[]
    def region(tag,minimum):
        if not minimum:
            if pix[tag]:
                flags.append([i,'Unexpected mask',tag])
            return
        if inside[tag]!=pix[tag] or pix[tag]<minimum:
            flags.append([i,'Lost area',tag,inside[tag],pix[tag]])
        if not (28<=trace['left'][tag]<=trace['right'][tag]<1052 and
                150<=trace['top'][tag]<=trace['bottom'][tag]<930):
            flags.append([i,'Unsafe bound',tag])
    for j,c in enumerate(state['tiles']):
        region(j+2,1400 if c else 0)
        if c:
            x=(trace['left'][j+2]+trace['right'][j+2])/2
            if abs(x-(146+150*(j%3)))>2:
                flags.append([i,'Horizontal drift',j])
    region(11,4200)
    region(24,2400 if state['mask']!=state['output'] else 0)
    tops=[]
    for lane,tag in enumerate([12,18]):
        active=bool(state['output']&(1<<lane))
        if lamps[lane]!=tag+int(not active):
            flags.append([i,'Wrong light',lane])
        region(tag,4200 if active else 0)
        region(tag+1,0 if active else 4200)
        for j,minimum in enumerate((11900,2200,4700)):
            region(tag+2+j,minimum)
        light=tag+int(not active)
        if (trace['bottom'][light]>=trace['top'][tag+2] or
                trace['bottom'][tag+2]>=trace['top'][tag+4]):
            flags.append([i,'Covered light or cargo',lane])
        top=trace['top'][tag+3]
        z=41 if lane==0 else 48
        if abs(top-(540-(62+2.6*state['lifts'][lane])*.573576-z*.819152))>3:
            flags.append([i,'Gate height',lane,top])
        tops.append(top)
    return dict(frame=i,id=row['id'],tick=row['tick'],view=row['view'],
                visible=inside[2:25],state=state,gateTop=tops),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Orientation changed')
    def at(cue,t=60):
        return trace[ids[cue,t]]
    assert at(44)['state']['lifts']==[60,60] and at(47)['state']['lifts']==[0,60]
    assert at(50)['state']['routes']==2 and at(50)['state']['lifts']==[60,60]
    assert at(53)['state']['lifts']==[0,0]
    for cue in (9,12,42,45):
        assert at(cue,45)['state']['mask']==1 and at(cue,46)['state']['mask']==0
        assert at(cue+1,29)['state']['mask']==0 and at(cue+1,30)['state']['mask']==2
        if at(cue,0)['top'][2]+102>at(cue+1,30)['top'][5]:
            flags.append(['Transfer hidden',cue])
    for cue in (5,11,14,17,20,29,38,41,44,47,50,53):
        if hashes[f'{ids[cue,0]:05}.png']==hashes[f'{ids[cue,60]:05}.png']:
            flags.append([cue,'Unchanged panel'])
    return dict(transfer=[45,90],press=100,raised=160,checks=['old','new','both','neither'])
