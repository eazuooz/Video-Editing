from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=25 else 10 for i in range(1,26)}
TITLES=["얼굴부터 보여 줄까요?","새 얼굴을 알리는 한 편","모험을 끝내고 받는 선물","내가 열기 전에 친구가 보내 줬다면","공유하면 오히려 좋아지는 장면","기대하게 만들고 직접 확인시킵니다","누가 어떤 순서로 보일까","등장을 맡길 사람","한 줄로 서로 다른 그림을 떠올린다면","스토리보드에서 정하는 것","그림에 시간을 넣으면","입체로 바꿔 봐야 알 수 있는 것","배경까지 전부 입체여야 할까요?","가까이 볼 때 필요한 것","같은 얼굴에 빛을 바꾸면","소리는 어디에 붙이면 좋을까요?","게임에서 되는 동작을 담을 차례","같은 회전을 앞과 옆에서","크게 잡으면 어디부터 잘릴까요?","상대도 함께 보여 주세요","박자를 어디에 맞출까요?","세 컷을 이어 보겠습니다","공개 전에 누가 확인할까요?","한 장면을 같이 기다리는 사람들","기대와 확인을 한 장면씩"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

PAPER=(243,230,192)
INK=(40,54,65)
RED=(202,68,50)
STEEL=(125,158,170)
CAPE=(626,478,1362,892)
EYES=(790,260,1238,512)
SPIN=(258,72,1822,952)
FACE=(507,60,1515,627)
SHOTS=((41.58,CAPE),(61.2,EYES),(46.03334,SPIN))
NAMES=('빨간 망토','투구 안의 눈','검 끝까지')

def sketch(f,x,y,w,i):
    # Storyboard thumbnails drawn in the same 16:9 frame.
    def p(a,b):return x+round(w*a/480),y+round(w*b/480)
    d=f.d
    def seg(a,b,c,e,colour=INK,t=5):
        d.line((*p(a,b),*p(c,e)),fill=colour,width=max(1,round(w*t/480)))
    def poly(points,fill):
        shape=[p(a,b) for a,b in points]
        d.polygon(shape,fill=fill)
        d.line(shape+shape[:1],fill=INK,width=max(2,round(w*4/480)),joint='curve')
    def oval(a,b,c,e,colour):
        d.ellipse((*p(a,b),*p(c,e)),fill=colour,outline=INK,width=round(4*w/480))
    d.rectangle((*p(0,0),*p(480,270)),fill=PAPER)
    if i==0:
        for a in (20,55,88,411,431,456):
            seg(a,233,a-12,36,STEEL,2)
        poly([(157,30),(198,9),(303,14),(349,70),(370,233),(304,227),(261,252),(214,241),(135,250),(124,207)],RED)
        for a in (187,245,288):
            seg(a,73,a+round(.35*(a-244)),220,INK,3)
        seg(150,47,323,44,PAPER,6)
    elif i==1:
        poly([(32,53),(128,13),(385,31),(446,104),(406,220),(235,259),(53,205)],STEEL)
        poly([(45,99),(150,115),(410,87),(396,167),(245,216),(89,188)],PAPER)
        for a in (172,335):oval(a-16,124,a+12,163,INK)
        for a in (135,205,275):seg(a,42,a+5,80,INK,11)
    else:
        seg(14,239,461,239,STEEL,3)
        poly([(99,89),(172,102),(132,225),(39,203)],RED)
        seg(128,159,100,234,INK,25)
        seg(141,160,162,232,INK,25)
        oval(95,88,164,187,STEEL)
        oval(91,24,174,105,STEEL)
        seg(127,66,176,71,INK,15)
        seg(126,116,218,139,INK,20)
        seg(225,110,219,161,INK,11)
        poly([(227,126),(408,125),(452,135),(402,146),(227,145)],STEEL)
    for a,b,t,j in ((4,4,1,1),(476,4,-1,1),(4,266,1,-1),(476,266,-1,-1)):
        seg(a,b,a+28*t,b)
        seg(a,b,a,b+25*j)

def frames(f,n,k,u,grab,local):
    if n in (7,10):
        for j,(sec,crop) in enumerate(SHOTS):
            x=113+j*577
            if n==7:f.pic(x,314,542,305,grab('knight',sec),crop)
            else:sketch(f,x,314,542,j)
            f.text(x+271,246,f'{j+1:02}   '+NAMES[j],44,Y if j<=k else M)
            if k>=2:f.line(x,661,x+541,661,(R,Y,G)[j],8)
        if k==3:f.text(960,791,'망토 한 번    →    시선 붙잡기    →    긴 검의 움직임',42,G)
        return
    if n==11:
        ticks=(18,14,26) if k==1 else (31,73,54)
        elapsed=min(local,sum(ticks)-1) if k in (1,2) else 0 if k==0 else 103
        i=int(elapsed>=ticks[0])+int(elapsed>=sum(ticks[:2]))
        sketch(f,512,182,896,i)
        f.text(960,737,('그림 세 장','짧게   ·   눈은 14프레임','눈에 머물기   ·   73프레임','애니매틱   ·   움직임과 길이를 미리 확인')[k],39,Y)
        a=324
        for j,duration in enumerate(ticks):
            b=a+round(1272*duration/sum(ticks))
            f.line(a,821,b-7,821,(R,Y,G)[j],25)
            a=b
        xx=324+round(elapsed*1272/sum(ticks))
        f.line(xx,795,xx,846,WHITE,6)
    elif n==13:
        f.text(960,230,'식당 배경을 겹치는 방법   ·   원리도',39,M)
        d=f.d
        d.rectangle((410,307,1510,762),fill=(84,63,60))
        for a in range(6):
            xx=439+a*177
            d.rectangle((xx,342,xx+150,544),fill=PAPER)
            seg=xx+75
            f.line(seg,342,seg,544,INK,5)
            f.line(xx,438,xx+150,438,INK,5)
        d.rectangle((410,590,1510,628),fill=(192,119,73))
        if k>=2:
            x=860+round(210*u) if k==2 else 1070
            d.ellipse((x-166,691,x+127,715),fill=INK)
            # A simple depth cue for the foreground object.
            for h in range(95,0,-1):
                c=tuple(round(a*(1-.39*h/95)) for a in (112,220,195))
                dx=round((95-h)*-.31)
                f.dot(x+dx,595+dx,c,h)
        f.text(960,829,('고정된 구도','한 장의 배경','움직이는 앞쪽 물체','평면 배경과 입체 물체')[k],41,G)

def ranger(f,n,k,u,grab):
    if n in (9,14,15,18,19):
        shots={
          9:((61.2,FULL),(61.2,EYES)),
          14:((61.2,FULL),(61.2,FACE)),
          15:((57.2,FACE),(61.2,FACE)),
          18:((40+min(2.03334,u*2.55) if k==0 else 42.03334,SPIN),(44+min(2.03334,u*2.55) if k==0 else 46.03334,SPIN)),
          19:((46.03334,(620,220,1388,652)),(46.03334,SPIN))}
        titles={9:('공간과 함께','눈 가까이'),14:('전체 모습','얼굴 가까이'),15:('그늘진 얼굴','빛을 받은 얼굴'),18:('앞쪽   18°','옆쪽   87°'),19:('칼끝 잘림','검 끝까지')}
        for i,(sec,crop) in enumerate(shots[n]):
            x=106+i*891
            f.pic(x,298,816,459,grab('knight',sec),crop)
            f.text(x+408,232,titles[n][i],44,(WHITE,Y)[i])
        if n==18 and k:f.text(960,824,'회전 시작 후 122프레임   ·   같은 순간',37,G)
        if n==19 and k:f.line(912,310,912,747,R,7)
        return
    if n==16:
        sec=(52.1+1.18*u,53.28,53.28,52.1+1.18*u)[k]
        f.pic(446,180,1028,578,grab('knight',sec),(262,125,1662,912))
        f.line(380,829,1510,829,GRID,9)
        xx=380+round(800*(sec-52.1))
        f.line(xx,796,xx,854,Y,7)
        f.text(1546,821,'소리 위치',36,M,'l')
        return
    if n==21:
        for i in range(2):
            y=349+i*335
            contact=(8,12)[i]
            tick=round(24*u) if k in (0,2) else 12
            sec=46.03334+(tick-contact)/60
            f.pic(132,y-155,544,306,grab('knight',sec),SPIN)
            f.text(1203,y-96,('박자 사이','박자에 맞춤')[i],40,Y if i else WHITE)
            f.line(801,y+62,1681,y+62,GRID,5)
            for t in range(0,25,6):
                x=801+round(880*t/24)
                f.line(x,y+8,x,y+104,WHITE,5)
            f.dot(801+round(880*contact/24),y+62,Y if not i else G,20)
            if k in (0,2):f.line(801+round(880*tick/24),y-25,801+round(880*tick/24),y+135,G,7)
        return
    seq={
     1:((40,SPIN),(61.2,FACE),(41.58,CAPE),(41.58,SPIN)),
     6:((41.58,SPIN),(61.2,FACE),(61.2,EYES),(44+u*3.3,SPIN)),
     12:(SHOTS[0],SHOTS[1],SHOTS[2],(44+u*3.6,SPIN)),
     22:(SHOTS[0],SHOTS[min(2,int(3*u))],(44+3.4*u,SPIN),SHOTS[2]),
     25:(SHOTS[0],(44+3.4*u,SPIN))}
    sec,crop=seq[n][k]
    f.pic(376,184,1168,657,grab('knight',sec),crop)

def events(f,n,k):
    info={
      3:('아공의 사자',('모험 시작','직접 진행','새로운 만남')),
      4:('공개 시점이 앞당겨지면',('온라인에서 봄','직접 진행','이미 본 장면')),
      5:('참전 소식',('공개','공유','함께 기대')),
      24:('공식 모음에서 볼 것',('첫 단서','정체 공개','실제 동작'))}
    title,labels=info[n]
    f.text(960,265,title,51,Y)
    for j,label in enumerate(labels):
        x=384+576*j
        c=(R if n==4 else G) if k>=j else M
        if j<2:f.arrow(x+188,520,x+389,520,c,7)
        f.text(x,519,label,45,c)
        if k>=j:f.line(x-147,605,x+147,605,c,7)
    if n==4 and k==3:f.text(960,763,'친구가 보내 준 장면을 뒤늦게 만납니다.',39,WHITE)
    if n==5 and k==3:f.text(960,763,'같은 날 함께 볼 수 있는 소식',39,WHITE)

def play(f,n,k,u,grab):
    if n in (2,8,23):
        sec=(2.5+u*2.5,5,5,3.5)[k] if n==2 else (4.5+min(.5,u),5,5,5)[k] if n==8 else 3.5
        f.pic(407,169,1106,622,grab('smash',sec),FULL)
        if n==8 and k<=1:
            f.d.rounded_rectangle((410,544,673,784),12,outline=Y,width=5)
        caption={2:('선수 선택 화면','새로 합류한 선수','대난투 X   ·   초기 시도','3DS · Wii U   ·   개별 참전 영상'),
                 8:('호무라  Pyra     ·     히카리  Mythra','호무라와 히카리','구성   ·   모노리스 소프트','원작의 연출 경험'),
                 23:('다양한 작품의 인물들','표정과 반응','권리자 확인','공개 전 함께 검토')}[n][k]
        f.text(960,842,caption,42,Y)
    else:
        sec=(27.5+2.6*u,29.5,27.5+2.6*u,29.5)[k] if n==17 else (29.5,28.2+u*1.9,30.1,30.1+u*1.5)[k]
        crop=(0,195,736,609) if n==20 and k==0 else FULL
        f.pic(359,180,1202,676,grab('peach',sec),crop)
        if n==20 and k==2:
            # Compare the two fighters after the knockback, beyond the smoke trail.
            f.line(475,305,1343,305,BG,13)
            f.arrow(1343,305,475,305,Y,7)
            for x,label in ((475,'밀려난 쪽'),(1343,'공격한 쪽')):
                f.line(x,297,x,368,Y,5)
                f.d.rounded_rectangle((x-105,209,x+105,274),10,fill=BG)
                f.text(x,241,label,34,WHITE)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==25 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (1,6,7,9,12,14,15,16,18,19,21,22,25):
        f=Frame(TITLES[n-1],'유니티   ·   기사 공개 시안')
        if n==7:frames(f,n,k,u,grab,t-starts[k])
        else:ranger(f,n,k,u,grab)
    elif n in (10,11,13):
        f=Frame(TITLES[n-1],'스토리보드' if n==10 else '그림과 시간' if n==11 else '구성 예시')
        frames(f,n,k,u,grab,t-starts[k])
    elif n in (2,8,17,20,23):
        f=Frame(TITLES[n-1],'얼티밋   ·   게임 화면')
        play(f,n,k,u,grab)
    else:
        f=Frame(TITLES[n-1],'원리도')
        events(f,n,k)
    return f.im
