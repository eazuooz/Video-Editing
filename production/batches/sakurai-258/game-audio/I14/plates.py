"""I14. The blind opening and the scene reveal share the same three cues."""
from early import CaptureFrame as Frame,G,M,Y,WHITE,GRID,R

REFERENCE_SECONDS={f"{i:02}":sec for i,sec in enumerate(
    [25,16,17,20,16,25,17,26,17,21,26,17,10],1)}
CUE_FRAMES={}
FULL=(0,0,1920,1080)
CUTS={'01':510,'04':240,'06':480,'08':510,'11':480}
SOLO_AUDIO_SCENES=tuple(CUTS)
PRESERVE_DYNAMICS=SOLO_AUDIO_SCENES
LISTENING_TRIM_DB={'04':-3}
TITLES=["소리만 듣고 장면이 떠오르나요?","좋아하는 게임의 소리가 아쉬웠나요?","거친 그림도 오래 기억에 남죠","짧은 잡음도 기억에 남을까요?","이 소리 하나로 손이 움직인다","방을 기억하게 만든 건 어떤 소리였나요?","좋은 소리를 고르는 기준","머릿속에 그린 장면과 같았나요?","가장 먼저 떠오르는 순간","밖에서 소리를 끄고 한다면","먼저 소리를 끄고 저장해 볼게요","같은 장면에 소리가 돌아오면","여러분의 명작에는 어떤 소리가 남았나요?"]
COUNTS=[4,3,4,3,4,4,4,4,4,4,4,3,2]
SHOTS=(('quake',36,150,'모루를 치는 망치'),('impact',240,120,'수정에 닿는 화살'),('lofi',2340,240,'방 안의 저장 신호'))


def audio_windows(scene):
    start=0
    for sid,length in CUTS.items():
        if sid==scene:
            return (('quiz',0,length/round(60*REFERENCE_SECONDS[scene]),start/60,(start+length)/60),)
        start+=length
    return ()


def save(f,t):
    if not (60<=t<105 or 150<=t<195):return
    f.d.rounded_rectangle((764,650,1156,739),radius=12,fill=(13,29,24),outline=G,width=3)
    f.line(810,689,824,704,G,7)
    f.line(824,704,851,674,G,7)
    f.text(995,694,'저장 완료',37)


def quiz(f,t,k,grab,reveal):
    j=0 if t<150 else 1 if t<270 else 2
    pos=t-(0,150,270)[j]
    if reveal and t<510:
        name,start,length,label=SHOTS[j]
        f.pic(408,164,1104,621,grab(name,(start+pos)/60),FULL)
        if j==2:save(f,pos)
        f.text(960,837,label,36,(G,Y,WHITE)[j])
        return
    for i,(name,start,length,label) in enumerate(SHOTS):
        c=(G,Y,WHITE)[i]
        x=368+592*i
        if reveal:
            mark=(48,42,78)[i]
            f.pic(x-272,300,544,306,grab(name,(start+mark)/60),FULL)
            f.text(x,693,label,37,c if i==k or k>=3 else M)
            if i==k:f.line(x-270,619,x+270,619,c,8)
        else:
            f.dot(x,465,c,112,ring=True)
            f.text(x,465,str(i+1),78,c)
            if t<510 and j==i:
                f.line(x-186,669,x+186,669,GRID,10)
                f.line(x-186,669,x-186+round(372*pos/length),669,c,10)
            elif t>=(150,270,510)[i]:f.dot(x,669,c,15)
    if not reveal:f.text(960,804,'세 가지 소리를 듣고 장소나 행동을 떠올려 보세요',39)


def room(f,n,t,k,grab):
    if n in (11,12):
        pos=t%240 if t<480 or n==12 else max(0,t-498)%240
        f.pic(408,164,1104,621,grab('lofi',39+pos/60),FULL)
        save(f,pos)
        label=('무음  ·  저장 표시를 보세요' if t<240 else '소리 켜기  ·  같은 화면') if n==11 and t<480 else '저장 완료  ·  영상에 더한 실험용 표시'
        f.text(960,837,label,37)
    else:
        f.pic(408,164,1104,621,grab('lofi',12+t%240/60),FULL)
        label=('첫 번째' if t<240 else '두 번째')+'   ·   Morning Coffee   /   HoliznaCC0'
        if t>=480:label='음악과 장작 소리  ·  어느 쪽에 더 오래 머물고 싶나요?'
        if n==2:label='다시 떠오르는 나만의 장면'
        f.text(960,837,label,35)


def ideas(f,n,t,k):
    if n==4:
        if t<240:
            f.dot(960,473,G if t<120 else Y,124,ring=True)
            f.text(960,473,str(t//120+1),83)
            f.text(960,763,'짧은 소리 두 가지를 들어 보세요',37)
        else:
            f.text(543,359,'짧은 잡음',47,G)
            f.text(1377,359,'화살의 마찰음',47,Y)
            f.arrow(543,466,790,662,G,7)
            f.arrow(1377,466,1130,662,Y,7)
            f.text(960,767,'어떤 장면에 놓을까요?',39)
        return
    cards={7:('가장 좋아하는 소리','음악','버튼 소리'),
           9:('내가 제일 좋아했던 게임','처음 켰을 때','겨우 이겼을 때'),
           10:('밖에서 플레이할 때','소리를 끄고','주변이 시끄러워도'),
           13:('여러분의 게임에는 어떤 소리가 남았나요?','손이 먼저 기억하는 소리','장소를 떠올리게 하는 소리')}[n]
    f.text(960,263,cards[0],50)
    for i,x in enumerate((535,1385)):
        c=(G,Y)[i]
        f.arrow(960,358,x,536,c,7)
        f.text(x,644,cards[i+1],40,c)


def render(scene,progress,grab):
    n=int(scene)
    t=round(progress*REFERENCE_SECONDS[scene]*60)
    lead=CUTS[scene]+18 if scene in CUTS else 0
    starts=CUE_FRAMES.get(scene) or [lead+round(i*(60*REFERENCE_SECONDS[scene]-lead)/COUNTS[n-1]) for i in range(COUNTS[n-1])]
    k=sum(t>=m for m in starts[1:])
    f=Frame(TITLES[n-1],'얌얌코딩  ·  소리와 기억')
    if n in (1,8):quiz(f,t,k,grab,n==8)
    elif n in (2,6,11,12):room(f,n,t,k,grab)
    elif n in (3,5):
        pos=(t//2)%120
        f.pic(408,164,1104,621,grab('impact',4+pos/60),FULL)
        if n==5 and 38<=pos<79:f.dot(936,475,G,113,ring=True)
        f.text(960,835,'소리 하나를 넣는다면 어느 순간일까요?' if n==3 else '명중을 알리는 순간  ·  다음 발을 쏠 수 있는 신호',37)
    else:ideas(f,n,t,k)
    return f.im
