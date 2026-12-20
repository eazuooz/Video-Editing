"""GE25. Distinguish authored cues, extracted gameplay and measured Unity trials."""
from pathlib import Path
import json

from PIL import Image
from early import Frame, M, G, Y, R, GRID, BG, WHITE, clamp

PLAN=json.loads(Path(__file__).with_name("edit-blueprint.json").read_text("utf-8"))
MIN=PLAN["minActionFrames"]
REFERENCE_SECONDS={f"{n:02}":d for n,d in enumerate((15,19,16,20,21,18,25,23,25,10),1)}
CUE_FRAMES={}
BLUE="#94d4ff"
ZELDA="야생의 숨결   ·   Archive 64"
CELLS="데드 셀   ·   Marrevca"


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


def eye(f,x,y,r,opened):
    f.dot(x,y,GRID,r)
    f.dot(x,y,M,r,True)
    if opened:
        f.d.ellipse((x-.83*r,y-.44*r,x+.83*r,y+.44*r),fill=WHITE)
        f.dot(x,y,G,.44*r)
        f.dot(x,y,BG,.27*r)
        f.dot(x+.10*r,y-.13*r,WHITE,.07*r)
    else:
        f.line(x-.64*r,y,x+.64*r,y,M,13)


def dagger(f,x,y,c):
    f.line(x-124,y,x-54,y,Y,19)
    f.line(x-55,y-45,x-55,y+45,Y,12)
    f.d.polygon([(x-44,y-28),(x+62,y-28),(x+130,y),(x-44,y)],fill=c)
    f.d.polygon([(x-44,y),(x+130,y),(x+62,y+28),(x-44,y+28)],fill=M)


def axe(f,x,y):
    f.line(x-80,y+96,x+42,y-96,Y,20)
    f.d.polygon([(x-13,y-44),(x+19,y-88),(x+105,y-83),(x+127,y-20),(x+101,y+43),(x+48,y+73)],fill=WHITE)
    f.d.line([(x+110,y-24),(x+87,y+29),(x+48,y+52)],fill=M,width=10)


def shaft(f,x,y,c):
    f.arrow(x-120,y,x+120,y,c,12)
    for z in range(3):
        a=x-96+21*z
        f.line(a-25,y-27,a,y,c,8)
        f.line(a-25,y+27,a,y,c,8)


def snow(i,grab):
    k=step("01",i,.25,.51,.77)
    split=max(251,min(cue("01",3,.51),end("01")-102))
    if i<251:
        t=7.55+i/60
    elif i<split:
        t=9.97
    else:
        t=22.52+(i-split)/60 if i-split<102 else 23.15
    f=Frame("방한복부터 구해야 눈밭에 갈 수 있을까?",ZELDA)
    pic(f,grab("botw",t),92,191,1168,657)
    if i>=split+102:
        f.d.ellipse((571,710,875,827),outline=BG,width=14)
        f.d.ellipse((575,714,871,823),outline=Y,width=7)
    f.text(1552,300,"추위를 막는 옷",48,Y)
    if i>=251:
        pic(f,grab("botw",9.97),1290,356,524,194,(520,316,1400,642))
    else:
        f.text(1552,437,"방한복",68)
    f.text(1552,666,("어디서 받을까요?","먼저 챙겨야 할까?","눈 위에 서 있죠","어떻게 올라왔을까?")[k],45,G)
    f.text(1552,810,"서로 다른 시점 발췌",31,M)
    return f


def discover(i):
    k=step("02",i,.2,.39,.62,.8)
    f=Frame("이 표적은 언제 공격할 수 있을까요?","가상 보스전   ·   규칙 찾기")
    open_at=cue("02",3,.39)
    sword_at=cue("02",4,.62)
    eye(f,1240,468,199,k>=2)
    if k==0:
        f.text(504,456,"갑옷으로 덮인 표적",58)
    elif k==1:
        p=progress(i,cue("02",2,.2),open_at)
        dagger(f,446+460*(1-abs(2*p-1)),467+111*max(0,p*2-1),WHITE)
        f.text(550,279,"열리기 전",49,R)
        f.text(1534,470,"튕겨 냄",43,R)
    else:
        p=progress(i,open_at,sword_at)
        shaft(f,324+794*min(1,p*2.3),466,Y)
        f.text(584,278,"눈을 향해 화살",54,Y)
        if p>.46:
            f.dot(1240,468,G,228,True)
            f.text(1595,471,"멈춤",54,G)
        if k>=3:
            dagger(f,426+455*progress(i,sword_at,sword_at+58),610,WHITE)
            f.text(228,610,"검",53,WHITE)
    f.note(("풀어야 할 규칙은 하나입니다.","갑옷에는 공격이 통하지 않습니다.","눈이 열릴 때 쏘면 움직임이 멎습니다.","멈춘 틈에 검으로 공격합니다.","눈이 열림   →   화살   →   멈춤   →   검")[k])
    return f


def repeat(i):
    k=step("03",i,.23,.53,.76)
    f=Frame("필수 전략   ·   같은 답을 다시 요구한다면?","가상 보스전   ·   같은 순서")
    for j,y in enumerate((321,614)):
        if j and k<2:
            f.text(980,y,"그다음에도 이 순서를 그대로 시킨다면?",47,M)
            continue
        c=G if not j else Y
        f.text(218,y,("첫 도전","세 번째")[j],52,c)
        eye(f,550,y,82,True)
        f.arrow(693,y,810,y,M)
        shaft(f,990,y,c)
        f.arrow(1160,y,1280,y,M)
        dagger(f,1468,y,WHITE)
        f.text(550,y+116,"눈이 열릴 때",36)
        f.text(990,y+116,"화살",36)
        f.text(1468,y+116,"검",36)
    f.note(("이 순서를 꼭 따라야 이깁니다.","눈을 관찰하고 쏠 때를 알아냅니다.","이미 아는 답을 한 번 더","이번에 새로 고민할 건 뭘까요?")[k])
    return f


def store(i,grab):
    start=min(cue("04",3,.45),end("04")-305)
    if i<start:
        f=Frame("보조 무기 중 하나를 고른다면?","악마성   ·   무기 종류 도식")
        dagger(f,512,463,WHITE)
        axe(f,1408,462)
        f.line(960,287,960,684)
        f.text(512,668,"단검",60,G)
        f.text(1408,668,"도끼",60,Y)
        f.note("어떤 무기로 싸우고 싶으세요?")
        return f
    f=Frame("이번에는 데드 셀의 상점입니다.",CELLS)
    dt=i-start
    t=34.92+dt/60 if dt<91 else 41.08+(dt-91)/60
    pic(f,grab("dead2",t if dt<305 else 43.96),89,184,1216,684)
    for j,label in enumerate(("방패","투척용 단검")):
        f.text(1574,280+183*j,label,52,(G,Y)[j])
        f.text(1574,350+183*j,("3,450","3,800")[j],41)
    f.line(1350,603,1798,603)
    f.text(1574,668,"소지금   3,083",42,M)
    f.text(1574,796,"쓸 수 있다면?",52,Y)
    return f


def gear(i,grab):
    k=step("05",i,.2,.42,.66,.81)
    f=Frame("내 손에 맞는 도구는?",CELLS)
    for j,x in enumerate((515,1405)):
        c=(G,Y)[j] if j==int(k>=2) or k==4 else M
        f.text(x,219,("방패로 받아치기","떨어져서 던지기")[j],49,c)
        crop=((470,202,1110,660),(853,139,1494,659))[j]
        pic(f,grab("dead2",(39.27,43.96)[j]),x-305,274,610,436 if not j else 495,crop)
        if j==int(k>=2) or k==4:
            f.line(x-317,277,x-317,710+59*j,c,9)
        f.text(x,823,("근접 공격을 받아치면 잠깐 보호막","맞은 적에게 출혈")[j],42,c)
    return f


def dominance(i):
    k=step("06",i,.31,.52,.74)
    f=Frame("어떤 거리에서도 하나만 좋다면?","가정   ·   만능 무기")
    f.text(204,348,"가까이",45,M)
    f.text(204,541,"멀리",45,M)
    for j in range(2):
        y=348+j*193
        shaft(f,565,y,Y)
        f.arrow(736,y,921+364*j,y,M)
        eye(f,1044+364*j,y,73,True)
        f.text(1598,y,"성공",51,G)
    if k>=2:
        for j in range(10):
            x=335+136*j
            f.dot(x,716,Y if j==0 else GRID,33)
            f.text(x,716,str(j+1),34,BG if j==0 else WHITE)
    f.note(("가까이서도 멀리서도 같은 무기","다른 방법을 써 볼 이유가 줄어듭니다.","열 개 가운데 매번 1번만","모든 성능을 같게 맞춰 볼까요?")[k])
    return f


def trial(i,grab):
    # Both rounds are normal-speed excerpts with the same start offset.
    # Arrival frames come from render-telemetry, not extrapolated positions.
    split=max(364,min(cue("07",4,.51),end("07")-364))
    matched=i>=split
    dt=i-split if matched else i
    offset=min(375,12+dt)
    f=Frame("두 설정을 같게 맞추면?" if matched else "멀리 쏘지만, 다음 발이 늦다면?","Unity   ·   자체 실험")
    for j,x in enumerate((500,1420)):
        c=(G,Y)[j]
        is_long=j and not matched
        f.text(x,223,"긴 사거리" if is_long else "중간 사거리",51,c)
        f.text(x,310,"다음 공격까지 4.0초" if is_long else "다음 공격까지 1.8초",42)
        arrive=263 if is_long else 348
        desc="접근 중"
        if offset>=arrive:
            desc=("4.37초" if is_long else "5.78초")+"에 접근"
        f.text(x,755,desc,48,c if offset>=arrive else M)
    pic(f,grab("range",((960 if matched else 0)+offset)/60),76,359,1768,344,(76,401,1844,745))
    if offset>=375:
        for j,x in enumerate((164,1084)):
            c=(G,Y)[j]
            first=263 if j and not matched else 348
            px=x+round(680*(first-12)/363)
            f.line(x,691,x+680,691,GRID,10)
            f.line(x,691,px,691,c,10)
            f.dot(px,691,c,12)
    if offset<348:
        m="사거리와 대기 시간 모두 같게" if matched else "발밑 선의 길이와 첫발을 피한 뒤의 거리를 보세요."
    else:
        m="동시에 접근했습니다." if matched else "오른쪽에서 먼저 접근했습니다."
    f.text(960,843,("멈춤   ·   점은 접근 시점" if offset>=375 else "1배속")+"   ·   "+m,37,WHITE)
    return f


def freedom(i):
    k=step("08",i,.18,.40,.56,.74)
    f=Frame("한 가지는 발견하게, 그다음은 고르게","가상 보스전   ·   규칙 수정")
    f.text(427,226,"발견할 규칙",52,G)
    eye(f,427,465,122,k>=1)
    f.text(427,684,"눈이 열릴 때 화살",51)
    f.arrow(606,463,785,463,G)
    f.text(876,463,"멈춤",52,G)
    f.text(1464,226,"이후의 선택",52,Y)
    for j,y in enumerate([367,604]):
        if k<j+2:
            f.text(1464,y,"?",62,GRID)
            continue
        c=(Y,BLUE)[j]
        f.arrow(972,463,1148,y,c,9)
        if j:
            shaft(f,1324,y,BLUE)
        else:
            dagger(f,1324,y,WHITE)
        f.text(1652,y-30,("가까이서 검","멀리서 활")[j],45,c)
        f.text(1652,y+40,("큰 한 방","거리 유지")[j],39,M)
    f.note("눈이 닫혀 있다면 공격이 튕깁니다." if k<2 else "약점을 알아낸 뒤에는 어느 쪽을 택해도 됩니다.")
    return f


def stills(f,grab,centres,y,w):
    # Preserve the pixel aspect of the game UI. Never infer which item
    # the player consumed on the way up from a later resistance timer.
    for (key,t,box),x in zip((
        ("start",18.46,(507,294,1416,683)),
        ("botw",25.63,(999,599,1838,958))),centres):
        pic(f,grab(key,t),x-w//2,y,w,round(w*.428),box)


def warmth(i,grab):
    start=max(419,min(cue("09",3,.42),end("09")-143))
    compare=max(start+143,cue("09",4,.64))
    f=Frame("눈밭을 지나는 두 가지 방법",ZELDA)
    if i>=compare:
        stills(f,grab,[510,1410],300,802)
        f.text(510,221,"잠깐 건널 때",54,G)
        f.text(1410,221,"오래 둘러볼 때",54,Y)
        f.text(510,717,"요리   ·   추위 저항 5분",46)
        f.text(1410,717,"방한복   ·   입고 있는 동안",46)
        f.note("두 방법 모두 이 눈밭의 추위를 견디게 해 줍니다.")
        return f
    coat=i>=start
    dt=i-start if coat else i
    playing=dt<(143 if coat else 419)
    t=(24.29 if coat else 13.12)+dt/60 if playing else (25.63 if coat else 18.46)
    pic(f,grab("botw" if coat else "start",t),92,191,1168,657)
    f.text(1556,272,"방한복" if coat else "매운 요리",55,Y if coat else G)
    if coat or i>=321:
        if coat:
            pic(f,grab("botw",25.63),1296,371,520,223,(999,599,1838,958))
        else:
            pic(f,grab("start",18.46),1296,371,520,223,(507,294,1416,683))
        f.text(1556,689,"입는 동안" if coat else "5분 동안",48)
        f.text(1556,781,"추위 저항",49,Y if coat else G)
    else:
        f.text(1556,457,"어떤 효과가",46)
        f.text(1556,533,"붙을까요?",46)
    return f


def recap(i,grab):
    f=Frame("공략을 찾는 재미, 방법을 고르는 재미","오늘의 정리")
    f.text(451,254,"무엇을 발견할까?",54,G)
    f.text(1328,254,"어떻게 해결할까?",54,Y)
    eye(f,451,511,142,i>=80)
    f.line(806,208,806,754)
    stills(f,grab,[1072,1576],415,475)
    for x,t in ((1072,"음식"),(1576,"방한복")):
        f.text(x,694,t,46,Y)
    f.text(451,721,"눈이 열리는 순간",45,G)
    f.note("두 가지 재미를 따로 생각해 보세요." if i<cue("10",2,.49) else "규칙을 알아낸 뒤에도 선택이 남아 있나요?")
    return f


def render(scene,u,grab):
    n=end(scene)
    assert n>=MIN[scene]
    i=round(u*n)
    filmed={"01":snow,"04":store,"05":gear,"07":trial,"09":warmth,"10":recap}
    if scene in filmed:
        return filmed[scene](i,grab).im
    return {"02":discover,"03":repeat,"06":dominance,"08":freedom}[scene](i).im
