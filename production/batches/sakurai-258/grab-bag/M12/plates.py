from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=10 else 10 for i in range(1,11)}
TITLES=["오늘 딱 하나만 보낼 수 있다면","출시용 원본을 확정하는 순간","남겨 두고 온 것","완성된 게임을 들고 기차에 탄 사람","도착할 때까지 손에서 놓을 수 없는 것","끝을 그을 수 있는 자리","업데이트에 넣으려면","그래도 오늘은 끝낸 날","다음 게임을 켤 때","어디까지 완성했나요?"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


def effect(f,n,k,u,grab):
    if n==7 or (n==1 and k==3):
        for j,(stamp,title) in enumerate(((21.42,'불꽃과 잔광'),(29.23,'불꽃과 연기'))):
            x=64+915*j
            f.pic(x,269,876,493,grab('blast',stamp),FULL)
            f.text(x+438,202,title,39,M)
            if n==7 and k>=2:
                f.dot(x+459,481,R,20,True)
                f.dot(x+459,481,R,5)
            if n==7 and k>=3:
                f.arrow(x+609,393,x+492,463,Y,6)
        if n==7 and k>=2:f.text(960,827,'관찰용으로 같은 표식을 더한 화면',37,Y)
        return
    at=(20.1,20.1+min(1.69,u*1.92),28+min(1.90,u*2.02),28)[k] if n==1 else (
        (28+1.10*u,29.10+.54*u,29.64+.35*u,29.99+.37*u)[k] if n==3 else
        (20.1+.74*u,20.84+.16*u,21.0+.55*u,21.55+.45*u)[k])
    if n==9 and k==0:
        # Only slow the approach. Keep the bright impact short.
        at=20.1+.5*min(1,u/.88)+.24*max(0,(u-.88)/.12)
    f.pic(368,172,1184,666,grab('blast',at),FULL)

def train(f,n,k,u):
    f.text(960,231,'패미컴과 게임보이 시절의 일화',41,M)
    if n==4 and k<2:
        f.d.rounded_rectangle((532,411,1386,605),57,outline=G,width=9)
        for j in range(5):
            x=635+j*134
            f.d.rounded_rectangle((x,451,x+93,526),12,fill=GRID)
        f.line(398,631,1531,631,M,5)
        f.line(398,647,1531,647,M,5)
        f.text(960,770,'신칸센에 실은 게임',49,Y)
        return
    f.line(371,545,1538,545,GRID,11)
    f.dot(371,545,G,19)
    f.dot(1538,545,G,19)
    for x,city in ((371,'도쿄'),(1538,'교토')):f.text(x,636,city,47,WHITE)
    x=371+round(1167*(min(1,u*1.4) if k==3 else 0)) if n==4 else 1538
    f.d.rounded_rectangle((x-119,330,x+119,477),11,outline=Y,width=7)
    for p in range(8):
        f.line(x-84+24*p,478,x-84+24*p,507,Y,8)
    f.text(x,401,'ROM',46,Y)
    f.text(960,817,'게임을 담은 롬' if n==4 else '닌텐도 본사 또는 우지 공장',42,Y)

def decisions(f,n,k):
    if n==2:
        labels=('효과 선택','검사','출시용 원본','발매')
        for j,label in enumerate(labels):
            x=312+j*434
            if j and j<=k:f.arrow(x-272,511,x-164,511,M,6)
            if k>=j:
                f.d.rounded_rectangle((x-139,438,x+139,584),17,outline=G if j!=2 else Y,width=6)
                f.text(x,511,label,39,WHITE)
        if k>=2:f.text(1180,709,'마스터업',45,Y)
    elif n==6:
        for j,label in enumerate(('먼저 보낸 판','다른 언어판')):
            y=316+186*j
            f.text(329,y,label,44,WHITE)
            f.line(541,y,1185+350*j,y,G,12)
            f.dot(1185+350*j,y,Y,20)
        if k>=1:
            f.line(1185,232,1185,391,Y,7)
            f.text(1413,243,'원본 확정',37,Y)
        if k==3:
            f.text(327,748,'업데이트 가능',39,WHITE)
            f.line(541,748,1185,748,G,12)
            f.dot(1185,748,Y,20)
            f.arrow(1227,748,1656,748,M,7)
            f.text(1479,659,'다음 수정',39,M)
    else:
        f.text(960,290,'오늘 함께 마친 일',47,M)
        for j,label in enumerate(('고르기','확인하기','원본 완성')):
            if n==8 and k<2 and j>k:continue
            x=438+j*522
            f.dot(x,529,Y if j==2 else G,169,True)
            f.text(x,529,label,44,WHITE)
        if n==10 or k==3:f.text(960,817,'출시할 버전이 완성됐습니다',47,Y)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==10 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (1,3,7,9):
        f=Frame(TITLES[n-1],'유니티   ·   가상의 출시 선택')
        effect(f,n,k,u,grab)
    elif n in (4,5):
        f=Frame(TITLES[n-1],'실물 롬 전달')
        train(f,n,k,u)
    else:
        f=Frame(TITLES[n-1],'마스터업')
        decisions(f,n,k)
    return f.im
