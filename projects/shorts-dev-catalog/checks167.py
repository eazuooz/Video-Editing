"""Compare native masks, crate identities and clocks against the independent board."""
from functools import lru_cache
from math import isclose, pi, sin
import mail167 as model
import score167 as score


expected=score.expected


@lru_cache(None)
def reference():
    return model.report()


def courier_point(row):
    x,y=score.project(*score.frame(row)['personCm'])
    bob=.025*sin(pi*(row['clock']%30)/30) if row['action']==1 else 0
    return [x,y-96*(.36+bob)]


def seals(row):
    return [[x,y-4.16] for x,y in map(lambda p:score.project(*p),score.frame(row)['boxesCm'])]


def can_occlude(row,k):
    """Only the courier, overhead rig or moving cargo may cover another latch."""
    if k==row['box']:
        return False
    dots=seals(row)
    x,y=dots[k]
    u,v=score.project(*score.frame(row)['personCm'])
    if abs(x-u)<56 and v-170<=y<=v+35:
        return True
    if row['box']>=0:
        u,v=dots[row['box']]
        if abs(x-u)<87 and y<=v+65:
            return True
    return False


def assess(row,i,tr,report_model):
    assert tr['frame']==i and tr['pose']==row and report_model==reference()
    state=expected(row)
    assert tr['parcels']==state['count'] and tr['orientation'] in (-1,1)
    for k,v in [('cx',2.3125),('cz',.8125),('span',6.75),('elevation',53.130102),('seconds',row['clock']/60)]:
        assert isclose(tr[k],v,abs_tol=.0001)
    obs=tr['state']
    for k in ('elapsed','late','count'):
        assert obs[k]==state[k]
    for k in ('person','boxes'):
        assert len(obs[k])==len(state[k]) and all(abs(a-b)<.002 for a,b in zip(obs[k],state[k]))
    pix,safe=tr['pixels'],tr['safe']
    assert len(pix)==len(safe)==46 and sum(pix)==1080**2 and sum(safe)==1024*780
    assert all(0<=a<=b for a,b in zip(safe,pix))
    flags=[]
    def fail(what,*v):
        flags.append([i,what,*v])
    def measured(tag):
        return [round(tr[k][tag]/max(1,pix[tag])+.5,3) for k in ('sumX','sumY')]
    def check_point(tag,point):
        if max(abs(a-b) for a,b in zip(measured(tag),point))>.7:
            fail('Centroid changed',tag,measured(tag),point)
    for k,n in enumerate(pix):
        if n and k>=2 and (safe[k]!=n or not (28<=tr['left'][k]<=tr['right'][k]<1052
                                            and 150<=tr['top'][k]<=tr['bottom'][k]<930)):
            fail('Outside the review area',k)
    if pix[0] or pix[3]<2700 or pix[5]<300 or pix[6]<100 or pix[7]<320 or not 1240<=pix[8]<=1400:
        fail('Board, mailbox or courier hidden',pix[:9])
    check_point(8,courier_point(row))
    if bool(pix[4])!=bool(row['path']):
        fail('Wrong route in view')
    if (row['spare']<0 and pix[9]) or (row['spare']>=0 and pix[9]<350):
        fail('Open tile hidden',pix[9])
    if (pix[11]<1350 if row['box']>=0 else pix[11]!=0):
        fail('Grabber visibility',pix[11])
    if pix[12]!=60*min(state['elapsed'],240) or pix[14]!=60*state['late']:
        fail('Time scale',pix[12],pix[14])
    points=seals(row)
    covered=[]
    for k,point in enumerate(points):
        dot=32+k
        if can_occlude(row,k):
            covered.append(k)
            continue
        if pix[16+k]<2100 or not 280<=pix[dot]<=350:
            fail('Crate or front latch hidden',k,pix[16+k],pix[dot])
        check_point(dot,point)
    if any(pix[16+len(points):30]) or any(pix[32+len(points):]):
        fail('Unexpected cargo')
    return dict(frame=i,id=row['id'],view=row['view'],tick=row['tick'],clock=row['clock'],
                elapsed=state['elapsed'],late=state['late'],boxes=state['count'],spare=row['spare'],
                courier=measured(8),movingSeal=measured(32+row['box']) if row['box']>=0 else None,
                potentialOcclusions=covered,visibleCrates=sum(n>0 for n in pix[16:30])),flags


def comparisons(ids,trace,hashes,flags):
    def at(i,t=60):
        return trace[ids[i,t]]
    def image(i,t=60):
        return hashes[f'{ids[i,t]:05}.png']
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Orientation changed')
    for group in ((16,17),(31,49),(33,50),(41,43,44),(51,52,53),(46,54)):
        if len({image(i) for i in group})!=1:
            flags.append(['Frozen pose changed',list(group)])
    for i in (6,10,14,16,25,26,27,28,31,32,33,36,40,41):
        if image(i,0)==image(i):
            flags.append([i,'Missing motion'])
    def elapsed(i):
        p=at(i)['pixels']
        return (p[12]+p[14])/60
    moving=at(31)['state']
    k=at(31)['pose']['box']
    clearance=moving['boxes'][3*k+1]-model.PERSON_HEIGHT_CM
    if clearance!=45 or moving['boxes'][3*k]!=moving['person'][0]:
        flags.append('No overhead crossing')
    arrivals=[elapsed(i) for i in (8,11,16,41)]
    if arrivals!=[120,180,270,240]:
        flags.append(['Arrival times',arrivals])
    return dict(arrivalTicks=arrivals,clearanceCm=clearance,
                freeTiles=[at(i)['pose']['spare'] for i in (20,27,29,35,38,41,46)],
                parcelTotals=[at(i)['parcels'] for i in (20,29,35,38,41,46)],
                deadlinePixels=[at(i)['pixels'][14] for i in (15,16)])
