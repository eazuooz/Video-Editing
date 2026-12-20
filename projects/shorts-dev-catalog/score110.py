"""Map the approved 60 Hz attic clock to recorded frames. No image interpolation."""
from flight110 import require


def index_at(c,local,poses):
    require(0<=local<c['count'] and 'sourcePts' not in c,'Invalid lab frame')
    shot,t,index=c['views'][local]
    require(shot==c['shot'] and t==local and 0<=index<len(poses),'Wrong recorded frame')
    pose=poses[index]
    require(pose['id']==c['id'] and pose['tick']==c['clockFrames'][local],'Mismatched pose')
    return index


def samples(cues):
    result=[]
    for c in cues:
        end=c['count']-1
        if 'sourcePts' in c:
            points=set(range(end+1))
        else:
            points={0,end,end//2}
            for edge in ('start','end','release'):
                k=c['edges'][edge]
                points.update((max(0,k-1),min(end,k)))
            for change in c['changes'].values():
                k=change['frame']
                points.update((k-1,k))
            # Check the first frame exposing each distinct native pose.
            ticks=c['clockFrames']
            points.update(k for k in range(1,len(ticks)) if ticks[k]!=ticks[k-1])
        assert min(points)>=0 and max(points)<=end
        result.extend([c['id'],c['start']+k] for k in sorted(points))
    return result
