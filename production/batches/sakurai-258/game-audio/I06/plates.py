"""I06. Dialogue editing, timing, and directing voices to picture."""
import importlib.util
from pathlib import Path
from early import CaptureFrame as Frame, G, M, WHITE, GRID, Y, R

spec=importlib.util.spec_from_file_location("au06_dialogue",Path(__file__).with_name("dialogue.py"))
booth=importlib.util.module_from_spec(spec)
spec.loader.exec_module(booth)
REFERENCE_SECONDS={f"{i:02}":sec for i,sec in enumerate(
    [19,20,19,16,18,21,19,20,19,17,19,17,21,21,20,23,18,21,18,10],1)}
CUE_FRAMES={}
FULL=(0,0,1920,1080)
SOLO_AUDIO_SCENES=tuple(booth.CUTS)
PRESERVE_DYNAMICS=SOLO_AUDIO_SCENES
TITLES=["두 마디에 담긴 작업","일 년과 한 시간","한 번 녹음하고 수없이 만나는 목소리","팬이 기억하는 목소리","대사가 없는 점프도 대본에 넣습니다","한 줄에 무엇을 적을까요?","같은 기사가 내야 하는 여러 소리","두 번째 말이 묻히는 이유","대답하는 시각은 그대로","한꺼번에 여섯 명이 싸운다면","사람과 장소를 맞추는 일","오랜만에 맡는 역할","유리 너머로 한 번 더","언어를 바꾸면 무엇이 달라질까요?","녹음 뒤에도 손이 가는 한마디","귀로 찾은 신호를 손으로 확인하기","혼자 말할 때와 함께 말할 때","질문 뒤에 얼마를 기다릴까요?","한 번 들을 때와 백 번 들을 때","다음에 녹음할 한 줄"]
WORDS={'ask':'지금 들어가도 되나?', 'long':'지금 들어가도 되나?  한 대 더 날아오면 어떡하지?',
       'now':'지금!', 'and':'그리고 지금!'}
COLORS=(G,Y)


def audio_windows(scene):
    start=0
    for sid,(frames,_) in booth.CUTS.items():
        if sid==scene:
            return (('booth',0,frames/round(60*REFERENCE_SECONDS[scene]),start/60,(start+frames)/60),)
        start+=frames
    return ()


def interval(frame,key):
    _,a,b=booth.POINTS[key]
    return (frame,frame+round(60*(b-a)))


def dialogue(f,sid,t,k):
    frames,cuts=booth.CUTS[sid]
    listen=t<frames
    start,end=0,frames
    if sid=='18':
        second=t>=144
        start,end=(144,312) if second else (0,144)
        cuts=cuts[2:] if second else cuts[:2]
    name=('편집 전','편집 후') if sid=='15' else ('질문','대답')
    scale=1300/(end-start)
    def x(frame):return 412+round((frame-start)*scale)
    for j,(begin,key) in enumerate(cuts):
        a,b=interval(begin,key)
        y=333+248*j
        c=COLORS[j]
        f.text(125,y,name[j],39,c,'l')
        f.line(410,y,1716,y,GRID,70)
        f.line(x(a),y,x(b),y,c,70)
        active=a<=t<b
        f.text(414,y-94,WORDS[key] if not listen or t>=a else '…',41,WHITE if active or not listen else M,'l')
    if listen:
        f.line(x(t),276,x(t),664,WHITE,5)
    else:
        a,b=interval(*cuts[0])
        if sid=='08':
            f.d.rectangle((x(cuts[1][0])-5,284,x(min(b,interval(*cuts[1])[1]))+5,630),outline=R,width=7)
        if sid in ('01','09','18'):
            f.line(x(b),691,x(cuts[1][0]),691,Y,9)
    note={'01':'이전에 녹음한 채널 음성 두 조각','08':'추가한 말 위로 대답이 겹칩니다',
          '09':'대답이 들어오는 순간은 그대로','15':'앞말을 덜어 내고 첫소리와 끝소리 확인',
          '18':'두 번째 대답까지의 간격을 늘렸습니다'}
    f.text(960,813,'얌얌코딩  ·  대사 편집 실험' if listen else note[sid],36)


def movement(f,n,t,k,grab):
    if n==16:
        # Two identical 216-frame runs. Hold the initial pose so the early cue can finish.
        stamp=t%216 if t<432 else 215 if t<450 else (t-450)%216
        index=720+max(0,stamp-50)
        f.pic(411,165,1098,618,grab('knight',index/60),FULL)
        if t<450:
            j=int(t>=216)
            f.text(960,838,('첫 번째','두 번째')[j]+'   ·   검이 움직일 때와 비교하세요',35,COLORS[j])
            if any(a<=t<b for a,b in [interval(*cut) for cut in booth.CUTS['16'][1]]):
                f.text(1271,358,'지금!',57,Y)
        else:
            f.text(960,838,'회피 신호를 먼저 주면 손을 움직일 시간이 생깁니다.',35)
        return
    start=12 if n==7 and k else 0
    f.pic(95,237,960,540,grab('knight',start+(t%240)/60),FULL)
    fields=['동작  ·  점프','대사  ·  흡!','시점  ·  지면을 떠날 때'] if n==5 else ['점프  ·  짧은 숨','공격  ·  기합','피격  ·  신음','고유 대사  ·  별도 녹음']
    for i,label in enumerate(fields):
        lit=i==(0 if k<2 else 1 if k==2 else 2) if n==5 else i<=min(3,k+1)
        f.text(1147,290+124*i,label,37,G if lit else M,'l')
    f.text(960,844,'동작을 보며 적은 녹음 항목 예시',32,M)


def example(f,n,t,k,grab):
    if n==17:
        sec=(38+(t%360)/60) if k<2 else (52+(t%300)/60)
        src=grab('pit',sec)
        f.pic(203,169,570,684,src,(0,0,1080,1296))
        f.d.rectangle((202,509,774,853),outline=G,width=6)
        f.text(1302,241,'아래쪽 대화 화면',38,G)
        f.pic(923,304,758,455,src,(0,648,1080,1296))
        f.text(1302,825,'함께 녹음하기  ·  따로 녹음하기',32)
        return
    if n in (3,12):
        src=grab('tie',2.35+min(119,(t//3)%402)/60)
        label='주먹을 들 때의 표정  ·  3분의 1 속도'
    elif n==10:
        sec=192+min(719,t)/60 if k<2 else 216+(t%360)/60
        src=grab('stock',sec)
        label='여섯 명이 동시에 말한다고 상상해 보세요'
    else:
        src=grab('smash',45+min(539,t//2)/60 if n==2 else 60+min(419,t//2)/60)
        label='개발과 녹음에 쓴 시간  ·  대난투의 한 사례' if n==2 else '한 판 안에서 같은 소리를 얼마나 자주 듣게 될까요?'
    f.pic(408,172,1104,621,src,FULL)
    f.text(960,841,label,36)


def session(f,n,k):
    if n==6:
        f.text(481,218,'일본 제작 사례  ·  세로로',39)
        for i,col in enumerate(('동작','점프','기합','흡！')):
            for j,glyph in enumerate(col):
                f.text(740-i*144,379+j*75,glyph,48,G if i in (0,2) else WHITE)
        f.arrow(742,640,277,640,Y,6)
        f.text(481,781,'오른쪽 줄부터',37,Y)
        f.text(1390,218,'우리 녹음표  ·  동작을 함께',39)
        for j,(a,b) in enumerate([('상황','발을 힘껏 구른다'),('길이','짧게'),('기합','흡!')]):
            f.text(1090,374+143*j,a,39,G,'l')
            f.text(1290,374+143*j,b,39,WHITE,'l')
        return
    if n==13:
        for j,(title,note) in enumerate([('연출자','토크백 버튼'),('성우','녹음 부스')]):
            x=446+j*1028
            f.d.rectangle((x-311,266,x+311,663),outline=GRID,width=7)
            f.text(x,355,title,49,COLORS[j])
            f.dot(x,471,COLORS[j],38,ring=(j==1 or k==0))
            f.text(x,593,note,39)
        if k>=1:f.arrow(773,470,1140,470,G,9)
        f.text(960,803,['유리 너머에서 듣기','버튼을 누르면 부스로 목소리가 갑니다','“조금 더 세게요.”',
                       '“발이 떨어지는 순간, 짧게 힘을 주세요.”','길이와 힘을 줄 지점을 함께 전달'][k],39)
        return
    cards={4:[('이전 작품','팬이 기억하는 목소리'),('최근 작품','배역의 변경 여부'),('이번 작품','성우와 일정 확인')],
           11:[('출연자','소속사와 날짜 조율'),('녹음실','내부 시설 또는 대관'),('함께 녹음','공통 시간 확보')],
           14:[('일본어 녹음','동작과 목소리 확인'),('북미와 유럽','언어에 맞춰 대사 조정'),('게임에 넣기','움직임과 길이 대조')],
           20:[('대본','어떤 순간에 말할까?'),('녹음','다른 말과 겹칠까?'),('플레이','여러 번 들어도 좋을까?')]}[n]
    for i,(a,b) in enumerate(cards):
        x=393+i*567
        c=G if i<=k or n==20 else M
        f.dot(x,480,c,27,ring=i>k and n!=20)
        if i<2:f.arrow(x+52,480,x+515,480,GRID,6)
        f.text(x,351,a,45,c)
        f.text(x,620,b,36)


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    t=round(progress*span)
    count=[4,4,4,4,4,5,4,4,4,4,4,4,5,4,4,4,4,4,4,2][n-1]
    lead=booth.CUTS[scene][0]+18 if scene in SOLO_AUDIO_SCENES else 0
    starts=CUE_FRAMES.get(scene) or [lead+round(j*(span-lead)/count) for j in range(count)]
    k=sum(t>=m for m in starts[1:])
    tag='얌얌코딩  ·  녹음 대본과 연출'
    if n in (2,19):tag='대난투 얼티밋  ·  LongplayArchive'
    if n in (3,12):tag='대난투 얼티밋  ·  Nintendo'
    if n==10:tag='대난투 Wii U  ·  LongplayArchive'
    if n==17:tag='Kid Icarus: Uprising  ·  LongplayArchive'
    if n in (5,7,16):tag='얌얌코딩  ·  유니티 기사'
    f=Frame(TITLES[n-1],tag)
    if n in (5,7,16):
        movement(f,n,t,k,grab)
    elif lead:
        dialogue(f,scene,t,k)
    elif n in (2,3,10,12,17,19):
        example(f,n,t,k,grab)
    else:
        session(f,n,k)
    return f.im
