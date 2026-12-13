"""Top view of an illustrative cluster assignment. Two cameras, one fixed set of lights.
All lamps and the eye lie in the same horizontal plane. The glass clips the
reflected view to the part visible through the mirror. Touching counts as overlap.
"""
from math import hypot
from mirror030 import eye_depth, mirror_half_width, half_field
from series import read, P, sha, store

lamps = {'A':(-.82,1.35,.34), 'B':(.66,2.58,.20), 'C':(1.74,2.22,.31)}
eye = eye_depth

def zones(back):
    # Near and far are relative to each eye. Limit both views to the same strip of room.
    out=[]
    for a,b in ((.25,1.75),(1.75,3.25)):
        w=lambda z:(eye+z)*min(half_field,mirror_half_width/eye) if back else (eye-z)*half_field
        for k in range(4):
            left,right=k*.5-1,k*.5-.5
            corners=[(left*w(a),a),(right*w(a),a),(right*w(b),b),(left*w(b),b)]
            out.append(dict(row='near' if (a>1)==(not back) else 'far',col=k+1,corners=corners))
    return out

def distance(polygon,x,z):
    distances=[]
    cross=[]
    for (ax,az),(bx,bz) in zip(polygon,polygon[1:]+polygon[:1]):
        u,v=bx-ax,bz-az
        cross.append(u*(z-az)-v*(x-ax))
        f=max(0,min(1,(u*(x-ax)+v*(z-az))/(u*u+v*v)))
        distances.append(hypot(ax+f*u-x,az+f*v-z))
    return 0 if min(cross)>=0 else min(distances)

def assign(back):
    result=[]
    for cell in zones(back):
        hits=[]
        for key,(x,z,r) in lamps.items():
            d=distance(cell['corners'],x,z)
            # Check the actual slanted polygon; a rectangular bounding test overcounts.
            witness=any(hypot(max(0,lo-x,x-hi),z-h)<=r for j in range(1001)
                        for h,lo,hi in [slice_at(cell['corners'],j/1000)])
            assert witness==(d<=r)
            if d<=r:hits.append(key)
        result.append(dict(**cell,lights=hits))
    return result

def slice_at(poly,t):
    def m(a,b):return a+(b-a)*t
    a,b,c,d=poly
    return m(a[1],d[1]),m(a[0],d[0]),m(b[0],c[0])

def test():
    unit=[(0,0),(1,0),(1,1),(0,1)]
    assert distance(unit,.5,.5)==0 and distance(unit,2,.4)==1
    assert distance(unit,2,2)>1 and distance(unit,2.0001,.4)>1
    views={}
    for back in (False,True):
        cells=assign(back)
        for cell in cells:
            for x,z in cell['corners']:
                assert abs(x)<=(eye+z if back else eye-z)*half_field+1.e-8
                if back:assert abs(x)*eye/(eye+z)<=mirror_half_width+1.e-8
        views['mirror' if back else 'direct']=cells
    def cols(view,key):
        return [c['col'] for c in views[view] if key in c['lights']]
    assert cols('direct','B')==[4] and cols('mirror','B')==[3]
    assert not cols('direct','C') and cols('mirror','C')
    return views

if __name__=='__main__':
    from pathlib import Path
    plan=P/'drafts/030-preflight.json'
    assert sha(plan)==read(P/'trials/030-input.json')['plan']
    record=dict(n=30,shot='D3',cues=[19,20,21,22],plan=sha(plan),source=sha(Path(__file__)),
        optics=sha(P/'mirror030.py'),eye=eye,glassHalfWidth=mirror_half_width,lamps=lamps,views=test(),
        comparison='B를 움직이지 않아도 왼쪽부터 세면 네 번째 칸에서 세 번째 칸으로 달라진다. C는 눈앞 시야의 어느 칸에도 안 닿지만 반사 시야에는 들어온다.',
        teaching='등을 먼저 고정하고 바닥 격자만 바꾼다. B의 표식과 칸 번호를 따라가고 C까지 목록에 추가해 앞서 계산한 명단이 맞지 않음을 보여 준다.',
        limitations='시야를 가로 네 칸으로 단순화한 수평 절단면이다. 실제 엔진의 칸 수, 등 배치, 실행 시간과 구분한다.',captured=False,locked=False)
    out=P/'trials/030-lights.json'
    import json
    record=json.loads(json.dumps(record))
    if not out.exists():store(out,record)
    assert read(out)==record
    print(sha(out))
