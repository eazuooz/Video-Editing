"""TM10. Decide on air control with measured jumps, then revisit the exit rule."""
from pathlib import Path
import json

from PIL import Image
from early import Frame, M, G, Y, R, GRID, BG, WHITE, clamp

PLAN=json.loads(Path(__file__).with_name("edit-blueprint.json").read_text("utf-8"))
MIN=PLAN["minActionFrames"]
REFERENCE_SECONDS={f"{n:02}":d for n,d in enumerate((21,28,27,27,26,28,30,31,30,28,27,10),1)}
CUE_FRAMES={}
BLUE="#94d4ff"
CAM="Unity   ·   자체 시연"
CREW="가상의 첫 방 회의"
CUP="컵헤드   ·   LongplayArchive / Spazbo4"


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



def hook(i,grab):
    f=Frame("뛰어 버렸는데 돌아갈 수 있을까?",CUP)
    k=step("01",i,.19,.47,.72)
    t=28.63+i/60 if i<209 else 31.12
    pic(f,grab("cup",t),90,183,1040,585)
    if i>=209:bracket(f,534,444,186,193)
    pill(f,1459,283,"1배속" if i<209 else "도약 직후",G)
    for j,line in enumerate((("가시를 넘는","한 번의 점프"),("발을 뗀 뒤에","겁이 난다면?"),
                             ("우리 게임은","어떻게 할까?"),("다시 돌아갈까?","끝까지 날아갈까?"))[k]):
        f.text(1468,468+j*106,line,55)
    f.note("컵헤드   ·   숲에서 만난 가시밭" if k<2 else "우리 팀의 가상 게임에 적용해 봅시다.")
    return f


def meeting(i):
    f=Frame("마침내 한 가지에는 동의했습니다",CREW)
    k=step("02",i,.17,.39,.65,.81)
    for j,(role,act,aim,c) in enumerate((("조작 설계","되돌아오기","실수를 만회하는 기회",G),
                                        ("맵 설계","그대로 건너기","발을 떼기 전의 긴장감",Y))):
        x=507+906*j
        pill(f,x,251,role,c)
        if k>j:
            f.text(x,390,act,51,WHITE)
            f.text(x,509,aim,42,c)
    if k>=3:
        for x in (507,1413):f.arrow(x,566,960,651,GRID)
        f.text(960,719,"다음 회의에서 정하죠",56,R)
    f.note(("첫 점프에서 어떤 경험을 줄까요?","처음 해도 안전하게","한 번 뛸 때 신중하게","오늘 정한 게 뭘까요?","새로 볼 자료가 있나요?")[k])
    return f


def authority(i):
    f=Frame("누가 정할 수 있나요?",CREW)
    k=step("03",i,.2,.42,.62,.81)
    f.text(960,259,"이 조작을 정할 권한이 있는 사람",53)
    for j,(title,answer) in enumerate((("자리를 비웠다면","두 의견과 시연 전달"),("함께 있다면","여기서 방향 결정"))):
        x=522+j*876
        if k<=j:continue
        f.arrow(960,332,x,459,G if j else BLUE)
        f.text(x,531,title,45,M)
        f.text(x,671,answer,52,G if j else BLUE)
    f.note(("누가 이 자리에서 선택할 수 있나요?","선택할 사람이 바로 볼 수 있게","결정할 디렉터가 함께합니다.","실수 만회와 도전 중 무엇이 먼저일까요?","내가 디렉터라면 지금 답할 차례")[k])
    return f



def scale(i):
    f=Frame("점프 하나가 바꾸는 일의 양",CREW)
    k=step("04",i,.18,.39,.6,.8)
    for j in range(8):
        x=132+(j%4)*429
        y=253+(j//4)*232
        active=k>=1 if j else True
        if k==4:active=(j==0)
        c=(R if k==3 else G if k==4 else Y) if active else GRID
        f.text(x+165,y,str(j+1)+"번 방",43,c)
        for q in range(3):
            left=x+q*110
            f.d.arc((left,y+64,left+99,y+225),180,360,c,width=8)
            f.dot(left,y+144,c,9)
        f.dot(x+319,y+144,c,9)
    f.text(960,725,("한 방의 도약 지점","방마다 3곳   ×   여덟 방","이미 전부 만들었다면?","24곳을 다시 뛰어 보기","먼저 한 방에서 선택하고 확인하기")[k],50)
    f.note("설명을 위한 가상 맵입니다.")
    return f


def jump_panel(f,grab,tick):
    raw=grab("jump",tick/60)
    for j,(x,src,origin,name,c) in enumerate(((80,56,400,"앞으로 계속",G),(977,968,1314,"공중에서 복귀",Y))):
        f.text(x+430,207,name,45,c)
        pic(f,raw,x,258,860,494,(src,268,src+860,762))
        marker=x+origin-src
        f.line(marker,689,marker,763,c,6)
        f.text(marker,781,"출발",30,c)
    return f


def full_speed(i,grab):
    f=Frame("발밑의 출발선을 보세요",CAM)
    k=step("05",i,.19,.41,.57,.79)
    # Reserve all three full-speed passes even for short recorded takes.
    start=min(cue("05",2,.19),end("05")-420)
    a=max(0,start)
    b=max(a+120,min(cue("05",3,.41),end("05")-300))
    d=max(b+120,min(cue("05",4,.57),end("05")-180))
    passed=sum(i>=offset for offset in (a,b,d))
    t=72 if not passed else min(191,72+i-(a,b,d)[passed-1])
    jump_panel(f,grab,t)
    note=("먼저 같은 높이로 뜁니다.","1배속   ·   1 / 3    두 사람을 함께","1배속   ·   2 / 3    왼쪽의 착지","1배속   ·   3 / 3    오른쪽의 착지")[passed]
    f.note("오른쪽은 출발선 뒤에 내립니다." if k==4 and t>=161 else note)
    return f


def pullback(i,grab):
    f=Frame("공중 제어   ·   뒤로 당기면?",CAM+"   ·   설정한 움직임")
    k=step("06",i,.2,.41,.6,.81)
    start=min(cue("06",2,.2),end("06")-350)
    tick=90 if i<start else min(161,90+(i-start)//4)
    if k==2:tick=min(119,108+max(0,i-cue("06",3,.41))//4)
    if k==3:tick=120
    if k>=4:tick=min(161,120+max(0,i-cue("06",5,.81))//4)
    jump_panel(f,grab,tick)
    if k==3:bracket(f,1294,265,214,312)
    label=("뛰기 전","오른쪽만 뒤로 당기도록 설정","앞으로 가는 속도가 줄어듭니다.","정지   ·   가장 멀리 나간 순간","되돌아오는 움직임")[k]
    if k!=3 and 90<tick<161 and not (k==2 and tick==119):label="0.25배속   ·   "+label
    f.note(label)
    return f


def measures(i,grab):
    f=Frame("두 발이 실제로 닿은 곳",CAM+"   ·   시작점 기준")
    k=step("07",i,.17,.45,.66,.81)
    for j,(x,c,src,delta) in enumerate(((92,G,56,2.16),(976,Y,968,-.39))):
        pic(f,grab("jump",(90 if k==0 else 161)/60),x,179,850,329,(src,433,src+850,762))
        mid=x+(344 if j==0 else 346)
        f.line(x+70,579,x+785,579,GRID,7)
        f.line(mid,549,mid,614,M,5)
        f.text(mid,649,"0",34,M)
        if k:
            landing=mid+round(delta*104)
            f.line(landing,510,landing,579,c,5)
            f.arrow(mid,579,landing,579,c,9)
            f.text(x+423,730,"앞으로 2.16칸" if j==0 else "뒤로 0.39칸",49,c)
        else:f.text(x+423,730,"각자 출발점",45,c)
    f.note(("1칸은 시연 속 거리 1단위입니다.","같은 높이, 다른 착지점","처음 하는 사람도 돌아올까요?","사람이 직접 조작해 볼 차례","가능한 동작과 실제 성공을 나눠 봅니다.")[k])
    return f


def chosen(i,grab):
    f=Frame("디렉터라면 지금 무엇을 고를까요?",CREW+"   ·   Unity")
    k=step("08",i,.21,.39,.66,.8)
    start=min(cue("08",2,.21),end("08")-142)
    tick=72+min(119,max(0,i-start))
    pic(f,grab("jump",tick/60),94,225,860,494,(968,268,1828,762))
    f.line(440,653,440,733,Y,7)
    f.text(440,762,"출발",33,Y)
    f.text(1050,273,"첫 방에서만 먼저",48,M,"l")
    if k:f.text(1050,407,"되돌아오기 허용",57,Y,"l")
    if k>=2:
        f.text(1050,538,"조작    공중에서 방향 전환",45,WHITE,"l")
        f.text(1050,646,"맵       돌아올 땅을 남기기",45,WHITE,"l")
    f.note(("목표   ·   겁이 나도 시도해 보게","실수를 만회할 기회를 줍니다.","다음 할 일이 분명해집니다.","두 사람이 함께 시작합니다.","그런데 시험해 보니…")[k])
    return f

def level(i,changed):
    s="10" if changed else "09"
    k=step(s,i,.2,.4,.6,.8)
    f=Frame("조건 하나만 바꾸면?" if changed else "별만 먹고 돌아오면?", "종이로 만든 첫 방   ·   가정")
    rule=changed and k>=2
    crossing=changed and k>=3
    start=cue(s,4,.6) if crossing else cue(s,3,.4) if not changed else 0
    t=progress(i,start,start+130) if crossing or not changed else 1
    left_x=545
    height=622
    take= t>=.5
    on_far_side=crossing and t>=1
    unlocked=on_far_side if rule else take
    f.text(102,245,"통과 조건",42,M,"l")
    f.text(407,245,"건너편 착지" if rule else "별 1개 얻기",49,WHITE,"l")
    pill(f,1576,246,"다음 방   "+("켜짐" if unlocked else "꺼짐"),G if unlocked else M,442)
    for x,label in ((204,"출발한 땅"),(1128,"건너편 땅")):
        box(f,x,height+28,486,99,GRID)
        f.text(x+243,height+77,label,43)
    for j in range(29):
        u=j/28
        cx=left_x+710*u if crossing else left_x+1420*u*(1-u)+604*u*(1-u)*(2*u-1)
        f.dot(round(cx),round(height-882*u*(1-u)),M if u>t else G,5)
    x=left_x+710*t if crossing else left_x+1420*t*(1-t)+604*t*(1-t)*(2*t-1)
    f.dot(round(x),round(height-882*t*(1-t)),WHITE,27)
    # A generic paper star. The diagram models the rule, not an engine collision.
    f.text(904,381,"★",74,Y if not take else GRID)
    if take:f.text(1545,474,"별 획득",42,Y)
    if changed:
        labels=("한 번도 건너지 않아도 통과합니다.","되돌아오기는 그대로 둡니다.","별을 먹어도 돌아오면 한 번 더","건너편에 착지해야 켜집니다.","복귀와 통과를 각각 확인하세요.")
    else:
        labels=("흰 점이 플레이어입니다.","다음 방 버튼을 누르면 통과합니다.","별은 얻었는데 다시 출발한 땅에?","목표는 스스로 건너는 연습","건너지 않아도 통과할 수 있습니다.")
    f.note(labels[k])
    return f


def verify(i,grab):
    f=Frame("첫 방에서 다시 확인할 두 가지",CUP)
    k=step("11",i,.18,.4,.59,.81)
    start=cue("11",4,.59) if k>=3 else 0
    offset=min(119,max(0,i-start))
    pic(f,grab("jump",(72+offset)/60),87,251,860,494,(968,268,1828,762))
    pic(f,grab("cup",min(31.95,30.72+offset/60)),980,251,860,484)
    f.text(517,202,"되돌아오기   ·   자체 Unity",42,Y)
    f.text(1410,202,"건너기   ·   컵헤드",42,G)
    f.note(("서로 다른 두 동작을 봅시다.","참고 장면   ·   서로 다른 두 게임","이제 우리 첫 방에서 해 볼 차례","재시도할 수 있나?    /    건너면 켜지나?","직접 확인하고 다음 방을 정합니다.")[k])
    return f


def recap(i,grab):
    f=Frame("결정 미루지 않기","오늘의 정리")
    second=i>=cue("12",2,.51)
    raw=grab("jump",2.7)
    for x,src in ((86,56),(980,968)):
        pic(f,raw,x,198,860,494,(src,268,src+860,762))
    f.text(960,743,"첫 방   ·   돌아오는 선택은 살리기" if second else "팀은 두 가지를 보여 주고, 책임자는 지금 결정",48,G)
    f.note("수정   ·   건너편에 착지해야 다음 방 열기" if second else "무엇을 위해 고르는지 함께 알려 주세요.")
    return f


def render(scene,u,grab):
    n=end(scene)
    assert n>=MIN[scene]
    i=round(u*n)
    diagrams={"02":meeting,"03":authority,"04":scale}
    if scene in diagrams:return diagrams[scene](i).im
    if scene in ("09","10"):return level(i,scene=="10").im
    filmed={"01":hook,"05":full_speed,"06":pullback,"07":measures,"08":chosen,
            "11":verify,"12":recap}
    return filmed[scene](i,grab).im
