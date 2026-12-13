"""Analytic screen-space reflection tests for two different surfaces.

In eye space the camera looks down -z. The input is the depth and colour
of the visible red patch, sampled at pixel centres before any reflections
are composited. A uniform background is placed eight metres away. No
history, probe fallback or hidden second layer can supply a missing pixel.
"""
from mirror030 import picture,half_field
from math import floor
from series import read, P, sha, store
from pathlib import Path

W=1080
def project(p):
    x,y,z=p
    return ((x/(z*half_field)+1)*W/2,(1-y/(z*half_field))*W/2)
def pixel(p):
    u,v=project(p)
    return floor(u),floor(v)
def inside(p):
    u,v=p
    return 0<=u<W and 0<=v<W
def sample(uv,bag):
    u,v=uv
    x,y,d=bag
    dx=((u+.5)*2/W-1)*half_field*d-x
    dy=(1-(v+.5)*2/W)*half_field*d-y
    return ('bag',d) if abs(dx)<.18 and abs(dy)<.20 else ('wall',8.)

def lesson(kind,bag):
    x,y,d=bag
    if kind=='mirror':
        other=(x,y,8-d)
        f=4/(8-d)
    else:
        assert kind=='water'
        other=(x,-2.10-y,d)
        f=-1.05/other[1]
    start=tuple(f*i for i in other)
    assert 0<f<1 and inside(pixel(start))
    if kind=='mirror':
        assert abs(start[2]-4)<.000001 and abs(start[0])<=2.
        assert abs(start[0]-picture(x)['contact'])<.000001
    else:
        assert abs(start[1]+1.05)<.000001
    direction=tuple(b-a for a,b in zip(start,bag))
    # Equal forward and reflected directions except for the sign at the surface normal.
    for i in range(3):
        sign=-1 if i==(2 if kind=='mirror' else 1) else 1
        assert abs(direction[i]-sign*start[i]*(1-f)/f)<.00001
    steps=128
    trace=[]
    for k in range(1,steps+9):
        p=tuple(a+b*k/steps for a,b in zip(start,direction))
        uv=pixel(p)
        if not inside(uv):
            status='outside'
            break
        name,z=sample(uv,bag)
        if k==1 or k%8==0:
            trace.append(dict(at=k,pixel=uv,rayDepth=round(p[2],4),visibleDepth=z))
        if abs(p[2]-z)<.012:
            assert name=='bag' and abs(k-steps)<=2
            status='hit'
            break
    else:status='no match'
    return dict(surface=kind,centre=bag,intersection=start,glassOrWater=pixel(start),
                direct=pixel(bag),stop=k,status=status,trace=trace)

def test():
    near=lesson('mirror',(.75,0.,2.))
    off=lesson('mirror',(2.5,0.,2.))
    water=lesson('water',(.34,-.45,3.4))
    assert near['status']==water['status']=='hit' and off['status']=='outside'
    assert pixel((2.5-.18,0.,2.))[0]>W and off['stop']<128
    # A real colour lookup has no red available even at the patch's nearest edge.
    assert all(sample((u,W//2),(2.5,0.,2.))[0]=='wall' for u in range(W))
    assert water['glassOrWater'][1]>water['direct'][1]
    assert pixel((0.,0.,1.))==(540,540)
    return [near,off,water]
if __name__=='__main__':
    import json
    plan=sha(P/'drafts/030-preflight.json')
    assert plan==read(P/'trials/030-input.json')['plan']
    r=dict(n=30,shot='D6',cues=list(range(36,43)),draft=plan,driver=sha(Path(__file__)),geometry=sha(P/'mirror030.py'),
        cases=test(),size=[W,W],depth='linear metres',pixelOrigin='top left',
        notes='수직 거울과 수면에서 반사 방향이 서로 다르다. 거울 안에 보이는 가방이 실제 화면을 완전히 벗어나면 반사 경로가 테두리에서 끊긴다. 이전 프레임과 보조 반사는 사용하지 않는다.',
        limits='한 겹의 빨간 면으로 확인한 기준값이다. Unity에서 가방의 색과 깊이 텍스처를 다시 읽고 가려짐과 화면 이탈을 따로 확인한다.',unity=False,gameScope=False)
    f=P/'trials/030-depth.json'
    if not f.exists():store(f,r)
    assert json.loads(json.dumps(r))==read(f)
    print(sha(f),[(t['surface'],t['glassOrWater'],t['direct'],t['status'],t['stop'])for t in r['cases']])
