"""Distance and first unobstructed sightline for the 028 teaching route, in metres."""
from math import hypot, isclose
from series import P,read,store,sha

goal=(100.0,0.0)
centre=(50.0,0.0)
speed=5
fps=60

def nearest(a,b,point):
    dx,dy=b[0]-a[0],b[1]-a[1]
    if dx==dy==0:
        return hypot(point[0]-a[0],point[1]-a[1])
    t=((point[0]-a[0])*dx+(point[1]-a[1])*dy)/(dx*dx+dy*dy)
    t=min(1,max(0,t))
    return hypot(point[0]-a[0]-dx*t,point[1]-a[1]-dy*t)

def path(offset,radius):
    mid=(50,offset)
    leg=hypot(*mid)
    if nearest((0,0),mid,centre)<=radius:
        raise ValueError('Path enters the obstacle')
    n=round(leg/speed*fps)
    assert isclose(n/fps*speed,leg)
    distance=0
    visibility=[]
    for i in range(n*2+1):
        position=(50*i/n,offset*(1-abs(i-n)/n))
        if i:
            step=hypot(position[0]-previous[0],position[1]-previous[1])
            assert isclose(step,speed/fps)
            distance+=step
        visibility.append(nearest(position,goal,centre)>radius)
        previous=position
    assert position==goal and isclose(distance,2*leg)
    first=visibility.index(True)
    assert all(visibility[first:]) and not any(visibility[:first])
    return dict(mid=mid,radius=radius,metres=round(distance,2),seconds=n*2/fps,firstVisible=first)

def experiment():
    clear=path(0,-1)   # negative radius means no obstruction
    bend=path(37.5,-1)
    narrow=path(37.5,10)
    wide=path(37.5,18)
    assert clear['metres']==100 and clear['seconds']==20
    assert bend['metres']==narrow['metres']==wide['metres']==125
    assert bend['seconds']==narrow['seconds']==wide['seconds']==25
    assert bend['firstVisible']==0<narrow['firstVisible']<wide['firstVisible']<750
    for shift,radius in [(0,18),(37.5,30)]:
        try:path(shift,radius)
        except ValueError:continue
        raise AssertionError('Through or tangent route allowed')
    return dict(clear=clear,bend=bend,narrow=narrow,wide=wide)

if __name__=='__main__':
    source=P/'trials/028-reference-listening.json'
    assert sha(source)=='2ddc88fb56facc4395e7f894e2c9b9e2353248b38edf9847b369bc4af5c6b095'
    report=dict(n=28,source=sha(source),runner=sha(P/'ridge028.py'),fps=fps,speed=speed,
                experiment=experiment(),limit='평면에서 시선과 장애물이 맞닿으면 보이지 않는 것으로 계산한다. 길이와 시간은 측정값이고, 체감 거리를 수치화하지 않는다.',
                realFootage=False,engineProof=False,locked=False)
    f=P/'trials/028-ridge.json'
    if not f.exists():store(f,report)
    import json
    assert read(f)==json.loads(json.dumps(report))
    print(sha(f),report['experiment'])
