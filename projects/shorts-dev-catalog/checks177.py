"""Compare native coverage and front-surface samples to the separate logical pixel model."""
from functools import lru_cache
from hashlib import sha256
from math import isclose

import pet177 as model
import score177 as score


@lru_cache(None)
def footprint(kind,t):
    f=score.scene(kind,t)
    x,y=f['center']
    mask=bytearray(88*88)
    for cx,cy,a,b,_ in f['ellipses']:
        for dx in range(-a,a+1):
            for dy in range(-b,b+1):
                if (dx*b)**2+(dy*a)**2>(a*b)**2:
                    continue
                u,v=cx+dx,cy+dy
                in_game=24<=x+u<204 and 44<=y+v<234
                in_work=276<=x+u<456 and 66<=y+v<234
                if kind=='embedded' and not in_game or kind=='behind' and (in_game or in_work):
                    continue
                mask[(v+44)*88+u+44]=1
    assert sum(mask)==f['visible']
    return sha256(mask).hexdigest()


def assess(row,i,trace,report):
    assert trace['frame']==i and trace['pose']==row and trace['parcels']==1
    assert trace['orientation'] in (1,-1)
    assert [trace[k] for k in ('cx','cz','elevation','span')]==[0,0,90,1080]
    assert isclose(trace['seconds'],row['clock']/report['hz'],abs_tol=1e-5)
    assert report['screen']==[480,270] and report['lookDirections']==9
    e=score.expected(row)
    f=e['f']
    state=trace['state']
    v=row['view']
    twin=v in score.TWINS
    wide=v in score.WIDE or row['id']==26
    assert all(state[k]==f['state'][k] for k in ('gaze','raw','gesture','notice'))
    assert state['center']==f['center'] and state['point']==e['probe'] and state['shells']==(34 if twin else 17)
    assert all(state[k]==e[k] for k in ('counts','pupils','target'))
    px,safe,x0,y0,x1,y1=(trace[p] for p in ('pixels','safe','left','top','right','bottom'))
    assert all(len(a)==40 for a in (px,safe,x0,y0,x1,y1))
    assert all(type(n)==int and n>=0 for n in px+safe)
    assert sum(px)==1080**2 and sum(safe)==1024*780
    flags=[]
    def require(ok,reason,*info):
        if not ok:
            flags.append([i,reason,*info])
    def box(tag):
        return [x0[tag],y0[tag],x1[tag],y1[tag]]
    def centre(tag,x,y,tol=1.5):
        require(abs(x0[tag]+x1[tag]+1-2*x)<2*tol and abs(y0[tag]+y1[tag]+1-2*y)<2*tol,
                'Projection',tag,[x,y],box(tag))
    for tag in range(1,40):
        require(px[tag]==safe[tag],'Outside guide',tag,px[tag],safe[tag])
        if px[tag]:
            x,y,r,b=box(tag)
            require(28<=x<=r<1052 and 150<=y<=b<930 and (r-x+1)*(b-y+1)>=px[tag],
                    'Safe bounds',tag,box(tag))
    if row['point']=='none':
        require(trace['visible']==f['visible'] and trace['mask']==footprint(row['kind'],row['clock']),
                'Logical pixel coverage',trace['visible'],f['visible'])
    else:
        require(trace['visible']==-1 and not trace['mask'] and px[23]>500,'Missing pointer')
    if not wide:
        require(trace['eyes']==[18,20]*(2 if twin else 1),'Pupil visibility',trace['eyes'])
        require(sum(px[4:21])>95000,'Glyph silhouette')
        for j in (6,9):
            cy=540.5 if twin else 530.5
            y=cy+f['ellipses'][j-4][1]*(6 if twin else 7)
            require(abs((y0[j]+y1[j]+1)*.5-y)<12,'Leaf pose',j,box(j))
    else:
        require(min(px[2],px[3])>=64000,'Window surfaces')
    if v in (3,4):
        expected=[f['probes'][k]['rgb'] for k in ('center','empty','rim')]
        actual=[[(q>>k)&255 for k in (16,8,0)] for q in trace['colours']]
        require(len(actual)==3 and all(abs(a-b)<=1 for x,y in zip(expected,actual) for a,b in zip(x,y)),
                'Alpha controls',actual,expected)
    if 6<=v<=8:
        require(px[28 if e['target']=='pet' else 29]>2700,'Click target marker')
    if 9<=v<=17 and not twin:
        gx,gy=state['gaze']
        centre(26,867+80*gx,421+80*gy)
        require(px[26]>4150,'Gaze grid')
        require(bool(px[27])==state['notice'],'Notice lamp')
        if state['gesture']=='rest':
            require(px[25]==0,'Hands should rest')
        else:
            centre(25,805 if state['gesture']=='left' else 929,681)
    require(px[32]>=1300,'Reference box')
    centre(32,84,864,18)
    for tag,x,y in ((33,48,177),(34,1032,906)):
        require(px[tag]==144,'Orientation fiducial',tag)
        centre(tag,x,y)
    return dict(index=i,pose=row,visible=px,measured=trace['visible'],mask=trace['mask'],
                logical=f['visible'],total=f['pixels'],target=state['target'],point=state['point'],
                gesture=state['gesture'],gaze=state['gaze'],raw=state['raw'],changes=state['counts'],
                pupilTags=trace['eyes'],colours=trace['colours']),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append(['Vertical orientation changed'])
    def at(i,t=60):
        return trace[ids[i,t]]
    def image(i,t):
        return hashes[f'{ids[i,t]:05}.png']
    for i in score.SWITCH:
        # At the centre of the gap, changing the order must leave the sprout visible.
        if (image(i,29)==image(i,30))!=(i==15):
            flags.append([i,'Unexpected transition'])
    for i in (3,4,5,6,7,8,16,26,30,31,32,35,38,48,49,54,55,56):
        if len({image(i,t) for t in (0,30,60)})<3:
            flags.append([i,'Movement not visible'])
    for a,b in ((3,4),(4,5),(6,7),(7,8),(9,10),(10,11),(11,12),(12,13),
                (15,16),(16,17),(18,19),(19,20),(20,21),(22,23),(23,24),(24,25),
                (29,30),(30,31),(31,32),(42,43),(43,44),(45,46),(46,47),(48,49),(49,50),
                (51,52),(52,53),(54,55),(55,56)):
        if image(a,60)!=image(b,0):
            flags.append([a,b,'Unexpected discontinuity'])
    if at(5,20)['visible']!=1392 or at(54)['visible']!=2835:
        flags.append(['Clipping control failed'])
    if at(50)['state']['counts']!=[22,1]:
        flags.append(['Gaze hysteresis mismatch'])
    return dict(edge=[ids[5,20],ids[54,60]],alpha=[ids[14,t] for t in (29,30)],
                stack=[ids[17,t] for t in (29,30)],click=[ids[i,60] for i in (20,22,23,25)],
                keys=[ids[i,60] for i in (29,30,31,32)],jitter=[ids[i,60] for i in (48,49,50)],
                note='No live input. Full masks are read only where pointer markers are absent.')
