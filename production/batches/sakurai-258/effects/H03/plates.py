"""FX03. Keep every timeline tied to the 60 fps contact log from BlastStudy."""
from math import sin,cos,pi
from early import Frame, G, Y, R, M, WHITE, GRID, clamp

REFERENCE_SECONDS={f"{n:02}":seconds for n,seconds in enumerate(
    (17,16,18,17,17,16,16,16,18,17,16,15,15,15,17,17,10),1)}
HEAD=["한 대는 왜 멀쩡할까?","불덩이 하나만 남기면","다섯 장으로 줄여 보면","시간 순서대로 펼치면","한순간에 눈을 붙잡는 빛","하얀 하늘에 하얀 섬광","어디에서 시작됐나요?","불꽃이 뻗는 방향","맞을 수 있는 시간","한 칸씩 밀어 보면","불꽃을 덮는 검은 연기","바로 지우면 더 잘 보일까?","불똥이 사라지는 순서","화면을 한 번 흔들면","땅에서 터질 때","다음 탄을 쏘기 전에","폭발을 세 부분으로 보세요"]
COUNTS=[5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,3]
CUE_FRAMES={}
ORIGIN=38
END=ORIGIN+7
KEYS=(39,43,49,66,107)
WIDE=(0,0,1920,1080)
CUT=(260,100,1660,980)
COLD='#183344'
FIRE='#ffa355'
COLS=(516,1404)


def audio_windows(scene):
    return ()


def local(s,t):
    marks=CUE_FRAMES.get(s) or [round(60*REFERENCE_SECONDS[s]*i/COUNTS[int(s)-1]) for i in range(COUNTS[int(s)-1])]
    k=sum(t>=v for v in marks[1:])
    return k,t-marks[k]


def replay(t):
    if t<468:
        return t%156,'기본 속도  ·  '+str(t//156+1)+' / 3'
    return 26+((t-468)//4)%106,'느리게  ·  ¼배속'


def pair(f,shot,a,b,fr,words,caption,rect=WIDE):
    h=round(844*(rect[3]-rect[1])/(rect[2]-rect[0]))
    top=511-h//2
    for j,idx in enumerate([a,b]):
        x=COLS[j]
        f.text(x,205,words[j],39,Y if j==0 else G)
        f.pic(x-422,top,844,h,shot(idx,fr),rect)
    f.note(caption)


def keys(f,shot,k,tau):
    for j,(pos,word) in enumerate(zip(KEYS,['섬광','팽창','불꽃','연기','잔불'])):
        x=260+350*j
        selected=(k==3 and min(4,tau//28)==j)
        f.pic(x-162,268,324,388,shot(12,pos),(542,0,1378,1000))
        if selected:f.d.rectangle((x-166,264,x+166,660),outline=Y,width=7)
        f.text(x,715,word,39,Y if selected else WHITE)
        if j<4:f.line(x+167,458,x+182,458,G,4)
    f.note('유니티로 만든 폭발에서 골라낸 다섯 순간입니다.')


def timeline(f,shot,k,dt):
    frames=(39,49,79)
    for j,pos in enumerate(frames):
        x=380+j*580
        f.pic(x-266,185,532,300,shot(12,pos),WIDE)
        f.text(x,529,('섬광','불꽃','연기')[j],37,(Y,FIRE,M)[j])
        if j==k:f.d.rectangle((x-271,180,x+271,490),outline=G,width=6)
    intervals=[(0,7,'빛줄기',Y),(0,48,'불꽃',FIRE),(11,99,'연기','#afa0ce')]
    for j,(start,end,name,color) in enumerate(intervals):
        y=608+j*70
        f.text(198,y,name,34,color)
        f.line(348,y,1734,y,GRID,6)
        if j<=k:
            f.line(348+14*start,y,348+14*end,y,color,26)
    if k>2:
        cursor=348+14*round(98*clamp(((dt%241)/200) if k==3 else .235))
        f.line(cursor,580,cursor,775,WHITE,5)
    f.note('세 줄은 모두 탄이 닿은 순간부터 읽습니다.' if k<3 else '주황색과 연보라색이 겹치는 시간을 보세요.')


def contact(f,shot,k,dt):
    # In this capture frames 38 through 44 are dangerous. Advance one frame at a time.
    fr=(34+min(11,dt//12),38+min(6,dt//17),44,41,46)[k]
    f.pic(103,192,906,558,shot(13,fr),(260,110,1660,972))
    f.text(1417,259,'맞을 수 있는 시간',44,Y)
    for j in range(9):
        x=1102+j*77
        color=R if j<7 else M
        f.d.rectangle((x,362,x+66,454),fill=('#8c362d' if j<7 else COLD))
        f.text(x+33,408,j+1,34,WHITE)
        if j==fr-ORIGIN:f.d.rectangle((x-3,359,x+69,457),outline=WHITE,width=6)
    f.text(1367,527,'일곱 장',35,R)
    f.text(1715,527,'종료',35,G)
    if k>=2:
        f.text(1450,642,'7 ÷ 60 ≈ 0.12초',50,WHITE)
    f.note('이 시연의 설정입니다.' if k<3 else '빨간 원이 사라지면 공격 판정도 끝납니다.')


def timing_pair(f,shot,k,dt):
    fr=(min(43,22+dt//6),43,38,62,75)[k]
    for j,(idx,legend) in enumerate(((8,'가까이 출발'),(9,'멀리서 출발'))):
        y=176+j*306
        f.pic(332,y,924,290,shot(idx,fr),(84,260,1836,810))
        f.text(196,y+143,legend,34,(Y,G)[j])
        cur=fr-ORIGIN
        if 0<=cur<7:
            f.dot(794,y+148,R,98,True)
        if cur>=5 and j==0:f.text(1536,y+146,'범위에 닿음',42,R)
        elif cur>=7 and j==1:f.text(1536,y+146,'판정이 끝난 뒤',42,G)
        else:f.text(1536,y+146,'이동 중',39,M)
    f.note('위아래 모두 같은 속도입니다. 두 비행체가 원에 닿는 시점이 다릅니다.')


def hypothetical(f,k,dt):
    f.text(516,232,'짧게 터지는 폭탄',41,Y)
    f.text(1404,232,'서서히 번지는 폭탄',41,G)
    t=(dt%200)/200
    for j,x in enumerate(COLS):
        y=525
        r=(1-(1-t)**3)*205
        life=(t<.21 if not j else t<.92)
        f.d.rectangle((x-403,292,x+403,754),fill=COLD)
        for n in range(14):
            a=n*2*pi/14
            spread=r if j else 185*(1-(1-min(1,t/.16))**3)
            f.dot(x+spread*.77*cos(a),y+spread*.77*sin(a),FIRE if life else '#957871',max(2,spread*.19))
        if life:f.dot(x,y,R,round(r if j else 185),True)
    f.note('가정한 두 규칙  ·  빨간 테두리가 위험 범위입니다.')

def render(scene,progress,grab):
    n=int(scene)
    t=round(progress*REFERENCE_SECONDS[scene]*60)
    k,dt=local(scene,t)
    fr,rate=replay(t)
    def shot(which,pos):
        return grab('blast',4*which+max(0,min(pos,239))/60)
    tag='얌얌코딩  ·  유니티 해안 연습장'
    if n==16:tag='얌얌코딩  ·  원리 도식'
    if n in (1,2,11,12,13,14,15):tag+='  ·  '+rate
    f=Frame(HEAD[n-1],tag)
    if n==1:
        pair(f,shot,8,9,fr,('첫 번째','두 번째'),'초록색 기체가 폭발에 닿는 순간을 비교해 보세요.')
    elif n==2:
        f.pic(420,168,1080,608,shot(1,fr),WIDE)
        f.note('탄과 불꽃이 처음 만나는 위치를 짚어 보세요.')
    elif n==3:
        keys(f,shot,k,dt)
    elif n==4:
        timeline(f,shot,k,dt)
    elif n==5:
        pos=fr if k==0 else min(39,24+dt//3) if k==1 else 39
        pair(f,shot,2,0,pos,('섬광을 생략','섬광을 더함'),
             '빛줄기 끝과 실제 공격 범위를 비교해 보세요.' if k>2 else '탄이 닿는 순간에 빛이 뻗습니다.')
        if k>2:f.dot(COLS[1],511,R,82,True)
    elif n==6:
        pos=min(39,24+dt//4) if k==0 else 39
        pair(f,shot,3,4,pos,('흰색으로 그리면','어두운 가장자리를 두면'),
             '가장 밝은 하늘에서 가느다란 끝을 보세요.')
    elif n==7:
        pos=38+min(17,dt//9) if k<3 else min(55,39+dt//15)
        f.pic(429,166,1062,604,shot(0,pos),(189,101,1731,979))
        f.note('얇은 고리가 바깥으로 퍼집니다.' if k<3 else '모든 방향이 한 점에서 만납니다.')
    elif n==8:
        pos=38+min(36,dt//5) if k<3 else 49
        f.pic(427,165,1066,608,shot(12,pos),(235,128,1685,955))
        f.note('중심에서 가장자리로' if k<3 else '불길이 커진 순간, 아직 맞을까요?')
    elif n==9:
        contact(f,shot,k,dt)
    elif n==10:
        timing_pair(f,shot,k,dt)
    elif n==11:
        pair(f,shot,5,0,fr,('불꽃과 불똥','연기를 더하면'),'남은 불빛이 줄어드는 자리를 보세요.',CUT)
    elif n==12:
        pair(f,shot,6,0,fr,('한 번에 지우기','천천히 흩어지기'),'화면이 비는 순간을 비교해 보세요.',CUT)
    elif n==13:
        pair(f,shot,7,0,fr,('연기만 남기면','잔불도 남기면'),'어두운 연기 주변의 작은 빛을 따라가세요.',(342,0,1578,762))
    elif n==14:
        pair(f,shot,0,10,fr,('카메라 고정','짧은 반동'),'달과 수평선이 움직인 거리를 보세요.')
    elif n==15:
        pair(f,shot,0,11,fr,('공중','지면'),'바닥을 따라 좌우로 뻗어 나가는 빛입니다.' if k>1 else '불길이 퍼지는 방향부터 살펴봅니다.')
    elif n==16:
        hypothetical(f,k,t)
    else:
        for j,(at,role,guide) in enumerate([(39,'섬광','맞은 곳'),(49,'불꽃','터지는 힘'),(73,'연기','다음 동작')]):
            x=374+j*586
            col=Y if k==0 and j<2 or k>0 and j==2 else WHITE
            f.text(x,233,role,43,col)
            f.pic(x-274,292,548,342,shot(9 if j==2 else 0,at),CUT)
            f.text(x,700,guide,38,col)
        f.note('위험이 끝난 순간을 플레이어가 알아볼 수 있게 만듭니다.')
    return f.im
