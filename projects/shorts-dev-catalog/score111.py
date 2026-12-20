"""Camera paths for the concertina lesson, independent of speech duration.

The pose indices are samples of the mechanical trials. Cue 38 keeps the
fully extended slide. Opening the bellows is a different experiment.
"""
from collections import defaultdict
from math import dist
import json

import pilot111_v2 as pilot
from series import P, read, sha

PLAN='5aeb8c769d38437970ad79be8f83c09fea0a16a359b0cbb3b6a862998c3657f1'
ref=pilot.ref
# The first switch has no tracking. The second uses the same instrument,
# attachment, and actor with a corrected hand. No blend between instruments.
SWITCHES={6,13,29}
GAME={1:'G1',33:'G2',42:'G3'}


def schedule():
    """Each span includes both extremes. Never infer angles from pixel distances."""
    # Short and large instruments are different trials. D6 starts at index
    # one to skip the large instrument at zero until the controlled swap.
    result={
        2:(6,'swap',range(1,122,2)), 3:(6,'swap',range(1,62)),
        4:(1,'swap',[0]), 5:(1,'swap',[0]), 6:(1,'swap',[0,1]), 7:(1,'swap',[1]),
        13:(3,'compare',[0,1]), 14:(3,'compare',[1]), 15:(3,'compare',[1]),
        16:(4,'play',[0]), 17:(4,'play',[0]), 18:(4,'play',[0]),
        19:(4,'play',range(0,36)), 20:(4,'play',range(35,61)), 21:(4,'play',range(60,121)),
        22:(5,'bend',[0]), 23:(5,'bend',range(0,61)),
        24:(5,'bend',[60]), 25:(5,'bend',[60]), 26:(5,'bend',[60]),
        27:(5,'bend',range(60,121)), 28:(5,'bend',[120]),
        29:(6,'swap',[0,1]), 30:(6,'swap',range(1,62)),
        31:(6,'swap',range(61,122)), 32:(6,'swap',range(1,62)),
        34:(6,'swap',range(61,122)),
        35:(7,'slide',[0]), 36:(7,'slide',[0]),
        37:(7,'slide',range(0,61)), 38:(7,'slide',[60]),
        39:(8,'slide',[0]), 40:(8,'slide',range(0,61)),
        41:(8,'play',(*range(60,121,2),*range(2,61,2))),
        43:(8,'play',range(60,121)), 44:(8,'play',range(0,61))}
    for cue in range(8,13):
        result[cue]=(2,'mark',[0])
    return result


def setup(shot,phase):
    cue=shot['id']
    camera=pilot.camera(shot)
    # Keep both endpoints and the entire performer in shot. The second
    # panel follows the hand from a different bearing during the returns.
    if cue in (2,3):
        camera['detail']=(26.,-18.,33.,20.+phase*5 if cue==2 else 25.+phase*4,32.,60.)
    if cue in (31,32):
        yaw=25.+phase*4 if cue==31 else 29.-phase*4
        camera['detail']=(26.,-18.,33.,yaw,32.,56.)
    if cue==34:
        camera['detail']=(26.,-18.,33.,28.-phase*5,32.,57.)
    if cue in (43,44):
        yaw=16.+4*phase if cue==43 else 20.-7*phase
        camera['detail']=(49.,-18.,33.,yaw,31.,78.)
    return camera


def poses():
    trials=ref.rig.trials()
    for cue,(view,group,indices) in sorted(schedule().items()):
        samples=trials[f'D{view}'][group]
        for t,index in enumerate(indices):
            frame=ref.packet(view,group,index,cue,samples[index])
            yield setup(frame,t/max(1,len(indices)-1))


def validate(rows,plan):
    if sha(P/'plans/111.json')!=PLAN or plan!=read(P/'plans/111.json'):
        raise ValueError('Reconcile revised speech with the recorded motion')
    actual=defaultdict(list)
    for row in rows:
        i=row['id']
        actual[i].append(row)
        assert plan['lines'][i-1]['shot']=='D'+str(row['view'])
        for panel in (0,1):
            pixels=ref.geometry(row,panel)
            assert min(ref.margin(pixels[k],panel) for k in ref.required(row,panel))>=48,(i,panel)
        for hand in ('left','right'):
            elbow=row[hand+'Elbow']
            assert abs(dist(row[hand+'Shoulder'],elbow)-ref.rig.UPPER)<1e-5
            assert abs(dist(row[hand+'Wrist'],elbow)-ref.rig.FORE)<1e-5
        if row['view'] in (4,5,6) or row['group']=='play' and row['view']==8:
            assert row['wristGap']<1e-5 and row['leftGap']<1e-5
    assert list(actual)==[i for i in range(1,45) if i not in GAME]
    for cue,(view,group,indices) in schedule().items():
        assert [r['index'] for r in actual[cue]]==list(indices)
        assert all(r['group']==group and r['view']==view for r in actual[cue])
    for before,after in zip(actual[6],actual[29],strict=True):
        assert all(before[k]==after[k] for k in ('rightWrist','leftHandle','width','target','wide','detail'))
    assert abs(actual[7][0]['wristGap']-16)<1e-5
    assert {x['width'] for x in actual[2]} >= {34.,46.}
    assert actual[32][-1]['width']>actual[32][0]['width']
    assert actual[34][-1]['width']<actual[34][0]['width']
    for i,j in ((2,3),(5,6),(6,7),(13,14),(18,19),(19,20),(20,21),
                (22,23),(23,24),(26,27),(27,28),(29,30),(30,31),(31,32),
                (32,34),(36,37),(37,38),(39,40),(40,41),(41,43),(43,44)):
        x,y=actual[i][-1],actual[j][0]
        for key in ('leftWrist','rightWrist','leftElbow','target','leftPlate'):
            assert dist(x[key],y[key])<1.e-5,(i,j,key)
    end=actual[38][0]
    assert end['width']==66 and end['rail']==18 and 5.68<end['wristGap']<5.70
    assert all(end[k]==actual[39][0][k] for k in ('target','leftWrist','rightWrist','width','rail'))
    assert actual[40][-1]['wristGap']<1e-5 and actual[40][-1]['width']==66
    return actual


def signature(row):
    return json.dumps(row,sort_keys=True,separators=(',',':'),allow_nan=False)


def split():
    rows=list(poses())
    validate(rows,read(P/'plans/111.json'))
    earlier={signature(v):i for i,v in enumerate(pilot.pilot())}
    fresh=[]
    links=[]
    for row in rows:
        ticket=signature(row)
        if ticket in earlier:
            links.append(('pilot',earlier[ticket]))
        else:
            links.append(('take',len(fresh)))
            fresh.append(row)
    return rows,fresh,links
