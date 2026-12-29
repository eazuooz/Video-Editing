from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=11 else 10 for i in range(1,12)}
TITLES=["한순간만 다시 보고 싶어요","원하는 조건에서 바로 시작하기","공격 한 번에 백 퍼센트","어디까지 날아갈까요?","개발 도구가 연습 도구로","같은 순간을 옆에서 보면","사진을 찍을 때도 쓰는 기능","카메라를 돌려도 못 하는 일","멈추고 싶은 순간에 누를 수 있게","매일 쓰는 기능부터","가장 많이 되풀이하는 시험"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

import csv
from pathlib import Path
from inventory import load
from functools import lru_cache
from hashlib import sha256
PANEL='#1e3636'

@lru_cache(1)
def trace():
    doc=load(Path(__file__).with_name('source-review.json'))['media']['knight']
    path=Path(doc['trace'])
    assert sha256(path.read_bytes()).hexdigest()==doc['traceSha256']
    with path.open(encoding='utf8') as data:
        return {(int(row['shot']),int(row['frame'])):(float(row['handX']),float(row['handY'])) for row in csv.DictReader(data) if row['shot'] in ('10','11')}

def tag(f,x,y,w,msg,c=G):
    f.d.rounded_rectangle((x-w//2,y-49,x+w//2,y+49),18,fill=PANEL,outline=c,width=4)
    f.text(x,y,msg,42,c)

def capture(f,x,y,w,h,crop,shot,step,grab,history=False,mark=True):
    f.pic(x,y,w,h,grab('knight',shot*4+step/60),crop)
    def point(frame):
        a,b=trace()[shot,frame]
        return round(x+(a-crop[0])*w/(crop[2]-crop[0])),round(y+(b-crop[1])*h/(crop[3]-crop[1]))
    if history:
        vals=[point(i) for i in range(70,step+1)]
        if len(vals)>=2:
            f.d.line(vals,fill=BG,width=9,joint='curve')
            f.d.line(vals,fill=Y,width=5,joint='curve')
    if mark:f.dot(*point(step),G,26,True)

def motion(f,n,k,u,t,starts,grab):
    if n==5:
        step=min(222,t) if k<2 else round(70+min(52,(t-starts[2])*.25))
        capture(f,305,175,1310,684,(57,80,1863,1023),10,step,grab,k>=2,k>=2)
        if k>=2:tag(f,547,249,388,'오른손 경로',Y)
        return
    if n in (6,7):
        for i,x in enumerate((106,1000)):
            if n==6 and i and k<2:continue
            zoom=0 if n==6 else (u*u*(3-2*u) if k==0 else 1)
            crop=tuple(round(a+(b-a)*zoom) for a,b in zip((380,175,1540,1014),(555,368,1395,973)))
            capture(f,x,239,811,582,crop,10+i,122,grab,mark=n==6 or k<2)
            f.text(x+405,193,('앞쪽   18°','옆쪽   87°')[i],38,(G,Y)[i])
        f.text(960,856,'같은 회전 공격  ·  촬영 122번',34,M)
        return
    if n==10:
        step=min(121,t) if t<starts[1]+84 else 122
        capture(f,162,190,921,655,(370,175,1550,1014),10,step,grab,False,k<3)
        if k<3:
            tag(f,1452,255,520,'재생 중' if step<121 else '일시 정지' if step==121 else '한 장 앞으로',Y)
            if step>=121:
                capture(f,1192,345,520,312,(790,554,990,674),10,step,grab)
                f.d.rectangle((1192,345,1712,657),outline=M,width=3)
                f.text(1452,708,'오른손 확대',36,M)
            tag(f,1452,797,520,'촬영 번호   '+str(step))
        else:f.text(1452,487,'일반 플레이',45,M)
        return
    step=(min(239,t),min(239,t-starts[1]),122,122)[k]
    capture(f,296,172,1328,698,(58,50,1862,998),10,step,grab,False,k>=2)
    if k>=2:tag(f,530,250,385,'여기서 정지',Y)

def parabolas(f,k,u):
    for i,color in enumerate((G,Y)):
        def point(s):return round(306+1310*s),round(691-(203+209*i)*4*s*(1-s))
        t=1 if k==1 else u if k==0 else min(1,1.6*u) if k==2 else 1
        if k>1:
            pts=[point(j*t/120) for j in range(121)]
            f.d.line(pts,fill=color,width=6,joint='curve')
        f.dot(*point(t),color,20)
    f.line(215,725,1699,725,GRID)
    f.text(960,816,'같은 도착점  ·  서로 다른 높이',42,M)

def panel(f,n,k):
    examples={
        2:['시험 조건 선택','누적 피해   100%','같은 조건에서 다시 시작'],
        3:['옆 강공격 1회','누적 피해   100%','직접 입력   100%'],
        8:['카메라   ·   회전과 확대','선수   ·   앞뒤 이동 제한','소지품   ·   표시 상태 확인'],
        9:['게임 조작','테스트용 조작기 찾기','한 조작기에서 버튼 조합'],
        11:['시험 조건','원하는 순간에 정지','바로 다시 실행']}
    for i,line in enumerate(examples[n]):
        y=307+195*i
        tag(f,960,y,947,line,G if i<=k or n==11 else M)
        if i<2 and n in (2,11):f.arrow(960,y+59,960,y+132)
    if n==9 and k>=2:f.text(960,822,'일반 조작과 겹치지 않게',38,Y)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==11 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    live=n in (1,5,6,7,10)
    f=Frame(TITLES[n-1],'유니티  ·  촬영 좌표 표시' if live else '디버그 기능  ·  원리도')
    if live:motion(f,n,k,u,t,starts,grab)
    elif n==4:parabolas(f,k,u)
    else:panel(f,n,k)
    return f.im
