"""CPU projection and full depth-tested pixel-centre checks for the signal-panel pilot."""
from math import cos, isclose, radians, sin

import score141 as score
import tiles141 as model

S,C=sin(radians(70)),cos(radians(70))


def compare(actual,want,key='reading'):
    if isinstance(want,dict):
        assert type(actual)==dict and actual.keys()==want.keys(),(key,actual,want)
        for k,v in want.items():
            compare(actual[k],v,key+'.'+k)
    elif isinstance(want,list):
        assert type(actual)==list and len(actual)==len(want),(key,actual,want)
        for j,v in enumerate(want):
            compare(actual[j],v,f'{key}[{j}]')
    elif type(want)==float:
        assert type(actual) in (int,float) and isclose(actual,want,abs_tol=.00012),(key,actual,want)
    else:
        assert type(actual)==type(want) and actual==want,(key,actual,want)


def centers(row):
    """The comparison plate is explicitly above the board even when seated.
    Leave 6 px along its edge out of the test for the obscured lower layer.
    """
    v=row['view']
    if v in score.DETAIL:
        for y in range(8):
            for x in range(8):
                yield x,y,0,416+(x-3.5)*66,475+(y-3.5)*66*S,False
        return
    moving=v in (2,18)
    left=96+row['slide']*20
    up=(.6+row['lift']*20)*C
    top=540-320*S-up
    for y in range(32):
        py=540+(y-15.5)*20*S
        for x in range(32):
            q=y//16*2+x//16
            px=106+x*20
            hidden=(moving and q==0 and left-6<px<left+326 and top-6<py<top+320*S+6)
            if moving and q==1:
                yield x,y,q,left+(x-15.5)*20,py-up,False
            else:
                yield x,y,q,px,py,hidden


def expected(row):
    state=score.expected(row)
    counts=[0]*16
    hidden=0
    for x,y,q,u,v,under in centers(row):
        assert 100<u<732 and 188<v<856,(row['id'],row['tick'],x,y,u,v)
        if under:
            hidden+=1
        else:
            packed=state['packed'][y*4+x//8]
            counts[4*q+(packed>>(14-2*(x%8))&3)]+=1
    assert sum(counts)+hidden==(64 if row['view'] in score.DETAIL else 1024)
    assert 0<=hidden<=256
    if row['view'] in (2,18):
        assert sum(counts[4:8])==256 and sum(counts[8:])==512
        if row['clock'] in (0,60):
            assert hidden==(256 if row['clock'] else 0)
    state.update(sampled=counts,hidden=hidden,rackChecks=1024 if row['view'] in score.RACK else 0)
    return state


def assess(row,i,trace,report_model):
    assert report_model['patterns']==[list(tile) for tile in model.PATTERNS]
    assert not report_model['gameInternals']
    compare(trace['pose'],row,'pose')
    want=expected(row)
    actual=dict(trace['state'])
    errors=actual.pop('errors')
    first=actual.pop('firstError')
    compare(actual,want,'state')
    compare([trace[k] for k in ('cx','cz','span','elevation')],[540.,0.,1080.,70.],'camera')
    compare(trace['seconds'],row['clock']/model.HZ,'seconds')
    assert trace['frame']==i and trace['switches']==1 and trace['orientation'] in (-1,1)
    pixels,safe=trace['pixels'],trace['safe']
    assert sum(pixels)==1080**2 and sum(safe)==1024*780
    assert all(len(trace[k])==32 for k in ('pixels','safe','left','right','top','bottom'))
    assert all(0<=a<=b for a,b in zip(safe,pixels))
    v=row['view']
    flags=[]
    def check(ok,*msg):
        if not ok:
            flags.append([i,*msg])
    def show(t,n):
        check(safe[t]>=n,'Visibility',t,safe[t],n)
    def center(t,x,y,dx=2,dy=2):
        a=(trace['left'][t]+trace['right'][t]+1)*.5
        b=(trace['top'][t]+trace['bottom'][t]+1)*.5
        check(abs(a-x)<=dx and abs(b-y)<=dy,'Projection',t,a,b,round(x,2),round(y,2))
    check(errors==0 and first==-1,'Wrong indexed colour or depth mask',errors,first)
    for t in range(2,32):
        check(pixels[t]==safe[t],'Outside the guide',t,pixels[t],safe[t])
    for t,y in ((30,190),(31,891)):
        show(t,300)
        center(t,1018,y)
    show(2,11000)
    show(3,75)
    center(2,883,281,10,15)
    for j,count in enumerate(want['sampled']):
        if count:
            # A partially covered pixel need not expose its whole square.
            minimum=2800 if v in score.DETAIL else 100 if j<4 and v in (2,18) else 235
            show(j+8,count*minimum)
    if v in (2,18):
        center(27,256+row['slide']*20,540-160*S-(2.6+20*row['lift'])*C,3,3)
        if row['clock']==60:
            check(sum(pixels[8:12])==0,'Lower plate visible after full registration')
    if v in score.DETAIL:
        show(27,1600)
        show(24,row['shown']*1950)
        show(25,(16-row['shown'])*1950)
        show(26,950)
    elif v in score.RACK:
        show(24,want['slots']*1240)
        show(25,(16-want['slots'])*1240)
        show(26,2900)
        if row['arrow']:
            show(28,18100)
            center(28,883,785)
        else:
            check(pixels[28]==0,'Unrequested arrow')
    else:
        show(24,28500)
        if v in (3,4,5,13,14):
            show(25,1300)
    return dict(frame=i,id=row['id'],view=v,clock=row['clock'],case=score.name(row),
                state=trace['state'],visible=safe[2:]),flags


def comparisons(ids,trace,hashes,flags):
    if len({t['orientation'] for t in trace})!=1:
        flags.append('Orientation changed')
    def same(a,b):
        return hashes[f'{ids[a]:05}.png']==hashes[f'{ids[b]:05}.png']
    for i,v in score.VIEWS.items():
        if score.VIEWS.get(i+1)==v or i in (11,20,23,29,32):
            if not same((i,60),(i+1,0)):
                flags.append([i,'Discontinuous shared boundary'])
    for a,b,reason in ((6,7,'Lift'),(7,8,'Land'),(10,11,'Palette'),
                       (13,14,'Other colours'),(21,22,'Low bytes'),(22,23,'High bytes'),
                       (29,32,'Recover slots'),(36,37,'Fill free slot'),
                       (42,43,'Colour spill'),(45,46,'All four glints'),(48,49,'One glint')):
        if same((a,60),(b,60)):
            flags.append([a,b,reason])
    if not same((8,60),(56,60)):
        flags.append('Opening comparison and closing alignment disagree')
    def s(i):
        return trace[ids[i,60]]['state']
    layers=[s(k) for k in (29,30,31,32)]
    compare([a['packed'] for a in layers],[s(29)['packed']]*4,'same pattern at all four costs')
    compare([a['selector'] for a in layers],[s(29)['selector']]*4,'same colour choices')
    baseline=s(32)['packed']
    def changed(i):
        return sum(((x^y)>>(2*b)&3)!=0 for x,y in zip(baseline,s(i)['packed']) for b in range(8))
    measured=dict(patternBytes=[a['bytesUsed'] for a in layers],slotsAfterArrow=s(37)['slots'],
                  bits=s(23)['reading'],indexChanges=[changed(i) for i in (43,46,49)],
                  packedAgreement=s(8)['same'],colourAgreement=s(8)['sameColor'],
                  saved=s(29)['bytesUsed']-s(32)['bytesUsed'])
    compare(measured,dict(patternBytes=[256,192,128,64],slotsAfterArrow=5,
                          bits=[0,0,1,2,2,3,3,3],indexChanges=[0,16,4],
                          packedAgreement=256,colourAgreement=48,saved=192),'examples')
    return measured
