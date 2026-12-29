from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=14 else 10 for i in range(1,15)}
TITLES=["벌써 다 읽으셨나요?","산 위에서 받은 선물","같은 속도로 읽히나요?","누르면 글자가 사라질까 봐","한 번 눌렀을 때와 두 번 눌렀을 때","표정과 몸짓이 따라오는 대화","어디서부터 다시 들려줄까?","말을 들으며 움직일 수도 있어요","지나간 말이 꼭 필요했다면","배속과 한 줄 넘기기는 다릅니다","처음엔 천천히, 다음엔 빠르게","소리를 끈 채로도 확인해 보세요","어느 문으로 가야 하죠?","읽는 사람에게 속도를 맡기기"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

PANEL='#1c3836'
A='북문은 닫혔어요. 등불이 켜진 동문으로 오세요.'
B='해가 지기 전에 도착해야 해요.'

def note(f,x,y,text,c=WHITE,w=1220):
    f.d.rounded_rectangle((x-w//2,y-66,x+w//2,y+66),20,fill=BG,outline=GRID,width=3)
    f.text(x,y,text,45,c)

def garden(f,n,t,k,u,grab):
    f.pic(340,165,1240,697,grab('gardenoverview',min(7.8,.1+t/65)),FULL)
    if n==4:
        note(f,960,761,A[:3+int((k+u)*6)] if k<2 else B,Y if k>=2 else WHITE)
        if k>1:note(f,1336,276,'한 번 눌렀는데…',R,425)
    elif n==13:
        note(f,960,761,A if k<2 else B)
        if k>=2:note(f,1305,251,'어느 문이었지?' if k==2 else '동문',Y,393)
    else:
        note(f,960,761,A)
        if k>=1 and n==11:note(f,1312,258,'동문',Y,301)


def gesture(f,k,u,grab):
    # Repeat the same Unity turn, once with the line, then with the replay choice.
    elapsed=((k%2)+u)/2
    read_at=.34
    sec=12.04+3.86*min(1,elapsed/.91)
    f.pic(124,201,662,640,grab('faces',sec),(402,0,1519,1080))
    f.text(1312,284,'동문으로 오세요.',67,WHITE)
    for i,(title,portion,color) in enumerate((
            ('읽기',min(1,elapsed/read_at),G),
            ('몸짓',min(1,elapsed/.91),Y))):
        y=459+126*i
        f.text(964,y,title,44,color)
        f.line(1080,y,1710,y,GRID,14)
        end=1080+round(630*portion)
        if end>1080:f.line(1080,y,end,y,color,14)
        f.dot(end,y,color,17)
    message='읽는 중' if elapsed<read_at else '글은 다 읽었어요' if elapsed<.91 else '몸짓도 끝났어요'
    if k==3:message='끝까지 보기   /   다음 대사로'
    note(f,1312,764,message,G if k==3 else WHITE,897)

def lines(f,n,k,u):
    if n==5:
        note(f,960,431,(A[:11] if k==0 else A if k<3 else B))
        for i,label in enumerate(('입력','떼기','다시 입력')):
            x=510+450*i
            f.dot(x,650,G if k>=i+1 else PANEL,47)
            f.text(x,772,label,45,M)
            if i<2:f.arrow(x+91,650,x+354,650)
        f.text(960,252,('나오는 중','끝까지 표시','읽고 나서','다음 문장')[k],48,Y)
    elif n==12:
        for i,(text,mute) in enumerate((('목소리','자막'),('자막','목소리'))):
            y=348+314*i
            f.text(399,y,mute+' 끔',42,M)
            note(f,1174,y,A if i else '말을 듣는 중',G if i else Y)
            if i==0:
                for j in range(32):
                    x=808+20*j
                    h=8+(j*j*7+round(u*60))%27
                    f.line(x,y+126-h,x,y+126+h,Y,7)
    else:
        for x,s in enumerate(('글자 완성','다음 문장','다시 보기')):
            mid=412+x*550
            note(f,mid,505,s,G if k==int(x==2) else WHITE,400)
            if x<2:f.arrow(mid+209,505,mid+338,505,Y)

def playhead(f,n,k,u):
    for i,lab in enumerate(('처음','다음 문장','마지막')):
        left=366+i*430
        f.d.rounded_rectangle((left,308,left+410,410),18,fill=PANEL)
        f.text(left+205,360,lab,43)
        if n==10 or k>=2:f.line(left,268,left,658,Y,5)
    if n==7:
        r=[.42,1.6,.42,1][k]
        f.text(173,542,'시작',44,M)
        f.line(366,542,1636,542,GRID,11)
        f.dot(round(366+430*r),542,G,22)
        note(f,960,774,('첫 문장','첫 단어를 놓침','시작 위치 표시','다음 말의 처음부터')[k],Y)
    else:
        for i,lab in enumerate(('배속','넘기기')):
            y=531+i*142
            f.text(282,y,lab,42,M,'r')
            f.line(366,y,1636,y,GRID,9)
            r=min(2.88,u*3.3) if i==0 else min(2,int(u*3.3))
            f.dot(round(366+430*r),y,G if i==0 else Y,22)

def road(f,n,t,k,u,grab):
    sec=min(11,.5+t/66) if n==8 else min(11,5+t/80)
    f.pic(230,186,1460,512,grab('path',sec),(190,221,1480,673))
    msg='앞으로 가세요.' if sec<4 else '모퉁이에서 위로.' if sec<7.2 else '오른쪽 문으로.'
    if n==8 or not k:note(f,960,786,msg,w=887)
    elif k==1:note(f,960,786,'어느 문이지?',M,811)
    else:note(f,960,786,'방금 안내   ·   오른쪽 문으로.',Y)

def gift(f,n,k,u,grab):
    if n==2:
        sec=(1.6,2.2,4.55,7.8)[k]+u*(.6,2.35,3.25,1.5)[k]
        f.pic(340,169,1240,698,grab('coat',sec),FULL)
    else:
        f.pic(84,304,865,416,grab('coat',6),(484,565,1440,1025))
        f.pic(971,304,865,416,grab('coat',9),(481,261,1436,721))
        f.text(516,221,'노인의 대화',42,M)
        f.text(1403,221,'방한복 획득',42,M)
        if k>=2:
            f.d.rectangle((1430,471,1686,526),outline=Y,width=5)
            f.text(1413,793,'추위에 견디는 효과',44,Y)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==14 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    tag='얌얌코딩  ·  대화 조작 예시'
    if n==6:tag='유니티 시연  ·  읽는 시간 예시'
    if n in (1,4,11,13):tag='언리얼 정원  ·  자체 대사'
    if n in (2,3):tag='야생의 숨결  ·  Archive 64'
    if n in (8,9):tag='유니티 시연  ·  길 안내'
    f=Frame(TITLES[n-1],tag)
    if n==6:gesture(f,k,u,grab)
    elif n in (1,4,11,13):garden(f,n,t,k,u,grab)
    elif n in (2,3):gift(f,n,k,u,grab)
    elif n in (5,12,14):lines(f,n,k,u)
    elif n in (7,10):playhead(f,n,k,u)
    elif n in (8,9):road(f,n,t,k,u,grab)
    return f.im
