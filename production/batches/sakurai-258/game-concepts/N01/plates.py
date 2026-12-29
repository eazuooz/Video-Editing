from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=21 else 10 for i in range(1,22)}
TITLES=["방금 지나친 적을 보세요","처음 하는 사람에게 필요한 한 수","적이 하나 더 온다면","보스가 남긴 무기","손에 넣는 순간이 달라진다","잡으려면 어디까지 맞혀야 할까","오늘은 별 한 발","날아오는 폭탄까지","실수의 크기는 비슷한데","발판이 끊긴 자리","공중에서 다시 결정할 수 있다","위로 가면 그냥 지나치는데","너무 쉬워도 괜찮을까","같은 세 구간을 얼마나 오래 할까","누구의 시간이 늘어날까","짧게 끝나도 다시 하는 이유","같은 계단에서 다른 한 수","시작하는 박자까지","한 판의 끝에서 기다리는 것","다음에 무엇을 해 볼까","처음에는 통과, 다음에는 도전"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


# The Game Boy picture in this recording is exactly 160:144 inside the 4K frame.
SCREEN=(720,0,3120,2160)
SHOTS={int(key):row for key,row in {"1":[[22.63,23.1,23.5,23.81,24.31],["오른쪽에 둘","첫 적을 머금고","별을 뱉어","다음 적에게 명중"],[23.12,23.52,23.82,24.13]],"2":[[31.5,32.6,33.3,33.6,33.66],["공중으로","아래쪽은 그대로","첫 게임보이판","끝까지 가는 길"]],"3":[[2.1,5,7.5,10,11.8],["1992년  ·  게임보이","기획 당시 19세","처음 던진 질문","적을 쓸 수 있다면?"]],"5":[[28.6,29.1,29.36,29.63,30.17],["위에서 오는 적","점프한 채로","다음 공격 준비","아래쪽 상대에게"],[28.6,29.19,29.57,30]],"7":[[22.64,23.4,23.96,24.12,24.31],["눈앞의 적","입에 머금고","별 발사","두 번째 적에게"],[23.1,23.49,23.82,24.07]],"8":[[69.35,70,70.88,71.5,72.69],["먼 곳에서 날아오는 폭탄","피하기만 한다면?","왼쪽에서 받기","반대 방향으로"],[69.55,70.6,71.5,72.62]],"10":[[43.9,44.27,44.32,44.65,45.16],["발판이 끝나는 곳","닿을 수 있을까?","일단 도약","첫 점프의 부담"]],"11":[[44.35,44.8,45.35,45.88,46.54],["높이 바꾸기","공중에서 한 번 더","떨어질 위험은 남는다","반대편에 도착"],[44.3,44.76,45.33,46.55]],"12":[[31.5,32.65,32.88,33.3,33.64],["위로 돌아가기","작은 화면","발밑을 보세요","다음 길을 볼 여유"]],"13":[[43.67,44.34,44.54,45.19,46.51],["개발 중 고민","누구에게 쉬울까?","여러 번 본 사람","지금 처음 보는 사람"]],"17":[[27.84,28.38,28.74,29.42,30.19],["내려가는 길","위와 아래에 하나씩","위쪽을 받아서","착지하고 쏘기"],[28.57,29.22,29.59,30]],"18":[[13.6,15.45,18.3,19.72,20.29],["그린 그린","도입 연주","장면 전환","화면 아래 체력 표시"]],"20":[[22.65,23.31,23.53,24.11,24.34],["처음의 두 상대","첫 번째 적을 받아서","별 한 발로","두 번째 적에게"],[23.06,23.53,23.82,24.09]],"21":[[28.4,29.55,30.14],["만회할 기회","같은 장소의 새 도전"]]}.items()}

def replay(f,n,k,u,t,grab):
    pts,words,*keyframes=SHOTS[n]
    a,b=pts[k:k+2]
    pos=a+(b-a)*min(1,u)
    if n==21 and k==0:
        pos=44.32+2.17*u
    pass_frames=round((pts[-1]-pts[0])*60)
    real=bool(keyframes and t<3*pass_frames)
    if real:
        pos=pts[0]+(t%pass_frames)/60
    elif keyframes:
        # Restart the close reading at take-off, even if the voice is already on cue three.
        span=round(REFERENCE_SECONDS[f'{n:02}']*60)
        r=max(0,min(1,(t-3*pass_frames)/max(1,span-3*pass_frames-1)))
        pos=pts[0]+(pts[-1]-pts[0])*r
    f.pic(126,180,760,684,grab('pillar',pos),SCREEN)
    f.text(1364,222,'게임보이판  ·  컬러 표시',31,M)
    if keyframes:
        snaps=keyframes[0]
        # Show four legible stages on the same line of sight as the full replay.
        labels={
            1:('두 상대','머금기','발사','명중'),
            5:('계단','공중에서','착지','반격'),
            7:('흡입','준비','발사','다음 적'),
            8:('폭탄','접근','받기','반격'),
            11:('끝','비행','공중','착지'),
            17:('각도','받기','착지','반격'),
            20:('두 상대','첫 적','별 한 발','명중')
        }[n]
        point=min(range(len(snaps)),key=lambda j:abs(snaps[j]-pos))
        f.text(1364,324,words[point] if not real else '전체 흐름을 보세요',46,Y)
        for i,sample in enumerate(snaps):
            x=1040+i*218
            f.pic(x-100,456,200,180,grab('pillar',sample),SCREEN)
            if i==point:
                f.d.rectangle((x-104,452,x+103,639),outline=Y,width=5)
            f.text(x,686,labels[i],31,Y if i==point else M)
            if i>0:f.line(x-213,731,x-4,731,G if i<=point else GRID,4)
            f.dot(x,731,Y if i==point else G if i<point else GRID,10)
        stage=f'기본 속도  {1+t//pass_frames} / 3' if real else '느리게 다시 보기'
        f.text(1364,814,stage,34,G)
    else:
        f.text(1364,324,words[k],48,Y)
        for i,label in enumerate(words):
            y=486+i*98
            col=Y if i==k else WHITE if i<k else M
            if i:f.line(1063,y-96,1063,y,GRID,4)
            f.dot(1063,y,col,10)
            f.text(1110,y,label,36,col,'l')
        if n==18:
            f.text(1364,416,'실황 원음 제외',30,G)


def line_up(f,words,k):
    for i,label in enumerate(words):
        x=318+434*i
        color=Y if i==k else G if i<k else M
        if i:f.arrow(x-345,495,x-80,495,G if i<=k else GRID,5)
        f.dot(x,495,color,62,True)
        f.text(x,494,i+1,48,color)
        f.text(x,642,label,39,color)


def routes(f,k,n,u):
    f.text(960,230,'세 구간을 담은 가상의 게임',37,M)
    turns=[(1,2,3),(1,2,1,2,1,2),(1,2,3,1,2,3)]
    which=n-14
    for idx,seq in enumerate(turns[:which+1]):
        y=345+154*idx
        f.text(174,y,['한 번에 통과','같은 곳에서 실패','스스로 한 번 더'][idx],38,WHITE,'l')
        count=len(seq) if idx<which or k==3 else 1+int((len(seq)-1)*min(1,(k+u)/3))
        for j,v in enumerate(seq[:count]):
            x=652+213*j
            if j:f.arrow(x-148,y,x-65,y,GRID,5)
            col=R if idx==1 and v==2 else Y if v==3 else G
            f.dot(x,y,col,49,True)
            f.text(x,y,v,37,col)
            if idx==1 and v==2:f.text(x+64,y-42,'×',43,R)
    f.note(['세 구간을 한 번에 지나면 끝','두 번째 구간에서 막히면 셋째 구간을 보지 못한다','통과한 뒤 다시 올 이유가 있을까?'][which])


def draw(f,n,k,u):
    if n==4:
        f.text(960,265,'록맨  ·  보스를 이긴 뒤 얻는 무기',43,WHITE)
        line_up(f,['보스와 만남','승리','무기 획득','다음 전투'],[2,3,0,1][k])
        f.note('무기를 얻기 전에 무엇이 필요한가요?')
    elif n==6:
        f.text(960,222,'두 가지 조준 방식  ·  설명을 위한 가정',35,M)
        for i,(y,word) in enumerate([(408,'선을 뻗기'),(677,'끌어오기')]):
            f.text(237,y,word,43,WHITE)
            f.line(500,y,1660,y,GRID,3)
            f.dot(496,y,G,23)
            if i==0:
                f.arrow(523,y,1546,y,G,9)
            elif k==3:
                f.line(505,y,1650,y-130,G)
                f.line(505,y,1650,y+130,G)
                f.arrow(1460,y+61,815,y+20,G,7)
            dy=0 if k<2 else round(74*min(1,2*u)) if k==2 else 74
            pull=min(1,max(0,(u-.23)/.66)) if i==1 and k==3 else 0
            f.dot(round(1505-982*pull),y+round(dy*(1-pull)),Y,26)
            if dy>=50 and i==0:f.text(1696,y+dy,'빗나감',34,R)
    elif n==9:
        f.text(960,227,'같은 실수  ·  한 박자 늦었다면?',39,M)
        for i,(y,word) in enumerate([(390,'적에게 한 대'),(648,'구덩이에 추락')]):
            f.text(130,y,word,40,WHITE,'l')
            for j in range(6):
                color=(G if j<5 else GRID) if not i else G
                f.d.rounded_rectangle((552+79*j,y-43,610+79*j,y+43),8,fill=color)
            if k>=i*2:
                f.arrow(1110,y,1285,y,GRID)
                f.text(1530,y,'목숨 1개 잃음' if i else '계속 진행',48,R if i else Y)
        if k==3:f.note('체력이 남아 있어도 추락하면 다시 시작')
    elif n in (14,15,16):
        routes(f,k,n,u)
    elif n==19:
        f.text(960,260,'스테이지와 소리  ·  원음 없는 순서도',40,M)
        line_up(f,['도입 연주','직접 조작','목표 달성','축하 춤'],[3,0,3,3][k])
        f.note('별도로 소리를 골라 듣는 사운드 테스트' if k==3 else '시작을 알릴 때와 성공을 축하할 때')
    else:
        raise ValueError(n)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==21 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    f=Frame(TITLES[n-1],'별의 커비  ·  1992' if n in SHOTS else '원리 도식')
    if n in SHOTS:replay(f,n,k,u,t,grab)
    else:draw(f,n,k,u)
    return f.im
