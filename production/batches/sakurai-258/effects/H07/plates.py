"""FX07 · Observe a recording, then orbit a real camera on an orthographic pier."""
from early import CaptureFrame as Frame, BG, G, GRID, M, R, Y, WHITE
from math import pi,cos
from pathlib import Path
import csv

REFERENCE_SECONDS={f'{i:02}': (10 if i==14 else 16) for i in range(1,15)}
CUE_FRAMES={}
TITLE=["굴러오는 쇠공의 흰 점","그림 한 장을 세운다면","모서리가 없는 공","산 정상에서 만난 왕","그림에 입체 하나 더하기","불꽃을 공중에 멈추기","겹쳐 놓고 옆에서 보면","작은 조각이 더하는 깊이","삼각형 둘이 가벼운 이유","돌아서는 물건","세로축 하나만 남기면","하늘에서 내려다보기","다시 언덕에서","빌보드 알아보는 법"]
WIDE=(0,0,1920,1080)
ZOOM=(259,84,1661,996)
DATA=Path("D:/YamyamProduction/sakurai-258/quality-20261220/captures/H07-full01/shots.csv")
with DATA.open(encoding='utf-8-sig') as table:
    RECORDS={(int(a['k']),int(a['f'])):a for a in csv.DictReader(table)}


def audio_windows(scene):
    return ()


def callout(f,x,y,r):
    f.dot(x,y,BG,r+5,True)
    f.dot(x,y,Y,r,True)


def split(f,shot,ids,fr,words,note):
    for j,idx in enumerate(ids):
        x=513+j*894
        f.text(x,207,words[j],40,(Y,G)[j])
        f.pic(x-416,246,832,542,shot(idx,fr),ZOOM)
    f.note(note)


def solo(f,shot,idx,fr,words):
    f.pic(85,183,1180,664,shot(idx,fr),WIDE)
    for j,s in enumerate(words):
        f.text(1550,363+j*111,s,37,Y if j==0 else WHITE)


def orbit(t):
    # Dwell at both ends. Run backwards through the same camera path to return.
    j=t%480
    return min(j,479-j)


def film(n,t,k,grab):
    king=n==4
    start,end=(39.86,42.02) if king else (10.40,12.33)
    width=int((end-start)*60)
    slow=t>=3*width
    compare=t>=3*width+width*3 or n==13 and k>=2
    f=Frame(TITLE[n-1],'슈퍼 마리오 64  ·  '+('세 순간 비교' if compare else '1/3배속' if slow else f'기본 속도  {t//width+1} / 3'))
    if compare:
        views=[(40.4,(0,124,908,819)),(41.42,(0,14,1068,831)),(41.96,(0,14,1068,831))] if king else [
            (10.62,(290,180,822,586)), (11.35,(537,237,1115,677)),(11.87,(491,357,1264,947))]
        for j,(pos,crop) in enumerate(views):
            x=374+j*586
            f.pic(x-271,222,542,414,grab('hill',pos),crop)
            f.text(x,707,(('등을 보일 때','돌아서는 중','옆모습') if king else ('저 멀리','다가오는 중','뛰어넘을 때'))[j],38,(WHITE,Y,G)[j])
        f.note('왕관의 겹침과 흰 수염이 나타나는 순서를 보세요.' if king else '공이 다가와도 밝은 점은 위쪽에 남아 있어요.')
    else:
        pos=start+((t-3*width)/180 if slow else t%width/60)
        f.pic(175,176,960,691,grab('hill',pos),(0,0,1500,1080))
        f.text(1496,379,'왕관과 수염' if king else '쇠공의 흰 점',40,Y)
        f.text(1496,496,'어디서 보이나요?' if king else '계속 위에 있나요?',36)
    return f.im

def render(scene,progress,grab):
    n=int(scene)
    t=round(progress*60*REFERENCE_SECONDS[scene])
    marks=CUE_FRAMES.get(scene) or [round(60*REFERENCE_SECONDS[scene]*j/(3 if n==14 else 5)) for j in range(3 if n==14 else 5)]
    k=sum(t>=m for m in marks[1:])
    dt=t-marks[k]
    if n in (1,4,13):return film(n,t,k,grab)
    def shot(mode,fr):
        return grab('boards',4*mode+fr/60)
    f=Frame(TITLE[n-1],'유니티  ·  부두 실험실')
    fr=orbit(t)
    if n==2:
        split(f,shot,(0,1),fr,('고정된 그림','카메라를 따라 회전'),'카메라를 옆으로 움직이면 어떤 공이 보이나요?')
    elif n==3:
        idx=2 if k==0 else 11 if k<=2 else 1
        words=[('그림이 놓인 판','네 모서리 확인'),('삼각형 2개','대각선 하나'),('공 그림 한 장','판 위에 붙이기'),('모서리 지우기','동그란 윤곽'),('밝은 부분도','그림에 포함')][k]
        solo(f,shot,idx,0 if k<=2 else min(dt,209),words)
    elif n==5:
        split(f,shot,(1,3),fr,('공 그림','공 그림과 입체 고리'),'고리가 공 앞을 지나는 순간을 찾아보세요.')
    elif n==6:
        if k<2:
            solo(f,shot,13,(t%137 if k==0 else 50),('불꽃이 퍼지는 중' if k==0 else '이 순간을 정지','작은 불꽃 9장'))
        else:
            solo(f,shot,4,min(138,(t-marks[2])//2),('옆에서 본 모습','각각의 네모가','한 장의 그림'))
    elif n==7:
        split(f,shot,(4,5),fr,('관찰용 카메라만 이동','그림도 같이 회전'),'같은 불꽃의 윤곽과 실제 그림을 비교합니다.')
    elif n==8:
        if k<4:
            split(f,shot,(5,6),fr,('불빛만','불빛과 잔불'),'흩어지는 잔불 사이로 깊이가 보이나요?')
        else:
            solo(f,shot,13,dt%138,('다시 재생','잔불의 이동 경로'))
    elif n==9:
        solo(f,shot,4 if k<3 else 5,136 if k<3 else orbit(dt),('삼각형 2개 × 9장','삼각형 18개') if k<3 else ('반투명한 면','겹쳐 그리는 영역'))
    elif n==10:
        split(f,shot,(9,10),fr,('부두에 고정','시선을 따라 회전'),'표식을 옆에서 보려면 어느 쪽을 고를까요?')
    elif n in (11,12):
        a,b=(12,14) if n==11 else (7,8)
        if n==12:
            fr=0 if k<2 else min(206,(t-marks[2])//2)
        else:
            fr=orbit(t) if k<4 else 206
        rec=RECORDS[b,fr]
        note=f"위에서 내려다본 각도  {float(rec['pitch']):.0f}°   ·   오른쪽 판의 세로 길이  {float(rec['height']):.0f} px"
        split(f,shot,(a,b),fr,('어느 쪽에서도 정면','세로축으로만 회전'),note)
    else:
        for i,(idx,label) in enumerate([(0,'고정'),(1,'정면 유지'),(8,'세로축 회전')]):
            x=374+586*i
            f.text(x,236,label,42,Y if i==k else WHITE)
            f.pic(x-270,307,540,416,shot(idx,min(t//2,206)),(370,86,1550,995))
        f.note('카메라를 옆으로, 그리고 위로 옮겨 보세요.')
    return f.im
