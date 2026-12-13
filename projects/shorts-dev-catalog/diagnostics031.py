"""Expected world coordinates for the Unity pilot. These are not measurements of shipped code."""
from math import hypot, isclose, radians, cos, sin
from series import P, W, read, sha, store, json
from score031 import samples, verify
from dot031 import similarity, light, fov

def observe(p):
    i=p['id']
    x,z=p['x'],p['z']
    if p['view']==3:
        # The return walk deliberately faces the same way as the entry.
        if i==26:room='garden' if x>0 else 'hall'
        elif i==27:room='hall' if x<0 else 'garden'
        else:room='hall'
        return dict(room=room,thresholdContact=abs(x)<1.e-7,doorWidth=2)
    c=similarity((1,0),(x,z))
    if p['view']==4:
        # The centre of a unit sphere is at (0,0). Its top-view probe is at (1,0).
        # A strip of parallel rays of width 0.36 crosses the tangent x=1.
        # This is a local planar patch; do not draw this strip as an arc on the ball.
        width=.36
        a=radians(p['angle'])
        ends=[]
        if c>1e-6:
            for offset in [-width/2,width/2]:
                startX=1+3*cos(a)-offset*sin(a)
                startZ=3*sin(a)+offset*cos(a)
                if startX<=1:continue
                ends.append(startZ-(startX-1)*sin(a)/cos(a))
        if len(ends)==2:
            assert isclose(ends[1]-ends[0],width/c,abs_tol=1.e-7)
        return dict(cosine=c,direct=light(p['angle']),incidentWidth=width,
                    tangentSpan=ends if len(ends)==2 else [],illuminated=c>1.e-6)
    length=hypot(x,z)
    shown=length*(1.-p['weight'])+p['weight']
    data=dict(cosine=c,tip=[shown*x/length,shown*z/length],foot=[shown*c,0])
    if p['view']==2:
        # Hinged panel rises across the ray at half distance. Test at the eye's height.
        wall=p['wall']
        obstruction=wall>=.5 and abs(z*.5-1.6)<=1.
        if obstruction:assert abs(x*.5-1.915111)<.002
        data.update(rawLength=length,signal=fov((x,z),obstruction),wallHeight=2*wall,
                    marker=[x,z],beamBlocked=obstruction)
    return data

def run():
    design=read(P/'trials/031-framing.json')
    assert design['draft']==sha(P/'plans/031.json')
    assert sha(P/'score031.py')==design['motion'] and verify()==design['tests']
    assert sha(P/'dot031.py')==read(P/'trials/031-math.json')['code']
    rows=[dict(pose=p,expected=observe(p))for p in samples()]
    def pick(i,t=.5):
        return next(r['expected']for r in rows if (r['pose']['id'],r['pose']['t'])==(i,t))
    assert pick(13)['foot'][0]>1 and pick(14,1)['foot'][0]<.5
    assert [pick(19,t)['signal']for t in (.5,.75)]==['visible','wall']
    assert [pick(20,t)['signal']for t in (0,.25,1)]==['wall','visible','range']
    assert pick(26)['room']=='hall' and pick(27)['room']=='garden'
    assert pick(28)['thresholdContact'] and pick(28,1)['room']=='hall'
    assert all(isclose(max(pick(i)['tangentSpan']),z,abs_tol=1e-6)for i,z in [(32,.18),(34,.36)])
    assert pick(35,1)['direct']==0 and not pick(35,1)['tangentSpan']
    data=dict(n=31,design=sha(P/'trials/031-framing.json'),code=sha(P/'diagnostics031.py'),
              model=sha(P/'dot031.py'),score=design['motion'],rows=rows,nativeCapture=False)
    name='031-expected-'+sha(P/'diagnostics031.py')[:16]+'.json'
    dst=W/name
    if not dst.exists():store(dst,data)
    assert data==read(dst)
    print(name,sha(dst),len(rows))

if __name__=='__main__':run()
