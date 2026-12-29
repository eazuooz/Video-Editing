from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=38 else 10 for i in range(1,39)}
TITLES=["하늘에서 배우고 땅에서 써먹기","새 기계와 함께 온 두 가지 질문","다음 휴대용 게임기의 빈자리","눈앞에서 멀어지는 길을 따라 쏘기","날아갈 때와 도착한 뒤","엄지 하나와 펜 하나","기획서 끝에서 정해진 주인공","날개가 있어도 스스로 날지 못한다","비행을 끝낼 이유가 생겼습니다","이 작품을 위해 모인 팀","가야 할 길을 먼저 지워 보면","모퉁이를 돌 시간까지 알 수 있다면","작은 화면에서 먼 적을 찾는 일","멀리 있는 적을 크게 만든 이유","왼손을 짧게 튕겨 봅시다","모아서 한 발 또는 연달아 여러 발","가까스로 피했을 때 돌아오는 기회","지구본을 돌리듯 시야를 움직이기","크게 돌리고 마지막에 조금만","공격 버튼을 다시 고를 필요가 없어요","오른쪽에도 패드를 붙이면 어떨까?","조작하는 동안 이야기는 어디에 있을까?","라디오를 듣듯 싸움을 따라가면","적이 일찍 나오면 대사도 앞당겨야 해요","늘 같은 상대와 싸우면 어떤 일이 생길까?","새 세력에서 무기까지 이어지게","무기를 바꾸면 걷는 느낌도 달라져요","같은 무기를 또 얻고 싶은 이유","남는 자리에 어떤 능력이 들어갈까?","내가 가진 하트로 난이도를 고릅니다","아까 지나온 문에는 왜 숫자가 있을까?","센 무기를 들 때 팀이 감수하는 것","공격할 사람과 보호할 사람이 바뀌는 순간","팀 대전에서 책상 위로","완성되지 않은 기계에 게임을 맞추는 일","다음 작업에 남은 경험","처음 시작하는 사람에게 건넬 일","첫 전투를 만드는 순서"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


from math import sin,cos,pi
PAGES={int(key):value for key,value in {"2":["big1"],"4":["control9","control8"],"5":["fight1"],"6":["play1","play4","play5"],"8":["big1"],"9":["fl2","stage6"],"11":["control9","play4","play6"],"25":["enemy1","enemy7","enemy10"],"26":["tool1","stage4","stage5"],"27":["tool4","tool5","tool9"],"28":["fight8","fight10"],"29":["move1","move3","move4"],"30":["fight2"],"34":["fs3","fs4"]}.items()}
SLOTS={int(key):value for key,value in {"1":[40.95,44.2],"13":[46.46,47.9],"14":[46.7,49.25],"15":[0.25,4.65],"16":[1,4.6],"17":[5,13],"18":[52,56.8],"20":[41,49.3],"22":[36,41.6],"23":[52,56.5],"31":[72,81.3],"37":[40.95,44.2]}.items()}
LABELS={
    2:['기계에 대한 의견','그 기계에 맞는 한 작품'],
    4:['앞으로 길게 뻗은 길','시야로 날아오는 적'],
    5:['공중  ·  경로가 정해져 있다','지상  ·  다음 길도 내가 고른다'],
    6:['왼손  ·  이동','오른손  ·  조준','손끝으로 시점 전환'],
    8:['1986년  ·  첫 작품','피트와 여신의 재등장'],
    9:['여신의 도움으로 비행','착지한 뒤에는 걸어서'],
    11:['목적지까지 자동 진행','날아오는 탄은 피하고','겨눈 곳을 쏘기'],
    25:['눈에 익은 적','낯선 모습','다른 방향의 위협'],
    26:['상대를 관찰','얻은 무기의 형태','장비마다 다른 개성'],
    27:['먼 곳으로 사격','팔에 끼우는 무기','가까이서 휘두르기'],
    28:['성능과 기술 확인','다른 무기와 조합'],
    29:['능력의 모양','가장자리부터','남은 공간 채우기'],
    30:['기준 난이도  2.0','하트를 걸고  0.1씩','예시 화면  6.0','실패하면 난이도 하락'],
    34:['카드 두 장을 마주 놓고','카메라로 비춰 대전']
}

def marker(f,x,y,num,word,active):
    c=Y if active else M
    f.dot(x,y,c,30,True)
    f.text(x,y,num,26,c)
    f.text(x+60,y,word,40,c if active else WHITE,'l')

def press(f,grab,n,k,u):
    keys=PAGES[n]
    notes=LABELS[n]
    if len(keys)==1:
        src=grab(keys[0],0)
        h=min(605,round(1040*src.height/src.width))
        w=round(h*src.width/src.height)
        f.pic(613-w//2,481-h//2,w,h,src,(0,0,*src.size))
        step=130 if n==30 else 185
        for j,word in enumerate(notes):
            marker(f,1235,480+(j-(len(notes)-1)/2)*step,j+1,word,j==({2:(-1,0,0,1),30:(1,0,2,3)}[n][k] if n in (2,30) else k//2))
        return
    step=880 if len(keys)==2 else 593
    selected={4:(0,1,1,-1),6:(-1,0,2,2),27:(-1,-1,-1,-1),9:(0,0,1,-1),11:(1,0,2,-1),
              26:(0,0,1,2),28:(0,0,1,-1),29:(0,1,2,-1),34:(-1,0,1,-1)}.get(n,(0,1,2,-1))[k]
    for j,key in enumerate(keys):
        x=round(960+(j-(len(keys)-1)/2)*step)
        c=Y if selected==j else G if selected<0 else M
        src=grab(key,0)
        h=min(530,round((step-48)*src.height/src.width))
        w=round(h*src.width/src.height)
        f.pic(x-w//2,460-h//2,w,h,src,(0,0,*src.size))
        f.line(x-step//3,762,x+step//3,762,c,7)
        f.text(x,818,notes[j],41,c)

WATCH={
    1:['빨간 눈 찾기','옆에서 오는 적','길까지 고른다면?','비행부터 연습'],
    13:['화면 깊숙한 골목','위에서 나타난 적','시야가 좁아질 때','다시 보기  ·  적과 피트'],
    14:['주인공과 키 비교','일부 적의 크기','피트의 4~5배까지','멀리서도 알아보게'],
    15:['패드를 기울이면 걷기','짧게 튕기면 돌진','입력 속도의 차이','발사도 함께'],
    16:['왼쪽  ·  모은 탄','오른쪽  ·  연속 사격','이동 방향도 확인','돌진과 사격의 조합'],
    17:['적이 다가오는 순간','옆으로 빠지는 피트','상대를 계속 겨누기','이동하는 손과 겨누는 손'],
    18:['펜으로 밀기','손을 떼도 회전','한 번 짚어 멈춤','지구본을 돌리듯'],
    20:['멀리서 발사','가까이서 휘두름','공격 버튼은 하나','거리에 따라 바뀜'],
    22:['아래  ·  말하는 사람','위  ·  전투 진행','대화도 함께 진행','싸우며 듣는 이야기'],
    23:['위  ·  적의 위치','아래  ·  대화','대화 설정 가능','말투로 살아나는 인물'],
    31:['내가 고른 난이도','문에 적힌 조건','지금은 지나가기','다음 도전의 목표'],
    37:['다시 처음의 골목','겨누고 쏘기','땅에서 방향 선택','무엇부터 맡길까?']
}

def action(f,grab,n,k,t,starts):
    a,b=SLOTS[n]
    # The recording shows both 3DS screens in the same frame.
    take=a+(t/60)%(b-a)
    if n==13:
        # The enemy enters from the top at 47 s. Show the approach before revealing this.
        if k==0:take=a+min(.46,t/60)
        elif k==1:take=46.92+min(.77,(t-starts[1])/60)
        elif k==2:take=46.8+min(.88,(t-starts[2])/180)
        else:take=46.78+min(.91,(t-starts[3])/180)
    if n==14 and k in (1,2):take=47.69
    if n==16 and k<2:
        # Loop only the SIDE DASH panel while the speaker describes it.
        take=2.13+((t-starts[k])%86)/60
    if n==31:
        take=23.5 if k==0 else a+min(b-a-.1,(t-starts[1])/60)
    src=grab('pit',take)
    if n==31 and k==0:
        f.pic(87,186,1080,648,src,(0,648,1080,1296))
        f.line(548,544,846,544,Y,5)
    else:f.pic(87,186,1080,648,src,(0,0,1080,648))
    x=1510
    if n in (18,22,23):
        f.pic(x-302,188,604,362,src,(0,648,1080,1296))
        f.text(x,611,'위아래 같은 순간',34,M)
        if n in (22,23) and k<2:
            lower=(n==22)==(k==0)
            f.line(1211 if lower else 87,560 if lower else 844,1812 if lower else 1167,560 if lower else 844,Y,8)
    elif n==15 and k<2:
        # The stick inset illustrates input speed. Footage shows the dash, not the thumb.
        f.text(x,263,'패드 입력 예시',35,M)
        f.dot(x,436,GRID,124,True)
        amount=ramp((t-starts[k])%84,0,50 if k==0 else 7)
        f.dot(x+round(amount*80),436,G if k==0 else Y,42)
        f.text(x,602,'천천히 밀기' if k==0 else '짧게 튕기기',42,WHITE)
    elif n==31:
        f.text(x,316,'진입할 때',38,M)
        f.text(x,417,'2.0',90,G)
        if k:
            f.text(x,490,'↓',40,M)
            f.text(x,558,'문이 요구하는 값   5',46,Y)
    elif n==16:
        xx=345 if k==0 else 894
        if k<2:f.line(xx-235,853,xx+235,853,Y,10)
        f.text(x,321,'옆으로 돌진하며' if k<2 else '방향에 따라',47,G)
        f.text(x,436,'모은 탄 한 발',47,Y if k==0 else WHITE)
        f.text(x,537,'여러 발 연속',47,Y if k==1 else WHITE)
    elif n==20:
        # Show frames from this encounter side by side with the moving view.
        for j,stamp in enumerate((41.4,48.6)):
            xx=x-150+300*j
            f.pic(xx-142,361,284,170,grab('pit',stamp),(0,0,1080,648))
            f.text(xx,294,['멀리','가까이'][j],37,G)
    else:
        for j,word in enumerate(WATCH[n][:3]):
            y=277+j*130
            if j<2:f.line(1249,y,1249,y+130,GRID,6)
            if j<=k:marker(f,1249,y,j+1,word,j==k)
    f.line(1240,675,1780,675,GRID,5)
    if n==13 and k<3:
        f.text(x,757,('길 끝에서 잠시 멈춤','등장 직후 멈춤','느리게 다시 보기')[k],34,G)
    elif n==14 and k in (1,2):
        f.text(x,757,'같은 순간  ·  크기 비교',34,G)
    elif n in (15,16,18,20,22,23,31) or k==3:
        f.text(x,754,WATCH[n][k],41,Y)
    else:
        f.line(1240,705,1240+540*((take-a)/(b-a)),705,G,7)
        f.text(x,778,'같은 구간 반복',34,M)

CHAIN={
    3:['짧게 한 번','오래 파고들기','다음 기기의 선택'],
    7:['날아서 이동','내려서 걷기','비행에 조건이 있다면?'],
    10:['기존 소라','별도 회사  ·  프로젝트 소라','작품 완성 후 해산'],
    21:['기본 이동  ·  왼손','확장 패드  ·  오른손','조준은 터치펜'],
    35:['개발 중인 기기','미들웨어','게임의 처리 속도'],
    36:['여러 제작팀','서로 다른 기준','두 기종의 다음 작품'],
    38:['화면 안에서 겨누기','적을 보고 피하기','다음 길 고르기']
}
def diagram(f,n,k,u,t,span):
    if n in CHAIN:
        phrases=CHAIN[n]
        turn={3:(-1,0,0,1),7:(-1,0,1,2),10:(1,0,2,2),21:(1,1,-1,2),35:(0,1,2,2),36:(0,1,1,2)}.get(n,(int(u>.46),2))[k]
        for j,label in enumerate(phrases):
            x=394+j*569
            color=Y if j==turn else G if j<turn else M
            f.dot(x,401,color,91,True)
            if n==38:
                if j==0:
                    f.dot(x,401,Y,27,True)
                    for dy in (-48,48):f.line(x,401+dy,x,401+dy*.37,G,6)
                elif j==1:
                    f.dot(x-22,443,G,13)
                    f.arrow(x-22,421,x+19,359,Y)
                else:
                    for dx in (-1,1):f.arrow(x,437,x+dx*48,362,G)
            else:f.text(x,401,j+1,67,color)
            f.text(x,572,label,41,color)
            if j<2:
                if n==3 and j==0:f.text(x+284,398,'또는',38,M)
                else:f.arrow(x+132,401,x+435,401,color)
        f.text(960,765,{3:'어떤 플레이어에게 어떤 시간을 줄까요?',7:'기획이 먼저  ·  그 뒤에 주인공',10:'한 작품을 위한 팀',
                   21:'좌우 교환 지원  ·  처리 부담 약 5%는 제작자의 회고',35:'하나가 달라지면 나머지에도 영향',36:'함께 만들며 맞춘 기준',38:'먼저 연습한 일에 새 결정을 하나씩'}[n],41,WHITE)
    elif n in (12,24):
        where=(k+u)/4
        x=220+1480*where
        f.text(960,219,'비행 경로를 단순하게 그린 예',34,M)
        f.line(220,427,1700,427,GRID,10)
        for j in range(5):
            xx=220+j*370
            f.line(xx,388,xx,462,Y if j==2 else M,6)
        f.line(220,427,x,427,G,10)
        f.dot(x,427,Y,24)
        f.text(960,321,'동굴 밖으로' if n==12 else '적과 마주칠 자리',45,Y)
        if n==12:
            for j in range(60):
                h=round((26 if j<30 else 98)*(.62+.38*sin(j*17)))
                xx=225+j*25
                f.line(xx,633-h,xx,633+h,G if xx<=x else GRID,10)
            f.text(960,823,'나오는 순간에 맞춰 음악이 커지는 예',39,WHITE)
        else:
            f.text(242,566,'늦게',36,R)
            f.line(618,567,1190,567,R,36)
            f.text(242,697,'미리',36,G)
            f.line(363,697,914,697,G,36)
            f.line(960,455,960,740,Y,4)
            f.text(960,818,'경고가 끝난 다음에 피할 틈이 필요합니다',39)
    elif n==19:
        x=331+1086*(ramp(u,.08,.81) if k==0 else 1)-112*(ramp(u,.12,.62) if k==2 else int(k>2))
        f.line(300,459,1610,459,GRID,7)
        f.dot(1305,459,Y,69,True)
        f.dot(1305,459,Y,16)
        for j in (-1,1):
            f.line(x+j*15,459,x+j*59,459,G,8)
            f.line(x,459+j*15,x,459+j*59,G,8)
        f.text(1305,292,'목표',41,Y)
        f.text(x,614,'조준점',41,G)
        f.text(960,798,'길게 밀어 크게 돌기' if k<2 else '짧게 끌어 조준점 맞추기',45)
    elif n in (32,33):
        if n==32:
            f.text(1053,210,('두 팀이 겨룹니다','팀원 모두가 함께 쓰는 눈금','한 번 쓰러질 때  ·  10칸에서 2칸 소모','같은 10칸에서  ·  더 강한 무기는 5칸 소모')[k],39,Y)
        for j in range(2):
            y=332+j*242
            f.text(337,y,['빛','어둠'][j],47,[Y,G][j])
            for p in range(10):
                count=10
                if j==0:
                    if n==32:count=[10,10,8,5][k]
                    else:count=2 if k==0 and u<.46 else 0
                elif n==33 and k>=2:count=0
                f.line(493+113*p,y,590+113*p,y,(Y if not j else G) if p<count else GRID,60)
            if count==0:
                f.text(1051,y,'우리 팀  ·  천사 보호' if k>=2 and not j else '상대 팀  ·  천사 공격' if j else '마지막에 쓰러진 사람  →  천사',40,WHITE)
        f.text(960,757,'무기의 가치에 따른 손실 비교  ·  눈금은 설명용' if n==32 else '우리 천사는 지키고 상대 천사를 쓰러뜨립니다',42,G)
    else:raise ValueError(n)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==38 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])

    if n in PAGES:
        f=Frame(TITLES[n-1],'닌텐도  ·  공식 자료')
        press(f,grab,n,k,u)
    elif n in SLOTS:
        f=Frame(TITLES[n-1],'3DS  ·  지상전 녹화')
        action(f,grab,n,k,t,starts)
    else:
        f=Frame(TITLES[n-1])
        diagram(f,n,k,u,t,span)
    return f.im
