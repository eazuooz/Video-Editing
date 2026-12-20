"""Measure each moving marker from visible pixels as well as comparing clock traces."""
from math import isclose,cos,sin,radians
from base64 import b64decode
import score186 as score

expected=score.expected
SCALE=1080/6.6


def assess(row,i,trace,report_model):
    assert trace['pose']==row and trace['frame']==i and report_model['firstAirborne']==[15,12]
    assert trace['orientation'] in (-1,1) and trace['parcels']==2
    assert trace['cx']==trace['cz']==0 and isclose(trace['span'],6.6,abs_tol=.00001)
    assert trace['elevation']==7 and isclose(trace['seconds'],row['clock']/60,abs_tol=.00001)
    a=expected(row)
    assert trace['state']==a
    pix,inside=trace['pixels'],trace['safe']
    assert len(pix)==len(inside)==32 and sum(pix)==1080**2 and sum(inside)==1024*780
    assert all(0<=x<=y for x,y in zip(inside,pix))
    flags=[]
    if b64decode(trace['probe'],validate=True)!=bytes((5,6)):
        flags.append([i,'Missing parcel centres'])
    for tag in range(5,29):
        if not pix[tag]:continue
        if inside[tag]!=pix[tag] or not(28<=trace['left'][tag]<=trace['right'][tag]<1052
                and 150<=trace['top'][tag]<=trace['bottom'][tag]<930):
            flags.append([i,'Safe area',tag])
    for j,key in enumerate(('upper','lower')):
        b=a[key]
        for tag,minimum in ((5,1200),(7,600),(9,1000),(11,160),(17,200),(21,80)):
            if inside[tag+j]<minimum:
                flags.append([i,'Silhouette',tag+j,inside[tag+j]])
        if bool(inside[19+j])!=b['shadow']:
            flags.append([i,'Layer visibility',key])
        mid=lambda tag:(trace['left'][tag+j]+trace['right'][tag+j])*.5
        x=539.5+(2.53-b['belt']*.001)*SCALE
        if abs(mid(5)-x)>8:
            flags.append([i,'Conveyor motion',key,mid(5),x])
        if row['caseName']!='turn':
            x=539.5+(-.32+b['ax']*.001+.055)*SCALE
            y=.165-2.2*j+(b['lift']+b['ay'])*.001
            projected=539.5-(y*cos(radians(7))-.114*sin(radians(7)))*SCALE
            err=trace['bottom'][11+j]-projected
            if abs(mid(11)-x)>4 or abs(err)>3:
                flags.append([i,'Foot phase',key,mid(11),x,err])
    return dict(id=row['id'],frame=i,tick=row['tick'],state=a),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:flags.append('Orientation changed')
    def at(i,t=60):
        return trace[ids[i,t]]
    def moved(k,first,last,field):
        return at(last)[field][k]-at(first)[field][k]
    # Between simulation ticks 11 and 12 the top toy waits while the lower responds.
    dy=[moved(k,30,31,'bottom') for k in (11,12)]
    if dy[0]!=0 or abs(dy[1]+7)>2:flags.append(['Jump response',dy])
    dx=[moved(k,31,32,'left') for k in (5,6)]
    if abs(dx[0]+17)>2 or abs(dx[1]+10)>2:flags.append(['Conveyor rate',dx])
    for pair in ((3,4),(21,22),(30,31),(31,32),(39,40),(54,55)):
        if len({hashes[f'{ids[k,60]:05}.png'] for k in pair})!=2:
            flags.append(['Missing contrast',pair])
    return dict(firstLiftPixels=dy,conveyorPixels=dx,firstVisibleTicks=[15,12])
