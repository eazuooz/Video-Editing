from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=26 else 10 for i in range(1,27)}
TITLES=["한 화면에 두 사람을 넣으면","두 개의 질문","새 기종에서의 첫 고민","친구가 빨리 달려가면","모두 보이는 판이라면","멀어지는 속도를 재 보면","카메라를 둘 사이에 놓으면","한 사람을 기준으로 삼는다","놓친 사람은 어디로?","누가 헬퍼가 될까","둘째 패드를 잡는 순간","적이 우리 편이 된다는 것","멀리서도 알아보는 기술","한 가지 능력으로 다른 동작","세 번째 타격까지 보려면","체력을 읽는 눈금도 바뀐다","오늘은 어느 판을 할까","먹으면서 달리기","같은 옆길, 다른 결정","짧은 끝을 여러 번","첫 모험에 남길 차이","입을 쓸 수 없는 모험","한 장의 그림과 조립할 지형","새 기법을 고를 때","친구에게 패드를 건넬 때","함께 시작하고 함께 끝내려면"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


# Quoted material stays in its original composition. Motion is confined to our own diagrams.
PICTURES={
    'pair':(256,192),'share':(256,192),'spring':(256,192),'hat':(256,192),
    'cast':(256,192),'cave':(540,192),'race':(540,196),'ship':(256,228),
    'choice':(540,202),'life':(256,192),'box':(276,498)
}
def still(f,grab,key,cx,cy,width):
    w,h=PICTURES[key]
    height=round(h*width/w)
    f.pic(cx-width//2,cy-height//2,width,height,grab(key,0),(0,0,w,h))

def context(f,n,k,t,u,grab):
    if n==5:
        length=round(REFERENCE_SECONDS['05']*60)
        at=30.13+t%77/60 if t<231 else 30.13+1.28*(t-231)/max(1,length-231)
        f.pic(88,203,1144,644,grab('cook',at),FULL)
        for y,x0,x1,h in [(365,473,904,76),(685,415,959,136)]:
            f.d.rounded_rectangle((x0,y-h,x1,y+h),radius=23,outline=Y,width=6)
        stage=f'기본 속도  {1+t//77} / 3' if t<231 else '느리게 다시 보기'
        f.text(1532,264,stage,34,G)
        f.text(1532,369,'뗏목 두 개',40,M)
        f.text(1532,486,'한 화면에 함께',49,Y)
        f.text(1532,666,'위쪽과 아래쪽을 보세요',35,G)
        return
    times=(14.92,15.94,16.74,17.56,19.92) if n==1 else (10,12,14.1,16.36,18.6)
    at=times[k]+u*(times[k+1]-times[k])
    f.pic(139,186,724,678,grab('nes',at),(384,0,1536,1080))
    f.text(1351,242,'한 명이 뛰는 실황에',37,M)
    f.text(1351,305,'친구가 남았다고 가정하면?',41,Y)
    px=1107-int(191*(k+u)/4)
    f.d.rectangle((985,434,1742,715),outline=GRID,width=5)
    f.dot(1460,545,Y,17)
    f.text(1460,604,'먼저 뛴 사람',32,Y)
    f.dot(px,594,G,16)
    f.text(px+52 if px>1010 else 900,657,'친구',31,G)
    f.text(1361,800,'스크롤 방향  →',35,WHITE)

def marker(f,x,y,returning):
    if not returning:
        f.dot(x,y,G,19)
        return
    f.d.polygon([(x,y-28),(x+9,y-9),(x+30,y-8),(x+14,y+7),(x+18,y+27),
                 (x,y+17),(x-18,y+27),(x-14,y+7),(x-30,y-8),(x-9,y-9)],fill=G)

def camera(f,n,k,u):
    # Same world coordinates for both rules. Only the viewpoint and recovery change.
    v=min(1,(k+u)/3) if n in (6,7,8) else 1
    front=312+1170*v
    helper=274+128*v
    together=(front+helper)/2
    focus=together if n==7 else front
    jump=max(0,min(1,(k+u-1.04)/1.18)) if n==9 else 0
    helper+=int(912*jump)
    flying=0<jump<1
    f.text(958,223,'전체 길에서 본 위치',34,M)
    f.line(177,325,1746,325,GRID,7)
    f.dot(front,325,Y,18)
    marker(f,helper,325,flying)
    f.text(283,242,'동료',35,G)
    f.text(1620,244,'앞사람',35,Y)
    if n==6:
        for i,(who,dist,color) in enumerate([('바퀴로 달리기',1034,Y),('천천히 걷기',148,G)]):
            y=530+i*163
            f.text(360,y,who,38,color)
            f.arrow(688,y,711+int(v*dist),y,color)
        f.note('이동 속도 차이를 보여 주는 모형')
        return
    left,right=focus-477,focus+477
    f.line(max(150,left),378,min(1778,right),378,WHITE,5)
    f.text(957,421,'가운데 기준' if n==7 else '앞사람을 따라가는 화면',36,WHITE)
    f.d.rectangle((481,479,1439,762),outline=M,width=5)
    for j in range(-4,15):
        x=round(960+171*j-focus)
        if 502<x<1416:f.line(x,687,x,724,GRID,8)
    # Keep the same landing mark in world space for both camera rules.
    target=round(960+1710-focus)
    if 551<target<=1369:
        f.line(target-56,683,target+56,683,WHITE,10)
        f.text(target,558,'착지점',30,WHITE)
    for at,color,word in [(front,Y,'앞사람'),(helper,G,'헬퍼')]:
        x=round(960+at-focus)
        if 504<=x<=1416:
            if word=='헬퍼':
                marker(f,x,605-round(180*jump*(1-jump)),flying)
            else:f.dot(x,605,color,21)
            if abs(front-helper)>135:f.text(max(560,min(1360,x)),656,word,30,color)
        else:
            dx=-1 if x<504 else 1
            f.arrow(960+dx*420,605,960+dx*533,605,color)
            f.text(960+dx*668,605,word,35,color)
    f.note({7:'두 사람의 중간은 남아도 앞길이 안 보인다',8:'앞에 길이 남고 뒤에 있던 동료는 멀어진다',9:'스페이스 점프  ·  다시 합류하는 원리'}[n])

def record(f,n,k,grab):
    if n==2:
        still(f,grab,'box',306,509,300)
        still(f,grab,'choice',1190,451,1125)
        f.text(1190,748,'한 화면을 나누는 법   ·   한 판을 고르는 법',40,Y)
        return
    if n==11:
        for i,(key,s) in enumerate([('pair','두 체력 막대'),('share','음식 나누기')]):
            x=506+900*i
            still(f,grab,key,x,466,714)
            f.text(x,804,s,41,Y if (k==3)==bool(i) else WHITE)
        return
    if n==16:
        still(f,grab,'life',554,499,820)
        for i,word in enumerate(['이전  ·  여섯 칸','이번  ·  길이로 표시']):
            y=373+224*i
            f.text(1406,y-79,word,36,M)
            for j in range(6 if i==0 else 1):
                x=1106+100*j
                f.d.rectangle((x,y,x+(92 if i==0 else 592),y+48),fill=(G if (i or j<5) else GRID))
            if i:f.d.rectangle((1611,y,1699,y+48),fill=GRID)
        f.text(1404,815,'게이지 모양의 예시',31,WHITE)
        return
    if n in (17,18,19,20,25):
        key='choice' if n in (17,20,25) else 'race' if n==18 else 'cave' if k<2 else 'ship'
        word={17:'코르크판에서 한 편 고르기',18:'먼저 들어오기와 음식 모으기',19:'모은 보물의 가치' if k<2 else '남은 시간',20:'한 번 끝내고 목표 바꾸기',25:'함께 할 수 있는 한 판'}[n]
        if key=='ship':
            still(f,grab,key,519,510,736)
            f.text(1374,420,'전함에 잠입하면',39,M)
            f.text(1374,532,'남은 시간을 확인',44,Y)
            f.text(1374,691,'화면 아래의 숫자',34,G)
        else:
            still(f,grab,key,960,458,1272)
            f.text(960,787,word,46,Y)
        return
    key={10:'pair',12:'pair',13:'hat',14:'cast',21:'spring'}[n]
    still(f,grab,key,534,516,808)
    words={
        10:['누가 두 번째일까?','상대에게서 얻은 기술','기술을 내어 주면','능력 칸은 비고 동료 등장'],
        12:['아까의 적이 동료가 된다','우산을 가진 헬퍼','적의 동작과 직접 조작','속도와 기술 조정'],
        13:['검과 모자','머리 위의 윤곽','동료를 만들 물건','지금 가진 기술'],
        14:['한 기술을 얻은 다음','한 번과 여러 번','방향과 순서','첫 타에 끝난다면?'],
        21:['첫 모험  ·  봄바람','처음 구상은 흡입부터','다음 판에서 복사','발매판은 첫 모험도 복사']
    }[n]
    for i,s in enumerate(words):
        f.text(1394,320+i*135,s,38,Y if i==k else WHITE if i<k else M)

def examples(f,n,k,u):
    if n in (3,22,26):
        rows={3:[('작업하는 컴퓨터','여러 창'),('플레이하는 두 사람','화면 하나')],
              22:[('일반적인 흐름','적을 흡입해 기술을 얻기'),('미수록 구상','물건을 찾아 기술을 쓰기')],
              26:[('뒤처진 친구','합류할 방법'),('함께할 시간','끝낼 수 있는 한 판')]}[n]
        for j,(a,b) in enumerate(rows):
            c=Y if (k>=len(rows) if n!=26 else k==1)==bool(j) else G
            y=343+j*307
            f.text(482,y,a,43,WHITE)
            f.arrow(833,y,1072,y,c)
            f.text(1435,y,b,42,c)
        if n==22:f.note('일정과 용량을 고려해 제외된 기획')
        return
    if n==15:
        f.text(960,247,'기술을 시험하는 모형  ·  체력만 다르게',37,M)
        for j,x in enumerate((489,1415)):
            f.text(x,362,['첫 타에 끝','세 번째까지'][j],44,WHITE)
            remaining=1 if not j else 4
            for i,damage in enumerate((1,1,2)):
                hit_at=(.44,) if j==0 else (1.42,2.12,2.65)
                used=i<len(hit_at) and k+u>=hit_at[i]
                if used:remaining=max(0,remaining-damage)
                f.dot(x-209+209*i,529,(Y if used else GRID),45,True)
                f.text(x-209+209*i,528,str(i+1),32,WHITE)
            for h in range(4 if j else 1):
                dx=x-231+121*h
                f.d.rectangle((dx,675,dx+108,719),fill=G if h<remaining else GRID)
        f.note('공격 순서와 남은 체력')
        return
    if n in (23,24):
        f.text(960,224,'이어 붙일 경사로  ·  설명을 위한 두 단면',40,M)
        for row,y in enumerate([459,734]):
            gap=61 if row==0 else 0
            slide=round(105*(1-min(1,k+u-1))) if n==23 and k>=1 else 105 if n==23 else 0
            for j in range(4):
                x=657+254*j+(slide if j>=2 else 0)
                start=y-j*40+(gap if j>=2 else 0)
                f.d.polygon([(x,start),(x+248,start-40),(x+248,y+89),(x,y+89)],fill=GRID)
                f.line(x,start,x+248,start-40,G,11)
                f.line(x,start+15,x+248,start-25,(R if row==0 and j>=2 else M),5)
            f.text(322,y-33,['경계가 어긋난다','끝의 높이를 맞춘다'][row],38,WHITE)
            if k>1 or n==24:f.dot(1165,y-80+gap//2,Y,50,True)
        return
    raise ValueError(n)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==26 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (1,4,5):
        tag='오버쿡드 2  ·  비교 실황' if n==5 else '슈퍼 마리오브라더스  ·  1인 실황'
        f=Frame(TITLES[n-1],tag)
        context(f,n,k,t,u,grab)
    elif 6<=n<=9:
        f=Frame(TITLES[n-1],'시점 비교 모형')
        camera(f,n,k,u)
    elif n in (3,15,22,23,24,26):
        f=Frame(TITLES[n-1],'원리 도식')
        examples(f,n,k,u)
    else:
        f=Frame(TITLES[n-1],'슈퍼 디럭스  ·  정지 자료')
        record(f,n,k,grab)
    return f.im
