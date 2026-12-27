from art import *

def openers(im,k,u,t,dt):
    if k=='a01':
        if u<.40: fullcut(im,'marsh',u/.4,'늪지의 작은 배')
        else:
            lakex(im,lake(t,0),65)
            label(im,55,65,'직접 그린 호수  /  반사광',gold)
            if u>.61:ring(im,548,896-56,53+7*sin(9*u))
    elif k=='a02':
        f=span(u,.1,.76)
        lakex(im,lake(1.2,f),73)
        label(im,56,67,'등불의 위치만 변경',mint)
        if .12<u<.82:arrow(im,(515,253),(570+815*f,253))
    elif k=='a03':
        p=lake(t,.93)
        q=span(u,.45,.95)
        x=round(0+q*111);y=round(70+q*63)
        lakex(im,p,y,round(135-68*q),x)
        label(im,57,66,'물결을 확대해 보면',mint)
    elif k=='a04':
        head(im,'01   /   눈으로 찾기','작은 가로줄이 물을 움직입니다')
        p=lake(t,0)
        box(im,p,68,220,720,660)
        bracket(im,222,677,174,88)
        line(im,(396,677),(846,247),gold,4);line(im,(396,765),(846,829),gold,4)
        box(im,p.crop((43,162,101,196)),849,247,1000,582)
        bracket(im,846,244,1005,588)
    elif k=='a05':
        hero(im,lake(t,.12),u,['등불 하나만','옮길 수 있을까?'],'AI가 그린 도트 게임')
        catpop(im,'puzzled',u,(1510,740))
    elif k=='a06':
        if u<.62:
            fullcut(im,'night',u/.62,'해 질 무렵')
        else:
            hero(im,lake(t,.36),u,['코드로 그리는','픽셀 아트'],'Pixelcore  /  픽셀코어')
            box(im,excerpt('title',(u-.62)/.38),1110,570,430,240,False)
            label(im,1110,854,'소개 영상  ·  트렌드딸깍',faint,26)
    elif k=='a07':
        fullcut(im,'bal',clip(.98*u),'비행선 선착장  ·  확대',1+.28*span(u,.5,.95),.73,.60)
        if u>.46:ring(im,1360,699,245,gold)
    elif k=='a08':
        p=excerpt('bal',.65)
        box(im,p,0,0,1920,1080,False)
        addr(im,'bal','겹치는 순서')
        for j,(x,y,xx,yy,s,c) in enumerate([(135,584,298,856,'앞  ·  난간',mint),(955,376,1227,570,'중간  ·  비행선',gold),(1520,171,1550,335,'뒤  ·  건물',white)]):
            if u>j*.25:
                arrow(im,(x+86,y+34),(xx,yy),c)
                label(im,x,y,s,c,37)
    elif k=='a09':
        head(im,'01   /   겹쳐 그리기','비행선만 움직인다면?')
        box(im,excerpt('bal',.25),70,244,1050,591,False)
        d=ImageDraw.Draw(im)
        for idx,(lab,c) in enumerate([('건물',white),('비행선',gold),('난간',mint)]):
            x=1304+round(170*span(u))*(idx==1);y=298+206*idx
            d.polygon([(x-110,y+37),(x+178,y+37),(x+298,y-33),(x+10,y-33)],fill=['#3d5361','#7a5534','#20564e'][idx],outline=c,width=4)
            txt(im,x+85,y,lab,39,c)
        if u>.32:arrow(im,(1277,586),(1467,586))
    elif k=='a10':
        # Clockwork appears in two different crops in the supplied montage.
        fullcut(im,'clock',u,'시계탑  ·  느리게 보기',1+.15*span(u),.57,.53)
    elif k=='a11':
        fullcut(im,'station',.05+u*.71,'고정된 배경 찾기')
        if u>.34:
            bracket(im,282,443,671,159,mint)
            label(im,293,389,'멈춰 있는 객차',mint)
    elif k=='a12':
        fullcut(im,'village',u,'어떤 부분을 바꿀까요?')
def layers(im,k,u,t):
    if k=='b01':
        source_pair(im,'gallery',u,'Pixelcore (픽셀코어)','01   /   도트 그림에서 코드로',['코딩 에이전트에','그림 그리는 법을','알려 주는 도구'])
    elif k=='b02':
        hero(im,lake(t,.0,0,span(u),span(u,.68,.92)),u,['달 뜬 호수에','배를 띄워 줘.'],'코딩 도우미에게 보낼 요청')
        txt(im,1112,672,'달 → 숲 → 수면 → 배',44,white,anchor='l')
    elif k=='b03':
        source_pair(im,'git',u,'말로 요청하면 어떻게 그려질까?','01   /   도구와 작업 순서',['요청문','↓  코딩 도우미','장면 코드','↓  WebGL 2','브라우저 화면'])
    elif k in ('b04','b05','b06'):
        f=span(u,.34,.85) if k=='b04' else 1
        lakex(im,lake(1.2,f,ghost=True),74)
        label(im,52,66,'실험  /  물에 남은 빛',coral)
        if k!='b04':
            ring(im,1396,393,88,mint)
            if k=='b06' or u>.36:
                bracket(im,291,703,482,167,coral)
                label(im,308,648,'이전 위치',coral,34)
            if k=='b06':arrow(im,(850,758),(1258,758),mint)
    elif k=='b07':stages(im,u)
    elif k=='b08':
        hero(im,lake(t,0,0,0,0),u,['먼저 배경부터','달이 뜬 밤'],'얌얌코딩  /  원리 시연')
    elif k=='b09':
        hero(im,lake(t,0,0,span(u,.3,.58),span(u,.65,.92)),u,['숲 앞에 물을','물 위에 배를'],'뒤에서 앞으로')
        for i,x in enumerate(['숲','수면','배']):
            if u>i*.31:label(im,1114+i*205,673,x,[white,blue,mint][i],42)
    elif k in ('b10','b11'):
        wrong=k=='b10'
        lakex(im,lake(2,0,0,1,1,occlude=wrong),56)
        label(im,55,65,'배 → 물     선체가 잘린 순서' if wrong else '물 → 배     선체가 보이는 순서',coral if wrong else mint)
        if u>.29:bracket(im,352,659,1212,220,coral if wrong else mint)
    elif k=='b12':stages(im,.34+.65*u)
    elif k=='b13':lakex(im,lake(t,0,span(u,.43,.53)),72)
def water(im,k,u,t):
    if k in ('c01','c02'):
        p=lake(t,0);lakex(im,p,77)
        if k=='c02':
            box(im,p.crop((39,165,101,198)),915,163,932,497)
            bracket(im,911,159,940,505)
            line(im,(797,706),(911,166));line(im,(797,871),(911,662))
        bracket(im,308,704,485,167)
        label(im,56,67,'물에 비친 등불',mint)
    elif k in ('c07','c08'):
        head(im,'02   /   물결의 움직임','가로줄들이 서로를 따라오게 만듭니다' if k=='c08' else '가로줄의 위치를 매번 바꾸면?')
        a,b=[lake(t,0,stage=i).crop((6,107,142,216)) for i in [5,6]]
        compare(im,a,b,'무작위 이동','시간차를 둔 이동',coral,mint)
        x=502 if u<.41 else 1416
        if k=='c08':arrow(im,(x,870),(x,790),mint if u>=.41 else coral)
    else:strips(im,k,u,t)
def test(im,k,u,t):
    if k=='d01':
        f=span(u,.31,.82);lakex(im,lake(1.2,f),73)
        label(im,58,61,'배와 물결 고정',mint)
        if u>.25:arrow(im,(521,221),(579+817*f,221))
    elif k=='d02':
        head(im,'03   /   한 조건만 바꿔 보기','등불을 움직이면 금빛도 따라옵니다')
        compare(im,*[lake(1.2,f).crop((0,76,240,226)) for f in [0,1]],'왼쪽 등불','오른쪽 등불')
        if u>.1:ring(im,312,636,55)
        if u>.38:ring(im,1613,635,55,mint)
    elif k in ('d03','d04','d05','d06'):
        f=0 if k=='d03' else span(u,.01,.26) if k=='d04' else 1-span(u,.17,.74) if k=='d05' else span(u,.12,.8)
        p=lake(1.2,f);x0=68+round(f*106)
        pix=p.getpixel((68,182))
        y=round(.2126*pix[0]+.7152*pix[1]+.0722*pix[2])
        box(im,p.crop((0,35,240,225)),0,0,1122,888)
        # Pixel centers measured in the original render grid, not video luma.
        x,y0=320,689
        ring(im,x,y0,32,mint)
        line(im,(x+32,y0),(1156,y0),mint,4)
        line(im,(1156,y0),(1156,433),mint,4)
        line(im,(1156,433),(1259,433),mint,4)
        txt(im,1240,157,'같은 한 칸의 색',58,white,anchor='l')
        txt(im,1243,246,'좌표  (68, 182)',39,mint,anchor='l')
        d=ImageDraw.Draw(im)
        d.rectangle((1259,349,1427,517),fill=pix,outline=mint,width=5)
        txt(im,1486,437,'밝기   '+str(y),52,gold,anchor='l')
        d.rectangle((1259,569,1811,605),'#203841')
        d.rectangle((1259,569,1259+round(552*y/255),605),gold)
        txt(im,1260,670,'어두움',32,faint,anchor='l')
        txt(im,1811,670,'밝음',32,faint,anchor='r')
        if k=='d06':
            xx=round((x0+.5)*1122/240)
            line(im,(xx,489),(xx,835),gold,5)
            label(im,xx-91,233,'가로  '+str(x0),gold)
            txt(im,1260,782,'같은 가로 위치를 공유',40,mint,anchor='l')
        else:txt(im,1258,796,'0부터 255까지  ·  시연 기준',34,faint,anchor='l')
    else:
        power=(1-span(u,.24,.33)) if k=='d07' else span(u,.15,.36)
        p=lake(t,0,power)
        lakex(im,p,76)
        label(im,53,65,'등불 켜짐' if power>.5 else '등불 꺼짐',gold if power>.5 else faint)
        if u>.29:label(im,1250,636,'달빛',blue)
        if k=='d08' and u>.39:label(im,353,670,'등불',gold)
def engine(im,k,u,t):
    if k=='e01':
        official(im,'chime',int(238*u),'엔진 예제 직접 실행')
    elif k=='e02':
        official(im,'tipping',min(239,int(88+148*u)),'대나무와 물줄기')
        if .58<u<.98:ring(im,768,770,128+5*sin(30*u))
    elif k in ('e03','e04','e05','e06'):
        head(im,'04   /   Pixelcore 엔진 실행',{'e03':'Albedo (바탕색)','e04':'Depth (깊이)','e05':'밝은 물체가 빛을 받은 곳일까요?','e06':'Lighting (조명)'}[k],'동일 프레임  /  tipping')
        if k=='e03':
            box(im,sample('tipping',120),325,214,1170,658)
            w=round(1170*span(u,.16,.9))
            if w>0:
                layer=fit(sample('tipping',120,'albedo'),1170,658)
                paste(im,layer.crop((0,0,w,658)),325,214)
                line(im,(325+w,214),(325+w,871),gold,5)
            label(im,72,482,'바탕색',gold)
            label(im,1815,482,'완성 화면',mint,33,'r')
        elif k=='e05':
            box(im,sample('tipping',120,'depth'),324,205,1248,702)
            ring(im,748,538,56,blue);label(im,390,431,'뒤쪽 산',blue)
            if u>.25:ring(im,972,552,79,gold);label(im,1039,426,'대나무',gold)
        else:
            mode='albedo' if k=='e04' else 'light'
            compare(im,sample('tipping',120,'depth' if k=='e06' else mode),sample('tipping',120,'depth' if k=='e04' else mode),
                    '바탕색' if k=='e04' else '깊이  ·  가까울수록 밝게','깊이' if k=='e04' else '조명  ·  빛의 분포')
            if k=='e06' and u>.48:ring(im,1744,562,81)
    elif k=='e07':
        frame=int(175*u);p=sample('tipping',frame)
        a=sample('tipping',120,'albedo')
        box(im,p,0,0,1920,1080)
        w=round(1920*(1-span(u,.11,.73)))
        if w:
            paste(im,fit(a,1920,1080).crop((0,0,w,1080)),0,0)
            line(im,(w,0),(w,1080),mint,5)
        label(im,56,69,'Pixelcore   /   바탕색에서 완성 화면까지',mint)
        if u>.32:ring(im,1659,600,94)
    elif k=='e08':
        head(im,'04   /   Pixelcore 엔진 실행','어디서 어두워졌을까요?','동일 프레임  /  pressing')
        for i,(v,lab) in enumerate([('albedo','바탕색'),('light','조명'),('final','완성 화면')]):
            x=50+i*614
            box(im,sample('pressing',120,v),x,321,588,331)
            txt(im,x+294,729,lab,44,gold if i==min(2,int(u*3)) else white)
            if i==min(2,int(u*3)):bracket(im,x-4,317,596,339)
    elif k=='e09':
        lamp=span(u,.43,.71)
        p=lake(t,0,lamp)
        crop=p.crop((27,63,211,208))
        box(im,crop,0,0,1118,882)
        txt(im,1197,234,'점검 순서',45,mint,anchor='l')
        txt(im,1197,369,'1. 바탕색과 윤곽',58,gold if u<.46 else white,anchor='l')
        txt(im,1197,545,'2. 빛이 닿는 범위',58,gold if u>=.46 else white,anchor='l')
        ring(im,589,435,108,mint) if u<.46 else ring(im,253,380,161,gold)
@lru_cache(None)
def field():
    rng=random.Random(416)
    p=Image.new('RGB',(320,180),'#12202a')
    d=ImageDraw.Draw(p)
    for y in range(0,180,2):
        d.rectangle((0,y,319,y+1),(21+y//6,34+y//5,41+y//6))
    for i,col in enumerate(['#21383e','#1e3035','#132129']):
        for x in range(-20+i*14,340,59-i*7):
            x+=rng.randrange(-10,10)
            d.polygon([(x,-1),(x+6+i*3,-1),(x-9,122),(x+10,180),(x-25,180)],col)
            for j in range(8):d.ellipse((x-j*4,8+j*9,x+10-j*4,14+j*9),col)
    for j in range(200):
        x,y=rng.randrange(320),rng.randrange(180)
        d.line((x,y,x+1,y),'#5b7263' if j%11==0 else '#39524d')
    for x,y,x2 in [(0,107,116),(195,87,320)]:
        d.rectangle((x,y,x2,y+21),'#243337')
        for j in range(104):
            a=rng.randint(x,x2);b=rng.randint(y,y+19)
            d.line((a,b,min(x2,a+rng.randrange(1,11)),b),rng.choice(['#1b2b30','#2e4140','#354844']))
        for b in range(x,x2,12):d.line((b,y+17,b-7,y+rng.randint(21,41)),'#182d30',2)
    return p
def platform(t,lit):
    im=field().copy();d=ImageDraw.Draw(im)
    if lit:
        for a,b,y in [(0,116,107),(195,320,87)]:
            d.rectangle((a,y,b,y+3),'#56bb9f')
            d.line((a,y,b,y),'#e5fec4')
    v=clip(t)
    x=round(86+146*v);y=round(107-20*v-201*v*(1-v))
    d.ellipse((x-5,y-13,x+4,y-4),'#f4c45b')
    d.rectangle((x-4,y-7,x+3,y-1),'#d77236')
    d.rectangle((x,y-10,x+5,y-9),'#351e23')
    d.line((x-6,y-6,x-14,y-8+round(2*sin(v*22))),'#ff9a68',2)
    return im
def gameplay(im,k,u,t,dt):
    if k=='f01':
        fullcut(im,'yards' if u<.45 else 'hollows',u/.45 if u<.45 else (u-.45)/.55,'별도 게임 사례  /  Emberwick')
    elif k=='f02':
        fullcut(im,'jump',span(u,.21,.89),'발판을 먼저 찾아보세요')
        if u<.31:bracket(im,900,549,795,130,gold)
    elif k=='f03':
        fullcut(im,'up',.06+.78*u,'착지 지점 관찰')
    elif k in ('f04','f05'):
        head(im,'05   /   발판의 경계','배경과 바닥의 색이 비슷하면?' if k=='f04' else '같은 거리, 다른 밝기')
        progress=clip((u-.25)/.61)
        if k=='f04':
            box(im,platform(progress,u<.31),349,199,1222,687)
            label(im,370,246,'윗면 강조' if u<.31 else '배경과 비슷한 색',gold if u<.31 else coral)
        else:compare(im,platform(progress,False),platform(progress,True),'경계가 흐린 발판','윗면을 밝힌 발판',coral,mint)
    elif k=='f06':
        # Keep full speed on the first viewing, with the preceding shot absorbing excess time.
        total=dt/max(u,1e-5) if u else 5
        off=dt-max(0,total-3.57)
        if off<0:fullcut(im,'hollows',.55+dt/6,'실제 플레이')
        else:fullcut(im,'vine',off/3.57,'1.0배속')
    elif k in ('f07','f08'):
        # Start and contact poses identified in the supplied 30 fps frames (26.79–30.36).
        seconds=(26.91+1.53*u) if k=='f07' else (27.36+.85*u)
        fullcut(im,'vine',(seconds-26.79)/3.57,'느리게 다시 보기' if k=='f07' else '덩굴 끝을 따라가 보세요')
        if k=='f08':
            if seconds<27.73:ring(im,929,212,98)
            elif seconds>27.81:ring(im,1207,841,85)
            else:arrow(im,(1176,286),(1204,728))
        elif u>.35:arrow(im,(1194,258),(1202,270+478*span(u,.35,.70)))
    elif k=='f09':
        head(im,'05   /   공격 읽기','공격의 방향과 충돌 판정','왼쪽  ·  Emberwick     오른쪽  ·  원리 시연')
        box(im,excerpt('vine',.23+.23*u),65,258,1040,585,False)
        label(im,85,312,'관찰한 동작',mint)
        x=1167;y=260
        label(im,x,y+42,'충돌을 설명하기 위한 예시',gold,31)
        d=ImageDraw.Draw(im)
        d.rectangle((x,731,1849,748),'#486776')
        d.rectangle((1626,583,1696,731),outline=mint,width=7)
        hit=span(u,.25,.71)
        tip=(round(1455+186*hit),round(374+288*hit))
        line(im,(1240,502),tip,coral,15);ring(im,*tip,45,coral)
        txt(im,1495,826,'도형이 겹치면 명중' if hit>.88 else '공격 범위와 대상',39,gold)
    elif k=='f10':
        fullcut(im,'lamp',u,'다음 행동을 알려 주는 빛')
def practice(im,k,u,t):
    if k=='g01':
        source_pair(im,'git',.55+u*.43,'프로젝트 폴더에서 시작합니다','06   /   직접 해 보기',['준비할 것','코딩 에이전트','Node.js','웹 브라우저'])
    elif k=='g02':
        head(im,'06   /   직접 해 보기','프로젝트에 Pixelcore 추가','공식 README  /  Install')
        d=ImageDraw.Draw(im);d.rectangle((116,287,1804,619),fill='#0d2231',outline='#345662',width=3)
        txt(im,182,366,'my-lake   /   터미널',38,mint,'Medium','l')
        cmd='npx skills add xikhar/pixelcore'
        txt(im,180,491,'> '+cmd,70,white,'code','l')
        txt(im,133,758,'설치할 프로젝트 폴더인지 먼저 확인하세요.',42,gold,anchor='l')
    elif k=='g03':
        source_pair(im,'gallery',u,'첫 요청에 넣을 두 가지','06   /   장면을 주문하는 법',['어떤 장면인가?','달이 뜬 호수','','무엇을 옮기나?','배 위의 등불'])
    elif k in ('g04','g05'):
        f=span(u,.52,.91)
        hero(im,lake(t if k=='g04' else 1.2,f),u,['달이 뜬 호수에','작은 배 한 척.'] if k=='g04' else ['물결을 멈춰도','등불은 움직여.'],'코딩 도우미에게 보낼 요청')
        txt(im,1110,659,'←  →     등불 옮기기' if k=='g04' else 'Space    물결 멈추기',45,mint,anchor='l')
    elif k in ('g06','g07'):
        f=1-span(u,.12,.39)+span(u,.55,.83) if k=='g06' else 1
        lakex(im,lake(1.2 if k=='g06' else t,f),73)
        label(im,55,65,'물결 정지' if k=='g06' else '물결 재생',mint)
        if k=='g06':control(im,t,0 if u<.43 else 1 if u<.55 else 2)
    elif k=='g08':
        lakex(im,lake(t,1-span(u,.23,.73)),69)
        label(im,58,66,'등불 위치  +  물결  →  반사광',gold)
    elif k=='g09':
        hero(im,lake(t,span(u,.2,.67)),u,['따로 움직일 것','함께 따라올 것'],'오늘의 도트 게임 설계')
        catpop(im,'relief',u,(1490,741))
def pane(k,u,t,dt):
    im=blank()
    if k[0]=='a':openers(im,k,u,t,dt)
    elif k[0]=='b':layers(im,k,u,t)
    elif k[0]=='c':water(im,k,u,t)
    elif k[0]=='d':test(im,k,u,t)
    elif k[0]=='e':engine(im,k,u,t)
    elif k[0]=='f':gameplay(im,k,u,t,dt)
    elif k[0]=='g':practice(im,k,u,t)
    else:raise KeyError(k)
    return im
