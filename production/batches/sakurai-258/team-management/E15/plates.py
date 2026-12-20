"""TM15. One walkable home, eleven views. The schedule and the puzzle are fictional."""
from pathlib import Path
import json

from PIL import Image
from early import Frame, M, G, Y, R, GRID, BG, WHITE, clamp

PLAN=json.loads(Path(__file__).with_name("edit-blueprint.json").read_text("utf-8"))
MIN=PLAN["minActionFrames"]
REFERENCE_SECONDS={f"{n:02}":d for n,d in enumerate((22,29,28,27,24,31,28,31,27,28,32,29,27,11),1)}
CUE_FRAMES={}
BLUE="#94d4ff"
CAM="Unreal Engine   ·   자체 시연"
CREW="가상의 편지 배달 게임"
CITY="심시티   ·   Victory Media Group / Heins Film"
REPORT="실내 담당 한 명   ·   가상 일정"
WOOD="#915323"
SKY="#84c5db"
PAPER="#eedfc9"


def audio_windows(scene):
    return []


def cue(s,k,fallback):
    frames=CUE_FRAMES.get(s,())
    return frames[k-1] if len(frames)>=k else round(REFERENCE_SECONDS[s]*60*fallback)


def step(s,i,*marks):
    return sum(i>=cue(s,k,t) for k,t in enumerate(marks,2))


def pic(f,src,x,y,w,h,crop=None):
    if crop:
        src=src.crop(crop)
    f.im.paste(src.resize((w,h),Image.Resampling.BILINEAR),(x,y))


def progress(i,a,b):
    return clamp((i-a)/max(1,b-a))


def end(s):
    return round(60*REFERENCE_SECONDS[s])


def box(f,x,y,w,h,c):
    f.d.rounded_rectangle((x,y,x+w,y+h),radius=8,fill=c)




def pill(f,x,y,label,c=G,w=305):
    box(f,x-w//2,y-42,w,84,c)
    f.text(x,y,label,44,BG)


def bracket(f,x,y,w,h):
    for dx in (0,w):
        for dy in (0,h):
            for color,size in ((BG,16),(Y,9)):
                f.line(x+dx,y+dy,x+dx+(-34 if dx else 34),y+dy,color,size)
                f.line(x+dx,y+dy,x+dx,y+dy+(-34 if dy else 34),color,size)




def run(i,a,b,offset=0):
    return min(b,a+max(0,i-offset)/60)


def shot(f,grab,key,t,x=88,y=192,w=1024):
    pic(f,grab(key,t),x,y,w,w*9//16)


def postcard(f,grab,t,x=1180,y=218,w=510):
    # Crop the central part of the front view without enlarging its pixels.
    box(f,x-15,y-15,w+30,w+30,PAPER)
    pic(f,grab("room",t),x,y,w,w,(432,4,1492,1064))


def hook(i,grab):
    f=Frame("왜 한 집만 들어갈 수 있을까?",CITY)
    k=step("01",i,.2,.46,.73)
    t=run(i,127.9,133.4) if i<330 else run(i,149,156.2,330)
    shot(f,grab,"city",t)
    f.text(1467,303,"도시의 불빛" if k<2 else "가상 프로젝트",44,BLUE)
    for j,line in enumerate((("저 창 안에는","누가 살까요?"),("한 집씩 모두","찾아가 보면?"),
                             ("디렉터가 고른","한 가지"),("들어갈 곳은","단 한 집만"))[k]):
        f.text(1467,480+j*104,line,57,Y if k==3 else WHITE)
    f.text(960,833,"This project is not endorsed by or affiliated with EA or its licensors.",30,M)
    return f


def letter(i,grab):
    f=Frame("주소가 지워진 편지 한 통","Unreal 시연   ·   가상 게임 구상")
    k=step("02",i,.16,.39,.62,.82)
    shot(f,grab,"street",run(i,.4,11.6))
    if k:
        postcard(f,grab,6.32,1257,215,456)
        f.text(1486,752,"봉투 속 사진" if k==1 else "책장 위의 산 그림",47,Y)
    else:
        box(f,1250,330,477,263,PAPER)
        f.line(1250,330,1488,480,WOOD,7)
        f.line(1727,330,1488,480,WOOD,7)
        f.dot(1488,474,R,26)
    f.note(("어느 집에 배달해야 할까요?","남은 단서 하나","두 가지가 함께 보입니다.","비슷한 창문들 사이에서","아, 바로 저 집이구나!")[k])
    return f


def painted_window(f,x,y,w,h,mountain,shelf,edge):
    box(f,x,y,w,h,edge)
    box(f,x+8,y+8,w-16,h-16,PAPER)
    x1,x2=x+w//4,x+3*w//4
    a,b=y+h//10,y+h*11//24
    box(f,x1,a,x2-x1,b-a,WOOD)
    f.d.rectangle((x1+5,a+5,x2-5,b-5),fill=SKY)
    if mountain:
        f.d.polygon(((x1+5,b-5),(x+w*.44,a+10),(x+w*.54,(a+b)/2),
                     (x+w*.59,a+14),(x2-5,b-5)),fill=GRID)
    else:
        f.dot(x+w//2,(a+b)//2,Y,(b-a)//4)
    top,bottom=y+h*6//10,y+h*9//10
    if shelf:
        box(f,x1-8,top,x2-x1+16,bottom-top,WOOD)
        dx=(x2-x1)//8
        for j in range(8):
            f.d.rectangle((x1+j*dx,top+5,x1+(j+1)*dx-3,bottom-5),fill=(R,Y,BLUE,GRID)[j%4])
    else:
        f.line(x1-10,top,x2+10,top,WOOD,10)
        for col in (x1,x2):f.line(col,top,col,bottom,WOOD,8)


def neighborhood(i):
    f=Frame("열두 집에 문을 달기로 했다",CREW)
    k=step("03",i,.18,.4,.6,.8)
    for j in range(12):
        x,y=98+(j%4)*252,196+(j//4)*191
        painted_window(f,x,y,211,165,j%3!=0,j in (0,3,5,9),Y if j==5 else GRID)
    f.text(1470,249,"원래 구상",44,Y)
    for j,label in enumerate(("모든 집에 들어가기","이웃에게 단서 듣기","가구 사이 걸어 보기")):
        if k>=j:f.text(1470,353+103*j,label,46)
    if k>=3:
        f.line(1220,456,1720,456,R,7)
        f.text(1470,703,"포기하면 아쉬운 경험",43,R)
    f.note(("운 좋으면 첫 집에서 찾을 수도 있죠.","엉뚱한 집에도 만날 사람이 있습니다.",
            "걸어 다닐 길까지 확인합니다.","이웃과 나누는 대화가 줄어듭니다.","디렉터가 감수할 선택")[k])
    return f


def night(i,grab):
    k=step("04",i,.21,.42,.6,.8)
    city=i<504
    f=Frame("밤이 되면 하나 더 볼 것",CITY if city else "Unreal 시연   ·   가상 점검")
    if city:shot(f,grab,"city",run(i,65,73.4))
    else:shot(f,grab,"street",run(i,2.6,7.8,504))
    f.text(1475,266,"불빛이 살아납니다" if city else "우리 동네에 적용한다면",46,Y)
    for j,s in enumerate(("밤에도 읽히는 단서","느린 기기에서 확인","남은 일정 확인")):
        if k>=j+2:
            f.dot(1222,404+j*111,G,12)
            f.text(1267,404+j*111,s,45,WHITE,"l")
    f.note(("심시티   ·   해가 지는 도시","가상의 동네에도 저녁을 넣는다면?","어두워져도 사진과 비교할 수 있나요?",
            "실제 기기에서 확인할 차례","처음 계획보다 늘어난 일들")[k])
    return f


def first_cut(i):
    f=Frame("누가 먼저 줄일 곳을 찾을까?",CREW)
    k=step("05",i,.24,.49,.78)
    pill(f,488,301,"프로듀서",BLUE)
    pill(f,1432,301,"디렉터",G)
    f.text(488,461,"지금 남은 비용과 시간",46)
    f.text(1432,461,"플레이어가 느낄 재미",46)
    if k>=1:
        f.arrow(1432,533,982,656,G)
        f.arrow(488,533,938,656,BLUE)
        f.text(960,719,"사진으로 집을 알아보는 순간은?",49,Y)
    f.note(("비용 얘기가 나올 때까지 기다릴까요?","방향을 정한 사람이 먼저 살펴봅니다.",
            "어디까지 줄여도 발견의 기쁨은 남을까?","첫 집의 작업 기록부터 보죠.")[k])
    return f


def budget(i):
    f=Frame("첫 집부터 예상과 달랐다",REPORT)
    k=step("06",i,.22,.42,.62,.81)
    f.text(960,229,"실내 작업에 쓸 수 있는 시간   24시간",48,Y)
    for j,(label,value,c) in enumerate((("처음 예상",24,BLUE),("첫 집 완료",4,Y),
                                        ("앞으로 필요",44,R),("실제로 남음",20,G))):
        if k<min(j+1,3):continue
        y=370+113*j
        f.text(170,y,label,43,WHITE,"l")
        box(f,523,y-34,24*value,68,c)
        f.text(561+24*value,y,str(value)+"시간",41,c,"l")
    f.note(("한 사람이 쓸 수 있는 총시간","2시간씩 열두 집","가구에 자꾸 걸려서 첫 집에 4시간",
            "앞으로 11곳   ×   4시간","44시간 필요   ·   20시간 남음")[k])
    return f


def cut(i,grab):
    f=Frame("어느 집 안까지 걸어가야 할까?","Unreal 시연   ·   게임 구상")
    k=step("07",i,.19,.38,.61,.79)
    shot(f,grab,"room",run(i,.3,11.7))
    f.text(1471,255,"열두 집 중",47,M)
    if k>=1:
        f.text(1471,389,"한 집",58,Y)
        f.text(1471,489,"직접 들어가 배달",44)
    if k>=3:
        f.text(1471,620,"나머지 열한 집",51,G)
        f.text(1471,717,"창밖에서 단서 비교",44)
    f.note(("방향을 다시 정할 시간","걸어 들어갈 곳은 어디인가요?","완성한 첫 집을 목적지로","다른 집에서 필요한 건 겉모습","단서를 비교할 재미는 남깁니다.")[k])
    return f

def parallax(i,grab):
    f=Frame("인테리어 매핑   ·   납작한 창 속의 방",CAM)
    k=step("08",i,.17,.38,.57,.78)
    if i<645:
        shot(f,grab,"room",run(i,.6,11.35),416,173,1088)
        f.text(1678,470,"1배속",39,G)
    else:
        for j,t in enumerate((.63,6.32,11.3)):
            x=81+596*j
            left=(530,424,337)[j]
            # Square observation crops keep the same pixel scale across views.
            pic(f,grab("room",t),x,180,563,563,(left,18,left+1044,1062))
        if k>=3:f.text(960,776,"Interior Mapping",36,Y)
    f.note(("카메라가 움직입니다.","왼쪽 벽에서 오른쪽 벽으로","보는 방향에 따라 가상의 벽을 계산합니다.",
            "시점에 따라 달라지는 방의 깊이","볼 수 있는 방과 들어갈 수 있는 방")[k])
    return f


def puzzle(i):
    f=Frame("편지를 받을 집은 어디일까?",CREW+"   ·   그림 예시")
    k=step("09",i,.21,.4,.61,.79)
    f.text(960,227,"산 그림   +   책장",49,Y)
    for j,(mountain,shelf) in enumerate(((False,True),(True,False),(True,True),(False,False))):
        x=106+438*j
        c=GRID if k==0 else Y if mountain else GRID
        if k>=3:c=G if j==2 else GRID
        painted_window(f,x,308,396,322,mountain,shelf,c)
        f.text(x+198,705,("사진과 일치" if j==2 and k>=3 else str(j+1)+"번 집"),45,G if j==2 and k>=3 else M)
    f.note(("사진과 같은 두 가지가 모두 있어야 합니다.","산 그림이 있는 두 집",
            "하나는 탁자, 다른 하나는 책장","그림과 가구가 모두 맞아야 하죠.","비교할 다른 단서가 남았습니다.")[k])
    return f


def hours(f,y,finished,revealed):
    count=finished*4
    windows=12-finished
    test=24-count-windows
    start=120
    for j,(n,label,c) in enumerate(((count,"실내",BLUE),(windows,"창",Y),(test,"검수",G))):
        if revealed>=j and n:
            box(f,start,y,70*n-4,103,c)
            f.text(start+35*n,y+51,label+" "+str(n)+"시간",40,BG)
        elif n:
            f.line(start,y+50,start+70*n-4,y+50,GRID,8)
        start+=70*n
    for j in range(25):f.line(120+70*j,y+111,120+70*j,y+126,M,3)


def time_left(i):
    f=Frame("공통 창문이 준비돼 있다면",REPORT)
    k=step("10",i,.19,.41,.59,.81)
    for j in range(11):
        x=129+151*j
        painted_window(f,x,218,135,123,j%2==0,j%4==1,GRID)
    f.text(960,419,"단서만 바꿔서 한 곳에 1시간   ×   11곳",44,Y)
    hours(f,500,1,min(2,k))
    if k>=2:f.text(960,720,"24시간에서 15시간을 쓰고 남은 9시간",47,G)
    f.note(("창문을 따로 만들 필요가 없다고 가정합니다.","다른 집의 단서에 11시간","첫 집에 쓴 4시간도 포함합니다.",
            "사진만 들고 배달할 집을 찾는 검수","공통 창 제작이 필요하면 다시 계산합니다.")[k])
    return f


def late(i):
    f=Frame("언제 알려 주었을까?",REPORT)
    k=step("11",i,.17,.4,.63,.81)
    f.text(124,240,"첫 집에서 알림",45,WHITE,"l")
    f.text(1787,240,"검수 9시간",48,G,"r")
    hours(f,300,1,2)
    f.text(124,518,"네 집을 만든 뒤 알림",45,WHITE,"l")
    if k>=1:f.text(1787,518,"검수 0시간",48,R,"r")
    hours(f,578,4,min(1,k))
    f.note(("다른 집도 같은 속도라고 가정합니다.","16시간을 쓰면 남은 창만 8시간","같은 방법인데 검수할 시간이 없습니다.",
            "더 기다리면 선택은 줄어듭니다.","막힌 순간에 말할 수 있는 팀")[k])
    return f


def handoff(i,grab):
    f=Frame("막힌 사람이 건네는 한 문장","Unreal 시연   ·   가상 대화")
    k=step("12",i,.27,.46,.62,.81)
    if k<3:shot(f,grab,"street",run(i,.85,11.7))
    else:shot(f,grab,"room",4.15)
    pill(f,1470,287,"실내 담당" if k<2 else "디렉터",BLUE if k<2 else Y,361)
    for j,t in enumerate((("가구에 걸려서","두 시간 더 썼어요."),("열두 집이 전부","걸어 다닐 방인가요?"),("이제 제가","이어받겠습니다."),
                          ("한 집만 열죠.","배달은 제가 해 볼게요."),("어렵다면 먼저","알려 주세요."))[k]):
        f.text(1470,459+110*j,t,46)
    f.note(("첫 집에 4시간   ·   예상보다 2시간 더","범위를 바꿀 수 있을 때 묻기","알려 준 다음이 중요합니다.",
            "확인할 일을 함께 맡습니다.","다음에 막혀도 바로 이야기할 수 있게")[k])
    return f


def memory(i,grab):
    f=Frame("마지막으로 남길 한순간",CITY+"   ·   단서 사진은 Unreal 시연")
    k=step("13",i,.25,.5,.78)
    t=run(i,133.2,141.85)
    shot(f,grab,"city",t)
    if k>=1:
        postcard(f,grab,6.32,1255,202,469)
        f.text(1488,744,"사진 속 산 그림" if k==1 else "책장까지 일치",45,Y)
    else:
        f.text(1482,354,"줄어든 경험",48,R)
        f.text(1482,488,"이웃과의 대화",55)
    f.note(("덜어낸 만큼 아쉬움도 남습니다.","가상의 배달 게임을 떠올려 보세요.","드디어 편지를 전할 수 있겠어요.","편지를 받을 집을 찾아낸 기쁨")[k])
    return f


def recap(i,grab):
    f=Frame("디렉터가 덜어내야 하는 것","오늘의 정리")
    second=i>=cue("14",2,.52)
    postcard(f,grab,6.32,204,207,537)
    f.text(1350,315,"막힌 순간에 바로 알리기",49,BLUE)
    f.text(1350,455,"직접 줄일 곳 정하기",49,G)
    if second:
        f.line(953,557,1732,557,GRID)
        f.text(1350,659,"지킬 경험 한 가지",56,Y)
    f.note("산 그림과 책장을 알아보는 순간" if second else "들어갈 한 집과 바라볼 열한 집")
    return f


def render(scene,u,grab):
    n=end(scene)
    assert n>=MIN[scene]
    i=round(u*n)
    charts={"03":neighborhood,"05":first_cut,"06":budget,"09":puzzle,"10":time_left,"11":late}
    if scene in charts:return charts[scene](i).im
    filmed={"01":hook,"02":letter,"04":night,"07":cut,"08":parallax,
            "12":handoff,"13":memory,"14":recap}
    return filmed[scene](i,grab).im
