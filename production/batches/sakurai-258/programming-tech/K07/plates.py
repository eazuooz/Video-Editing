from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=11 else 10 for i in range(1,12)}
TITLES=["고친 색이 원래대로 돌아왔어요","같은 출발점에서 나뉜 파일","한 사람씩 고치면 어떨까요?","기다리는 동안에 할 수 있는 일","원래 파일까지 세 개를 비교합니다","서로 다른 줄을 합친 결과","이름을 둘 다 고치면","색을 안 건드려도 사라지는 이유","되돌리기 전에 먼저 찾을 것","두 사람의 결과가 다 남았나요?","마지막에 한 번 더 열기"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

from PIL import Image
PANEL='#1f3334'

def field(f,x,y,w,s,c,sz=43):
    f.d.rounded_rectangle((x-w//2,y-51,x+w//2,y+51),16,fill=PANEL,outline=c,width=4)
    f.text(x,y,s,sz,c)

def robots(f,n,k,t,grab):
    original=('연습장',True,'어제')
    renamed=('달빛 배달',False,'첫 줄만 변경')
    merged=('달빛 배달',True,'두 수정 병합')
    if n==1:
        pair=(original,('달빛 배달',False,'오늘'))
    elif n==6:
        pair=(renamed,('연습장',True,'마지막 줄만 변경') if k<2 else merged)
    elif n==8:
        if k<2:
            pair=(('연습장',True,'색을 고친 공용 파일'),('달빛 배달',False,'동료의 사본'))
        else:
            pair=(('달빛 배달',False,'파일 전체 덮어쓰기'),('달빛 배달',True,'변경한 줄만 합치기'))
    else:
        pair=(('달빛 배달',False,'색을 잃은 파일'),('달빛 배달',True,'제목과 색 모두 확인'))
    for i,(title,mint,label) in enumerate(pair):
        x=(132,1010)[i]
        c=G if mint else Y
        tick=175+t%56
        frame=grab('courier',(8 if mint else 4)+tick/60)
        zoom=frame.crop((815,38,1103,200)).resize((770,433),Image.Resampling.NEAREST)
        f.im.paste(zoom,(x,309))
        field(f,x+385,239,715,title,c)
        f.text(x+385,811,label,39,c)
        if (n==8 and k>=2 and i==k-2) or (n==10 and i==1 and k==1):
            f.d.rectangle((x-4,305,x+774,746),outline=c,width=7)
        if n==10 and k==0 and i==1:
            f.d.rounded_rectangle((x+14,175,x+756,302),19,outline=WHITE,width=5)

def changes(f,n,k):
    if n==3:
        for i,x in enumerate((386,963,1540)):
            f.text(x,317,('담당자','공용 파일','다음 사람')[i],39,M)
            s=('작업 중','잠김','차례 대기') if k<2 else ('수정 제출','잠금 해제','최신본 받기')
            field(f,x,501,440,s[i],G if k>=2 else Y)
            if i<2:f.arrow(x+246,503,x+330,503)
        f.text(960,753,'파일 잠금을 쓰는 경우',42,M)
        return
    if n==7:
        field(f,960,266,596,'제목  ·  연습장',WHITE)
        for i,x in enumerate((540,1380)):
            f.arrow(960,351,x,492)
            if k>=i:field(f,x,597,648,('달빛 배달','새벽 특송')[i],(G,Y)[i])
        if k>=2:f.text(960,784,'같은 줄에서 충돌   ·   팀에서 제목 결정',43,R)
        return
    base=['연습장','주황']
    rows=[base,['달빛 배달','주황'],['연습장','민트']]
    heads=['공통 파일','제목 수정','색 수정']
    if n==9:
        rows=[['연습장','민트'],['달빛 배달','주황'],['달빛 배달','민트']]
        heads=['이전 기록','현재 파일','색만 복구']
    elif n==11:
        rows[-1]=['달빛 배달','민트']
        heads[-1]='두 변경 확인'
    for i,(title,color) in enumerate(rows):
        x=411+553*i
        if n==2:
            heads=['공용 파일','내가 받은 사본','동료의 사본']
            title,color=base
            if i>0 and k<2:continue
        if n==4 and i>k:continue
        if n==5 and i>k:continue
        if n==9 and i==2 and k<2:continue
        f.text(x,256,heads[i],43,WHITE)
        field(f,x,429,484,title,G if title!=base[0] else M)
        field(f,x,614,484,color,G if color=='민트' else Y)
        if n==5 and i and (k==i or k==3):
            yy=429 if i==1 else 614
            f.d.rounded_rectangle((x-258,yy-67,x+258,yy+67),22,outline=WHITE,width=5)
    f.text(960,805,'변경 기록에서 필요한 줄 선택' if n==9 else '같은 파일의 첫 줄과 마지막 줄',42,M)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==11 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    live=n in (1,6,8,10)
    f=Frame(TITLES[n-1],'유니티  ·  설정 결과 예시' if live else '버전 관리  ·  문서 비교')
    if live:robots(f,n,k,t,grab)
    else:changes(f,n,k)
    return f.im
