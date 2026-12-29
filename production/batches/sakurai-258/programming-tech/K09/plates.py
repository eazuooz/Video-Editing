from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=9 else 10 for i in range(1,10)}
TITLES=["왼손은 얼굴까지 올라갔을까요?","한 군데만 흐리게 만들기","방패 위치와 손 위치를 함께 봅니다","망토가 등을 덮는 순간","흔들리는 소품을 잠깐 치우면","누구에게 어떤 화면을 보여줄까요?","캐릭터 바깥도 정리해 볼게요","한 장을 남기기 전에","보이는 부분만 바꿔 보세요"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

from PIL import Image
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from inventory import load
import csv

@lru_cache(1)
def positions():
    source=load(Path(__file__).with_name('source-review.json'))['media']['shield']
    trace=Path(source['trace'])
    assert sha256(trace.read_bytes()).hexdigest()==source['traceSha256']
    with trace.open(encoding='utf8') as data:
        rows=list(csv.DictReader(data))
    poses=[(float(r['x']),float(r['y'])) for r in rows]
    assert len(poses)==960 and poses[:240]==poses[240:480] and poses[480:720]==poses[720:]
    return poses

def view(f,x,side,grab,spin,step,amount,legend,marker=False,fade=False,bar=False,close=False):
    group=2 if spin else 0
    sample=group*4+step/60
    crop=(455,302,1354,921) if close else (199,16,1721,1064)
    scaled=(side,round(1048*side/1522))
    y=235
    def layer(sec):
        return grab('shield',sec).crop(crop).resize(scaled,Image.Resampling.LANCZOS)
    if amount==1:im=layer(sample)
    elif amount==0:im=layer(sample+4)
    else:im=Image.blend(layer(sample+4),layer(sample),amount)
    if fade:im=Image.blend(Image.new('RGB',scaled,(29,52,74)),im,.28)
    f.im.paste(im,(x,y))
    f.text(x+side//2,188,legend,39,Y if amount<1 else WHITE)
    sx,sy=positions()[group*240+step]
    px=round(x+(sx-crop[0])*side/(crop[2]-crop[0]))
    py=round(y+(sy-crop[1])*scaled[1]/(crop[3]-crop[1]))
    if marker:
        f.dot(px,py,Y,31,True)
        f.arrow(px-138,py+90,px-29,py+23,Y,5)
    if bar:
        f.d.rounded_rectangle((px-158,py-24,px+158,py+24),13,fill=GRID)
        f.d.rounded_rectangle((px-157,py-23,px+57,py+23),13,fill=G)
        f.text(px+98,py,'68',31,WHITE)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==9 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    f=Frame(TITLES[n-1],'유니티  ·  같은 자세에서 장비 비교')
    spin=n in (4,5)
    hold=99 if spin else 149
    if n in (1,4):step=min(hold,t)
    elif n in (3,6,7):step=hold
    elif n==5:step=min(239,t-starts[2] if k>=2 else t)
    elif n==8:step=min(149,t-starts[2] if k>=2 else t)
    else:step=min(149,t)
    if (n==1 and k<3) or (n==4 and k<2):
        view(f,541,839,grab,spin,step,1.,'등을 보이는 순간' if spin and k else '회전 공격' if spin else '방패 올리기')
        return f.im
    f1,f2=(1.,1.)
    left,right='원래 모습','원래 모습'
    mark1=mark2=False
    if n==1:
        if k>=2:f2=.35;right='방패 35%'
    elif n==2:
        left='전체 28%'
        if k>=2:f2=.35;right='방패만 35%'
    elif n in (3,6):
        f1,f2=.35,0.
        left,right='방패 35%','방패 숨김'
        mark1=mark2=k>=2
    elif spin:
        left='망토 켬'
        f2=0. if n==5 or k>1 else 1.
        right='망토 숨김' if not f2 else '같은 순간'
    elif n==7:
        f1=f2=.28
        left,right='체력과 손 표시','손 표시만'
        mark1=mark2=True
    elif n==8:
        f1=.35
        left,right='자세 확인','표시 끔'
        mark1=True
    else:
        f2=0 if not k else 1
        left,right='원래 모습','방패 숨김' if not k else '다시 켬'
    view(f,97,839,grab,spin,step,f1,left,mark1,fade=n==2,bar=n==7,close=n in (3,7))
    view(f,985,839,grab,spin,step,f2,right,mark2,close=n in (3,7))
    f.text(960,854,'같은 회전 공격  ·  망토의 영향' if spin else '같은 방어 동작  ·  민트색 팔의 위치',34,G)
    return f.im
