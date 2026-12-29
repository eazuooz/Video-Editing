from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=11 else 10 for i in range(1,12)}
TITLES=["던지기 전에 꼭 보여 줄 것","보는 사람을 위한 한 판","시연이 필요한 자리","내 자리에서 보던 것과 다르면","한 판 안에 넣을 순서","멋진 장면 하나로 끝날 때","발판이 올라온 뒤에도 해 보세요","직접 설명하다가 막힌다면","관객이 없어도 연습할 수 있습니다","다시 보면 가르쳐 줄 게 늘어납니다","시연 전에 적어 둘 두 줄"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

def throw(f,n,k,u,grab):
    a={
     1:(26.2+u*2.8,28.5,27.6,25.9),
     2:(20.4,20.4+u*.61,25.9+u*.36,26.2),
     8:(25.9,25.9,25.9+u*.36,26.26),
     10:(27.6,25.9+u*.3,26.2+u*2.85,25.9)}[n][k]
    txt={1:('붙잡고 던지기','친구에게 보여 준다면?','어디서 잡았을까요?','두 선수의 처음 간격'),
         2:('멀리서 시작','상대에게 접근','손을 뻗는 순간','다가가는 과정도 보입니다'),
         8:('가까이 가서 잡으세요','여기서 되나요?','한 걸음 더 다가갑니다','질문 덕분에 찾은 설명'),
         10:('공중으로 솟는 장면','다가가서 잡는 장면','내려올 때까지','다시 한다면 여기부터')}[n][k]
    f.pic(320,191,1280,560,grab('zang',a),(0,0,1920,840))
    if a==25.9:
        f.line(1017,451,1017,597,Y,5)
        f.line(1132,451,1132,597,Y,5)
        f.line(1017,566,1132,566,Y,6)
    f.text(960,826,txt,44,G if k==3 else Y)

def reach(f,n,k,u,grab):
    a={4:(5.6+u*2.9,8.5,8.5,8.5+u*1.9),
       6:(9.6+u*.92,10.52,11.5,21.9+u*2.6),
       7:(16+1.2*u,17.2,17.2+1.5*u,25.55+1.44*u)}[n][k]
    f.pic(353,172,1214,683,grab('fight',a),FULL)
    if n==4 and k<3:
        f.d.rounded_rectangle((370,176,653,267),12,outline=Y,width=6)
        if k==2:
            f.pic(978,614,541,205,grab('fight',a),(3,3,463,177))
            f.d.rectangle((977,613,1518,818),outline=Y,width=5)
    if n==6 and k==1:
        f.dot(1021,260,Y,59,True)
        f.arrow(1277,377,1094,294,Y,7)
        f.d.rounded_rectangle((1242,390,1540,458),12,fill=BG)
        f.text(1391,423,'피해량 80',38,WHITE)
    if n==7 and k==1:
        f.arrow(1210,288,1130,398,Y,7)
        f.d.rounded_rectangle((1196,205,1442,278),12,fill=BG)
        f.text(1319,240,'높아진 발판',37,WHITE)

def talk(f,n,k):
    cases={
      3:('시연 장소',('신규 선수 발표','게임 행사와 시상식','다른 팀의 게임'),'직접 해 보고 보여 줄 행동을 고릅니다.'),
      5:('대난투 시연 계획',('필살기','일반 공격과 공방','비장의 무기'),'마지막 기술을 쓸 기회까지 남겨 둡니다.'),
      9:('첫 시연 연습',('옆자리의 친구','첫 번째 버튼','다음 질문'),'질문이 나올 곳에서 한 번 멈춰 보세요.'),
      11:('친구에게 가르쳐 준다면',('던져 보세요','얼마나 가까이?','다가가는 모습'),'시작 위치까지 담아야 따라 할 수 있습니다.')}
    title,labels,end=cases[n]
    f.text(960,251,title,52,Y)
    for i,name in enumerate(labels):
        x=373+i*587
        c=G if i<=k or n==11 and k else M
        f.text(x,415,str(i+1).zfill(2),38,c)
        f.text(x,553,name,47,WHITE)
        if i<2:f.arrow(x+218,549,x+359,549,c)
    if k==3 or n==11 and k:f.text(960,760,end,41,G)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==11 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (1,2,8,10):
        f=Frame(TITLES[n-1],'스트리트 파이터 6   ·   장기에프')
        throw(f,n,k,u,grab)
    elif n in (4,6,7):
        f=Frame(TITLES[n-1],'ARMS   ·   대전')
        reach(f,n,k,u,grab)
    else:
        f=Frame(TITLES[n-1],'시연 순서')
        talk(f,n,k)
    return f.im
