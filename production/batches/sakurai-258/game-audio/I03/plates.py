"""AU03. Five two-part auditions, one 60 Hz timeline."""
from early import CaptureFrame as Frame, G, M, WHITE, GRID, Y, R

REFERENCE_SECONDS={f"{i:02}":sec for i,sec in enumerate(
    [20,17,17,20,16,20,17,17,19,17,17,21,10],1)}
CUE_FRAMES={}
FULL=(0,0,1920,1080)
SOLO_AUDIO_SCENES=('01','04','06','09','12')
PRESERVE_DYNAMICS=SOLO_AUDIO_SCENES
TITLES=["두 번 터졌는데 한 번만 묵직하다","다른 사람의 방으로","폭발에서 사라진 부분","시작을 알려 주는 한 겹","전체를 키우면 생기는 문제","처음 소리와 수정한 소리","익숙한 기준을 남겨 두기","아예 소리를 끈다면","끝까지 남아야 하는 신호","실제로 확인하는 순서","오락실에서 기억하는 소리","기계를 거쳐 들렸던 울림","어디서든 알아챌 한순간"]
CAPTIONS={1:('처음 소리','저음 줄임'),4:('저음 줄임','저음 줄임  +  짧은 파열음'),
          6:('낮은 울림','낮은 울림  +  짧은 파열음'),9:('수정한 소리','수정 후 저음 줄임')}


def audio_windows(scene):
    if scene in SOLO_AUDIO_SCENES:
        i=SOLO_AUDIO_SCENES.index(scene)
        return (('speaker',0,300/round(60*REFERENCE_SECONDS[scene]),5*i,5*i+5),)
    return ()


def burst(f,n,t,k,grab):
    if n in (8,13):
        if n==8 and k>=3:
            for j,(stamp,label) in enumerate(((36,'닿기 직전'),(38,'첫 섬광'),(57,'불꽃'))):
                x=92+592*j
                f.pic(x,282,552,311,grab('blast',stamp/60),FULL)
                f.text(x+276,687,label,42,(WHITE,Y,G)[j])
            f.text(960,830,'소리를 끄고 볼 때도 접촉을 찾을 수 있나요?',36)
        else:
            f.pic(408,172,1104,621,grab('blast',min(149,t%177)/60),FULL)
            f.text(960,840,'표적이 있던 위치를 보세요' if n==8 else '어디서든 알아채야 할 순간을 정해 두세요',37)
    elif t<318:
        j=int(t>=150)
        stamp=min(t%150,149) if t<300 else 149
        f.pic(408,172,1104,621,grab('blast',stamp/60),FULL)
        f.text(960,842,('첫 번째','두 번째')[j]+'   ·   같은 장면, 다른 소리',37,(G,Y)[j])
    else:
        stamp=min(149,(t-318)%183)
        for j,x in enumerate((84,988)):
            f.pic(x,254,848,477,grab('blast',stamp/60),FULL)
            f.text(x+424,203,CAPTIONS[n][j],37,(G,Y)[j])
        f.text(960,826,'같은 충돌 순간  ·  저음만 조절한 청취 실험' if n==1 else
               '특정 기기 대신 낮은 소리를 줄여 본 예시' if n in (4,9) else '낮은 소리는 유지하고 앞에 탁 소리를 더했습니다',36)


def spectrum(f,n,k):
    # Qualitative band diagram rather than a frequency response of any device.
    f.text(960,223,'저음을 줄인 실험  ·  개념도' if n==3 else '헤드폰으로 다시 확인하기  ·  개념도',43)
    for j,title in enumerate(('처음 소리','저음 줄임' if n==3 else '전체를 키운다면')):
        x=94+901*j
        f.text(x+404,349,title,40,(G,Y)[j])
        f.line(x,710,x+801,710,GRID,4)
        for i,h in enumerate((176,228,239,195,149,122,103,71,49,42,37,29)):
            low=i<4
            level=1 if j==0 else (.15 if low else 1) if n==3 else 1.32
            u=x+27+i*66
            f.line(u,708,u,708-round(h*level),Y if low else G,40)
        f.text(x+122,755,'저음',31,Y)
        f.text(x+597,755,'더 높은 소리',31,M)
    f.text(960,846,'같은 변화라도 듣는 환경에 따라 다르게 들립니다.',36)


def desk(f,n,t,k,grab):
    sec=(28 if n==7 and k<2 else 37)+min(6.9,t/60%7)
    f.pic(78,244,1024,576,grab('lofi',sec),FULL)
    names={2:['헤드폰','컴퓨터 스피커','TV 스피커'],
           7:['기준 장면 저장','새 기기로 듣기','같은 장면 대조'],
           10:['장면 고정','재생 기기 변경','차이 기록','수정 전후 대조']}[n]
    index={2:[0,0,1,2,2],7:[0,0,1,1,2],10:[0,1,2,3]}[n][k]
    for i,item in enumerate(names):
        y=294+i*137
        f.dot(1213,y,G if i==index else M,15,ring=i!=index)
        f.text(1271,y,item,40,G if i==index else WHITE,'l')


def cabinet(f,t,k):
    later=t>=150
    for j,x in enumerate((503,1417)):
        color=Y if j else G
        speaker=x-246
        if j:
            f.d.rectangle((speaker-106,345,speaker+178,661),outline=Y,width=11)
            for z in (1,-1):
                a=496+z*130
                f.line(speaker,492,speaker+122,a,M,4)
                f.line(speaker+122,a,speaker+399,503+z*86,M,4)
        f.d.polygon([(speaker-86,470),(speaker-86,530),(speaker-42,530),(speaker+25,607),
                     (speaker+25,393),(speaker-42,470)],fill=color)
        for i in range(3):
            r=45+50*i
            f.d.arc((speaker+52-r,500-r,speaker+52+r,500+r),-52,52,fill=color,width=7)
        f.dot(x+304,500,color,22)
        f.text(x,230,('짧은 타격음','통의 울림을 더한 예시')[j],39,color)
        if t<300 and j==int(later):
            f.line(x-330,704,x+330,704,color,8)
    f.text(960,819,'얌얌코딩 자체 효과음  ·  짧은 반사음을 더한 실험',32,M)


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    t=round(progress*span)
    count=[5,5,5,5,5,4,5,5,4,4,4,5,2][n-1]
    lead=318 if scene in SOLO_AUDIO_SCENES else 0
    starts=CUE_FRAMES.get(scene) or [lead+round(j*(span-lead)/count) for j in range(count)]
    k=sum(t>=m for m in starts[1:])
    tag='얌얌코딩  ·  유니티 비행정'
    if n in (2,7,10):tag='얌얌코딩  ·  유니티 로파이 방'
    if n in (3,5,12):tag='얌얌코딩  ·  원리 도식'
    if n==11:tag='슈퍼 스트리트 파이터 2 터보  ·  FightSpy'
    f=Frame(TITLES[n-1],tag)
    if n in (2,7,10):
        desk(f,n,t,k,grab)
    elif n in (3,5):
        spectrum(f,n,k)
    elif n==11:
        stamp=6.58+min(1.59,(t%365)/180)
        f.pic(408,172,1104,621,grab('sf2',stamp),FULL)
        f.text(960,846,'디제이의 발차기  ·  무음으로 느리게 보기',37)
    elif n==12:
        cabinet(f,t,k)
    else:
        burst(f,n,t,k,grab)
    return f.im
