"""I04. Two audible takes before revealing the levels or the changed sound."""
from early import CaptureFrame as Frame, G, M, WHITE, GRID, Y, R

REFERENCE_SECONDS={f"{i:02}":sec for i,sec in enumerate(
    [23,22,19,26,19,25,16,20,17,22,27,17,17,10],1)}
CUE_FRAMES={}
FULL=(0,0,1920,1080)
SOLO_AUDIO_SCENES=('01','04','06','11')
PRESERVE_DYNAMICS=SOLO_AUDIO_SCENES
TITLES=["어느 쪽에서 책을 더 읽고 싶나요?","입에 붙는 곡과 오래 머물고 싶은 방","귀가 따라갈 길을 정해 봅시다","같은 장작, 같은 음악","눈이 바쁜 순간","비탈이 스쳐 갈 때","이 골목에서 무엇이 들릴까요?","내 발과 남의 발","방을 돌 때마다 새 곡이 나온다면","다시 만날 기회를 주는 법","턴테이블에서 소파까지","편곡으로 남길 것","귀에 남았으면 하는 한 가지","한 장면에 한 번씩 물어보세요"]
CAPTIONS={1:('통통 튀는 가락','느긋한 가락'),
          4:('처음 크기','음악만 12 dB 낮춤'),
          6:('음악','음악  +  바람'),
          11:('턴테이블 옆','소파 옆  ·  높은 소리와 음량을 줄임')}


def audio_windows(scene):
    if scene in SOLO_AUDIO_SCENES:
        i=SOLO_AUDIO_SCENES.index(scene)
        return (('room',0,480/round(60*REFERENCE_SECONDS[scene]),8*i,8*i+8),)
    return ()


def picture(n,j,frame,grab):
    if n==6:
        return grab('ridge',796+frame/60)
    sec=76 if n==11 and j==0 else 13
    return grab('lofi',sec+frame/60)


def compare(f,n,t,k,grab):
    if t<498:
        j=int(t>=240)
        stamp=t%240 if t<480 else 239
        f.pic(408,172,1104,621,picture(n,j,stamp,grab),FULL)
        f.text(960,841,('첫 번째','두 번째')[j]+'   ·   '+{
            1:'편하게 들어 보세요',4:'장작이 튀는 소리에 집중하세요',
            6:'몸에 힘이 들어가는 순간을 찾아보세요',11:'같은 가락을 찾아보세요'}[n],37,(G,Y)[j])
        for q,x in enumerate((411,969)):
            f.line(x,811,x+540,811,GRID,5)
            f.line(x,811,x+round(540*min(1,max(0,(t+1-240*q)/240))),811,(G,Y)[q],5)
        return
    reveal=(k>=2 if n==4 else True)
    for j,x in enumerate((84,988)):
        stamp=min(239,(t-498)%278)
        f.pic(x,254,848,477,picture(n,j,stamp,grab),FULL)
        name=CAPTIONS[n][j] if reveal else ('첫 번째','두 번째')[j]
        f.text(x+424,201,name,36,(G,Y)[j])
    desc={1:'벽난로는 같은 녹음, 같은 크기',4:'두 번 모두 장작 소리의 크기는 같습니다' if reveal else '무엇을 조절했을까요?',
          6:'비행 실황에 바람 소리를 따로 입힌 예시',11:'같은 녹음에 거리감을 더하는 믹싱'}[n]
    f.text(960,835,desc,37)


def corner(f,t,k):
    # Move the listener up to a corner. A second set of steps continues beyond it.
    f.line(193,322,887,322,M,8)
    f.line(887,322,887,187,M,8)
    f.line(193,652,1318,652,M,8)
    f.line(1318,652,1318,187,M,8)
    stop=min(1,t/189)
    for i in range(6):
        x=280+94*i
        if i/6<stop:
            f.dot(x,487+(-1)**i*32,G,12)
    f.dot(280+round(565*stop),487,G,32)
    f.text(570,242,'나  ·  멈춤' if stop==1 else '나  ·  이동',37,G)
    if k>=1:
        for i in range(5):
            f.dot(1100+(-1)**i*28,221+i*63,Y,13,ring=i>(t//35)%5)
        f.text(1543,358,'다가오는 발소리',37,Y)
    f.text(960,792,('모퉁이 너머를 볼 수 없는 상황','나는 멈췄는데 발소리가 계속된다',
                    '바람과 음악을 줄여 발소리를 드러내기','시야 밖의 움직임을 먼저 감지','믹싱  ·  여러 소리의 균형을 맞추는 일')[k],39)


def theme(f,n,k):
    if n==10:
        for j,place in enumerate(('책상','소파','창가')):
            x=423+535*j
            f.text(x,228,place,43)
            for y,label,color in [(415,'곡 '+('가','나','다')[j],(G,Y,R)[j]),
                                  (682,('주제곡  ·  경쾌하게','주제곡  ·  부드럽게','주제곡  ·  잔잔하게')[j],G)]:
                if y==682 and k<2:
                    continue
                f.dot(x,y-70,color,15)
                if j<2:
                    f.line(x+23,y-70,x+512,y-70,GRID,5)
                f.text(x,y,label,37,color)
        f.text(960,824,'같은 가락이 다시 돌아올 기회' if k>=2 else '장소마다 곡을 바꾸면 각 곡은 한 번씩',38)
    else:
        f.text(960,230,'한 가지 가락을 두 가지 편곡으로',45)
        for j,x in enumerate((535,1385)):
            for i,h in enumerate((0,54,76,39,68,20)):
                f.dot(x-274+110*i,460-h,G,19)
            f.text(x,572,('피아노','기타')[j],40,(G,Y)[j])
            for i in range((10,3)[j]):
                u=x-280+i*(59,195)[j]
                f.line(u,660,u+(26,165)[j],660,(G,Y)[j],23)
            f.text(x,740,('짧게 뛰는 반주','길게 이어지는 반주')[j],36)
        f.text(960,842,'편곡 아이디어  ·  위는 가락의 흐름, 아래는 반주의 길이',30,M)


def play(f,n,t,k,grab):
    key='lofi'
    if n==5:
        key='ridge'
        stamp=784+min(t/60,11.98)
    elif n==7:
        key='street'
        stamp=min(t/60,11.98)
    elif n==9:
        stamp=20+min(14.98,t/60) if k<3 else 37+(t%360)/60
    elif n==13:
        stamp=50+(t%480)/60 if k==0 else 37+(t%360)/60 if k==1 else 13+(t%240)/60
    elif n==2:
        stamp=12+(t%480)/60
    elif n==3 and k<2:
        stamp=5+(t%240)/60
    else:
        stamp=13+(t%240)/60
    f.pic(408,172,1104,621,grab(key,stamp),FULL)
    note={2:'책장보다 먼저 따라가게 되는 멜로디',3:'환경음  ·  공간의 상태를 알려 주는 소리',
          5:'가까워지는 사면과 기울어지는 몸',7:'상상해 보세요  ·  내 발이 멈춘 뒤에도 들리는 소리',
          9:'이 방을 떠올리게 하는 가락',13:'하루를 마치고 쉬는 시간',14:'감정부터 정하고, 소리와 음악에 순서를 주세요'}
    f.text(960,841,note[n],37)


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    t=round(progress*span)
    count=[4,5,5,5,5,4,4,5,4,5,5,4,4,2][n-1]
    lead=498 if scene in SOLO_AUDIO_SCENES else 0
    starts=CUE_FRAMES.get(scene) or [lead+round(j*(span-lead)/count) for j in range(count)]
    k=sum(t>=m for m in starts[1:])
    tag='얌얌코딩  ·  유니티 로파이 방'
    if n in (5,6):tag='라이더스 리퍼블릭  ·  NCR Gameplay'
    if n==7:tag='얌얌코딩  ·  언리얼 거리'
    if n in (8,10,12):tag='얌얌코딩  ·  원리 도식'
    f=Frame(TITLES[n-1],tag)
    if lead:
        compare(f,n,t,k,grab)
    elif n==8:
        corner(f,t,k)
    elif n in (10,12):
        theme(f,n,k)
    else:
        play(f,n,t,k,grab)
    return f.im
