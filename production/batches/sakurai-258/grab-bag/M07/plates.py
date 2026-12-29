from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=12 else 10 for i in range(1,13)}
TITLES=["이 많은 캐릭터를 누가 만들었을까?","계약을 위해 세운 회사","회사 하나와 제작팀 하나","숫자 하나를 정하는 일","팀을 꾸리면 따라오는 일","독립해서도 출근합니다","개발비가 들어오는 날","출시하고 팔려야 들어오는 돈","출시 직전에 멈춘다면","왜 이런 부담을 떠안을까?","작게 남기로 한 선택","내일도 만들 수 있으려면"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


def gameplay(f,n,k,u,grab):
    if n==1:
        if k<2:
            # Keep the two solid portraits in view on either side of the cursor change.
            at=8.04 if not k else (8.04 if u<.3 else 8.62+.5*(u-.3)/.7)
            f.pic(355,172,1216,684,grab('hero',at),FULL)
            if k==1:f.d.rounded_rectangle((362,609,674,826),17,outline=Y,width=7)
        else:
            f.pic(80,214,1024,576,grab('hero',9.12),FULL)
            f.text(1477,270,'게임을 함께 만드는 사람들',40,WHITE)
            for j in range(5):person(f,1197+j*140,400,G)
            if k==2:
                f.text(1477,636,'모두 한 회사 직원일까?',49,Y)
            else:
                f.line(1161,514,1793,514,GRID,5)
                f.text(1477,626,'소라의 제작 직원',41,M)
                f.text(1477,718,'직접 채용은 드물었어요',47,Y)
        return
    if n==3:
        at=11.58+.36*u if not k else 37.9+.61*u
        f.pic(80,218,976,549,grab('hero',at),FULL if not k else (0,28,1536,892))
        for j,(role,name) in enumerate((('발매','닌텐도'),('위탁 개발','반다이 남코 스튜디오'),('디렉터 소속','유한회사 소라'))):
            if k<=j:break
            f.text(1155,258+j*186,role,33,M,'l')
            f.text(1155,326+j*186,name,50,WHITE,'l')
        f.text(568,822,'슈퍼 스매시브라더스 얼티밋',38,G)
        return
    if n==4:
        at=(29.5,29.5+1.6*min(1,u*1.3),31.12,31.12)[k]
        f.pic(370,178,1184,666,grab('hero',at),FULL)
        if k>0:
            for y,h,c,word in ((243,45,G,'난이도'),(712,41,Y,'점수')):
                f.d.rounded_rectangle((814,y-h,1110,y+h),15,outline=c,width=6)
                f.text(1706,y,word,38,c)
                f.arrow(1584,y,1130,y,c,5)
        return
    if n==6:
        at=44.5+min(4.5,(k+u)*1.4)
        f.pic(368,177,1184,666,grab('hero',at),FULL)
        if k==3:f.d.rounded_rectangle((374,701,1544,837),12,outline=Y,width=5)
        return
    at=72.45+.68*u if k==0 else 81.5+min(3,(k-1+u)*1.65)
    f.pic(368,177,1184,666,grab('hero',at),FULL)

def person(f,x,y,c):
    f.dot(x,y-31,c,26)
    f.d.rounded_rectangle((x-38,y+4,x+38,y+61),17,fill=c)

def team(f,n,k):
    if n==2:
        f.d.rounded_rectangle((158,321,754,650),22,outline=G,width=6)
        f.text(456,422,'유한회사 소라',53,WHITE)
        person(f,456,534,G)
        if k>=1:f.text(456,735,'일본의 회사 형태',35,M)
        if k==3:
            f.d.rounded_rectangle((1166,321,1762,650),22,outline=Y,width=6)
            f.text(1464,422,'함께 만드는 회사',49,WHITE)
            for j in range(3):person(f,1344+j*120,534,Y)
            f.line(754,496,1166,496,WHITE,6)
            f.text(960,423,'계약',43,Y)
    else:
        for j in range(4):person(f,535+j*270,353,(G,G,Y,Y)[j])
        f.text(940,216,'동료 네 명이 독립했다면',47,WHITE)
        if k==0:return
        for j,label in enumerate(('제작','운영')):
            x=235+800*j
            f.text(x,553,label,46,G if not j else Y,'l')
            f.text(x,643,('난이도와 보상을 설계','급여와 다음 일감을 준비')[j],39,WHITE,'l')
        f.line(237,742,1697,742,GRID,39)
        pivot=1279 if k<2 else 964 if k==2 else 681
        f.line(237,742,pivot,742,G,39)
        f.line(pivot,742,1697,742,Y,39)
        f.text(964,827,'한정된 시간',35,M)

def calendar(f,n,k):
    cancelled=n==9
    show_bottom=n>=8
    for j,label in enumerate(('첫 달','다음 달','그다음 달','출시','판매')):
        x=655+249*j
        if cancelled and j>=3:
            if j==3:f.text(x,284,'취소',40,R)
            continue
        f.text(x,284,label,39,M if j<3 else WHITE)
        f.line(x,334,x,707,GRID,4)
    for i,label in enumerate(('월별 개발비','판매 연동 보수')):
        y=430+i*203
        if i and not show_bottom:break
        if n==7 and k==0:break
        f.text(144,y,label,43,WHITE,'l')
        f.line(541,y,1387 if cancelled else 1753,y,GRID,6)
        for j in range(3):
            x=655+249*j
            if i:
                if n==8 and k==0:continue
                f.line(x-20,y,x+20,y,M,7)
            else:f.dot(x,y,G,24)
        if i and not cancelled and (n>8 or k==3):
            f.dot(1651,y,Y,25)
    if cancelled:
        f.line(1402,335,1402,709,R,7)
        if k>=2:f.text(1654,635,'보수 없음',39,R)
    f.dot(148,196,G,12)
    if show_bottom:f.dot(181,196,Y,12)
    f.text(215,196,'지급 시점 예시',31,M,'l')
    if n==12:
        f.text(960,805,'출시 전까지 누가 비용을 낼까요?',50,Y)
    elif n==10:
        f.text(960,805,('출시 뒤에 생기는 판매 수입','판매 위험을 나눈 선택','매달 준비할 급여','출시를 기다리는 비용')[k],48,Y)
    else:
        f.text(960,805,{7:'예시 A   ·   계약한 날짜에 지급',8:'예시 B   ·   당시 디렉터 개인의 경험',9:'출시까지 가지 못했다면'}[n] if (n!=7 or k) else '가상의 개발 일정',39,M)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==12 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (1,3,4,6,11):
        f=Frame(TITLES[n-1],'슈퍼 스매시브라더스 얼티밋')
        gameplay(f,n,k,u,grab)
    elif n in (2,5):
        f=Frame(TITLES[n-1],'유한회사 소라' if n==2 else '가상 사례')
        team(f,n,k)
    else:
        f=Frame(TITLES[n-1],'지급 방식 비교' if n!=12 else '정리')
        calendar(f,n,k)
    return f.im
