"""GE28. Game observations, hypothetical combat timing, measured Unity movement."""
from pathlib import Path
import json

from PIL import Image
from early import Frame, M, G, Y, R, GRID, BG, WHITE, clamp

PLAN=json.loads(Path(__file__).with_name("edit-blueprint.json").read_text("utf-8"))
MIN=PLAN["minActionFrames"]
REFERENCE_SECONDS={f"{n:02}":d for n,d in enumerate((20,20,25,20,22,24,23,24,28,23,25,24,10),1)}
CUE_FRAMES={}
BLUE="#94d4ff"
TRAIN="하데스 II   ·   ScatterGamez   ·   2024"
RUN="스플래툰 3   ·   Squid, Kid, Salmonid"
FIGHT="하데스 II   ·   Jamaiplays   ·   2024"
CROP=(576,114,1536,776)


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


def ring(f,x,y,r):
    f.dot(x,y,BG,r+4,True)
    f.dot(x,y,Y,r,True)


def practice(i,grab):
    f=Frame("한 방이 너무 세다면 위력부터 낮출까요?",TRAIN)
    moving=i<684
    t=37.72+(i%228)/60 if moving else 40.86
    pic(f,grab("hades",t),84,174,1040,693,(576,114,1566,774))
    f.text(1483,276,"월장석 도끼",56,Y)
    if moving:
        f.text(1483,396,"기본 속도    "+str(i//228+1)+" / 3",40,M)
        for j,label in enumerate(("첫 휘두름","두 번째 휘두름","내려찍기")):
            active=j==int(t>=39.07)+int(t>=40.52)
            f.dot(1273,533+108*j,Y if active else GRID,15)
            f.text(1322,533+108*j,label,49 if active else 44,WHITE if active else M,"l")
    else:
        f.text(1483,469,"이 맛에 쓰는데",55)
        f.text(1483,581,"이걸 깎는다면?",57,R)
        f.text(1483,800,"마지막 공격   ·   정지",35,M)
    return f


def wait_for_it(i,grab):
    f=Frame("마지막 한 방까지 기다리는 시간",TRAIN)
    if i<456:
        t=37.72+i/120
        pic(f,grab("hades",t),85,179,972,671,CROP)
        f.text(1463,289,"0.5배속",52,G)
        label="첫 휘두름" if t<39.07 else "반대 방향" if t<39.75 else "기다리는 틈" if t<40.52 else "내려찍기"
        f.text(1463,500,label,62,Y)
        f.line(1194,676,1732,676,GRID,12)
        f.line(1194,676,1194+538*i/456,676,G,11)
    else:
        for j,t in enumerate((38.26,39.34,40.86)):
            x=88+j*592
            pic(f,grab("hades",t),x,265,554,383,CROP)
            f.text(x+277,711,("첫 휘두름","반대 방향","내려찍기")[j],49,(G,G,Y)[j])
        f.note("훈련장   ·   같은 공격에서 뽑은 세 순간")
    return f


def flatten(i):
    f=Frame("어느 순간부터 무기가 닮아 갈까?","가상의 대전   ·   조정 전후")
    k=step("03",i,.20,.39,.65,.85)
    if k<2:
        for j,(text,sub) in enumerate((("팀 내부 대전","어떤 기술 때문에 졌나?"),("온라인 대전 기록","어떤 상대에게 자주 이겼나?"))):
            x=510+j*900
            f.text(x,253,text,52,G if not j else Y)
            for n in range(3):
                a=x-189+189*n
                f.dot(a,465,G,36)
                f.dot(a,590,(BLUE,Y,R)[n],36)
                f.line(a,520,a,535,M,8)
            f.text(x,720,sub,44)
        f.note("같은 싸움을 직접 해 보고, 여러 상대와의 기록도 봅니다.")
        return f
    for j,(label,y) in enumerate([("한 방의 위력",371),("다음 공격까지 걸리는 시간",645)]):
        f.text(969,y-119,label,47)
        for n,(weapon,c) in enumerate((("도끼",Y),("검",G))):
            p=progress(i,cue("03",3+n,(.39,.65)[n]),cue("03",4+n,(.65,.85)[n]))
            width=(1150-407*p) if not n else (324+418*p)
            a=y-55+92*n
            f.text(250,a+24,weapon,40,c)
            box(f,375,a,1150,48,GRID)
            box(f,375,a,width,48,c)
            f.line(375+(1150 if not n else 324),a-4,375+(1150 if not n else 324),a+52,WHITE,6)
    f.note("흰 선은 조정 전의 위치입니다." if k<4 else "위력도 기다리는 시간도 비슷해졌습니다.")
    return f


def mirror(i):
    f=Frame("같은 박자라도 고른 이유가 달라요.","미러전과 서로 다른 무기")
    k=step("04",i,.22,.49,.76)
    for j in range(2):
        y=364+j*318
        f.text(110,y-116,("같은 캐릭터로 겨루고 싶었다면","서로 다른 손맛을 원했다면")[j],48,G if not j else Y,"l")
        for n in range(2):
            a=y-27+n*91
            c=(G,Y)[j and n]
            f.text(255,a,("나","친구")[n] if not j else ("묵직한 도끼","빠른 검")[n],40,c)
            f.line(485,a,1743,a,GRID,5)
            delta=(355 if not n else 160) if j and k<3 else 235
            for x in range(510,1740,delta):
                f.dot(x,a,c,(33 if not n else 14) if j and k<3 else 22)
    f.note("점 하나가 공격 한 번입니다." if k<3 else "다르게 골랐는데, 공격하는 박자가 같다면?")
    return f


def salmon(i,grab):
    split=max(288,min(cue("05",3,.44),end("05")-222))
    roll=i>=split
    elapsed=i-split if roll else i
    motion=elapsed<(222 if roll else 288)
    t=((9.42 if roll else 20.85)+elapsed/60 if motion else (9.9 if roll else 22.00))
    f=Frame("같은 플레이어가 연어런에서 무기를 바꾸면",RUN)
    pic(f,grab("dynamo" if roll else "fire",t),86,191,1168,657)
    f.text(1549,288,"세 번째 웨이브" if roll else "두 번째 웨이브",40,M)
    f.text(1549,451,"다이너모 롤러" if roll else "양손에 든 총",55,Y if roll else G)
    f.text(1549,571,"바닥에 붙여 전진" if roll else "움직이며 연사",47)
    f.text(1549,800,"기본 속도" if motion else "동작 정지",36,M)
    return f


def taste(i,grab):
    k=step("06",i,.23,.44,.63,.76)
    f=Frame("직접 겨눌까, 길을 막을까?",RUN)
    for j,(x,key,t) in enumerate(((84,"fire",10.1),(984,"dynamo",10.25))):
        start=cue("06",2,.23) if j else 0
        playing=start<=i<start+(50 if j else 72)
        if playing:
            t=(10.02 if j else 9.68)+(i-start)/60
        pic(f,grab(key,t),x,270,852,479)
        if not playing:
            if j:
                f.line(x+502,646,x+608,655,BG,12)
                f.line(x+502,646,x+608,655,Y,7)
            else:
                ring(f,x+426,516,52)
        f.text(x+426,219,("조준점을 맞히는 손맛","길을 막아 주는 폭")[j],48,(G,Y)[j] if k>=j else M)
    f.note(("같은 사람의 다른 두 차례   ·   취향 예시","나는 어떤 쪽이 좋을까요?","같은 의견이 계속 눈에 들어오면","내가 보는 글에 다른 의견도 있을까?","두 무기를 바꿔 써 보고 불편했던 곳을 비교합니다.")[k])
    return f


def phases(i,grab):
    k=step("07",i,.21,.35,.58,.77)
    f=Frame("휘두르는 동작을 나눠 봅시다.",TRAIN if i<147 or k==0 else "가상 기술   ·   세 구간")
    if i<147 or k==0:
        pic(f,grab("hades",39.02+i/60 if i<147 else 39.34),100,194,950,656,CROP)
        f.text(1451,391,"한 번 휘두를 때",56)
        f.text(1451,522,"무엇을 바꿀 수 있죠?",53,Y)
    else:
        f.text(117,228,"가상 기술의 시간표",45,M,"l")
        for j,(x,w,label,detail,c) in enumerate(((129,497,"준비","공격하기 전",G),(636,444,"활성","맞힐 수 있는 때",R),(1090,699,"후속 동작","다시 추스르는 때",Y))):
            f.text(x+w//2,351,label,56,c)
            box(f,x,426,w,58,c if k>=2+j//2 else GRID)
            f.text(x+w//2,563,detail,44)
        if k>=4:
            f.text(311,706,"그림의 속도",42,BLUE)
            for j in range(15):
                box(f,623+74*j,688,64,36,BLUE)
        f.note("판정 시간과 그림의 속도는 따로 조정할 수 있습니다." if k>=4 else "세 구간의 길이는 예시입니다.")
    return f


def knockback(i):
    f=Frame("같은 한 방도 그 뒤가 달라집니다.","가상 대전   ·   넉백과 방어")
    k=step("08",i,.24,.48,.72,.88)
    if k<3:
        for j,y in enumerate((341,640)):
            f.text(237,y,("작은 넉백","큰 넉백")[j],45,(G,Y)[j])
            f.line(493,y+91,1543,y+91,GRID,8)
            f.dot(578,y,G,53)
            f.line(981,y-86,981,y+82,R,6)
            f.text(981,y-136,"다음 공격의 끝",35,M)
            t=progress(i,cue("08",2+j,(.24,.48)[j]),cue("08",2+j,(.24,.48)[j])+78)
            x=778+round((141 if not j else 602)*t)
            f.dot(x,y,Y,47)
            if t>.2:f.arrow(768,y,x-52,y,WHITE,7)
        f.note("어디까지 밀려나는지 보세요." if not k else "가까우면 다음 공격, 멀어지면 숨 돌릴 거리")
    else:
        t=progress(i,cue("08",4,.72),end("08"))
        for j,y in enumerate((348,619)):
            f.text(260,y,("빨리 회복","천천히 회복")[j],45,(G,Y)[j])
            box(f,516,y-45,1128,90,GRID)
            box(f,516,y-45,580+548*min(1,t*(1.65 if j==0 else .66)),90,(G,Y)[j])
            f.line(1096,y-58,1096,y+58,WHITE,7)
        f.text(960,211,"막은 뒤의 방어 게이지",47)
        f.note("흰 선은 막은 직후의 잔량입니다.")
    return f


def recovery(i):
    f=Frame("한 방의 위력은 그대로, 헛치면 더 오래","가상 대전   ·   초당 60프레임")
    k=step("09",i,.18,.39,.61,.83)
    f.text(207,248,"위력 80",52,Y)
    f.text(887,244,"빗나간 뒤 행동할 수 없는 시간",45,WHITE)
    for j,y in enumerate((421,649)):
        length=18 if j and k>=2 else 12
        f.text(210,y,"조정 후" if j else "조정 전",46)
        for n in range(1,21):
            x=364+60*(n-1)
            color=G if n>length else (Y if n<=12 else R)
            box(f,x,y-37,53,74,color)
            f.text(x+26,y,n,29,BG)
        f.text(1706,y,(("피격" if j else "방어 가능") if k>=4 else f"{length}프레임"),39,R if j and k>=2 else G)
    if k>=3:
        x=364+60*14
        f.d.rectangle((x-3,366,x+55,703),outline=WHITE,width=5)
        f.text(x+26,315,"반격 도착",38,WHITE)
    f.note(("검을 휘두른 뒤 빈틈이 생긴다고 해 볼게요.","열두 프레임이 지나면 막을 수 있습니다.","붉은 여섯 칸만큼 빈틈이 늘었습니다.","헛친 뒤 15번째 프레임에 반격이 닿는다면?","15번째에는 위는 방어 가능, 아래는 여전히 빈틈")[k])
    return f


def width_demo(i):
    f=Frame("정면으로 닿는 거리는 그대로","가상 대전   ·   공격 판정의 폭")
    k=step("10",i,.24,.49,.73)
    t=progress(i,0,cue("10",2,.24))
    for j,x in enumerate((109,1008)):
        y=494
        half=round(197-(116*t if j else 0))
        f.text(x+407,223,("넓은 판정","폭을 줄인 판정")[j],49,(G,Y)[j])
        f.dot(x+74,y,M,43)
        f.d.rectangle((x+136,y-half,x+753,y+half),fill="#18352d",outline=(G,Y)[j],width=5)
        f.line(x+142,y,x+746,y,GRID,4)
        for z in range(2):
            ty=y-143*z
            inside=abs(ty-y)<=half
            f.dot(x+466,ty,WHITE,15)
            f.text(x+588,ty,"명중" if inside else "회피",43,R if inside else G)
        f.arrow(x+137,728,x+751,728,M,6)
    f.note(("흰 점은 상대의 위치입니다.","가운데 있는 상대는 양쪽 모두 맞습니다.","가장자리의 상대는 오른쪽에서만 피합니다.","빈틈을 늘리면 타이밍을, 폭을 줄이면 조준을 고민합니다.")[k])
    return f


def crossing(i,grab):
    # Native DS11/05 timestamps. The interval ends immediately before the exit frame.
    start=min(cue("11",2,.13)-15,max(0,end("11")-630))
    elapsed=i-max(0,start)
    replay=elapsed>=444
    synced=i-max(max(0,start)+444, cue("11",5,.51))
    together=replay and 0<=synced<240
    challenge=i>=cue("11",4,.36)
    title="노란 선 사이에서 버튼을 누른다면?" if challenge else "걷기와 대시, 어느 쪽이 유리할까요?"
    tag="각자 구간 중앙에서 정지" if replay else "기본 속도" if elapsed>=0 else "출발 전"
    if together:
        tag="첫 선부터 나란히  ·  기본 속도"
    f=Frame(title,"Unity  ·  "+tag)
    frame=126+max(0,elapsed)
    live=None if replay else grab("ds1105",frame/60)
    for j,(label,entry,exit_frame,middle,col) in enumerate((
        ("걷기",344,548,446,G),("대시",177,206,191,BLUE))):
        x=86+900*j
        x0=180+835*j
        stamp=entry+synced if together else middle if replay else frame
        src=grab("ds1105",stamp/60) if replay else live
        pic(f,src,x,241,848,462,(x0,273,x0+790,703))
        f.text(x+424,198,label,49,col)

        # Map local X through the orthographic camera into the crop, then onto the floor.
        origin=(-4.25,4.25)[j]
        for local in (-1.60,-1.10):
            px=x+round((960+(origin+local)*1080/11-x0)*848/790)
            f.line(px,606,px,692,BG,13)
            f.line(px,609,px,688,Y,7)

        samples=max(0,min(stamp+1,exit_frame)-entry)
        if replay and not together:
            samples=exit_frame-entry
        f.line(x+32,731,x+816,731,GRID,9)
        if samples:
            f.line(x+32,731,x+32+round(samples*784/204),731,col,10)
        if samples==0:
            f.text(x+424,782,"진입 전",39,M)
        else:
            f.text(x+424,782,f"{samples}프레임    {samples/60:.2f}초",44,col)
    if together:
        note="두 사람이 첫 선에 들어온 순간을 맞췄습니다."
    elif replay:
        note="같은 구간, 버튼을 누를 시간은 얼마나 남을까요?" if i<cue("11",7,.76) else "목표 앞에서는 언제부터 걸어가시겠어요?"
    else:
        note="노란 선 사이를 지나는 시간   ·   초당 60프레임"
    f.text(960,855,note,37,WHITE)
    return f


def hecate(i,grab):
    f=Frame("이 도끼를 고른 이유",FIGHT)
    k=step("12",i,.18,.38,.57,.81)
    if i<372:
        pic(f,grab("axe",5.35+i/60),341,160,1238,618,(0,0,1920,959))
    else:
        for j,t in enumerate((6.5,7.0)):
            x=88+895*j
            pic(f,grab("axe",t),x,214,850,455,(212,108,1708,908))
            f.text(x+425,726,("밀려오는 파도","도끼를 휘두르는 순간")[j],44,(G,Y)[j])
    f.note(("헤카테   ·   기본 속도","도끼와 다른 색의 파도를 보세요.","한 번 더 휘두를까?  먼저 피할까?","결정한 뒤에 오는 한 방","다시 이 무기를 고를 이유가 남았나요?")[k])
    return f


def recap(i,grab):
    f=Frame("그 무기를 고른 이유를 먼저 찾으세요.","오늘의 정리")
    for j,(key,t,label,trade,area) in enumerate((
        ("hades",40.86,"강한 한 방","기다리는 틈",(576,114,1536,773)),
        ("fire",10.1,"움직이며 연사","조준 유지",(263,110,1655,1065)),
        ("dynamo",9.90,"길을 막는 폭","진행 방향 잡기",(258,110,1650,1065)))):
        x=87+592*j
        pic(f,grab(key,t),x,206,562,385,area)
        f.text(x+281,656,label,47,Y)
        f.text(x+281,755,trade,41,G if i>=cue("13",2,.48) else M)
    f.text(960,848,"하데스 II   ·   ScatterGamez      /      스플래툰 3   ·   Squid, Kid, Salmonid",31,M)
    return f


def render(scene,u,grab):
    n=end(scene)
    assert n>=MIN[scene]
    i=round(u*n)
    filmed={"01":practice,"02":wait_for_it,"05":salmon,"06":taste,"07":phases,
            "11":crossing,"12":hecate,"13":recap}
    if scene in filmed:
        return filmed[scene](i,grab).im
    return {"03":flatten,"04":mirror,"08":knockback,"09":recovery,"10":width_demo}[scene](i).im
