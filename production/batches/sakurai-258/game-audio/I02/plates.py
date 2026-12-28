"""AU02. Give playback a clean lead and expose relative mix priorities after it."""
from early import CaptureFrame as Frame, G, M, WHITE, GRID, Y, R
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location('au02_foley',Path(__file__).with_name('foley.py'))
bank = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bank)
REFERENCE_SECONDS = {f'{n:02}':(10 if n==17 else 19) for n in range(1,18)}
CUE_FRAMES = {}
SOLO_AUDIO_SCENES = dict(bank.CUTS)
PRESERVE_DYNAMICS = ('13','14')
STEP_DB = {'13':(-23.2,)*9, '14':(-22.,-29.3,-29.7,-27.4,-28.8,-29.9,-23.8,-26.6,-28.9)}
TITLES = ["방금 맞았나요?","주먹이 닿는 순간","발소리와 칼바람","승부를 바꾸는 소리","누구에게 중요한 결과인가","휘두른 소리와 맞은 소리","딱 맞춰 막았을 때","기술을 쓴 순간과 그 결과","목소리와 폭발이 겹치면","성공했을 때만 나는 소리","검을 휘둘렀다는 대답","뛰는 소리와 착지하는 소리","발소리가 기계처럼 들리는 이유","발을 디딘 자리는 그대로","신발 밑의 바닥이 바뀐다면","눈을 감고 결과를 맞혀 보세요","다음 행동을 결정하는 소리"]
FULL = (0,0,1920,1080)
TAGS = ['유니티  ·  태엽 권투','유니티  ·  태엽 권투','언리얼 보행  +  유니티 기사',
        '슈퍼 스매시브라더스 얼티밋  ·  LongplayArchive','슈퍼 스매시브라더스 얼티밋  ·  LongplayArchive',
        '유니티  ·  태엽 권투','유니티  ·  태엽 권투','대전 효과음 설계 예시','대전 효과음 설계 예시','대전 효과음 설계 예시',
        '유니티  ·  기사 시연','유니티  ·  기사 시연','발소리 실험','발소리 실험','발소리 실험','청취 실험','유니티  ·  태엽 권투']


def audio_windows(scene):
    head = 0
    for sid,duration in bank.CUTS:
        if sid==scene:
            return (('foley',0.,duration/round(60*REFERENCE_SECONDS[scene]),head/60,(head+duration)/60),)
        head += duration
    return ()


def contact(f,n,fr,k,listen,grab):
    def shot(i,time):
        return grab('marks',4*i+time/60)
    if n==17:
        for j,(idx,text) in enumerate([(0,'맞았다'),(23,'막았다')]):
            x = 84+904*j
            f.pic(x,230,848,477,shot(idx,min(149,fr%181)),FULL)
            f.text(x+424,778,text,42,(Y,G)[j])
        return
    if n==6:
        i,local = (24,fr) if fr<102 else (0,fr-102)
        f.pic(416,175,1088,612,shot(i,local),FULL)
        f.text(960,842,'첫 번째' if fr<102 else '두 번째' if listen else '두 번째  ·  타격음이 이어진다',38)
        return
    idx = 23 if n==7 else 0
    im = shot(idx,fr)
    if n==1 and listen:
        f.text(960,382,"소리부터 들어보세요",53,G)
        f.text(960,558,"주먹이 로봇에 닿았을까요?",43)
        f.line(520,745,1400,745,GRID,6)
        f.dot(round(520+fr*880/150),745,WHITE,14)
        return
    if listen:
        f.pic(408,178,1104,621,im,FULL)
        f.text(960,847,'소리를 먼저 들어보세요  ·  직접 만든 효과음',33,M)
        return
    f.pic(82,244,1008,567,im,FULL)
    f.text(586,194,'장갑이 닿는 순간' if 57<=fr<73 else '같은 장면 다시 보기',33)
    f.text(1470,250,'믹스에서 앞에 둔 소리',37)
    for j,label in enumerate(('태엽 장치','방패' if idx else '타격')):
        strong = (j==0)==(n==1)
        y = 365+164*j
        f.text(1163,y,label,36,WHITE,'l')
        f.line(1165,y+68,1770,y+68,GRID,24)
        active = j==0 or 57<=fr<=85
        f.line(1165,y+68,1165+(554 if strong else 116),y+68,(G if strong else Y) if active else M,24)
    f.text(1468,742,'상대적 강조  ·  설명용 표시',32,M)


def knight(f,n,fr,k,listen,grab):
    if n==3:
        for j,(name,im,crop) in enumerate([
          ('발을 디딜 때',grab('stop',min(fr,89)/60),(0,474,960,1074)),
          ('검을 휘두를 때',grab('knight',12+(51+max(0,fr-90))/60),(274,146,1646,1004))]):
            x=84+j*904
            f.pic(x,254,848,530,im,crop)
            active = (fr>=90)==bool(j)
            f.text(x+424,200,name,38,G if active else WHITE)
            if active:f.line(x,790,x+848,790,G,9)
        f.text(960,852,'발소리와 칼바람  ·  자체 제작 효과음',35)
        return
    if n==11:
        tag = '검이 허공을 가르는 소리'
        im = grab('knight',12+fr/60)
    else:
        tag = '도약' if fr<135 else '착지'
        im = grab('knight',min(239,max(0,round((fr-23)*1.75)))/60)
    f.pic(416,172,1088,612,im,FULL)
    f.text(960,839,tag+'  ·  직접 붙인 효과음' if n==11 else tag+'  ·  시연 녹화 속도 1.75배',35)


def decisions(f,n,k,fr,grab):
    if n==4:
        for j,t in enumerate((51.90,52.90)):
            x = 82+j*906
            f.pic(x,260,848,477,grab('spirit',t),FULL)
            f.text(x+424,203,('첫 타격','다음 타격')[j],37,(Y,G)[j])
        f.text(960,830,'두 순간을 먼저 보고 결과를 생각해 보세요',35)
        return
    if n==5:
        f.pic(76,253,1040,585,grab('spirit',51.6+min(102,fr//2%151)/60),FULL)
        f.text(596,198,'두 차례 타격  ·  무음 감속',35,M)
        f.text(1488,251,'다음 행동이 달라지면?',40,Y)
        f.text(1488,412,'탈락',50,G if k>=2 else WHITE)
        f.line(1488,489,1488,549,GRID,5)
        f.text(1488,639,'남은 기회가 줄어든다',36)
        f.text(1488,770,'탈락했을 경우의 예시',29,M)
        return
    rows = ['탈락','타격  ·  저스트 실드','폭발','필살기 시작  ·  기합','회피  ·  일반 방어  ·  매달리기']
    focus = (3 if k<2 or k==4 else 1) if n==8 else (3 if k<3 else 2) if n==9 else 4
    f.text(94,205,'먼저 알아야 할 결과부터',38,M,'l')
    for j,text in enumerate(rows):
        y=325+j*114
        if j==2 and n==8 or j==4 and n<10:
            continue
        selected = j==focus
        color=Y if selected else M
        f.line(113,y,152,y,color,12 if selected else 4)
        f.text(199,y,text,42 if selected else 37,color,'l')
    choices={1:('타격','상대에게 닿았나?'),2:('폭발','얼마나 큰 폭발인가?'),
             3:('기술의 시작','무엇을 썼나?'),4:('조건을 만족한 순간','성공했나?')}
    if n==9 and focus==3:choices[3]=('기합과 필살기','둘 다 들리는가?')
    if n==10:choices[4]=('방어에 성공한 예','방패가 울렸는가?')
    x,y=choices[focus]
    f.text(1416,225,x,43,G)
    if n==8 or n==10:
        stamp = (92 if n==10 else 0) + min(149,fr%178)/60
        f.pic(1104,285,624,351,grab('marks',stamp),FULL)
    else:
        f.pic(1104,285,624,351,grab('spirit',52.90),FULL)
    f.text(1416,700,y,37)
    f.text(1416,801,'대난투의 예시  ·  상황에 따라 조절',29,M)


def steps(f,n,fr,listen):
    if n==16:
        f.text(960,315,'두 동작의 결과를 들어보세요.' if listen else '타격 뒤에 방어 소리가 들립니다.',42)
        for j,x in enumerate((593,1327)):
            f.text(x,475,'첫 번째' if not j else '두 번째',37,M)
            f.text(x,625,'?' if listen else ('막힘' if j else '명중'),62,(Y,G)[j])
        f.line(460,790,1460,790,GRID)
        f.dot(round(460+fr*1000/180),790,WHITE)
        return
    times=(15,45,75,105,135,165,195,225) if n==15 else bank.LOOPS
    if n==15:
        f.text(532,273,'앞쪽' if listen else '나무',44,Y)
        f.text(1388,273,'뒤쪽' if listen else '풀밭',44,G)
        f.line(960,322,960,710,GRID,4)
    else:
        f.text(960,247,'같은 소리를 아홉 번' if n==13 else '같은 간격에 울림과 크기를 조금씩 바꾸기',44)
    for j,beat in enumerate(times):
        x=205+round(j*1510/(len(times)-1))
        y=507+(-82 if j%2 else 82)
        on = fr>=beat
        c=(G if n!=15 or j>=4 else Y) if on else GRID
        left=x-35
        # Heel and sole with a gap that is still legible on mobile.
        f.d.rounded_rectangle((left-31,y-26,left-7,y+26),radius=7,fill=c)
        f.d.rounded_rectangle((left+4,y-31,left+75,y+31),radius=25,fill=c)
        if n!=15 and on:
            # Relative RMS of the first 17 frames from each local footstep.
            db = STEP_DB[str(n)][j]
            f.line(x,352,x,352-round(71*10**((db+22)/20)),Y,15)
        if on and fr<beat+12:
            f.dot(x,y,WHITE,75,True)
    f.text(960,799,'바닥이 바뀌는 지점' if n==15 else '노란 막대는 발소리의 세기  ·  한 걸음에 0.35초',36,M)


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    frame=round(progress*span)
    cut=SOLO_AUDIO_SCENES.get(scene,0)
    lead=cut+18 if cut else 0
    count=2 if n==17 else 4 if n==16 else 5
    starts=CUE_FRAMES.get(scene) or [lead+round(j*(span-lead)/count) for j in range(count)]
    k=sum(frame>=x for x in starts[1:])
    listen=frame<lead
    local=min(cut-1,frame if listen else (frame-lead)%(cut+20)) if cut else frame
    f=Frame(TITLES[n-1],TAGS[n-1])
    if n in (1,2,6,7,17):
        contact(f,n,local,k,listen,grab)
    elif n in (3,11,12):
        knight(f,n,local,k,listen,grab)
    elif n in (4,5,8,9,10):
        decisions(f,n,k,local,grab)
    else:
        steps(f,n,local,listen)
    return f.im
