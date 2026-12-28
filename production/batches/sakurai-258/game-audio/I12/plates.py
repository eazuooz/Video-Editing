"""I12. Hold game footage constant when switching tracks."""
from early import CaptureFrame as Frame,G,M,Y,WHITE,GRID,R

REFERENCE_SECONDS={f"{i:02}":sec for i,sec in enumerate(
    [33,18,19,17,31,18,18,16,16,19,18,33,10],1)}
CUE_FRAMES={}
FULL=(0,0,1920,1080)
CUTS={'01':840,'05':720,'12':840}
SOLO_AUDIO_SCENES=tuple(CUTS)
PRESERVE_DYNAMICS=SOLO_AUDIO_SCENES
TITLES=["같은 물고기를 두 번 낚았습니다","이 곡처럼 해 주세요","듣는 기준이 바뀌는 순간","작곡가가 받은 질문","코너를 돌 때 무엇이 들리나요?","원하는 점과 맡겨 둘 부분","밴드 이름 하나로 생긴 오해","연주법과 분위기를 나누면","그 노래 자체가 이야기라면","두 해를 사는 가족","곡을 보내기 전에 적을 세 가지","낚시의 재미를 어디에 둘까요?","한 곡을 보낼 때 함께 보낼 말"]
TRACKS=('Morning Coffee   ·   HoliznaCC0','Pixel Peeker Polka - faster   ·   Kevin MacLeod','Wholesome   ·   Kevin MacLeod')
SEQUENCE={1:(0,1),5:(1,2,0),12:(1,0)}


def audio_windows(scene):
    start=0
    for sid,length in CUTS.items():
        if sid==scene:
            return (('demo',0,length/round(60*REFERENCE_SECONDS[scene]),start/60,(start+length)/60),)
        start+=length
    return ()


def movie(f,n,t,k,grab):
    racing=n in (5,6)
    source,first,frames=('kart',2760,240) if racing else ('fish',240,420)
    lead=CUTS.get(f'{n:02}',0)
    live=t<lead
    if live:
        j,idx=divmod(t,frames)
        caption=('첫 곡','둘째 곡','셋째 곡')[j]+'    /    '+TRACKS[SEQUENCE[n][j]]
    else:
        tick=max(0,t-lead-(18 if lead else 0))
        idx=(tick//2)%frames
        caption={
            1:'물고기가 올라오는 순간과 기다리는 순간',
            3:'매일 같은 음악을 듣고 편집한다면?',
            5:'전자음의 속도  ·  통통 튀는 느낌  ·  여유',
            6:'코너를 벗어나는 순간  ·  앞으로 튀어나갈 기대감',
            12:'조마조마한 순간과 한밤의 여유'
        }[n]
    frame=grab(source,(first+idx)/60)
    f.pic(410,163,1100,619,frame,FULL)
    f.line(410,793,1510,793,GRID,5)
    f.line(410,793,410+round(1100*idx/frames),793,G,5)
    f.text(960,846,caption,34,Y if live else WHITE)


def generation(f,k):
    f.text(960,209,'나의 시체를 넘어서 가라   ·   하나 (花)',43)
    for j in range(3):
        x=424+536*j
        c=(G,Y,WHITE)[j] if j<=k else M
        f.text(x,332,('첫 세대','자녀','손주')[j],35,c)
        f.line(x-128,488,x+128,488,c,34)
        if j<2 and k>=1:f.arrow(x+143,488,x+394,488,G,6)
        f.text(x,589,'약 2년',32,c)
    if k>=2:f.text(960,754,'짧은 생애를 이어 가는 가족  ·  피고 지는 꽃',38)


def brief(f,n,k):
    if n in (2,4):
        f.text(960,217,'“이 곡처럼 해 주세요”',51)
        cards=('장면','함께 들을 곡','원하는 기분') if n==2 else ('빠르기?','악기의 질감?','분위기 전환?')
        for i,x in enumerate((373,960,1547)):
            c=(G,Y,WHITE)[i] if (i<=k or n==4) else M
            f.arrow(960,333,x,532,c,6)
            f.text(x,631,cards[i],42,c)
        f.text(960,818,'레퍼런스  ·  방향을 잡으려고 함께 듣는 곡' if n==2 else '어느 부분을 남기면 좋을까요?',34,M)
        return
    if n in (7,8):
        f.text(960,207,'갓 핸드   ·   첫 스테이지 음악',42)
        f.text(960,321,'Gene’s Rock-a-Bye',37,Y)
        f.text(960,445,'벤처스에서 떠올린 두 가지',37)
        for j,(x,name) in enumerate(((522,'특징적인 기타 연주'),(1398,'서프 록의 분위기'))):
            c=G if n==8 and j else M if n==8 else WHITE
            if n==7 and (k<2 or j and k<3):continue
            f.arrow(960,507,x,636,c,6)
            f.text(x,721,name if n==8 or not j else '부탁한 쪽이 원한 것',41,c)
        return
    if n==9:
        f.text(960,237,'무엇이 이 장면과 맞을까요?',44)
        for j,(a,b) in enumerate((('곡이 주는 느낌','새 음악을 의뢰'),('곡에 담긴 이야기','그 곡의 사용을 협의'))):
            y=425+j*226
            if j>k:continue
            f.text(575,y,a,42)
            f.arrow(884,y,1107,y,G,7)
            f.text(1439,y,b,42,Y)
        return
    for j,(a,b) in enumerate((('언제','장면을 짚고'),('어떤 감정','원하는 이유를 적고'),('어디까지','새 제안도 들어 보기'))):
        x=392+567*j
        f.text(x,337,a,46,(G,Y,WHITE)[j])
        f.dot(x,479,(G,Y,WHITE)[j],25)
        if j<2:f.arrow(x+53,479,x+508,479,GRID,6)
        f.text(x,637,b,37)


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    t=round(progress*span)
    lead=CUTS[scene]+18 if scene in CUTS else 0
    count=3 if n in (8,9) else 2 if n==13 else 4
    starts=CUE_FRAMES.get(scene) or [lead+round(i*(span-lead)/count) for i in range(count)]
    k=sum(t>=m for m in starts[1:])
    tag='얌얌코딩  ·  음악 의뢰'
    if n in (1,3,12):tag='모여봐요 동물의 숲  ·  LongplayArchive'
    if n in (5,6):tag='마리오 카트 8 디럭스  ·  LongplayArchive'
    f=Frame(TITLES[n-1],tag)
    if n in (1,3,5,6,12):movie(f,n,t,k,grab)
    elif n==10:generation(f,k)
    else:brief(f,n,k)
    return f.im
