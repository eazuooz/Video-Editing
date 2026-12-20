"""TM09. The room is real Unity footage. The inbox and staffing times are fictional."""
from pathlib import Path
import json

from PIL import Image
from early import Frame, M, G, Y, R, GRID, BG, WHITE, clamp

PLAN=json.loads(Path(__file__).with_name("edit-blueprint.json").read_text("utf-8"))
MIN=PLAN["minActionFrames"]
REFERENCE_SECONDS={f"{n:02}":d for n,d in enumerate((21,28,24,29,26,30,27,27,30,23,29,28,23,10),1)}
CUE_FRAMES={}
BLUE="#94d4ff"
CAM="자체 게임   ·   Unity"
CREW="가상의 편집팀"
BOTH="Unity 녹화   ·   가상 검수 사례"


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



def show(f,grab,t,x=87,y=189,w=1016):
    # The side-by-side cut uses the same native crop on both sides.
    # No source pixels are enlarged; player motion and speed are unchanged.
    crop=None
    if 22<=t<36 and w!=820:
        if w<=919:crop=(576,322,1504,844)
        elif w==1060:crop=(364,189,1596,882)
        else:crop=(508,248,1644,887)
    pic(f,grab("room",t),x,y,w,round(w*9/16),crop)


def film(i,start,finish,offset=0):
    return start+min(finish-start,max(0,i-offset)/60)


def tag(f,x,y,label,color=G,w=252):
    box(f,x,y-38,w,76,color)
    f.text(x+w/2,y,label,42,BG)


def letter(f,x,y,lines,stage):
    for j,(when,subject) in enumerate(lines):
        z=y+j*115
        color=G if j==stage else M
        f.text(x,z,when,40,color,"l")
        f.text(x+276,z,subject,42,WHITE if j==stage else M,"l")
        f.line(x,z+52,x+675,z+52,GRID,3)


def hook(i,grab):
    f=Frame("내일 아침에 답해도 될까?",BOTH)
    k=step("01",i,.25,.54,.74)
    show(f,grab,film(i,37.5,43.65))
    tag(f,1183,247,"17시 50분",Y)
    f.text(1183,383,"받은 메일 한 통",46,M,"l")
    f.line(1183,445,1802,445)
    if k:
        f.text(1183,537,"모니터를 언제",54,WHITE,"l")
        f.text(1183,625,"크게 보여줄까요?",54,WHITE,"l")
    if k>=2:f.text(1183,733,"내일 아침에 볼까?",40,R,"l")
    f.note("발소리를 붙일 사람도 같은 답을 기다립니다." if k==3 else "게임 소개 영상 편집 중")
    return f


def walk(i,grab):
    f=Frame("어디까지 걷는 걸 보여줄까?",CAM)
    k=step("02",i,.19,.42,.63,.82)
    if i<839:
        show(f,grab,film(i,22,35.9),430,172,1060)
        f.text(174,480,"1배속",44,G)
        f.text(1713,480,"소파" if i<200 else "이동" if i<530 else "책상",45,Y)
    else:
        for j,t in enumerate((30.1,34.8)):
            x=88+891*j
            show(f,grab,t,x,186,850)
            f.text(x+425,724,("걷는 도중","앉은 뒤")[j],43,(Y,G)[j])
    f.note(("얌얌코딩 3D 로파이 방","테이블을 돌아서 책상까지","걷는 도중에 자르면?","앉을 때까지 기다리면?","이제 가상의 편집팀에 들어가 봅니다.")[k])
    return f


def decision(i):
    f=Frame("각자 다른 일을 하지만",CREW)
    k=step("03",i,.25,.5,.74)
    for j,(role,task,c) in enumerate((("편집","장면 자르기",BLUE),("소리","발소리 맞추기",Y))):
        y=324+j*290
        tag(f,145,y,role,c)
        f.text(480,y,task,51,WHITE,"l")
        if k:f.arrow(870,y,1152,467,c)
    if k:
        f.text(1463,315,"디렉터의 결정",43,M)
        f.text(1463,466,"어디서 자를까?",58,G)
    if k>=2:f.text(1463,623,"둘 다 다시 편집" if k==2 else "한 기준을 함께 사용",43,R if k==2 else G)
    f.note(("화면과 소리를 한 장면으로","전체 방향을 책임지는 사람","늦게 정하면 두 번 손봅니다.","팀이 다음 일을 시작할 수 있게")[k])
    return f


def requests(i):
    f=Frame("검수할 작업이 많아지면",CREW)
    k=step("04",i,.19,.4,.6,.81)
    starts=("개인 대화","게시판","메일")
    names=("창밖의 비","책상 장면","레코드판")
    for j in range(3):
        y=302+j*160
        f.text(126,y,starts[j],44,M,"l")
        f.arrow(397,y,644,y,G if k>=2 else GRID)
        if k>=3:
            tag(f,690,y,"검수 요청",G,277)
            f.text(1040,y,names[j],49,WHITE,"l")
        else:
            f.text(690,y,names[j],49,WHITE,"l")
        if k>=4:f.text(1674,y,f"{j+1}번째",42,Y)
    f.text(130,204,"평소 논의",36,BLUE,"l")
    f.text(690,204,"검수 메일함" if k>=2 else "확인할 작업",36,BLUE,"l")
    f.note(("사람도, 다시 볼 작업도 많아집니다.","여기저기 흩어진 요청","완성한 작업의 검수 창구를 정합니다.","제목 앞에 같은 말을 붙입니다.","받은 순서대로 모인 세 건")[k])
    return f


def in_order(i,grab):
    f=Frame("지금 보던 장면부터 마칩니다",BOTH)
    k=step("05",i,.21,.43,.64,.79)
    focus=max(0,min(2,k-1))
    t=film(i,69,75) if focus==0 else 29.1 if focus==1 else film(i,78.1,83.4,cue("05",4,.64))
    show(f,grab,t)
    f.text(1150,257,"받은 순서",45,Y,"l")
    letter(f,1150,395,(("15시 02분","빗줄기"),("15시 10분","책상"),("15시 12분","레코드판"))[:2 if k==0 else 3],focus)
    f.note(("같은 질문이 일찍 도착했다면?","먼저 온 빗줄기 장면","이제 책상 장면을 확인합니다.","레코드판은 그다음","알림마다 하던 검수를 끊지 않습니다.")[k])
    return f


def compare(i,grab):
    f=Frame("같은 길이, 두 가지 편집",BOTH)
    k=step("06",i,.2,.42,.65,.84)
    start=min(cue("06",2,.2),end("06")-600)
    local=i-start
    if local<0:
        show(f,grab,27.6,435,177,1050)
        f.note("8초 중 어디서 모니터로 바꿀까요?")
        return f
    tick=local if local<480 else 240
    repeat_start=max(start+480,cue("06",4,.65))
    if i>=repeat_start:
        tick=min(421,240+(i-repeat_start)//2)
    for j,(cut,c) in enumerate(((150,Y),(432,G))):
        x=88+891*j
        t=27.6+tick/60 if tick<cut else 37.5+(tick-cut)/60
        show(f,grab,t,x,183,850)
        f.text(x+425,708,("2.5초에 전환","7.2초에 전환")[j],45,c)
        mid=x+round(850*cut/480)
        f.line(x,755,mid,755,M,8)
        f.line(mid,755,x+850,755,c,8)
        f.dot(x+round(850*tick/480),755,WHITE,10)
    f.note("같은 8초를 1배속으로 비교합니다." if local<480 else
           "잠시 멈춤   ·   오른쪽은 자세를 잡을 때까지" if i>=repeat_start and tick==421 else
           "0.5배속   ·   오른쪽의 마지막 발걸음" if i>=repeat_start else
           "4초에서 정지   ·   왼쪽은 이미 컴퓨터가 보입니다.")
    return f


def reply(i,grab):
    f=Frame("함께 받아야 할 답장",BOTH)
    k=step("07",i,.22,.41,.59,.81)
    show(f,grab,film(i,31.8,35.9,cue("07",2,.22)) if k<3 else 38.4,84,203,919)
    f.text(1080,265,"15시 20분",46,Y,"l")
    f.text(1080,380,"받는 사람   편집 담당, 소리 담당",41,M,"l")
    f.line(1080,435,1803,435)
    if k>=1:f.text(1080,510,"앉고 나서 전환",53,G,"l")
    if k>=2:f.text(1080,624,"발소리는 앉기 전까지",51,BLUE,"l")
    f.note(("두 사람에게 같은 기준을 보냅니다.","편집자가 찾을 장면","소리 담당이 찾을 마지막 발걸음","각자 어디를 살펴볼지 정해집니다.","그 이유까지   ·   느긋한 기분을 남기려고")[k])
    return f


def rounds(i):
    f=Frame("다시 볼 기회가 생깁니다",CREW)
    k=step("08",i,.2,.43,.6,.78)
    for j,(when,what,next_task) in enumerate((("15시 10분","첫 요청","어디서 자를까?"),("15시 20분","첫 검수","앉은 뒤에 전환"),("15시 40분","두 번째 검수","붙인 소리 확인" if not k else "발소리 한 번 더?" if k==1 else "마지막 한 번 빼기"),("16시","세 번째 검수","다음 장면으로"))):
        if j==3 and k<3:break
        y=258+j*143
        c=G if j in (1,3) else R if j==2 and k==1 else Y
        f.text(230,y,when,44,c,"l")
        if j:f.line(579,y-143,579,y,GRID,7)
        f.dot(579,y,c,15)
        f.text(698,y,what,47,WHITE,"l")
        f.text(1197,y,next_task,43,c,"l")
    f.note("첫 답장이 빨라지면 고친 결과까지 볼 수 있습니다." if k>=3 else "발소리는 가상의 수정 사례입니다.")
    return f


def pending(i):
    f=Frame("다들 바쁜데 왜 밀릴까?",CREW)
    k=step("09",i,.21,.43,.63,.83)
    if k<3:
        f.text(492,255,"진행 중",47,G)
        f.text(1409,255,"답을 기다리는 중",47,Y)
        for j,t in enumerate(("다른 화면 편집","배경음 고르기")):
            f.text(492,406+j*163,t,49,WHITE)
        f.line(951,231,951,723,GRID,4)
        f.text(1409,402,"전환 시점" if not k else "소리 팀장의 결정",51,WHITE)
        if k>=2:
            for j in range(3):
                x=1170+j*235
                f.arrow(1409,466,x,581,Y)
                f.text(x,654,"장면 "+str(j+1),40,Y)
    else:
        for j,(title,count,c) in enumerate((("어제 미룬 요청",1,R),("새로 온 요청",2,BLUE),("아침 검수",3,Y))):
            x=341+618*j
            f.text(x,310,title,44,M)
            f.text(x,520,str(count)+"건",98,c)
            if j<2:f.text(x+309,525,("＋","＝")[j],70,WHITE)
    f.note(("지금 할 수 있는 다른 일을 합니다.","한 사람에게 필요한 답","세 장면도 같은 기준을 기다립니다.","한 건이 내일로 넘어가면","결정할 수 있는 건 오늘 답합니다.")[k])
    return f

def distractions(i,grab):
    f=Frame("집중이 끊기는 다섯 번",BOTH)
    k=step("10",i,.24,.51,.74)
    show(f,grab,film(i,69.25,74.7) if k==0 else film(i,38,43.7,cue("10",2,.24)))
    f.text(1184,250,"내일 회의를 위한 기획",45,Y,"l")
    if k:
        n=min(5,1+max(0,i-cue("10",2,.24))//47) if k==1 else 5
        for j in range(n):
            y=366+80*j
            f.text(1185,y,"메일 "+str(j+1),39,R,"l")
            f.arrow(1380,y,1481,y,M)
            f.text(1555,y,"첫 문장",43,WHITE,"l")
    f.note(("회의 준비를 시작합니다.","한꺼번에 도착한 메일","읽었던 문장을 처음부터 다시","내 작업도 끝낼 시간이 필요합니다.")[k])
    return f


def protect(i):
    f=Frame("검수 시작 시간도 알려 줍니다",CREW)
    k=step("11",i,.26,.43,.61,.82)
    for j,t in enumerate(("9시","10시","11시","12시")):
        x=168+518*j
        f.text(x,261,t,46,Y if j==2 else M)
        f.line(x,320,x,736,GRID,3)
    box(f,168,343,1036,130,G)
    f.text(686,407,"기획에 집중",52,BG)
    box(f,1204,343,518,130,Y)
    f.text(1463,407,"검수 재개",48,BG)
    if k:
        p=progress(i,cue("11",3,.43),cue("11",3,.43)+85)
        for j,start in enumerate((330,604,1037)):
            x=round(start+(1299+j*164-start)*p)
            f.dot(x,605,BLUE,48)
            f.text(x,605,str(j+1),41,BG)
    f.note(("우리 팀이 함께 정한 오전 두 시간","세 건을 받은 순서대로","열한 시부터 차례대로","동료도 시간을 예상하고 움직입니다.","팀 사정에 맞는 시간을 함께 정하세요.")[k])
    return f


def return_mail(i,grab):
    f=Frame("다시, 오후 다섯 시 오십 분",BOTH)
    k=step("12",i,.24,.44,.64,.8)
    show(f,grab,film(i,32.7,35.9) if not k else film(i,37.15,41.15,cue("12",2,.24)))
    f.text(1170,295,"화면",42,G,"l")
    f.text(1170,390,"앉은 뒤에 전환",53,WHITE,"l")
    if k:
        f.line(1170,478,1820,478)
        f.text(1170,557,"발소리 크기",42,Y,"l")
        f.text(1170,660,("","스피커에서는?","내일 확인 가능","담당자를 정해요","내일 제가 들어볼게요")[k],47,WHITE,"l")
    f.note(("지금 정할 수 있는 부분","다른 장비로 들어야 하는 부분","당장 장비를 쓸 수 없다면?","우리 팀이 쓰는 두 줄 답장","지금 정할 일과 내일 들을 일을 구분합니다.")[k])
    return f


def tomorrow(i,grab):
    f=Frame("가장 먼저 듣게 될 소리",BOTH)
    k=step("13",i,.28,.54,.77)
    show(f,grab,film(i,84.2,89.75))
    f.text(1173,263,"내일 오전 11시",55,Y,"l")
    f.text(1173,387,"디렉터가 직접",45,WHITE,"l")
    f.text(1173,482,"스피커로 발소리 확인",46,WHITE,"l")
    if k:
        f.line(1173,557,1820,557)
        f.text(1173,655,"오늘은 화면 확정" if k==1 else "제시간에 퇴근",48,G,"l")
    f.note(("무엇을, 누가, 언제 확인할지","기다리며 시간을 다시 묻지 않도록","내일의 첫 검수까지 정했습니다.","오늘 어떤 답장을 먼저 끝내시겠어요?")[k])
    return f


def recap(i,grab):
    f=Frame("그날 일을 마치는 법","오늘의 정리")
    second=i>=cue("14",2,.53)
    for j,(label,stamp,task) in enumerate((("오늘",34.8,"집중 시간을 지키고 차례로 답하기"),("남은 일",87.6,"다음 담당자와 시각 적기"))):
        x=100+886*j
        c=G if not j else Y
        f.text(x+410,215,label,48,c)
        show(f,grab,stamp,x,269,820)
        f.text(x+410,810,task,44,c if j==second else M)
    return f


def render(scene,u,grab):
    n=end(scene)
    assert n>=MIN[scene]
    i=round(u*n)
    charts={"03":decision,"04":requests,"08":rounds,"09":pending,"11":protect}
    if scene in charts:return charts[scene](i).im
    filmed={"01":hook,"02":walk,"05":in_order,"06":compare,"07":reply,
            "10":distractions,"12":return_mail,"13":tomorrow,"14":recap}
    return filmed[scene](i,grab).im
