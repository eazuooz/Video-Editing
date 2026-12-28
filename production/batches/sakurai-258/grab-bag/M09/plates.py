from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=15 else 10 for i in range(1,16)}
TITLES=["방금 그거 봤어요?","출근하는 길이 사라졌습니다","좋아진 점부터 볼까요?","일할 자리가 있나요?","같은 화면을 보고 있나요?","화면이 도착하는 시간","점심시간 한 판","먼저 해결할 수 있는 것","지원 요청은 어디에 하나요?","받는 사람이 고릅니다","누구에게는 책상보다 이게 먼저","한 곳에서 주문한 이유","개발이 끝날 때까지","어디서 막혔는지 다시 묻기","처음 질문으로 돌아가면"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


from PIL import Image

def game(f,n,k,u,grab):
    if n==5:
        shot=grab('peach',24)
        for j,x in enumerate((70,1003)):
            f.pic(x,245,848,477,shot,FULL)
            if j and k>=2:
                patch=f.im.crop((x,245,x+848,722))
                patch=Image.blend(patch,Image.new('RGB',patch.size),.56)
                f.im.paste(patch,(x,245))
            label='기준 화면' if not j else ('같은 순간' if k<2 else '설명용으로 어둡게 조정')
            f.text(x+424,794,label,40,G if not j else Y)
        return
    if n==1:at=22.8+min(1,2*u)*1.2 if k==0 else 24
    elif n==7:at=21.5+(k+u)*1.75
    elif n==13:at=26+min(2.5,(k+u)*.9)
    else:at=23+min(1,u*2.4) if not k else 24
    f.pic(368,171,1184,666,grab('peach',at),FULL)
    if (n==1 and k in (1,2)) or (n==15 and k==1):
        f.dot(1310,461,Y,116,True)
        f.text(1723,422,'이 순간',40,Y)
        f.arrow(1649,451,1447,454,Y,7)

def room(f,n,k,u,grab):
    pos=k+u
    if n==2:at=22+pos*3.25
    elif n==3:at=2+pos*2
    elif n==9:at=31+pos
    else:at=38.4+pos*.9
    if n in (2,4):
        f.pic(368,171,1184,666,grab('room',at),FULL)
        if n==4 and k==0:
            f.dot(814,669,Y,149,True)
        if n==2 and k==0:
            f.text(181,220,'2020년 4월',36,Y)
        return
    f.pic(67,226,992,558,grab('room',at),FULL)
    labels={3:['통근 시간','방 온도','식사','빠진 물건은?'],
            9:['별도 예산','재택 장비','신청 대상은?','개발팀 전체'],
            11:['필요한 물건','거치대와 칸막이','카메라와 헤드셋, 매트','집마다 다른 선택']}
    for i in range(k+1):
        y=292+i*148
        f.dot(1167,y,G if k==i else M,11)
        f.text(1226,y,labels[n][i],40,WHITE if i==k else M,'l')

def remote(f,n,k,u):
    if n==6:
        for i,word in enumerate(('음성','화면')):
            y=394+i*256
            f.text(187,y,word,46,WHITE)
            f.line(454,y,1624,y,GRID,8)
            f.dot(454,y,M,13)
            f.dot(1624,y,M,13)
            ratio=min(1,max(0,(k-1+u)/(.95 if i==0 else 1.88)))
            x=454+round(1170*ratio)
            if i:f.d.rounded_rectangle((x-62,y-38,x+62,y+38),9,fill=BG,outline=Y,width=6)
            else:f.dot(x,y,G,33)
        f.text(454,237,'보낸 사람',39,M)
        f.text(1624,237,'받는 사람',39,M)
        f.text(960,803,'전달 시점의 차이를 가정한 예시',38,Y)
        return
    if n in (8,14):
        if n==14 and k<2:
            f.text(960,338,'당시 디렉터 개인의 추정',56,WHITE)
            f.text(960,530,'생산성 약 30% 감소',85,Y)
            f.text(960,708,'한 프로젝트를 이끌며 느낀 변화',43,M)
            return
        for j,(title,item) in enumerate((('사서 보낼 물건','책상   ·   의자   ·   모니터'),('같이 정할 시간','대전 테스트'))):
            x=530+j*860
            f.text(x,289,title,48,G if not j else Y)
            f.d.rounded_rectangle((x-360,439,x+360,673),24,outline=GRID,width=6)
            if n==14 or k>=j+2:f.text(x,553,item,43,WHITE)
        if n==14:f.text(960,807,'오늘은 어디서 기다렸나요?',48,Y)
        return
    if n==10:
        f.text(960,240,'각자 필요한 크기를 고릅니다',46,WHITE)
        for j,width in enumerate((260,425)):
            x=564+j*789
            f.line(x-width//2,419,x+width//2,419,G,22)
            for off in (-width//2+22,width//2-22):
                f.line(x+off,429,x+off,555,G,13)
        for j,l in enumerate(('제품 링크','소라 주문','집으로 배송','개인 소유')):
            if j>k:break
            x=315+j*433
            if j:f.arrow(x-290,741,x-155,741,M,6)
            f.text(x,741,l,41,Y)
        return
    for i in range(3):
        y=301+i*199
        f.text(311,y,('개발사','협력사','외부 인력')[i],43,WHITE)
        if k<1:continue
        if k<3:
            f.arrow(504,y,741,y,M,7)
            f.text(950,y,'각자 신청',42,M)
            if k==2:f.text(1511,y,'소유와 관리 확인',39,Y)
        else:
            f.arrow(505,y,795,501,G,6)
    if k==3:
        f.text(1000,501,'소라가 구매',48,G)
        f.arrow(1201,501,1382,501,Y,8)
        f.text(1573,501,'개인 소유',46,Y)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==15 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (1,5,7,13,15):
        f=Frame(TITLES[n-1],'대전 실황   ·   관찰 예시')
        game(f,n,k,u,grab)
    elif n in (2,3,4,9,11):
        f=Frame(TITLES[n-1],'유니티로 만든 예시 공간')
        room(f,n,k,u,grab)
    else:
        f=Frame(TITLES[n-1],'예시' if n==6 else '재택근무 사례')
        remote(f,n,k,u)
    return f.im
