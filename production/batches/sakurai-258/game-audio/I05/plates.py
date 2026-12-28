"""I05. One timeline for two physical cues, then a material listening test."""
import importlib.util
import math
from pathlib import Path
from early import CaptureFrame as Frame, G, M, WHITE, GRID, Y, R

spec=importlib.util.spec_from_file_location("au05_materials",Path(__file__).with_name("materials.py"))
bank=importlib.util.module_from_spec(spec)
spec.loader.exec_module(bank)
REFERENCE_SECONDS={f"{i:02}":sec for i,sec in enumerate(
    [19,15,21,17,17,19,15,22,20,19,24,23,10],1)}
CUE_FRAMES={}
FULL=(0,0,1920,1080)
RUNS={sid:(length,stamps,kinds) for sid,length,stamps,kinds in bank.TAKES}
SOLO_AUDIO_SCENES=tuple(RUNS)
PRESERVE_DYNAMICS=SOLO_AUDIO_SCENES
TITLES=["어느 주먹이 더 셌나요?","발목에 별이 뜨는 순간","이 발차기에는 어떤 소리가 어울릴까요?","눈에 보이는 힘보다 더 크게","같은 소리가 어색해지는 순간","닿는 순간과 힘의 크기","눈에 없는 정보를 귀로 채우기","회색 블록의 정체","부딪친 뒤에 남는 소리","색과 소리가 만날 때","부서지는 벽도 마찬가지예요","어느 칸에서 재료가 바뀌었나요?","소리가 맡은 일을 고르세요"]
CAPTIONS={1:('짧은 접촉','접촉  +  낮은 울림'),3:('가벼운 소리','무거운 소리'),
          6:('낮은 울림','낮은 울림  +  짧은 파열음'),11:('충격','충격  +  나무 쪼개짐')}
SOURCES={1:('marks',1680),3:('sf2',990),6:('marks',1680),11:('wall',0)}


def audio_windows(scene):
    start=0
    for sid,frames,*_ in bank.TAKES:
        if sid==scene:
            return (('materials',0,2*frames/round(60*REFERENCE_SECONDS[scene]),start/60,(start+2*frames)/60),)
        start+=2*frames
    return ()


def impact(f,n,t,k,grab):
    sid=f'{n:02}'
    length,stamps,_=RUNS[sid]
    key,offset=SOURCES[n]
    end=length*2+18
    if t<end:
        j=int(t>=length)
        idx=t%length if t<length*2 else length-1
        f.pic(408,172,1104,621,grab(key,(offset+idx)/60),FULL)
        f.text(960,845,('첫 번째','두 번째')[j]+'   ·   얌얌코딩이 만든 효과음',37,(G,Y)[j])
        return
    idx=min(length-1,((t-end)//2)%(length+14))
    frame=grab(key,(offset+idx)/60)
    for j,x in enumerate((84,988)):
        color=(G,Y)[j]
        f.pic(x,231,848,477,frame,FULL)
        f.text(x+424,185,CAPTIONS[n][j],37,color)
        # Qualitative layers, not measured volume or a second recorded take.
        layers={1:(1,3),3:(1,3),6:(2,3),11:(2,6)}[n][j]
        mark=x+385
        f.line(mark-204,771,mark+290,771,GRID,4)
        if layers & 1:
            f.line(mark,724,mark,801,color,10)
        if layers & 2:
            pts=[(mark+h,771-round(28*math.sin(h*.147)*math.exp(-h*.011))) for h in range(230)]
            f.d.line(pts,fill=color,width=5)
        if layers & 4:
            for dx,dy in ((4,30),(26,24),(63,21),(79,33),(107,18),(135,21),(204,13)):
                f.line(mark+dx,771-dy,mark+dx,771+dy,color,5)
        if stamps[0]<=idx<stamps[0]+9:
            f.dot(mark,771,WHITE,10)
    f.text(960,851,'느리게 보기  ·  아래 그림은 소리의 구성을 나타냅니다',31,M)


def block(f,x,y,kind):
    top,side,end,detail={
        'wood':((244,188,115),(193,117,63),(144,76,43),(111,60,34)),
        'stone':((175,200,211),(118,146,162),(80,106,123),(61,78,98)),
        'gray':((185,197,199),(135,150,159),(102,117,130),(89,104,115))
    }[kind]
    f.d.polygon([(x-132,y-46),(x+48,y-46),(x+132,y-119),(x-48,y-119)],fill=top)
    f.d.polygon([(x-132,y-46),(x+48,y-46),(x+48,y+104),(x-132,y+104)],fill=side)
    f.d.polygon([(x+48,y-46),(x+132,y-119),(x+132,y+31),(x+48,y+104)],fill=end)
    if kind=='wood':
        for i in range(6):
            f.d.line([(x-129+z,y-31+23*i+round(4*math.sin(.05*z+i))) for z in range(172)],fill=detail,width=3)
            f.line(x-118+i*27,y-52,x-51+i*27,y-110,side,3)
        for j in (8,17,24):
            f.d.ellipse((x+91-j,y-8-j*2,x+91+j,y-8+j*2),outline=detail,width=3)
    if kind=='stone':
        for a,b,w in [(-91,-22,13),(-64,45,19),(-99,77,11),(10,16,18),(21,78,7),(-38,-6,8)]:
            f.d.polygon([(x+a-w,y+b),(x+a-w+6,y+b-w),(x+a+w,y+b-6),(x+a+w//2,y+b+7)],fill=end)
        f.d.line([(x-66,y-46),(x-43,y-24),(x-49,y-7),(x-26,y+21)],fill=detail,width=4)


def drop_state(fr,stamp):
    return round(143*(1-(max(0,min(1,(fr-stamp+24)/24)))**2))


def blocks(f,n,t,k):
    duration,stamps,kinds=RUNS[f'{n:02}']
    end=duration*2+18
    listen=t<end
    j=int(t>=duration)
    if not listen:
        j=int(k>=1) if n==10 else int(k>=2)
        if n==12:j=0 if k==2 else 1
    material=kinds[j]
    reveal=n==10 or (not listen and ((n==8 and k>=2) or (n==12 and k>=1)))
    fr=t%duration if t<duration*2 else duration
    title=('첫 번째','두 번째')[j]
    f.text(960,222,title+'   ·   '+('다른 한 칸을 찾아보세요' if n==12 else '세 칸의 소리를 들어보세요')
           if listen else {8:'나무와 돌을 떠올리며 만든 소리' if reveal else '같은 모양에 다른 소리',
                            10:'돌을 놓은 자리' if not j else '나무를 놓은 자리',
                            12:'어느 한 칸이 바뀌었나요?' if not reveal else '첫 줄  ·  모두 나무' if not j else '둘째 줄  ·  가운데만 돌'}[n],39,(G,Y)[j])
    for i,stamp in enumerate(stamps):
        x=493+i*467
        kind=('wood','stone','wood')[i] if material=='mixed' else material
        y=590
        f.d.polygon([(x-166,y+117),(x+59,y+117),(x+169,y+35),(x-56,y+35)],fill=GRID)
        dy=drop_state(fr,stamp)
        block(f,x,y-dy,kind if reveal else 'gray')
        if stamp<=fr<stamp+12:
            f.line(x-152,y+125,x+84,y+125,Y,7)
        label={'wood':'나무','stone':'돌'}[kind] if reveal else ('왼쪽','가운데','오른쪽')[i]
        f.text(x,798,label,38,Y if reveal and kind=='stone' else WHITE)


def diagram(f,n,k):
    for j,x in enumerate((544,1376)):
        show=n!=7 or k<3
        block(f,x,457,('wood','stone')[j] if show else 'gray')
        f.text(x,655,('나무','돌')[j] if show else '색을 가리면?',40,(G,Y)[j])
        if n==9:
            f.line(x-246,779,x+246,779,GRID,4)
            if j==0:
                pts=[(x-222+a,779-round(30*math.exp(-a*.012)*math.sin(a*.13))) for a in range(382)]
                f.d.line(pts,fill=G,width=6)
            else:
                for d,r in [(0,33),(80,17),(143,12),(245,9),(296,5)]:
                    f.dot(x-222+d,779,Y,r)
            f.text(x,842,('짧은 울림','충격 뒤의 알갱이')[j],31)
    if n==7:f.text(960,817,'블록을 놓을 때 들리는 소리를 상상해 보세요',37)


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    t=round(progress*span)
    count=[4,4,4,4,4,4,4,4,5,3,5,5,2][n-1]
    lead=2*RUNS[scene][0]+18 if scene in RUNS else 0
    starts=CUE_FRAMES.get(scene) or [lead+round(j*(span-lead)/count) for j in range(count)]
    k=sum(t>=m for m in starts[1:])
    tag='얌얌코딩  ·  재질 실험'
    if n in (1,6):tag='유니티  ·  태엽 권투'
    if n in (2,3,4):tag='슈퍼 스트리트 파이터 2 터보  ·  FightSpy'
    if n==5:tag='얌얌코딩  ·  언리얼 거리'
    if n==11:tag='유니티  ·  목재 공방'
    f=Frame(TITLES[n-1],tag)
    if n in SOURCES:
        impact(f,n,t,k,grab)
    elif n in (8,10,12):
        blocks(f,n,t,k)
    elif n in (7,9):
        diagram(f,n,k)
    elif n in (2,4):
        fr=min(101,(t//3)%110)
        f.pic(408,172,1104,621,grab('sf2',(990+fr)/60),FULL)
        if 39<=fr<51:
            for radius,color in ((52,(20,24,35)),(43,(20,24,35)),(48,Y)):
                f.dot(733,700,color,radius,ring=True)
        f.text(960,846,'발목 옆 작은 빛  ·  3분의 1 속도',36)
    elif n==5:
        f.pic(408,172,1104,621,grab('street',min(719,t)/60),FULL)
        f.text(960,846,'어깨를 가볍게 건드렸다고 상상해 보세요',36)
    else:
        f.pic(85,237,846,476,grab('marks',28+(t%120)/60),FULL)
        block(f,1242,489,'wood')
        block(f,1595,489,'stone')
        f.text(508,807,'얼마나 세게 닿았을까?',38,G)
        f.text(1419,807,'무엇으로 만들었을까?',38,Y)
    return f.im
