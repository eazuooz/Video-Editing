from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=11 else 10 for i in range(1,12)}
TITLES=["분명히 고쳐 달라고 했는데","읽은 사람과 맡은 사람","캐릭터 한 명은 몇 가지 일일까요?","한 번 맞는 순간에도","바로 시작할 수 있는 일","끝난 일과 멈춘 일","다시 해 볼 수 있게 적으세요","같은 기록을 다음 사람에게","수정했다고 닫아도 될까요?","오늘 내 차례인 일 찾기","티켓을 열면 보여야 하는 것"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

PANEL='#182e32'
def card(f,x,y,w,s,c=G,sz=42):
    f.d.rounded_rectangle((x-w//2,y-50,x+w//2,y+50),16,fill=PANEL,outline=c,width=4)
    f.text(x,y,s,sz,c)

def contact(f,n,k,t,grab):
    stamp=min(106/60,.1+t/60)
    if n==4:stamp=min(1.7,stamp)
    if n==7:stamp=(.1,1.49,1.7,106/60)[k]
    if n==8:stamp=(1.5,106/60,106/60,106/60)[k]
    show=stamp>1.75
    large=(n==8 and k==1 or n==7 and k==3)
    for i,x in enumerate((180,1040)):
        crop=(342+i*910,365,642+i*910,630) if large else (147+i*925,270,777+i*925,817)
        f.pic(x,200,700,610,grab('box',stamp),crop)
        if large:
            cx=x+(325 if i==0 else 336)
            f.dot(cx,600,Y,73,True)
        f.text(x+350,841,('판정도 같이 흔들림','그림만 흔들림')[i],35,(R,G)[i])
    if n in (7,8,9) and not large:
        text={
            7:('017   ·   재현 절차','같은 거리에서 시작','첫 타격 뒤 같은 위치를 검사','왼쪽만 두 번째에 빗나감'),
            8:('017   ·   동작 담당자','판정 위치 확인','017   ·   충돌 담당자에게 전달','017   ·   재현 절차 유지'),
            9:('017   ·   오른쪽이 목표','수정 후 테스트 담당자에게','017   ·   같은 위치에서 재시험','017   ·   확인 완료'),
        }[n][k]
        card(f,960,271,825,text,Y if k<3 else G,39)
    if n==9 and k>=2:
        f.d.rounded_rectangle((1036,348,1744,814),18,outline=G,width=6)
    if n==4 and k:
        if k==1:
            # Add each job when the narrator names it during the freeze.
            label='판정 거리'
            if t>=238:label+='    ·    빛'
            if t>=265:label+='    ·    소리'
        elif k==2:
            label='타격감    ·    밸런스'
        else:
            label='판정 확인 완료    ·    빛과 소리 대기'
        card(f,960,270,872,label,G if k==3 else Y,39)
    if show and large:
        for x,label,color in ((530,'빗나감',R),(1390,'적중',G)):
            card(f,x,260,325,label,color,39)

def panel(f,n,k):
    if n==3:
        for i,(name,detail) in enumerate((('명세','동작 결정'),('모델','몸 만들기'),('뼈대와 동작','움직이기'),('조작','버튼 연결'))):
            x=302+i*439
            card(f,x,403,353,name,G if k>=i else M)
            if k>=i:f.text(x,568,detail,40,Y)
            if i<3:f.arrow(x+187,403,x+240,403)
        f.text(960,742,'캐릭터 한 명을 추가하는 일',45,M)
        return
    if n==5:
        for i,(x,y,txt) in enumerate(((491,365,'모델과 뼈대'),(1387,365,'캐릭터 동작'),(491,704,'효과음 후보 찾기'))):
            card(f,x,y,614,txt,Y if i==1 else G)
        f.arrow(839,365,1043,365,Y)
        f.text(1387,520,'모델을 기다리는 중',40,Y)
        if k>=2:f.text(1387,704,'먼저 시작 가능',40,G)
        return
    if n==6 or n==10:
        data=[('모델','유진','완료'),('동작','다은','보류'),('효과음','다은','진행 중'),('기술 추가','하늘','취소')]
        for j,header in enumerate(('할 일','담당자','상태')):
            f.text(425+534*j,233,header,37,M)
        if n==10:data=data[1:3]
        for i,row in enumerate(data):
            y=341+117*i
            color=Y if row[2]=='보류' else G if row[2]=='진행 중' else M
            for j,text in enumerate(row):f.text(425+534*j,y,text,45,color)
            f.line(246,y+55,1670,y+55,GRID,2)
        if n==6 and k>1:f.text(960,826,'목요일 뼈대 변경  →  금요일 시연 일정 확인',42,Y)
        if n==10 and k>=2:
            f.text(960,649,'유진에게 수정된 뼈대 받기',45,Y)
            if k==3:f.text(960,777,'동작 연결 후 테스트 담당자에게 전달',42,G)
        return
    f.text(960,254,'연습장  017     ·     두 번째 공격이 빗나감',48,Y)
    for i,(key,value) in enumerate((('현재 담당','다은  ·  테스트' if n==11 or k==3 else '미지정'),('다음 행동',('기록 보관' if k else '같은 위치에서 재시험') if n==11 else '어느 쪽이 빗나가는지 기록'),('상태','재시험 완료' if n==11 and k==1 else '확인 대기'))):
        y=416+152*i
        f.text(442,y,key,41,M)
        card(f,1161,y,931,value,G if value!='미지정' else R)
    if n==2 and k==0:f.text(960,841,'읽음  3명',37,WHITE)


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==11 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    live=n in (1,4,7,8,9)
    f=Frame(TITLES[n-1],'유니티  ·  가상 오류 사례' if live else '작업표  ·  가상 팀')
    if live:contact(f,n,k,t,grab)
    else:panel(f,n,k)
    return f.im
