"""Independent design inputs for 029. Unity needs to confirm actual projection and visibility."""
from math import cos
import numpy as np
from series import P, W, read, sha, store

def cards():
    """Three alpha cutouts, same UV footprint and separate tapered ends. RGBA32, bottom row first."""
    y, x = np.mgrid[0:512,0:256]
    t = 1 - (y+.5)/512
    x = (x+.5)/256
    colors = [(248,181,75),(212,94,51),(111,70,114)]
    for layer, tint in enumerate(colors):
        pixels = np.zeros((512,256,4),dtype=np.uint8)
        for lock in range(6):
            offset = (.19 + .28*layer + lock)/6
            end = .92 + .08*cos(1.3*lock+layer)
            line = offset + .027*np.sin(4*t + lock*.7+layer*.5)*t
            width = (.043 + .006*cos(lock))*(1-.43*t)*np.clip((end-t)*6,0,1)
            side = (x-line)/np.maximum(width,1.e-6)
            inside = (np.abs(side)<1) & (width>0)
            light = .89 + .11*np.cos(4*side+.3) + .07*np.sin(10*t)
            pixels[inside,0:3] = np.clip(np.array(tint)*light[inside,None],0,255)
            pixels[inside,3] = 255
        yield pixels

def fill(width, count, thick, shift):
    """Projected cross section through 30 equally spaced locks, kept strands share their original axes."""
    # All distances in hundredths of a nominal 90-pixel band, multiplied by width.
    # Include the left edge and exclude the right to resolve exact pixel ties.
    x = (2*np.arange(width)+1)*4500
    centers = (300*np.arange(30) + 150 + round(300*shift))*width
    if count==10:
        centers=centers[1::3]
    assert count==len(centers)
    distance=x[:,None]-centers[None,:]
    half=thick*50*width
    return np.any((distance>=-half)&(distance<half),axis=1).mean().item()

def check():
    plan=P/'drafts/029-shoulder.json'
    assert sha(plan)=='663610c638fe612941f2b3e7ea3ee1a3e1e70dc4ebc3bb03ca8f6a0be89d0a63'
    dst=W/('cards029-'+sha(P/'cards029.py')[:16])
    dst.mkdir(exist_ok=True)
    files={}
    seen=np.zeros((512,256),dtype=bool)
    coverage=[]
    for layer,rgba in enumerate(cards()):
        f=dst/f'card-{layer}.rgba'
        if not f.exists():
            with f.open('xb') as out:out.write(rgba.tobytes())
        assert f.read_bytes()==rgba.tobytes()
        files[f.name]=sha(f)
        behind=(rgba[:,:,3]>0) & ~seen
        assert behind.mean()>.07
        seen|=behind
        coverage.append(dict(layer=layer,added=round(behind.mean().item(),4),total=round(seen.mean().item(),4)))
    tests=[]
    for width in (90,135,180,270):
        for shift in (-.13,0,.13):
            a,b,c=[fill(width,n,t,shift) for n,t in [(30,2),(10,2),(10,6)]]
            assert a-b>.25 and abs(a-c)<.04
            tests.append(dict(width=width,shift=shift,fill=[round(z,4) for z in (a,b,c)]))
    report=dict(n=29,plan=sha(plan),source=sha(P/'cards029.py'),folder=dst.as_posix(),textures=files,
        D1=dict(info='256×512 RGBA32, UV 원점은 왼쪽 아래. 0을 맨 앞에 두고 1과 2를 뒤로 겹친다. 투명한 곳에서만 다음 층을 본다.',flatMasks=coverage),
        D4=dict(info='서른 가닥 중 매 세 가닥의 가운데만 남기고 굵기를 세 배로 바꾼다. 90픽셀 폭의 단면에서 2·2·6픽셀, 축을 일정하게 두고 화면 배율과 위치 변화도 시험했다. 픽셀 중심이 왼쪽 경계와 같으면 포함하고 오른쪽 경계와 같으면 제외한다.',tests=tests),
        limitations='독립적인 수업용 수치다. 실제 게임의 가닥 수나 도구 설정과 구별한다. 카드 각도·원근·가림·안티앨리어싱과 멀리서 보이는 양은 Unity 촬영 후 다시 측정한다.',
        capture=False,gameChecked=False,scriptLock=False)
    target=P/'trials/029-cards.json'
    if not target.exists():store(target, report)
    assert read(target)==report
    print(sha(target),coverage,tests[1])
if __name__=='__main__':
    check()
