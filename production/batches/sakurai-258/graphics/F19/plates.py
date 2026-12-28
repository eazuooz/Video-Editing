"""GR19. Keep pose time, silhouette and wardrobe versions locked to the same frames."""
from early import CaptureFrame as Frame,G,M,Y,WHITE,clamp

REFERENCE_SECONDS={f"{i:02}":sec for i,sec in enumerate(
    (14,16,16,16,15,15,15,15,16,16,16,16,18,10),1)}
CUE_FRAMES={}
HEAD=["이 사람은 어디에 왔을까?","옷을 다 입혔는데 왜 낯설까?","사라진 모자와 가방","다음 옷에도 남길 것","바깥선에 남는 특징","강조는 크기의 차이에서","멀리 있는 동료 찾기","누군지는 알겠는데 뭘 할까?","빈틈이 알려 주는 행동","그림자 세 개를 읽어 보세요","같은 가방, 다른 목적","플레이어가 서 있는 자리","다음 시안을 고르는 질문","다시 처음 그림자로"]
COUNTS=[4,4,4,4,4,4,4,4,4,4,4,4,5,3]
WIDE=(0,0,1920,1080)
PORTRAIT=(420,0,1500,1080)


def audio_windows(scene):
    return ()


def time_at(s,t):
    n=COUNTS[int(s)-1]
    starts=CUE_FRAMES.get(s) or [round(j*60*REFERENCE_SECONDS[s]/n) for j in range(n)]
    k=sum(round(t*60)>=a for a in starts[1:])
    return k,max(0,t-starts[k]/60)


def pair(f,left,right,words):
    for x,tint,img,label in zip((508,1412),(Y,G),(left,right),words):
        f.text(x,201,label,38,tint)
        f.pic(x-424,246,848,514,img,(69,0,1851,1080))


def one(f,image,title):
    f.pic(408,169,1104,621,image,WIDE)
    f.text(960,836,title,38)


def grounded(f,image,x,y,w,h,*,seated=False,close=False):
    # Crops keep the same pixel scale in the three-way comparison. Feet land
    # at y=987, but the seated clip's support point is y=635..640 in the take.
    rect=(287,54,1574,835) if close else PORTRAIT
    left,top,right,bottom=rect
    contact=638 if seated else 987
    floor=y+round(h*(contact-top)/(bottom-top)) if close else y+round(h*987/1080)
    offset=floor-y-round(h*(contact-top)/(bottom-top))
    paper=image.getpixel((0,0))
    f.d.rectangle((x,y,x+w-1,y+h-1),fill=paper)
    f.pic(x,y+offset,w,h-offset,image,(left,top,right,top+round((h-offset)*(bottom-top)/h)))
    # Keep the support under the contact edge, outside the silhouette.
    f.line(x+12,floor+4,x+w-12,floor+4,'#ccb999',3)
    cx=x+round(w*((914 if seated else 970)-left)/(right-left))
    r=round(w*(151 if seated else 108)/(right-left))
    f.line(cx-r,floor+4,cx+r,floor+4,'#a48a66',5)


def lineup(f,images,labels,*,actions=False):
    for j,(image,label) in enumerate(zip(images,labels)):
        x=380+580*j
        if actions:
            grounded(f,image,x-269,220,538,538,seated=j==1)
        else:
            f.pic(x-269,220,538,538,image,PORTRAIT)
        f.text(x,187,label,33,G if j==1 else Y)


def wardrobe(f,s,k,t,tau,take):
    sec=t%4
    if s=='01':
        one(f,take(1,sec),'손에 무엇을 들고 있을까요?' if k<3 else '알아본 단서를 기억해 두세요.')
    elif s=='02':
        if k<2:
            one(f,take(0,sec),'카메라를 든 여행객')
        else:
            pair(f,take(0,sec),take(11,sec),('익숙한 차림','같은 옷과 얼굴'))
            f.note('옷의 무늬는 그대로인데, 무엇이 달라졌나요?')
    elif s=='03':
        pair(f,take(11,sec),take(0,sec),('잠깐 나온 이웃?','길을 나선 여행객?'))
        if k>=2:
            # The brim and rucksack are stable inside these two envelopes.
            cx,cy,rad=(1428,363,55) if k==2 else (1382,455,72)
            f.d.ellipse((cx-rad,cy-rad,cx+rad,cy+rad),outline='#c64322',width=7)
        f.note(('두 사람의 얼굴을 비교해 보세요.','바뀐 건 모자와 가방입니다.','이마 앞에 길게 나온 모자챙','등 뒤로 툭 튀어나온 가방')[k])
    elif s=='04':
        pair(f,take(1,sec),take(0,sec),('다음 옷에 남길 모양','그 안을 채울 색과 무늬'))
        f.note('모자와 가방 중 어느 쪽이 더 먼저 보이나요?')
    elif s=='05':
        pair(f,take(0,sec),take(1,sec),('색과 무늬','실루엣'))
        f.note('모자챙의 끝을 양쪽에서 찾아보세요.')
    elif s=='06':
        lineup(f,[take(i,sec) for i in (10,5,1)],('기본 차림','모자','모자와 가방'))
        f.note('두 번째는 모자챙, 세 번째는 가방을 눈으로 따라가 보세요.')
    else:
        # At a distance the face should be hard to see. All three share a baseline.
        small=clamp((t-.3)/1.4)
        if k==3:
            small*=1-clamp(tau/1.1)
        d=round(464-293*small)
        f.d.rectangle((86,203,1834,705),fill='#f1e5cc')
        for j,shot in enumerate((10,1,10)):
            x=384+j*576
            f.pic(x-d//2,704-d,d,d,take(shot,sec),PORTRAIT)
            if k==3 and j==1:
                f.line(x-76,724,x+76,724,G,6)
                f.text(x,180,'여행객',32,G)
        f.note('모자를 쓴 친구는 어디 있을까요?' if k<3 else '작은 화면에도 모자와 짐은 남습니다.')


def action(f,s,k,t,tau,take):
    sec=t%4
    if s=='08':
        angle=min(239/60,max(0,tau if k==2 else 4 if k==3 else 0))
        pair(f,take(2,angle),take(3,angle),('카메라만 이동','같은 순간의 외곽선'))
        f.note('인물의 자세는 같습니다. 렌즈 쪽을 보세요.')
    elif s=='09':
        pair(f,take(3,0),take(3,239/60),('앞에서 보이는 모양','옆에서 보이는 모양'))
        if k>=2:
            f.d.ellipse((1420,326,1544,450),outline='#c64322',width=7)
        f.note('카메라와 턱 사이의 빈틈을 살펴보세요.')
    elif s in ('10','11','14'):
        color=s=='11'
        shots=(0,6,8) if color else (1,7,9)
        labels=('사진 준비','지도 보기','걸어가기') if color else ('첫 번째','두 번째','세 번째')
        lineup(f,[take(i,sec) for i in shots],labels,actions=True)
        f.note({'10':'사진을 찍으려는 사람과 길을 찾는 사람을 골라 보세요.',
                '11':'같은 여행객이라도 행동은 달라집니다.',
                '14':'누구인지, 무엇을 하는지 확인하세요.'}[s])
    elif s=='12':
        phase=239/60*(1-clamp(tau/3)) if k==1 else (239/60 if k==0 else 0)
        pair(f,take(2,phase),take(3,phase),('플레이어가 보는 모습','플레이어가 읽는 윤곽'))
        f.note('관객이 캐릭터를 어디서 만나는지 먼저 정합니다.')
    elif s=='13':
        for x,i,label in ((508,6,'가지고 있는 짐'),(1412,7,'지도를 바라보는 자세')):
            f.text(x,201,label,38,Y if i==6 else G)
            grounded(f,take(i,sec),x-424,246,848,514,seated=True,close=True)
        f.note('길을 잃었다는 느낌이 전해지나요?')


def render(scene,progress,grab):
    t=round(progress*REFERENCE_SECONDS[scene]*60)/60
    k,tau=time_at(scene,t)
    f=Frame(HEAD[int(scene)-1],'얌얌코딩  ·  유니티 여행객 시연')

    def take(i,sec):
        return grab('poses',4*i+min(239/60,max(0,sec)))

    if scene<='07':
        wardrobe(f,scene,k,t,tau,take)
    else:
        action(f,scene,k,t,tau,take)
    return f.im
