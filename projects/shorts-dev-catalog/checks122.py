"""Check Unity measurements against platform122 via an independent cue projection."""
from math import isfinite
import score122 as score


def compare(key,actual,want):
    if isinstance(want,list):
        if not isinstance(actual,list) or len(actual)!=len(want):
            raise ValueError((key,'Wrong number of values'))
        for a,b in zip(actual,want,strict=True):
            compare(key,a,b)
    elif isinstance(want,dict):
        if set(actual)!=set(want):
            raise ValueError((key,'Different fields'))
        for name,value in want.items():
            compare(name,actual[name],value)
    elif isinstance(want,float) or key in ('front','reference'):
        if type(actual) not in (int,float) or not isfinite(actual) or abs(actual-want)>.002:
            raise ValueError((key,actual,want))
    elif actual!=want or type(actual)!=type(want):
        raise ValueError((key,actual,want))


def assess(row,frame,readings):
    q=score.expected(row)
    v=row['view']
    if len(readings)!=2:
        raise ValueError('Need a pair of simultaneous views')
    issues=[]
    for j,r in enumerate(readings):
        for key in ('id','view','tick','mode','index'):
            compare(key,r[key],row[key])
        compare('frame',r['frame'],frame)
        compare('panel',r['panel'],j)
        kind=('mesh' if v==8 else 'map') if j else ('cab' if v>=15 else 'train')
        compare('kind',r['kind'],kind)
        compare('state',r['state'],q)
        compare('marks',r['marks'],score.map_marks(row,q) if kind=='map' else [])
        a=r['visible']
        if len(a)!=22 or any(type(n)!=int or n<0 for n in a) or sum(a)!=1080*540 or any(a[k] for k in (2,4,9)):
            raise ValueError((frame,j,'Invalid coverage histogram'))
        def require(ok,reason):
            if not ok:
                issues.append([frame,j,reason])
        trees=a[10:16]
        village=a[16:]
        if kind=='mesh':
            require(a[6]>250 and trees[0]>900,'Check the triangle edges and tree surface')
            require(sum(a)==a[0]+a[6]+trees[0],'Unrelated object in the close-up')
            continue
        if kind in ('train','map'):
            require(a[1]>=400,'Train outside the panel')
            require(a[7]>=500,'Track missing')
        if kind=='map':
            require(a[3]>=12,'Missing FBX station lamps')
            for n,area in enumerate(trees):
                require(area>=75 if n<q['trees'] else area==0,f'Incorrect visibility of tree {n+1}')
            count=q['completed'] if v>=15 else (6 if q['showNext'] else 0)
            for n,area in enumerate(village):
                require(area>=100 if n<count else area==0,f'Incorrect visibility of house {n+1}')
            require(a[5]>300 if row['id']>=57 else a[5]==0,'Check tunnel cutaway')
        if kind=='cab':
            closed=row['id']>=57 and q['front']<16
            require(a[8]>=200 if closed else a[8]==0,'Exit screen and track position disagree')
            require(sum(village)>=800 if q['showNext'] else sum(village)==0,
                    'Missing village or premature reveal')
    return dict(frame=frame,id=row['id'],tick=row['tick'],view=v,state=readings[0]['state'],
                marks=readings[1]['marks'],visible=[r['visible'] for r in readings]),issues
