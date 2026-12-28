"""FX09 · Torch, furnace, blade and fragment density at a fixed camera scale."""
from early import CaptureFrame as Frame, BG, G, GRID, M, R, Y, WHITE
REFERENCE_SECONDS={f'{i:02}':10 if i==13 else 18 if i in (1,12) else 16 for i in range(1,14)}
CUE_FRAMES={}
TITLE=["불의 크기를 재는 기준","가마에 불을 피워 봅시다","크기와 밀도","불붙은 칼을 고쳐 달라는 주문","무늬를 반복하면","작은 불씨를 더하면","지나간 자리에 남은 것","그림을 크게 저장하는 비용","무엇을 늘릴지 고른다면","빠르게 타오르는 느낌","돌을 깨 보면","처음의 횃불로 돌아가면","효과의 크기를 맞추는 법"]
CROP=(281,99,1639,981)

def audio_windows(scene):
    return ()

def film(n,t,k,grab):
    axe=n==7
    key='hades' if axe else 'margit'
    name='하데스 II' if axe else '엘든 링'
    length=107 if axe else 189
    slow=t>=3*length
    still=t>=3*length+(321 if axe else 333)
    f=Frame(TITLE[n-1],name+'  ·  '+('세 순간 비교' if still else '1/3배속' if slow else f'기본 속도  {t//length+1} / 3'))
    if still:
        pics=[(22.66,(615,208,1460,853)),(23.28,(572,120,1436,780)),(23.87,(372,219,1208,857))] if axe else [
            (23.25,(951,156,1699,727)),(27.28,(533,294,1309,887)),(28.26,(422,218,1386,955))]
        for j,(pos,crop) in enumerate(pics):
            x=374+586*j
            f.pic(x-271,211,542,414,grab(key,pos),crop)
            f.text(x,701,(('휘두르기 전','흩어진 불씨','다음 궤적') if axe else ('횃불과 손','닿는 순간','몸 앞에 번지는 빛'))[j],39,(WHITE,Y,G)[j])
        f.note('도끼와 작은 점의 크기를 비교하세요.' if axe else '손, 옷자락과 불을 함께 보세요.')
    else:
        u=t%length
        if slow:pos=(22.62 if axe else 27.06)+(t-3*length)/180
        elif axe:pos=22.62+u/60
        else:pos=23.06+u/60 if u<78 else 27.06+(u-78)/60
        crop=(100,34,1832,1008) if axe else (0,0,1920,1080)
        f.pic(86,183,1180,664,grab(key,pos),crop)
        f.text(1548,394,'바닥의 주황색 띠' if axe else '횃불과 손' if pos<25 else '빛을 받은 옷자락',40,Y)
        f.text(1548,495,'무엇과 비교할까요?',35)
        if slow:
            if axe and 23.1<pos<23.5:
                f.d.rounded_rectangle((463,273,904,568),radius=31,outline=Y,width=7)
            if not axe and 27.63<pos<28.4:
                f.d.rounded_rectangle((457,346,833,733),radius=25,outline=Y,width=7)
    return f.im

def render(scene,progress,grab):
    n=int(scene)
    t=round(progress*60*REFERENCE_SECONDS[scene])
    marks=CUE_FRAMES.get(scene) or [round(60*REFERENCE_SECONDS[scene]*j/(3 if n==13 else 5)) for j in range(3 if n==13 else 5)]
    k=sum(t>=m for m in marks[1:])
    if n in (1,7,12):return film(n,t,k,grab)
    def shot(mode,fr):
        return grab('kiln',4*mode+fr/60)
    f=Frame(TITLE[n-1],'유니티  ·  불꽃 실험실')
    fr=t%240
    if n==4:
        f.pic(86,173,1174,661,shot(4,fr),(0,0,1920,1080))
        if k>=2:
            for x in (465,960):
                f.dot(x,596,Y,45,True)
        f.text(1545,394,'손잡이와 칼끝',44,Y)
        f.text(1545,501,'사이를 나눠 봅시다.',37)
    elif n==8:
        f.pic(84,240,700,454,shot(4,fr),CROP)
        for i in range(1 if k==0 else 2):
            x=965+i*489
            extent=151*(i+1)
            y=439
            for r in range(4*(1+i)):
                for j in range(4*(1+i)):
                    a=x+38*j-extent//2
                    b=y+38*r-extent//2
                    c=Y if (r<1+i and j<1+i and k>=2) else G
                    f.d.rectangle((a,b,a+33,b+33),fill=c)
            f.text(x,693,'4 × 4' if i==0 else '8 × 8',41)
        f.note('그림 크기 예시  ·  픽셀 하나를 저장하는 크기가 같을 때' if k<2 else '16픽셀에서 64픽셀로  ·  면적과 저장량 4배')
    elif n==13:
        for j,(idx,word) in enumerate([(0,'크기의 기준'),(3,'밀도'),(7,'움직임')]):
            x=375+j*585
            f.text(x,223,word,44,Y if j==k else WHITE)
            f.pic(x-276,289,552,410,shot(idx,fr),(338,78,1582,1002))
        f.note('무엇과 비교할지 정한 뒤 실제 속도에서 다시 봅니다.')
    else:
        ids,names,note={
            2:((0,1),('횃불 크기','하나를 확대'),'벽돌과 양옆 눈금은 같습니다.'),
            3:((1,2),('불꽃 하나','불꽃 다섯 개'),'같은 너비에 봉우리가 몇 개 보이나요?'),
            5:((4,5),('길게 늘린 무늬','일곱 번 반복'),'오른쪽 불꽃의 박자를 보세요.'),
            6:((5,6),('같은 박자','시차와 불씨'),'불씨를 하나 골라 칼날의 길이와 비교하세요.'),
            9:((6,8),('불씨 34개','불씨 78개'),'실제 화면 크기를 줄인 예' if k>=3 else '불꽃과 불씨가 겹쳐 그려지는 곳을 봅니다.'),
            10:((6,7),('4초에 4번','4초에 7번'),'같은 손잡이와 날  ·  불꽃의 속도 비교'),
            11:((9,10),('큰 조각 9개','작은 조각 81개'),'돌을 깨기 전의 벽돌 높이까지 같이 보세요.')}[n]
        if n==3 and k<=1 or n==9 and k==2:fr=73
        if n==11 and k==4:fr=68
        small=n==9 and k>=3
        for j,idx in enumerate(ids):
            x=511+898*j
            f.text(x,209,names[j],41,(Y,G)[j])
            if small:f.pic(x-140,425,280,182,shot(idx,fr),CROP)
            else:f.pic(x-420,243,840,546,shot(idx,fr),CROP)
        f.note(note)
    return f.im
