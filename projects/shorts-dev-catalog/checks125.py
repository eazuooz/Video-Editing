"""Compare the independent editor solver, visible pixel IDs and camera projections."""
from math import isfinite
import score125 as score


def compare(key,actual,want):
    if isinstance(want,dict):
        if not isinstance(actual,dict) or set(actual)!=set(want):
            raise ValueError((key,'Different fields'))
        for name,value in want.items():
            compare(name,actual[name],value)
    elif isinstance(want,list):
        # Vector3 is written as named components by JsonUtility.
        if isinstance(actual,dict) and set(actual)==set('xyz'):
            actual=[actual[c] for c in 'xyz']
        if not isinstance(actual,list) or len(actual)!=len(want):
            raise ValueError((key,'Missing measurements'))
        for a,b in zip(actual,want,strict=True):
            compare(key,a,b)
    elif type(want) in (int,float):
        tol=.025 if key=='marks' else .003
        if type(actual) not in (int,float) or not isfinite(actual) or abs(actual-want)>tol:
            raise ValueError((key,actual,want))
    elif type(actual)!=type(want) or actual!=want:
        raise ValueError((key,actual,want))


def assess(row,frame,readings):
    if len(readings)!=2:
        raise ValueError('Need a simultaneous pair')
    q=score.expected(row)
    flags=[]
    for j,r in enumerate(readings):
        kind=score.kind(row,j)
        for key in ('id','view','tick','clock'):
            compare(key,r[key],row[key])
        compare('kind',r['kind'],kind)
        compare('panel',r['panel'],j)
        compare('frame',r['frame'],frame)
        compare('state',r['state'],q)
        compare('marks',r['marks'],score.projection(row,q,j))
        a=r['visible']
        if len(a)!=16 or any(type(n)!=int or n<0 for n in a) or sum(a)!=1080*540 or a[9]:
            raise ValueError((frame,j,'Bad visibility data'))
        def require(ok,reason):
            if not ok:
                flags.append([frame,j,reason])
        if kind in ('robot','plan'):
            # At the neutral pose a vertical shin is directly behind its
            # knee from above. Use the oblique camera for lower-link coverage.
            require(a[1]>1500 and min(a[2],a[8])>300,'Missing body, upper links or knees')
        if kind=='robot':
            require(a[3]>300,'Missing lower links')
        if kind in ('robot','toe'):
            require(a[4]>40,'Missing fixed cone')
        if kind in ('triangle','toe','edge'):
            require(a[10]>60 and a[3]>200,'Check toe and lower link')
        if kind=='triangle':
            require(a[2]>400 and a[8]>250,'Check upper link or knee')
        if kind=='toe':
            require(a[5]>50,'Missing floor mark')
            if row['view']>=5:
                require(a[6]>50,'Missing hip ring')
        if kind=='edge':
            require(a[7]>1000,'Missing cutaway')
        m=r['marks']
        for n in ([13,14,15,16,17,18] if kind=='plan' else [0,1,2,3] if kind=='triangle' else [2]):
            x,y=m[n*2:n*2+2]
            require(24<=x<=1056 and 24<=y<=516,'Clipped guide mark')
    return dict(frame=frame,id=row['id'],tick=row['tick'],view=row['view'],clock=row['clock'],
                state=readings[0]['state'],marks=[r['marks'] for r in readings],
                visible=[r['visible'] for r in readings]),flags


def comparisons(ids,checks):
    def get(i,t=30):
        return checks[ids[i,t]]['state']
    frozen,locked=get(11,60),get(15,60)
    launch,land,next_group=get(22,60),get(32,0),get(32,20)
    low,high=get(48),get(49)
    def y(p):
        return p['y'] if isinstance(p,dict) else p[1]
    result=dict(slip=[frozen['slip'],locked['slip']],
                transition=[launch['legs'][0]['phase'],land['legs'][0]['phase'],next_group['legs'][3]['phase']],
                contactCounts=[get(31)['contacts'],land['contacts'],get(32,40)['contacts']],
                knees=[y(q['legs'][0]['knee']) for q in (low,high)],
                edgeGap=[get(52)['legs'][0]['gap'],get(54,45)['legs'][0]['gap']],
                missing=[get(58)['legs'][0]['miss'],get(59,60)['legs'][0]['miss']])
    compare('paired readings',result,dict(slip=[12,0],transition=['launch','land','launch'],
            contactCounts=[3,6,3],knees=[11.2,40],edgeGap=[-2,12],missing=[10,0]))
    return result
