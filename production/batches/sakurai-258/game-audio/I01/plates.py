"""AU01. Compare the same frames with different beat spacing on a 60 Hz clock."""
from early import CaptureFrame as Frame, G, GRID, M, WHITE, Y

REFERENCE_SECONDS = {f"{i:02}": t for i,t in enumerate(
    [16,18,19,17,16,17,19,17,14,18,20,18,20,18,10],1)}
CUE_FRAMES = {}
TITLES = ["빨간 차가 앞서가는 순간","첫 번째 주행","두 번째 주행","손가락으로 세어 보기","같은 4초에 여덟 박","싸울 때는 얼마나 빠를까","대전용으로 편곡한 곡의 템포","내 팔이 돌아오는 시간","책을 읽을 때도 같은 음악을 쓸까","책장을 넘기고 싶어지는 때","한 방에서도 달라지는 속도","계단을 내려갈수록","같은 걸음에 길어진 간격","내 게임으로 시험하기","음악을 고르는 기준"]
FULL = (0,0,1920,1080)
SCORES = {"02": ((60, 4),), "03": ((120, 8),), "10": ((120, 8),),
          "11": ((60, 4),), "13": ((100, 4), (80, 4))}
SOLO_AUDIO_SCENES = tuple(SCORES)
CUES = [5,4,5,5,5,4,5,5,4,4,5,5,4,5,3]


def audio_windows(scene):
    span = round(REFERENCE_SECONDS[scene]*60)
    frame = 0
    for bpm,beats in SCORES.get(scene, ()):
        edge = frame + round(beats*3600/bpm)
        yield 'coffee', frame/span, edge/span, 11.22, 11.22+60*beats/85
        frame = edge


def row(f, x, y, length, count, age, color, labeled=False):
    f.line(x,y,x+length,y,GRID,4)
    for i in range(count):
        u = round(x+i*length/count)
        bright = age >= i
        radius = 24 if i <= age < i+.24 else 15
        f.dot(u,y,color if bright else M,radius,ring=not bright)
        if labeled and bright:
            f.text(u,y+60,str(i+1),33,color)
    if 0 <= age < count:
        at = round(x+age*length/count)
        f.line(at,y-35,at,y+35,WHITE,3)


def ruler(f,t,paired):
    f.text(950,239,"4초 동안 탁자를 두드린다면",47)
    for j in range(5):
        x = 451 + 318*j
        f.line(x,375,x,735 if paired else 589,GRID,3)
        f.text(x,328,f"{j}초",34,M)
    for j in range(1+int(paired)):
        y = 464 + j*215
        f.text(87,y,f"{60*(j+1)} BPM",44,(G,Y)[j],"l")
        row(f,451,y,1272,4*(j+1),t%4.55*(j+1),(G,Y)[j],True)
    f.text(960,834, "1초에 두 번   ×   60초   =   120박" if paired else "1초에 한 번   ×   60초   =   60박",41)


def compare_cars(f,grab,t,step):
    same = grab('rally',39.90 + min(t%4.55,239/60))
    for j,x in enumerate((78,988)):
        col = (G,Y)[j]
        f.pic(x,240,848,477,same,FULL)
        f.text(x+424,192,("첫 번째","두 번째")[j],38,col)
        if step >= 2:
            row(f,x+48,799,752,4*(j+1),t%4.55*(j+1),col)
    if step>=2:
        f.text(960,863,"같은 4초  ·  같은 위치",32)


def game(f,key,note):
    f.pic(392,178,1136,639,key,FULL)
    f.text(960,855,note,35)


def pace(f,t,step):
    f.text(960,237,"대난투 스매시브라더스  ·  대전 편곡 사례",45)
    for i,speed in enumerate((130,170,200)):
        if i and step<i+1:
            continue
        color = G if i<2 else Y
        y = 380 + 152*i
        f.text(90,y,f"{speed} BPM",43,color,'l')
        row(f,458,y,1250,round(speed/10),t%6.5*speed/60,color)
    f.text(960,826,"같은 6초 동안의 박 수   ·   200 BPM은 드문 사례" if step>=3 else "같은 6초 동안의 박 수",38)


def stairs(f,frame,listen):
    # Marker moves every 36 frames. Only the score changes at frame 144.
    pos = min(8,frame//36)
    for j in range(9):
        x, y = 260+j*169, 333+j*57
        f.line(x,y,x+169,y,G if j<4 else Y,7)
        if j<8:
            f.line(x+169,y,x+169,y+57,GRID,5)
        if j==pos:
            f.dot(x+84,y-32,WHITE,25)
    f.text(91,208,"한 칸에 0.6초  ·  계속 같은 간격",35,M,"l")
    if listen:
        f.text(1782,217,"위층     100 BPM",42,G,'r')
        row(f,1160,305,595,4,frame/36,G)
        f.text(110,608,"아래층     80 BPM",42,Y,'l')
        row(f,124,695,595,4,(frame-144)/45,Y)
    f.text(957,852,"직접 만든 계단 예시  ·  아래로 내려갈수록 음악이 느려진다",36)


def render(scene,progress,grab):
    n = int(scene)
    span = REFERENCE_SECONDS[scene]*60
    frame = round(progress*span)
    t = frame/60
    lead = sum(round(beats*3600/bpm) for bpm,beats in SCORES.get(scene,()))
    count = CUES[n-1]
    starts = CUE_FRAMES.get(scene) or [lead+round(j*(span-lead)/count) for j in range(count)]
    step = sum(frame>=x for x in starts[1:])
    age = max(0,t-starts[0]/60)
    tag = ('포르자 호라이즌 5  ·  C Δ I O' if n in (1,2,3,14) else
           'ARMS  ·  LongplayArchive' if n in (6,8) else
           '얌얌코딩  ·  Unity 로파이 방' if n in (9,10,11,15) else '박자 실험  ·  원리 도식')
    f = Frame(TITLES[n-1],tag)
    if n in (4,5):
        ruler(f,t,n==5)
    elif n==7:
        pace(f,t,step)
    elif n in (12,13):
        stairs(f,frame%360,n==13)
    elif n in (6,8):
        u = t%4.55
        a = grab('fight',(3.5 if n==6 else 6.8)+min(u,239/60))
        if n==8 and step>=1:
            f.pic(464,173,992,558,a,FULL)
            row(f,522,786,876,8,u*2,Y)
            f.text(960,854,'4초에 여덟 박을 넣은 가상 예시',34,M)
        else:
            game(f,a,'팔이 돌아오는 시간까지 지켜보세요')
    elif n==3 and age>0 and step>=1:
        compare_cars(f,grab,max(0,t-starts[1]/60),step)
    elif n in (1,2,3,14):
        u = t%4.55
        if frame<lead:
            note = '첫 번째  ·  음악만 들어보세요' if n==2 else '두 번째  ·  음악만 들어보세요'
        else:
            note = '어느 쪽에서 손에 힘이 더 들어갔나요?' if n==14 else '두 차의 위치가 뒤바뀌는 순간'
        game(f,grab('rally',39.9+min(u,239/60)),note)
    elif n==11 and step>=1:
        game(f,grab('lofi',min(33.99,22+(frame-starts[1])/60)), '독서에서 작업으로  ·  음악을 바꿀 순간')
    else:
        note = ('같은 음악을 다른 빠르기로' if n==15 else
                '벽난로의 불꽃을 보세요' if n==11 else '책장을 언제 넘기고 싶나요?')
        game(f,grab('lofi',12+min(t%4,239/60)),note)
    return f.im
