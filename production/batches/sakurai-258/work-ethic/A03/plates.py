"""WE03. Turn a request made in a meeting into a choice on the race course.

Before editing set REFERENCE_SECONDS[scene] to its actual frame count / 60.
Optionally set CUE_FRAMES[scene] to the local start frame of every subtitle,
in subtitle-pairs.json order. Native clips keep their real playback rate.
Provide grab('corner', seconds) from the separately verified CornerPractice
capture. Do not substitute the DS05 camera test.
"""
from math import cos, pi, sin
from PIL import Image
from early import BG, G, GRID, M, WHITE, Y, Frame, clamp

FPS = 60
REFERENCE_SECONDS = dict(zip(
    ("01","02","03","04","05","06","07","08","09","10","11","12"),
    (14,18,16,19,17,18,18,18,17,19,21,10)))
CUE_FRAMES = {}
# Speech timing estimates used only until the actual read is available.
_DEFAULTS = {
    "01": (0,.31,.58,.75),
    "02": (0,.19,.45,.57,.81),
    "03": (0,.11,.28,.50,.73),
    "04": (0,.15,.30,.53,.70,.84),
    "05": (0,.26,.49,.70,.82),
    "06": (0,.38,.59,.79),
    "07": (0,.21,.41,.63,.78),
    "08": (0,.14,.35,.55,.73),
    "09": (0,.15,.43,.64,.78),
    "10": (0,.23,.47,.72),
    "11": (0,.24,.46,.65,.79),
    "12": (0,.24,.47,.77),
}


def audio_windows(scene):
    # The three commercial clips were marked source-muted. CornerPractice
    # is silent as well. Narration and the channel bed are mixed separately.
    return ()


def smooth(x):
    x=clamp(x)
    return x*x*(3-2*x)


def course(title):
    return Frame(title,"가상 코스  ·  설명도")


def gate(f,x,y,color):
    f.line(x,y-54,x,y+54,color,8)
    for k in (-54,54):
        f.line(x-16,y+k,x+16,y+k,color,7)


def road(f,y=440,origin=180,entry=1430):
    # Same right turn throughout. Only the time bars in 05 are to scale.
    f.line(origin,y,entry,y,GRID,88)
    for x in range(origin+18,entry-36,70):
        f.line(x,y,x+32,y,M,3)
    f.d.arc((entry-170,y,entry+170,y+340),270,360,fill=Y,width=88)
    f.line(entry+126,y+170,entry+126,y+240,Y,88)
    f.arrow(entry+126,y+142,entry+126,y+212,BG,7)
    gate(f,origin,y,WHITE)
    gate(f,entry,y,Y)


def retry(f,x,y,label,color):
    f.d.rounded_rectangle((x-182,y-50,x+182,y+50),radius=16,outline=color,width=4)
    f.text(x,y,label,48,color)


def back(f,x,y,target,amount):
    # Trace back from the corner to the selected restart line.
    end=round(x+(target-x)*smooth(amount))
    if x-end>25:
        f.arrow(x,y,end,y,G,8)
        f.dot(end,y,G,9)


def full(src):
    f=Frame("","")
    f.d.rectangle((0,0,1919,889),fill=BG)
    f.im.paste(src.resize((1568,882),Image.Resampling.BILINEAR),(176,4))
    return f


def opening(t,c,grab):
    # Keep the city turn in the selected 11.5–19.6 s interval even on a
    # shorter read. Leave the game completely before introducing 30 s.
    change=min(8.1,max(4.8,c[2]))
    if t<change:
        pos=min(11.5+max(0,(8.1-change)*.76)+t,19.6-1/FPS)
        f=full(grab("rally",pos))
        # Track the middle chevron in the actual source. The box clears
        # before the green checkpoint banner occludes it.
        if 14.25<=pos<15.76:
            keys=((14.25,164,80),(14.5,164,79),(14.75,153,76),(15,139,68),
                  (15.25,121,60),(15.5,101,58),(15.75,67,57),(15.8,59,57))
            for (a,x,y),(b,r,s) in zip(keys,keys[1:]):
                if a<=pos<b:
                    u=(pos-a)/(b-a)
                    cx=176+round((x+(r-x)*u)*1568/330)
                    cy=4+round((y+(s-y)*u)*882/186)
                    w=round(52+33*(pos-14.25))
                    for pad,color,width in [(5,BG,10),(0,G,6)]:
                        f.d.rectangle((cx-w-pad,cy-48-pad,cx+w+pad,cy+48+pad),outline=color,width=width)
                    break
        return f
    f=course("딱 한 번 더, 저 코너만")
    road(f)
    f.text(180,320,"출발",48)
    f.text(1520,320,"마지막 코너",50,Y)
    back(f,1430,595,180,(t-change)/1.15)
    if t>=c[3]:
        f.text(790,717,"다시 여기까지  30초",62,G)
    return f


def pitch(t,c):
    f=course("연습 모드는 어디서 시작할까요?")
    road(f)
    f.text(177,303,"출발선",47)
    f.text(1524,293,"연습할 코너",48,Y)
    retry(f,416,720,"기록 도전",WHITE)
    f.line(180,507,180,720,M,5)
    f.arrow(234,720,184,720,M,5)
    if t>=c[1]:
        retry(f,1080,720,"구간 연습",G)
        if t<c[3]:
            f.text(803,303,"다가오는 출시일",46,M)
        else:
            to=round(1080-900*smooth((t-c[3])/1.2))
            f.line(1080,668,1080,576,G,6)
            if to<1050:f.arrow(1080,576,to,576,G,7)
            if t>=c[4]:
                f.text(803,303,"기존 출발선 그대로",53,G)
    return f


def car(f,x,y,steer=False):
    # A single top-down diagram, without fictitious in-game telemetry.
    for side in (-1,1):
        f.d.rounded_rectangle((x-136,y+side*64-15,x-77,y+side*64+15),radius=7,fill=M)
        angle=.36 if steer else 0
        f.d.polygon([(x+99+a*cos(angle)-b*sin(angle),y+side*64+a*sin(angle)+b*cos(angle))
                     for a,b in ((-31,-15),(31,-15),(31,15),(-31,15))],fill=Y if steer else M)
    f.d.rounded_rectangle((x-154,y-52,x+154,y+52),radius=22,fill=Y,outline=BG,width=4)
    f.d.polygon([(x+10,y-45),(x+48,y-35),(x+48,y+35),(x+10,y+45)],fill=BG)
    f.d.rectangle((x-90,y-36,x-65,y+36),fill=GRID)
    for k in (-29,29):
        f.line(x+141,y+k-10,x+141,y+k+10,WHITE,9)


def snapshot(t,c):
    restored=t>=c[4]
    freeze=c[2]<=t<c[4]
    f=Frame("다시 출발선에서" if restored else "달리던 순간을 그대로 불러온다면?",
            "가상 코스  ·  정지" if freeze else "가상 코스  ·  설명도")
    f.d.rectangle((62,336,1858,565),fill=GRID)
    for x in range(78,1840,100):
        f.line(x,450,x+43,450,M,4)
    x=273 if restored else round(273+514*min(1,t/c[2])**2)
    f.line(273,306,273,596,WHITE,10)
    f.text(273,247,"출발선",48)
    car(f,x,450,steer=freeze)
    if restored:
        f.text(995,710,"항상 같은 자리에서 정지",58,G)
    elif freeze:
        f.dot(x,450,G,14)
        f.line(x,490,x,642,G,5)
        f.text(x,707,"위치",52,G)
        if t>=c[2]+(c[3]-c[2])*.44:
            f.arrow(x+179,450,1522,450,WHITE,9)
            f.text(1325,270,"속력",52)
        if t>=c[3]:
            f.d.arc((x-45,373,x+243,661),0,22,fill=Y,width=10)
            f.arrow(x+137,537,x+380,629,Y,6)
            f.text(1320,701,"바퀴 방향",52,Y)
    return f


def player_view(t,c,grab):
    f=Frame("운전대를 잡은 사람에게 읽어 보세요","가상 코스  ·  Unity 시연")
    # One continuous take of the top lane. Cut to the real stationary
    # starting pose, then trace the distance the driver has to cover again.
    reset=c[4]
    pressed=t>=reset
    pos=3.5 if pressed else max(0,3.4+t-reset)
    f.pic(0,313,1920,238,grab("corner",pos),(0,202,1920,440))
    f.text(140,242,"출발선",49,G if pressed else M)
    f.text(1558,242,"마지막 코너",49,Y)
    if pressed:
        back(f,1558,611,140,(t-reset)/.6)
    else:
        f.dot(1558,611,Y,10)
    if t<c[2]:
        f.text(960,753,"연습하고 싶은 건 마지막 3초",61,Y)
    else:
        retry(f,371,753,"다시 도전",G if pressed else WHITE)
        if pressed:
            f.text(1154,753,"또 30초를 달려야 해요",64,G)
        else:
            f.text(1154,753,"기존의 다시 시작 기능을 쓰면",56)
    return f


def laps(t,c):
    f=course("같은 코너를 세 번 더 연습하면")
    for row in range(3):
        if row and t<c[1]+(row-1)*.48:break
        y=336+132*row
        f.text(170,y,f"{row+1}회",45)
        f.d.rectangle((296,y-35,1495,y+35),fill=GRID)
        f.d.rectangle((1496,y-35,1615,y+35),fill=Y)
        f.text(896,y,"직선 30초",44)
        f.text(1556,y,"3초",43,BG)
    if t>=c[1]+.6:
        f.text(1556,219,"코너  9초",53,Y)
    if t>=c[2]:
        f.text(896,219,"직선  90초",53,G)
        f.text(960,772,"30초 × 3회  =  1분 30초",62,G)
    return f

def priorities(t,c,grab):
    stamp=min(91.2+t,108-1/FPS)
    src=grab("rally",stamp)
    if t<c[1]:
        return full(src)
    f=Frame("직접 게임을 하는데도 왜 놓칠까요?","두 가지 관점")
    p=smooth((t-c[1])/.6)
    if p>=1:
        f.text(1516,241,"출근하고 나면",48,WHITE)
        f.text(1516,395,"어제 고친 버그",47,Y)
        if t>=c[2]:
            f.text(1516,505,"오늘 마감할 일",47,Y)
        f.text(649,844,"방금 놓친 부분부터 해 보고 싶다",46,M if t>=c[3] else G)
        if t>=c[3]:
            f.line(1284,592,1748,592,GRID,4)
            f.text(1516,703,"내일 할 일까지",52,Y)
    width=round(1568-448*p)
    height=round(width*9/16)
    f.im.paste(src.resize((width,height),Image.Resampling.BILINEAR),(round(176-87*p),round(4+161*p)))
    return f


# Endpoints are exclusive. Never fabricate a place number or animate the HUD.
# At 70.85 the third-place icon starts flipping to second. Cut before the flip.
_KART=((44.3,46.7),(50.4,53.6),(58.9,62.),(68.5,70.7),(82.8,89.))


def kart(t,c,seconds,grab):
    # Align the return to first with the "back in front" cue. On a short
    # read trim the outer handles of each excerpt, not playback speed.
    if seconds<11.5:
        raise ValueError("WE03/07 needs time to see all five excerpts. Allow at least 11.5 s.")
    front=min(seconds-2.5,max(8.,c[3]))
    second=min(front-3.,max(5.,c[2]+.55))
    edges=[0.,min(second-1.7,max(3.1,c[1]+.95)),second,(second+front)/2,front,seconds]
    index=sum(t>=e for e in edges[1:-1])
    lo,hi=_KART[index]
    window=edges[index+1]-edges[index]
    local=t-edges[index]
    pos=lo+max(0,(hi-lo-window)/2)+local
    # If the opening question needs more time, hold the 2/3 sign,
    # never the 1/3 lap counter from just before the line.
    hold=pos>=hi
    if index==0 and window>hi-lo:
        extra=window-(hi-lo)
        # Stop on the second-lap sign, then continue driving into the first cut.
        hold=.70<=local<.70+extra
        pos=lo+local-min(extra,max(0,local-.70))
    pos=min(hi-1001/60000,pos)
    src=grab("canyon",pos)
    f=Frame("앞 구간에서도 순위가 바뀝니다" if t>=c[4] else "이 구간에서 순위가 바뀐다면?",
            "마리오 카트  ·  장면 발췌")
    f.im.paste(src.resize((1248,702),Image.Resampling.BILINEAR),(78,168))
    if index==0:
        f.text(1590,249,"바퀴 수",47,M)
        f.pic(1384,322,412,171,src,(203,948,461,1055))
    else:
        f.text(1590,249,"현재 순위",47,M)
        f.pic(1400,301,380,330,src,(1599,833,1857,1057))
    label="정지 화면" if hold else ("바퀴 수를 보세요" if index==0 else "같은 바퀴에서 발췌")
    f.text(1590,691,label,39,Y)
    for j in range(5):
        x=1375+89*j
        f.line(x,805,x+72,805,G if j==index else GRID,10)
    return f


def approach(t,c,grab):
    change=min(12.95,max(7.4,c[3]))
    if t<change:return full(grab("speed",1.85+t))
    f=course("멈춰서 꺾을까, 달려와서 꺾을까?")
    for i,y in enumerate((344,687)):
        f.line(130,y,1518,y,GRID,98)
        f.d.arc((1393,y-49,1643,y+201),270,360,fill=Y,width=98)
        gate(f,1518,y,Y)
        f.text(950,222 if i==0 else 566,
               "진입선 바로 앞에서 출발" if i==0 else "직선에서 미리 가속",47,(M,G)[i])
        x=1340 if i==0 else round(302+1038*min(1,(t-change)/3.)**2)
        if i and x>511:
            f.arrow(228,y,x-168,y,G,10)
        if i==0:f.text(211,y,"정지",46,WHITE)
        car(f,x,y)
    return f


def unity(grab,k):
    if not 0<=k<1050:raise ValueError(k)
    src=grab("corner",k/FPS)
    if src.size!=(1920,1080):raise ValueError("WE03 requires a verified 1080p Unity capture.")
    f=Frame("","")
    f.im.paste(src.crop((0,0,1920,890)),(0,0))
    return f


def restart(i,t,c,grab):
    if i<360:return unity(grab,i)
    f=course("기존 출발 기능을 한 번 더 쓴다면?")
    road(f)
    f.text(210,296,"기록 도전",47,WHITE)
    f.text(1533,290,"코너 진입",47,Y)
    if t>=c[2]:
        p=smooth((t-c[3])/max(.7,c[4]-c[3]))
        x=round(180+917*p)
        gate(f,x,440,G)
        f.text(x,612,"구간 연습",45,G)
        if p>=1:
            f.arrow(x+39,440,1407,440,G,9)
            f.text(960,778,"코너에 닿기 전에 속도를 낼 만큼",49)
    return f


def runup(i,t,c,N,grab):
    # 360–419 establishes the +25 s offset. Preserve all 300 moving
    # lead-in frames, then let viewers read the clocks at the held entry.
    if N<810:
        raise ValueError("WE03/10 needs at least 13.5 seconds for both clocks and the turn.")
    def entering(n):
        frame=unity(grab,n)
        # Both clocks now show 108 km/h. Guide the eye to the actual
        # readouts while the viewer is comparing them, including on mobile.
        first=max(360,round(c[2]*FPS))
        if first<=i<round(c[3]*FPS):
            x=1340+round(286*smooth((i-first+1)/18))
            for y in (207,531):
                frame.line(1340,y,x,y,G,8)
        return frame
    if i<450:return entering(360+i)
    # The 90 native hold frames end at 809. Extend only the still.
    resume=min(N-360,max(450,round(c[2]*FPS)+90))
    if i<resume:return entering(809)
    if i<resume+240:return entering(810+i-resume)
    f=course("연습 쪽이 더 느리다면?")
    road(f)
    f.text(212,301,"전체 주행",47)
    f.text(1505,300,"진입선",47,Y)
    gate(f,1104,440,G)
    f.text(1104,602,"구간 연습",47,G)
    progress=smooth((i-resume-240)/68)
    target=round(1095-441*progress)
    for x in range(1095,target,-48):
        f.line(x,440,x-24,440,G,9)
    if target<1080:
        for y in range(390,491,24):f.line(target,y,target,y+11,G,8)
    f.text(960,776,"출발 지점을 뒤로 옮겨 가속 거리를 늘립니다.",46)
    return f


def answer(t,c,seconds,grab):
    # Keep the right turn at 130–132 s even if the question is brief.
    change=max(4.,min(c[4],seconds-5.5))
    if t>=change:
        duration=seconds-change
        start=min(128.4,123.3+max(0,13.5-duration)*.66)
        return full(grab("rally",min(136.8-1/FPS,start+t-change)))
    f=course("어느 쪽을 고르시겠어요?")
    road(f)
    short=t>=c[2]
    if short:gate(f,1104,440,G)
    f.text(251,300,"기록 도전",49,M if short else WHITE)
    if short:f.text(1104,300,"구간 연습",49,G)
    f.arrow(1138 if short else 204,440,1408,440,G if short else WHITE,8)
    f.text(960,730,"직선에서 출발해 마지막 코너만" if short else "처음부터 코스 전체를",58,G if short else WHITE)
    return f


def recap(t,c):
    f=Frame("플레이어가 매번 하는 일은?","정리")
    road(f)
    f.text(182,298,"출발선",48)
    f.text(1510,298,"마지막 코너",47,Y)
    back(f,1430,594,180,t/1.2)
    if t<c[2]:
        f.text(960,781,"팀의 제안을 플레이어에게 그대로 말해 보세요.",49)
    else:
        gate(f,1104,440,G)
        f.text(1104,298,"연습 시작",50,G)
        f.arrow(1137,440,1405,440,G,8)
        f.text(960,781,"그 사람이 반복할 일부터 줄여 봅시다.",55,G)
    return f


def render(scene,progress,grab):
    N=round(FPS*REFERENCE_SECONDS[scene])
    i=min(N-1,round(N*clamp(progress)))
    t=i/FPS
    seconds=N/FPS
    c=[v*seconds for v in _DEFAULTS[scene]]
    if scene in CUE_FRAMES:
        frames=CUE_FRAMES[scene]
        if len(frames)!=len(c) or not all(0<=a<b<N for a,b in zip(frames,frames[1:])):
            raise ValueError(f"WE03/{scene}: check local subtitle frame starts")
        c=[v/FPS for v in frames]
    if scene=="01":f=opening(t,c,grab)
    elif scene=="02":f=pitch(t,c)
    elif scene=="03":f=snapshot(t,c)
    elif scene=="04":f=player_view(t,c,grab)
    elif scene=="05":f=laps(t,c)
    elif scene=="06":f=priorities(t,c,grab)
    elif scene=="07":f=kart(t,c,seconds,grab)
    elif scene=="08":f=approach(t,c,grab)
    elif scene=="09":f=restart(i,t,c,grab)
    elif scene=="10":f=runup(i,t,c,N,grab)
    elif scene=="11":f=answer(t,c,seconds,grab)
    elif scene=="12":f=recap(t,c)
    else:raise KeyError(scene)
    return f.im
