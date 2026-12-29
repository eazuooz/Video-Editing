from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=15 else 10 for i in range(1,16)}
TITLES=["올해 최고의 긴장감은?","이번엔 기사가 옵니다","상을 정하는 질문","느긋하게 오래 즐겼다면","다른 재미에 같은 점수를 매긴다면","그럼 시상식은 왜 열까요?","판매량 옆에 남는 한마디","서로 다른 해의 대상","인기투표로 결정될까요?","똑같이 좋아해도 달라지는 표","다른 질문을 던지는 상","개발자가 심사해도 될까?","카드판에서 고개를 들면","시상식이 끝나고 만날 게임","내가 건네고 싶은 상"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


def scene_game(f,n,k,u,grab):
    if n in (1,4,7):
        sec={1:(4.15+.85*u,5+1.58*u,6.58+.24*u,6.82),
             4:(4.15+2.43*u,6.58+u*1.32,7.9+2.3*u,10.2),
             7:(6.58,6.58+1.32*u,7.9+1.74*u,9.64+.56*u)}[n][k]
        f.pic(360,170,1200,675,grab('fish',sec),FULL)
        if (n==1 and k>1) or (n==7 and k==0):
            f.dot(899,501,Y,96,True)
        if n==7 and k>=1:f.d.rounded_rectangle((723,361,1109,670),22,outline=Y,width=6)
        return
    sec={2:(1550+4*u,1565.4+u*3.45,1575.3+u*2.28,1577.58),
         5:(1578+u*2.65,1584.3+u*2.7,1587+min(1.4,u*2.6),1588.4),
         14:(1554+u*3,1557+u*4,1561+u*4.4,1565.4)}[n][k]
    raw=grab('knight',sec)
    if n==5:
        f.pic(92,224,1024,576,raw,FULL)
        for j,(name,crop,area) in enumerate((
            ('트리 가드',(438,828,1488,898),(326,666,886,703)),
            ('플레이어',(132,18,553,59),(162,233,387,256)))):
            y=543-j*274
            col=Y if j==0 else G
            focus=(k==1 and j==0) or (k==2 and j==1)
            f.text(1472,y,name,44,col)
            if focus:
                f.d.rounded_rectangle((1159,y+46,1785,y+(110 if not j else 128)),8,outline=col,width=5)
            f.d.rounded_rectangle(area,7,outline=col if k not in (1,2) or focus else GRID,width=6 if focus else 3)
            f.pic(1172,y+58,600,40 if not j else 58,raw,crop)
        f.text(1472,787,('서로의 체력','아래쪽  ·  적의 남은 체력','위쪽  ·  내 남은 체력','다음에 피할 순간은?')[k],39,WHITE)
    elif n==14:
        f.pic(95,244,960,540,raw,FULL)
        f.text(575,190,'친구가 좋아하는 엘든 링',36,M)
        if k>0:
            f.arrow(1097,508,1231,508,G,6)
            f.text(1508,381,'다음에 해 볼 게임은?',40,M)
            if k>=2:f.text(1508,520,'인스크립션',56,Y)
            if k==3:f.text(1508,650,'덱 구성과 탈출 퍼즐',36,G)
    else:
        f.pic(360,170,1200,675,raw,FULL)

def ballot(f,k):
    for j,total in enumerate((10,100)):
        x=520+j*880
        f.text(x,239,('가상의 게임 A','가상의 게임 B')[j],42,M)
        if not k:continue
        f.text(x,331,f'{total}명 플레이',41,WHITE)
        for i in range(total):
            row,col=divmod(i,10)
            f.dot(x-180+col*40,408+34*row,Y if k>=2 and col<5 else GRID,12)
        if k>=3:f.text(x,814,str(total//2)+'표',51,Y)
    if k>=2:f.text(960,546,'각각 절반',42,G)

def podium(f,n,k):
    if n==8:
        a=(('2020','모여봐요 동물의 숲'),('2022','엘든 링'))
        top='일본 게임 대상   ·   연간 작품 부문 대상'
    else:
        a=(('연간 작품 부문 대상','엘든 링'),('게임 디자이너스 대상','인스크립션'))
        top='2022년   ·   서로 다른 선정 기준'
    f.text(960,256,top,48,G)
    for j,(type_,name) in enumerate(a):
        x=512+896*j
        f.text(x,419,type_,46,WHITE)
        f.line(x-316,517,x+316,517,GRID,6)
        if n==8 and k<j+2:continue
        f.text(x,645,name,58,Y)
    if n==13:
        f.text(1408,799,('','덱을 만들고','방 안의 수수께끼','덱 구성  +  탈출 퍼즐')[k],39,G)

def frame(f,n,k):
    if n==6:
        f.text(960,264,('시상식이 필요한 이유','게임 이름이 불리면','같은 장면을 기억하는 사람들','함께 기뻐하는 순간')[k],47,WHITE)
        f.d.polygon([(820,391),(1100,391),(1042,537),(990,570),(930,570),(878,537)],fill=Y)
        f.line(960,544,960,663,Y,31)
        f.line(837,669,1083,669,Y,28)
        if k>=2:
            for i,title in enumerate(('개발팀','플레이어')):
                x=407+i*1106
                for j in (-1,0,1):
                    f.dot(x+j*126,495,G,34)
                    f.d.rounded_rectangle((x+j*126-53,548,x+j*126+53,624),16,fill=G)
                f.text(x,728,title,43,WHITE)
        if k==3:
            for s in (-1,1):f.arrow(960+s*191,506,960+s*327,506,G,5)
        return
    lines={
        3:(('강가에서','물고기를 놓치면?'),('들판에서','이번에 맞으면?')),
        9:(('일반 투표','플레이어의 의견'),('선정 위원회','작품 심사')),
        11:(('질문','어떤 놀이가 새로웠나?'),('2022년 심사위원 8명','독창성  ·  참신함')),
        12:(('심사하는 사람','게임 개발자'),('본인 참여작','스스로 추천할 수 없음')),
        15:(('상에 붙이고 싶은 이름','가장 긴장한 순간'),('상에 담을 한 장면','찌가 잠기기 직전'))}[n]
    f.text(960,258, {3:'오늘의 가상 심사',9:'2022년   ·   연간 작품 부문',11:'게임 디자이너스 대상',12:'2022년 기준',15:'내가 주는 상'}[n],46,G)
    for j,(one,two) in enumerate(lines):
        x=500+920*j
        if j and k<(1 if n==15 else 2):continue
        f.text(x,422,one,44,M)
        f.arrow(x,506,x,605,G,6)
        f.text(x,713,two,49,Y if j else WHITE)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==15 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (1,2,4,5,7,14):
        f=Frame(TITLES[n-1],'모여봐요 동물의 숲' if n in (1,4,7) else '엘든 링   ·   림그레이브')
        scene_game(f,n,k,u,grab)
    else:
        f=Frame(TITLES[n-1],'일본 게임 대상   ·   CESA' if n in (8,9,11,12,13) else '가상 예시')
        if n in (8,13):podium(f,n,k)
        elif n==10:ballot(f,k)
        else:frame(f,n,k)
    return f.im
