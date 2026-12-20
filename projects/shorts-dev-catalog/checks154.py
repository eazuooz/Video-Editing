"""Check a later native capture against the independent CPU village and two local image hashes."""
from math import isclose
import re

import score154 as score


def assess(row,i,trace,report):
    expected=score.expected(row)
    assert trace['pose']==row and trace['frame']==i
    assert trace['orientation'] in (-1,1) and trace['parcels']==1
    assert [trace[n] for n in ('cx','cz','span','elevation')]==[0,0,1080,90]
    assert isclose(trace['seconds'],row['clock']/report['hz'],abs_tol=1e-5)
    assert all(re.fullmatch('[0-9a-f]{64}',trace[k]) for k in ('cameraRGB','withoutTip'))
    state=trace['state']
    assert state.keys()==expected.keys()
    for key,value in expected.items():
        if key in ('yaw','height','topY','peakY'):
            assert isclose(state[key],value,abs_tol=.00012),(i,key,state[key],value)
        else:
            assert state[key]==value,(i,key,state[key],value)

    px,safe,x0,x1,y0,y1=(trace[k] for k in ('pixels','safe','left','right','top','bottom'))
    assert all(len(a)==32 for a in (px,safe,x0,x1,y0,y1))
    assert sum(px)==1080**2 and sum(safe)==1024*780
    assert all(type(k)==int and k>=0 for k in px+safe)
    issues=[]
    def require(condition,reason,*more):
        if not condition:
            issues.append([i,reason,*more])
    def bounds(tag):
        return [x0[tag],y0[tag],x1[tag],y1[tag]]
    def coverage(tag,low,high=1080**2):
        require(low<=px[tag]<=high,'Coverage',tag,px[tag],low,high)
    for tag in range(1,32):
        require(safe[tag]==px[tag],'Guide overlap',tag,px[tag],safe[tag])
        if not px[tag]:
            continue
        left,top,right,bottom=bounds(tag)
        inside=(60<=left<=right<1020 and 370<=top<=bottom<910) if tag<=7 else (
            28<=left<=right<1052 and 150<=top<=bottom<360)
        require(inside,'Panel bounds',tag,bounds(tag))
        require(px[tag]<=(right-left+1)*(bottom-top+1),'Impossible area',tag)
    require(sum(px[1:8])==960*540,'Camera coverage',sum(px[1:8]))
    require(px[6]==trace['yellow'],'Wrong gable colour',px[6],trace['yellow'])
    coverage(2,0,0)   # the west house never enters the camera
    coverage(4,0,0)   # front wall of the middle house always stays occluded
    for tag,index in ((1,0),(3,2),(5,4)):
        if not expected['field'][index]:
            coverage(tag,0,0)
    if expected['yaw']==90:
        coverage(7,960*540,960*540)
    if expected['yaw']==0:
        for tag in (3,5):
            coverage(tag,10000)
        y=370+expected['topY']
        require(all(abs(a-b)<=1 for a,b in zip(bounds(1),(396,y,683,831))),
                'Wall projection',bounds(1),y)
        require(abs(px[1]-288*(832-y))<=289,'Wall area',px[1])
    # The outline has slopes +/-1. Continuous area h^2 and discrete pixel
    # coverage can differ by one scanline. A subpixel tip need not survive.
    h=max(0,expected['topY']-expected['peakY']) if expected['masks'][3]&4 else 0
    if h:
        require(abs(px[6]-h*h)<=h+2,'Exposed triangle area',px[6],h)
        if px[6]:
            require(540-h-1<=x0[6]<=x1[6]<541+h and
                    496<=y0[6]<=y1[6]<497+h,'Tip outside outline',bounds(6))
        if h==48:
            require(all(abs(a-b)<=1 for a,b in zip(bounds(6),(492,496,587,543))),
                    'Full tip bounds',bounds(6))
    else:
        coverage(6,0,0)
    for tag,x in zip(range(8,12),(162,288.5,360,431.5)):
        coverage(tag,1810,2040)
        require(abs((x0[tag]+x1[tag]+1)/2-x)<2 and abs((y0[tag]+y1[tag]+1)/2-198)<2,
                'Map placement',tag,bounds(tag))
    coverage(12,240,350)
    coverage(13,5000)
    coverage(14,220)
    coverage(15,1500)
    require(abs((x0[15]+x1[15]+1)/2-965)<18 and abs((y0[15]+y1[15]+1)/2-257)<18,
            'Reference crate',bounds(15))
    rim=sum(bool(mask) for mask in expected['masks'][1:])
    coverage(24,270*rim,460*rim)
    view=row['view']
    if view<=4:
        coverage(21,5700,7200)
    elif view<=8:
        coverage(20,1700)
    elif 13<=view<=15:
        coverage(19,650)
        if expected['card']:
            coverage(18,180 if row['id']==42 else 6000)
        else:
            coverage(18,0,0)
    else:
        coverage(16,3100)
        coverage(17,300)
    if view>=7:
        coverage(22,260)
    for tag,xy in ((30,(72,174)),(31,(1008,342))):
        coverage(tag,144,144)
        require((x0[tag]+6,y0[tag]+6)==xy,'Fiducial',tag,bounds(tag))
    return dict(index=i,pose=row,submitted=state['submitted'],counts=state['counts'],
                centralMask=state['masks'][3],cameraRGB=trace['cameraRGB'],
                visibleAreas=px[1:8],wall=bounds(1),roof=bounds(6) if px[6] else None,
                phoneTipHeight=round(h*375/1080,3),through=state['through']),issues


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append(['Unstable vertical orientation'])
    def camera(i,t=60,field='cameraRGB'):
        return trace[ids[i,t]][field]
    groups=(((9,60),(10,29),(10,30),(11,60)),
            ((26,60),(34,29),(34,30),(35,60),(36,60),(44,60),(47,60)),
            ((51,60),(52,60),(53,29),(54,60),(56,60)))
    for points in groups:
        if len({camera(*k) for k in points})!=1:
            flags.append(['Changed camera after a valid filter',points])
    for i,t,j,u in ((9,60,26,60),(20,60,21,60),(48,0,50,60),(50,60,52,60),(53,29,53,30)):
        if camera(i,t)==camera(j,u):
            flags.append(['Missing camera change',i,t,j,u])
    if camera(53,29,'withoutTip')!=camera(53,30,'withoutTip'):
        flags.append([53,'Changed pixels outside the gable rectangle'])
    for i in (8,10,34,42,46,53):
        a,b=(hashes[f'{ids[i,t]:05}.png'] for t in (29,30))
        if a==b:
            flags.append([i,'Missing change in native demonstration'])
    edge=sorted((r['pose']['clock'],r['pixels'][5]) for r in trace if r['pose']['view']==7)
    if edge[0][1]!=0 or not any(t==7 and area>0 for t,area in edge):
        flags.append([21,'Right house at the view edge',edge])
    return dict(unchanged=groups,rightHouse=edge,triangleCounts=[
        trace[ids[k,60]]['state']['submitted'] for k in (9,11,26,35,44,50,52,53,54)],
        omission=[ids[53,t] for t in (29,30)],cameraRectangle=[60,370,960,540],
        tipRectangle=[492,496,96,48],units='Whole-mesh candidates followed by front triangles')
