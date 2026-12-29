from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=16 else 10 for i in range(1,17)}
TITLES=["검을 고쳐 달랬는데 왜 점프가 열리죠?","기술 하나에 이름은 둘","파일을 여는 사람의 질문","어떤 종류의 기술인가","공격 뒤 숫자 읽기","연속 공격의 두 번째만 고치려면","방향은 어디에 적을까요?","옆 스매시를 직접 조립하기","공중 앞 공격은 어느 쪽일까요?","같은 여섯 개를 두 번 정렬하기","세기를 말로 적어 보면","게임에서는 왜 방향이 먼저일까요?","짧은 이름의 함정","다음에 합류할 사람","미리 보기를 끄고 찾아보세요","첫 단어로 묶고 마지막까지 읽기"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

PANEL='#203939'
def tag(f,x,y,w,label,c=G,sz=48,active=True):
    f.d.rounded_rectangle((x-w//2,y-58,x+w//2,y+58),18,fill=PANEL if active else BG,outline=c if active else GRID,width=4)
    f.text(x,y,label,sz,c if active else M)

def folders(f,n,k,u,grab):
    if n==1:
        labels=('최종','진짜 최종')
    elif n==13:
        labels=('SW','SwordSwing')
    elif n==14:
        labels=('Ttwigi','Jump')
    else:
        labels=('Jump','SwordSwing')
    for i,x in enumerate((510,1410)):
        sword=(n==13 or n in (1,15) and i==1)
        active=k>=(2 if i else 1) if n==1 else k>=3 if n==15 else k>=3 or i==0
        tag(f,x,277,728,labels[i],Y if i else G,52,active or n==15 and k<3)
        if active and (n!=15 or i):
            if sword:
                # Stop on the extended blade, so a late look still reveals the answer.
                sec=min(13.58,12.6+u*3) if k<3 or n==15 else 13.58
            else:
                sec=.1+min(3.48,u*4)
            f.pic(x-400,384,800,450,grab('knight',sec),FULL)
        else:
            f.d.rounded_rectangle((x-400,384,x+400,834),18,outline=GRID,width=5)
            f.text(x,616,'?' if n!=13 else '검  ·  방패',65,Y)
    if n==13 and k==2: f.text(1410,753,'어느 쪽일까요?',37,G)
    if n==14 and k<3:f.text(1410,750,'뛰기',49,G)

def duel(f,n,k,u,t,grab):
    tick=min(6.4,t/60)
    f.pic(92,246,1056,594,grab('smash',60+tick),FULL)
    if n==4:
        tag(f,1498,385,571,'A   일반 공격',G,47,k>=1)
        tag(f,1498,685,571,'B   필살기',Y,47,k>=3)
        if k>=2:f.text(1498,490,'Attack',45,G)
        if k>=3:f.text(1498,791,'Special',45,Y)
    else:
        tag(f,1498,363,571,'위   →   필살기',G,48,k>=1)
        tag(f,1498,685,571,'SpecialHi',Y,57,k>=2 if n==2 else k==3)
        f.text(1498,243,'조작할 때',37,M)
        f.text(1498,560,'폴더에서 찾을 때',37,M)
        if k==3:f.text(1498,809,'필살기   →   위',39,Y)
    f.text(614,193,'대난투  ·  대전 예시',33,M)

def sorting(f,n,k):
    if n==11:
        opts=[('Hard','Light','Medium'),('1   Light','2   Medium','3   Hard')]
        for i,x in enumerate((520,1400)):
            f.text(x,246,['영어 글자순','세기 번호순'][i],47,WHITE)
            for a,name in enumerate(opts[i]):
                tag(f,x,390+158*a,670,name,Y if 'Hard' in name else G if 'Light' in name else WHITE,50,k>=1+i)
        f.text(960,836,'정렬 실험용 이름',33,M)
        return
    category=['AttackHi','AttackLw','AttackS','SpecialHi','SpecialLw','SpecialS']
    direction=sorted([q[6:]+q[:6] if q.startswith('Attack') else q[7:]+q[:7] for q in category])
    for i,ls in enumerate((direction,category)):
        x=525+870*i
        f.text(x,215,['방향부터','종류부터'][i],44,G if not i else Y)
        for a,label in enumerate(ls):
            y=310+91*a
            hit=('Hi' in label if n==3 and k==0 or n==10 and k==1 else 'Special' in label)
            show=hit and (n==3 or k>0 and (not i or k>2))
            if show:f.d.rounded_rectangle((x-309,y-38,x+309,y+38),13,fill=PANEL)
            f.text(x,y,label,43,Y if show else M if k else WHITE)
    f.text(960,861,'정렬 실험  ·  같은 여섯 기술의 이름을 바꿔 보았습니다',32,M)

def direction(f,k):
    labels=[('N   중립',960,507),('Hi   위',960,263),('S   옆',1460,507),('Lw   아래',960,752)]
    for _,x,y in labels[1:]:f.line(960,507,x,y)
    for a,(name,x,y) in enumerate(labels):
        tag(f,x,y,376,name,Y if a==2 else G,48,a<=k*2-1 or k>=2)

def build(f,n,k,u):
    if n==6:
        for i,x in enumerate((435,960,1485)):
            tag(f,x,457,464,'Attack1'+str(i+1),Y if i==1 else G,56,k<3 or i==1)
            f.text(x,600,str(i+1)+'타',42,Y if i==1 and k==3 else WHITE)
        if k==3:f.arrow(960,728,960,656,Y)
        f.text(960,246,'약한 공격  ·  연속 동작의 순서',43,G)
        return
    if n==5:
        tag(f,545,451,644,'Attack1',G,64,k>=1)
        tag(f,1375,451,644,'Attack4',Y,64,k>=2)
        if k>=1:f.text(545,609,'약한 공격',50,G)
        if k>=2:f.text(1375,609,'스매시 공격',50,Y)
        if k==3:f.text(960,801,'숫자  =  분류 기호',45,WHITE)
        return
    parts={8:[('Attack','일반 공격'),('S','옆'),('4','스매시')],9:[('Attack','일반 공격'),('Air','공중'),('F','앞')],16:[('Attack','같은 종류'),('Air','공중'),('F','앞')]}[n]
    for i,(a,b) in enumerate(parts):
        x=461+i*499
        show=k>=min(i+(n==8),2) or n==16
        if show:
            tag(f,x,394,416,a,(G,Y,WHITE)[i],62)
            f.text(x,531,b,43,M)
    if k==3 or n==16 and k==1:
        f.arrow(960,598,960,661)
        f.text(960,747,''.join(a for a,b in parts),70,Y)
        if n==9:f.text(960,843,'옆 스매시   AttackS4',35,G)


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==16 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    head='유니티  ·  파일 찾기' if n in (1,13,14,15) else '대난투  ·  이름 규칙' if n in (2,4,12) else '정렬 실험' if n in (3,10,11) else '동작 이름 읽기'
    f=Frame(TITLES[n-1],head)
    if n in (1,13,14,15):folders(f,n,k,u,grab)
    elif n in (2,4,12):duel(f,n,k,u,t,grab)
    elif n in (3,10,11):sorting(f,n,k)
    elif n==7:direction(f,k)
    else:build(f,n,k,u)
    return f.im
