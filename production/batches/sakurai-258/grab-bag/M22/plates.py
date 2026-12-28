from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=10 else 10 for i in range(1,11)}
TITLES=["그 점프를 만든 사람은 어디로 갔을까?","두 게임의 엔딩을 나란히 놓으면","이름으로 어디까지 알 수 있을까?","한 사람의 이름을 두 곳에서 찾다","한 권에 들어간 두 이야기","같은 점프를 가르친다면","세 장만 골라서 설명하기","다음 작품을 기다리는 마음","여러분이 보고 있는 이 화면도","한 줄에서 끝나지 않는 이야기"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


CROP=(225,298,875,688)

def credit(f,x,y,label,names,accent):
    f.text(x,y,label,50,accent)
    f.line(x-296,y+61,x+296,y+61,GRID,4)
    f.text(x,y+138,'캐릭터 동작',35,M)
    for j,name in enumerate(names):
        c=Y if name=='여름' else WHITE
        f.text(x,y+232+j*84,name,47,c)
        if name=='여름':f.line(x-58,y+269,x+58,y+269,c,5)


def book(f,n,k):
    f.d.polygon([(366,236),(962,281),(1554,236),(1554,716),(962,763),(366,716)],fill='#efe0c6')
    f.line(960,280,960,761,'#b89664',7)
    f.text(659,374,'페르시아의 왕자',49,BG)
    f.text(659,592,'게임 개발',44,GRID)
    if n==4:
        f.text(960,838,'조던 메크너',42,Y)
        if k>=2:
            f.text(1265,374,'리플레이',52,BG)
            f.text(1265,592,'글과 그림',44,GRID)
        if k==3:f.arrow(762,495,1152,495,'#ab4c20',9)
    else:
        f.text(1261,374,'가족의 기억',49,BG)
        for i,(s,dx) in enumerate([('전쟁',0),('떠나온 집',124),('새 출발',304)]):
            x=1104+dx
            if k>=1:
                f.dot(x,527,'#963c28',15)
                if i<2:f.line(x,527,x+[124,180][i],527,'#963c28',6)
                f.text(x,601,s,33,BG)
        f.text(960,838,'리플레이  ·  두 이야기를 엮은 자전적 만화',39,G)


def jump(f,n,k,t,u,grab):
    if n==7:
        for i,(stamp,title) in enumerate([(4.2,'발이 떨어질 때'),(5.1,'공중에 있을 때'),(6.86,'다시 닿을 때')]):
            x=105+i*581
            f.text(x+274,274,title,42,G if k==i or k==3 else M)
            f.pic(x,345,550,330,grab('retry',stamp),CROP)
            if k==i or k==3:
                f.line(x,685,x+550,685,Y,7)
                px,py=[(270,258),(332,166),(446,290)][i]
                f.dot(x+px,345+py,Y,33 if i==2 else 44,True)
        f.text(960,811,'동작을 가르치는 세 장',43)
        return
    sec=3.81+(t/60)%3.31
    if n==9 and k>=2:sec=4.2
    f.pic(162,249,965,579,grab('retry',sec),CROP)
    if n==1:
        f.text(1474,318,'엔딩에서 본 이름',41,G)
        if k>=1:
            f.text(1474,490,'캐릭터 동작',37,M)
            f.text(1474,594,'여름',61,Y)
        if k==3:f.text(1474,737,'다음 편에는?',41)
    elif n==6:
        f.text(1474,310,'점프를 설명할 때',41,G)
        f.text(1474,474,'딱 세 장만',57,Y)
        for i in range(3):
            x=1270+148*i
            f.d.rectangle((x,608,x+111,713),outline=G,width=5)
            f.text(x+56,660,'?',46)
    else:
        f.text(1466,361,'게임 만들기',45,G)
        f.text(1466,461,'상자를 넘게 만든다',35)
        if k>=2:
            f.text(1466,629,'영상 만들기',45,Y)
            f.text(1466,729,'발끝에서 멈춘다',35)
            f.dot(637,697,Y,77,True)


def path(f,n,k):
    label='엔딩에서 사라진 이름' if n!=8 else '한 사람이 만든 점프'
    f.text(493,476,label,48,Y)
    items={3:['특허 수익','다른 분야의 발명','새 직장'],8:['다음 작품을 기다리는 팬','세 장으로 배운 학생','학생의 첫 게임'],10:['다음 게임','새로운 책','첫 수업']}[n]
    upto=3 if n==10 else 1+k
    for j,s in enumerate(items[:upto]):
        y=286+211*j
        f.line(785,480,945,480,Y,6)
        f.line(945,480,945,y,G,6)
        f.arrow(945,y,1141,y,G)
        f.text(1196,y,s,41,WHITE,'l')
    if n==10:f.text(960,826,'지금은 뭘 만들고 있을까요?',43,G)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==10 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    tag='조던 메크너  ·  작품 소개' if n in (4,5) else '얌얌코딩  ·  유니티와 편집' if n==9 else '가상의 사례  ·  유니티 시연' if n in (1,6,7) else '가상의 제작진 명단' if n==2 else '창작자의 여러 길'
    f=Frame(TITLES[n-1],tag)
    if n in (1,6,7,9):jump(f,n,k,t,u,grab)
    elif n in (4,5):book(f,n,k)
    elif n==2:
        credit(f,514,250,'첫 작품',['여름','가을'],G)
        credit(f,1410,250,'두 번째 작품',['가을','겨울','봄'],G)
        if k==3:f.text(516,761,'다음 이야기는?',42,Y)
    else:path(f,n,k)
    return f.im
