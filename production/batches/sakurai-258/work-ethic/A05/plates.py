"""WE05. One proposal about a two-step clear, built from real frames.

lesson_video.bind supplies scene lengths and spoken cue starts before rendering.
Times are measured from each local source, never the original longplay.
"""
from PIL import Image

from early import BG, G, GRID, M, R, WHITE, Y, Frame, clamp

REFERENCE_SECONDS = dict(zip((f"{n:02d}" for n in range(1,12)),
                             (16,18,18,16,17,19,17,16,17,19,10)))
CUE_FRAMES = {}

# Local puyo clip, source pixels. The left board contains four blues at y=938.
# At 17.40 the three reds touch the fourth on the right, NOT the left.
BOARD = (65, 584, 625, 1072)
GRID_CROP = (323, 313, 773, 713)
BLUE = '#86b9fe'


def cue(scene, number, fallback):
    starts = CUE_FRAMES.get(scene, ())
    if len(starts) >= number:
        return starts[number-1] / 60
    return REFERENCE_SECONDS[scene] * fallback


def ease(t, begin, duration):
    u=clamp((t-begin)/duration)
    return u*u*(3-2*u)


def playback(scene):
    """Full-speed sections only. Holds and slow analysis use narration and bed."""
    if scene == "01":
        # Let the audience choose before the fourth blue reaches the row.
        # Line four names the colour. The first burst is at 16.45s in the capture.
        release = min(REFERENCE_SECONDS[scene]-5.2, max(1.25, cue(scene,4,.34)-1.03))
        return release, 15.42, 19.20
    if scene == "04":
        return 0., 14., 18.5
    if scene == "10":
        duration = REFERENCE_SECONDS[scene]
        if duration >= 14:
            start = min(cue(scene,4,.43), duration-8.1)
            return start, 28.4, 36.5
    return None


def audio_windows(scene):
    clip = playback(scene)
    if clip is None:
        return ()
    delay,a,b = clip
    duration = REFERENCE_SECONDS[scene]
    return (("puyo", delay/duration, (delay+b-a)/duration, a, b),)


def box(f, rect, color=Y, width=6):
    f.d.rectangle(rect, outline=BG, width=width+6)
    l,t,r,b = rect
    f.d.rectangle((l+3,t+3,r-3,b-3), outline=color, width=width)


def ring(f, x, y, r, color=Y):
    f.dot(x,y,color,r,True)
    f.d.ellipse((x-r-3,y-r-3,x+r+3,y+r+3),outline=BG,width=3)
    f.d.ellipse((x-r+6,y-r+6,x+r-6,y+r-6),outline=BG,width=3)


def stack(f, grab, stamp, cx, cy, scale=1., mark=False):
    """Isolate the lower left playfield. Match markers to its native pixels."""
    w,h=round(560*scale), round(488*scale)
    x,y=cx-w//2,cy-h//2
    assert x>=0 and x+w<=1920 and y>=0 and y+h<=890
    f.pic(x,y,w,h,grab("puyo",stamp),BOARD)
    def point(a,b):
        return x+round((a-65)*scale),y+round((b-584)*scale)
    if mark:
        ring(f,*point(383,1018),round(47*scale))
    return point


def overview(f, grab, stamp, left=False, queue=False):
    f.d.rectangle((0,0,1919,889),fill=BG)
    src=grab("puyo",stamp)
    f.im.paste(src.resize((1320,880),Image.Resampling.BILINEAR),(300,4))
    f.text(151,204,"뿌요뿌요",48,Y)
    f.text(151,272,"피버",48,Y)
    f.text(151,367,"GBA",39,M)
    if left:
        box(f,(360,116,810,880))
    if queue:
        box(f,(825,105,968,318),G)
        f.text(1766,220,"다음 색",46,G)
        f.text(1766,299,"확인",43,WHITE)


def opening(t, grab):
    release,held,end=playback("01")
    stamp = held+min(0,t-.8)+max(0,t-release)
    if stamp < end:
        f=Frame("","")
        overview(f,grab,stamp,left=t<release)
        if t<release:
            if t>=.8:
                box(f,(562,267,671,450),Y)
            f.text(1769,325,"어떤 색이",46,G)
            f.text(1769,399,"먼저?",53,Y)
        elif stamp>=18.05:
            f.text(1771,307,"두 번",53,Y)
            f.text(1771,394,"터졌다",48)
        return f
    f=Frame("이 한 수를 기획서에 담는다면?", "퍼즐 기획")
    stack(f,grab,16.05,519,519,1.17)
    stack(f,grab,17.4,1401,519,1.17)
    f.arrow(889,518,1031,518,G,8)
    return f


def proposal(t,grab):
    f=Frame("두 번째 불꽃", "우리 팀의 퍼즐 제안")
    if t < cue("02",3,.29):
        stack(f,grab,16.05,960,502,1.21)
        return f
    page = cue("02",3,.29)
    split = cue("02",5,.52)
    release = cue("02",6,.69)
    if t < split:
        f.text(960,241,"기획서 첫 장" if t < cue("02",4,.45) else "연쇄가 터질수록 더 신나는 게임",61,Y)
        u = ease(t,page,.35)
        stack(f,grab,16.05,960,502+round(84*u),1.21-.22*u)
        return f
    f.text(960,241,"연쇄가 터질수록 더 신나는 게임",61,Y)
    # Both proposals share the same first board. Reveal the hands-off result on its own cue.
    u=ease(t,split,.38)
    x=960-round(440*u)
    stack(f,grab,16.05,x,586-round(42*u),.99-.24*u)
    if u<1:
        return f
    f.text(x,804,"박자에 맞춰 누른다",49)
    for j in range(3):
        lit=((t-split)/.48-j)%3<.64
        f.dot(x-310,435+j*95,G if lit else M,24,not lit)
    if t<release:
        f.text(1398,535,"두 번째는 누가 터뜨릴까?",48,M)
        return f
    stamp = min(17.4,16.05+max(0,t-release-.32))
    stack(f,grab,stamp,1400,544,.75,True)
    f.arrow(1093,428,1093,650,G,8)
    f.text(1400,804,"손을 떼고 기다린다",49,G)
    return f


def pitch(t,grab):
    f=Frame("두 번째는 누가 터뜨릴까?", "제안서  ·  연쇄")
    four=cue("03",3,.27)
    p=stack(f,grab,16.05,536,511,1.28,t>=cue("03",6,.72))
    if t>=four:
        a,b=p(101,896)
        x,y=p(428,980)
        box(f,(a,b,x,y),BLUE)
    if t>=cue("03",4,.44):
        f.text(1005,299,"그림 한 장과 두 줄",43,G,"l")
        f.line(1005,359,1815,359,GRID)
    if t>=cue("03",5,.59):
        f.text(1005,456,"파랑이 사라지면 빨강이 떨어진다.",49,WHITE,"l")
    if t>=cue("03",6,.72):
        f.text(1005,568,"빨강이 이어지면 저절로 터진다.",49,Y,"l")
    if t>=cue("03",7,.84):
        f.text(1005,722,"추가 입력 없음",44,G,"l")
    return f


def replay(t,grab):
    if t<4.5:
        f=Frame("빨강 세 개로 어떻게 터졌을까?", "뿌요뿌요 피버  ·  1배속")
        stack(f,grab,14+t,960,515,1.36)
        return f
    if t<9.1:
        stamp=15.8+(t-4.5)*.5
        f=Frame("오른쪽 아래 한 알을 보세요", "같은 장면  ·  0.5배속")
        stack(f,grab,stamp,695,512,1.34,stamp<17.54)
        if stamp<16.43:
            f.text(1463,475,"파랑 네 개가 모이면",53,BLUE)
        elif stamp<17.2:
            f.text(1463,475,"받침이 사라지고",53,WHITE)
            f.arrow(1463,568,1463,704,R,8)
        elif stamp<17.85:
            f.text(1463,475,"세 알과 한 알이 연결",53,Y)
        else:
            f.text(1463,475,"두 번째 폭발",55,Y)
        return f
    f=Frame("맨 끝에서 한 알이 이어진다", "뿌요뿌요 피버  ·  정지 비교")
    for x,stamp,label in ((505,16.05,"위에 놓인 세 알"),(1415,17.4,"한 칸 내려온 뒤")):
        f.text(x,236,label,48)
        p=stack(f,grab,stamp,x,586,1.08,True)
        if stamp>17:
            for a in (226,304,383):
                f.dot(*p(a,865),M,35,True)
                f.arrow(*p(a,766),*p(a,808+round(43*ease(t,9.1,.64))),G,6)
    f.arrow(875,579,1045,579,Y,8)
    return f


def strips(t,grab):
    f=Frame("장마다 한 가지씩 넘겨 봅시다","기획서  ·  연쇄")
    show=cue("05",2,.14)
    read=cue("05",5,.58)
    titles=("놓을 자리","사라지는 조건","다시 연결")
    stamps=(14.8,16.05,17.4)
    if t<show:
        stack(f,grab,14.8,960,508,1.15)
        return f
    s=cue("05",3,.33)
    active = (0 if t<show+(s-show)/2 else 1 if t<s else 2)
    if t>=read:
        active=min(2,int(3*(t-read)/max(.1,REFERENCE_SECONDS["05"]-read)))
    for i,(x,stamp,title) in enumerate(zip((364,960,1556),stamps,titles)):
        if t<read and i>active:
            continue
        color=Y if i==active else WHITE
        f.text(x,247,title,50,color)
        stack(f,grab,stamp,x,550,.91,i==2 and i==active)
        f.line(x-254,819,x+254,819,color if i==active else GRID,7)
    return f


def grid(f,grab,stamp,x,y,w=585):
    f.pic(x-w//2,y-round(w*4/9),w,round(w*8/9),grab("grid",stamp),GRID_CROP)


def landing(t,grab):
    f=Frame("색을 확인하는 시점은 언제일까?", "Unity  ·  우리 팀의 낙하 예시")
    length=REFERENCE_SECONDS["06"]
    # Grid y is stable at 9.0s. Cue five says the movement has ended.
    # Retain at least 1.8s for the two-position comparison.
    contact=min(length-2.4,max(3.8,cue("06",5,.55)))
    if t<contact+.6:
        stamp=max(2.5,9.+t-contact)
        grid(f,grab,stamp,558,507,729)
        f.text(1420,344,"떨어지는 중",51,M if stamp>=9 else G)
        f.arrow(1420,436,1420,585,GRID,6)
        f.text(1420,682,"멈춘 뒤",54,Y if stamp>=9 else M)
        if stamp>=9:
            f.line(708,777,814,777,Y,7)
    else:
        for x,stamp,label in ((528,7.0,"낙하 중"),(1392,9.4,"멈춘 뒤 검사")):
            f.text(x,239,label,49,G if stamp==7 else Y)
            grid(f,grab,stamp,x,584,583)
            if stamp>9 and t>=cue("06",7,.82):
                # Blue piece near (674, 652) on the original plate.
                ring(f,x+164,764,44,Y)
        f.arrow(875,585,1045,585,Y,8)
    return f

def audience(t,grab):
    f=Frame("같은 자료에서 어디까지 보여 줄까?", "참석자에 따라 꺼낼 장")
    developer=t>=cue("07",5,.56)
    f.text(115,262,"프로그래머" if developer else "팀 전체",52,G,"l")
    f.text(115,375,"어느 순간에" if developer else "만들어 볼 만큼",49,WHITE,"l")
    f.text(115,461,"검사할까?" if developer else "재미있을까?",49,WHITE,"l")
    f.line(617,212,617,823,GRID)
    if developer:
        grid(f,grab,9.4,1244,493)
        f.text(1244,825,"조각이 멈춘 뒤 확인",42,Y)
    else:
        for x,stamp,cap in [(976,16.05,"한 번 놓고"),(1550,17.4,"두 번 터뜨린다")]:
            stack(f,grab,stamp,x,491,.88,stamp>17)
            f.text(x,808,cap,47,Y)
    return f


def overview_page(t,grab):
    f=Frame("착지 규칙은 어디에 있을까?", "기획서 목차")
    choices=(("퍼즐 규칙","대전","연출"),("배치","연쇄","점수"))
    for n,terms in enumerate(choices):
        if n and t<cue("08",3,.3):
            continue
        left=118+n*496
        for j,label in enumerate(terms):
            y=306+j*153
            active=n==j
            if active:
                f.line(left-29,y-39,left-29,y+39,G,9)
            f.text(left,y,label,51,G if active else M,"l")
        if n==0 and t>=cue("08",3,.3):
            f.arrow(397,306,531,306,G,6)
    if t>=cue("08",5,.57):
        f.arrow(830,459,959,459,G,6)
        f.text(1410,248,"착지    2 / 3",52,Y)
        grid(f,grab,9.4,1410,527,469)
        for j in range(3):
            x=1200+j*144
            f.line(x,814,x+128,814,(G,Y,GRID)[j],8)
    return f


def tokens(f,cx,cy,green,stage):
    """Original four-column rules sketch. Shape coding is preserved without color."""
    def xy(col,row):
        return cx-168+112*col,cy+112*row
    for i in range(5):
        f.line(cx-224+112*i,cy-168,cx-224+112*i,cy+168,GRID,3)
    for j in range(4):
        f.line(cx-224,cy-168+112*j,cx+224,cy-168+112*j,GRID,3)
    down=ease(stage,.18,.48)
    for n in range(4):
        x,y=xy(n,0)
        if stage<.19:
            r=round(41*(1-ease(stage,0,.18)))
            if r:
                f.d.rectangle((x-r,y-r,x+r,y+r),fill=BLUE)
        if n>0:
            f.dot(x,round(y-112*(1-down)),R,42)
        x,y=xy(n,1)
        if n==0 or n==3 and not green:
            f.dot(x,y,R,42)
        else:
            f.d.polygon([(x,y-45),(x+45,y),(x,y+45),(x-45,y)],fill=G)
    if stage>.76:
        f.line(cx-56,cy,cx+168,cy,WHITE,7)
        if not green:
            f.line(cx+168,cy,cx+168,cy+112,WHITE,7)
    if green:
        ring(f,*xy(3,1),54)
        if stage>.8:
            # Only a corner touches at lower left. It does not count.
            a,b=xy(0,1)
            f.line(a+44,b-69,a+69,b-44,Y,6)
            f.line(a+44,b-44,a+69,b-69,Y,6)


def ask(t,grab):
    f=Frame("같은 그림을 보며 질문하기", "발표  ·  우리 팀의 제안")
    which=cue("09",4,.5)
    changed=t>=cue("09",5,.68)
    stack(f,grab,16.05,522,526,1.21,t>=which)
    if not changed:
        f.text(1044,408,"파랑이 사라지면 빨강이 떨어진다.",48,WHITE,"l")
        f.text(1044,532,"빨강이 이어지면 저절로 터진다.",48,Y,"l")
    else:
        f.text(1420,233,"한 알만 바꾼다면?",49,Y)
        tokens(f,1420,509,True,0.)
        f.text(1420,788,"가정  ·  오른쪽 아래가 초록",42,G)
    return f


def choice(t,grab):
    clip=playback("10")
    if clip and t>=clip[0]:
        delay,a,b=clip
        if t<delay+b-a:
            f=Frame("","")
            overview(f,grab,a+(t-delay),queue=t>=delay+1)
            return f
        f=Frame("첫 장에 약속할 재미", "플레이어의 선택")
        stack(f,grab,16.05,543,515,1.24,True)
        f.text(1404,395,"다음 색을 보고",61,WHITE)
        f.text(1404,535,"한 수 앞을 고른다",60,Y)
        return f
    f=Frame("옆이나 위아래로 네 개가 닿으면", "우리 팀의 규칙  ·  가정")
    end=clip[0] if clip else REFERENCE_SECONDS["10"]
    start=min(cue("10",2,.18),end*.55)
    stage=clamp((t-start)/max(.5,min(1.8,end-start)))
    for x,diff,label in [(512,False,"빨강 네 개 연결"),(1408,True,"빨강 세 개만 연결")]:
        f.text(x,254,"처음 배치" if not diff else "한 알만 변경",48,M)
        tokens(f,x,518,diff,stage)
        if stage>=.77:
            f.text(x,789,label,48,G if diff else Y)
    return f


def closing(t,grab):
    f=Frame("기획서 첫 장에 남길 것", "오늘의 정리")
    stack(f,grab,16.05,513,511,1.26,True)
    f.text(1018,299,"무엇을 고르나요?",48,G,"l")
    f.text(1018,395,"다음 색을 보고 놓을 자리",54,WHITE,"l")
    if t>=cue("11",3,.45):
        f.text(1018,569,"왜 재미있나요?",48,G,"l")
        f.text(1018,668,"한 번의 선택으로 두 번의 폭발",52,Y,"l")
    return f


_RENDERERS=(opening,proposal,pitch,replay,strips,landing,audience,
            overview_page,ask,choice,closing)


def render(scene,progress,grab):
    duration=REFERENCE_SECONDS[scene]
    t=min(round(progress*duration*60)/60,duration-1/60)
    return _RENDERERS[int(scene)-1](t,grab).im
