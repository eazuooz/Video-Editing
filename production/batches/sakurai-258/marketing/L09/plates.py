from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=24 else 10 for i in range(1,25)}
TITLES=["한 장으로 설명해 보세요","무엇을 알고 싶을까요?","매일 다시 찾아간 공략집","처음 본 사람의 오해","밀려난 다음이 중요합니다","잡지사에 도착한 설명서","독자가 바로 펼칠 수 있게","작은 사진에 무엇을 남길까","직접 편집한 첫 사이트","공략집에서 속보로","개발 중인 게임을 보여 주다","맡기면 얼마나 빨라질까요?","지금 놓친 게 뭐죠?","묻고 답하는 공략집","바로 쓸 수 있어도 확인할 것","평일마다 새 글 한 편","한 주치 준비가 얼마나 될까요?","작업을 어떻게 나눴을까요?","금요일에 올라온 조작 안내","같은 캐릭터로도 다시 올 이유","내일도 눌러 볼 이유","우리 팀이라면 어디까지 맡길까","스크롤을 멈출 한 장","공략집을 다시 찾는 이유"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


def strip(f,k):
    for i,s in enumerate(('초대   ·   공략','후속작   ·   속보','대난투 X   ·   연재')):
        x=389+570*i
        if i and k>=i:f.arrow(x-364,491,x-219,491,M,6)
        if k>=i:
            f.text(x,406,s,44,Y if k==i else WHITE)
            f.text(x,572,('어떻게 하지?','어디까지 만들었지?','오늘은 뭘까?')[i],38,G)
    if k>2:f.text(960,766,'월요일부터 금요일까지',42,Y)

def edge(f,n,k,u):
    f.line(368,677,1158,677,G,12)
    f.line(1158,677,1158,779,G,9)
    f.d.rectangle((886,588,966,666),fill=Y)
    f.dot(1458,734,R,45)
    f.text(916,488,'나',38,Y)
    f.text(1458,843,'상대',38,R)
    if n==4 and k<3:
        if k>=2:f.arrow(1012,600,1400,690,WHITE,6)
        f.text(961,293,('처음 보는 규칙','둘이서 싸우는 게임?','얼마나 멀리 밀까?')[k],52,WHITE)
    else:
        for i in range(0,20):
            h=i/20
            f.dot(1458-h*296,683-h*50-486*h*(1-h),M,5)
        if k>0:f.arrow(985,587,1142,587,Y,6)
        if k>=2:f.arrow(976,508,1318,391,Y,6)
        f.text(958,273,('발판 밖으로','끝에서 기다릴까?','직접 뛰어내릴까?','돌아오는 길을 두고 생기는 선택')[k],49,WHITE)

def route(f,n,k):
    items={
        6:('제작 완료','매장 진열','설명 문서','여러 잡지사'),
        7:('게임의 묘미','독자에게 직접','궁금할 때 검색','공략 사이트'),
        10:('초대작','2001. 5. 17.','속보 사이트로','개발 중 소식'),
        11:('게임큐브','개발 중인 화면','새 소식','누가 쓸까?'),
        12:('디렉터','담당자','새 기술의 재미','원고 검토'),
        14:('질문에 직접 답변','웹사이트','첫 번째 독자','다음 독자'),
        15:('게시하기','시험용 화면','미공개 이름','공개 가능 범위'),
        18:('디렉터의 원고','팀의 사진','미국과 유럽의 지원','오늘의 새 글'),
        21:('컨트롤러 검색','다음 날 다시 방문','기다리는 소식','들르는 습관'),
        24:('지금 궁금한 것','다시 찾아올 이유')
    }[n]
    if n==6:
        f.line(353,350,1567,350,GRID,10)
        for i in range(2):
            if k>=i:
                f.dot(353+1214*i,350,G,16)
                f.text(353+1214*i,274,items[i],41,WHITE)
        if k>=2:
            f.d.rounded_rectangle((714,385,1206,601),16,outline=G,width=4)
            f.text(960,450,items[2],42,Y)
            f.text(960,536,'규칙  ·  선택할 순간',34,M)
        if k>=3:
            for x in (441,960,1479):
                f.arrow(960,616,x,725,G,5)
                f.text(x,796,'잡지사',40,WHITE)
        return
    if n==15:
        f.d.rounded_rectangle((256,236,1664,801),23,outline=M,width=5)
        f.text(960,502,items[k],51,WHITE)
        if k>=1:
            f.text(474,323,'다음 지역   R',35,Y)
            if k>=2:f.d.rounded_rectangle((307,270,642,387),14,outline=R,width=7)
        f.text(960,707,'가상의 개발 화면',33,M)
        return
    desc={
        7:('발신','공개','필요할 때','도착'),
        10:('공략집','후속작 공지','제목의 변화','공개 시점'),
        11:('후속작','스크린샷','독자의 발견','작성자'),
        12:('게임을 아는 쪽','맡긴다면','먼저 설명','전달 후'),
        14:('답변','창구','질문자','함께 읽기'),
        18:('글','장면','언어별 준비','공개'),
        21:('오늘','내일','그다음','다시'),
        24:('첫 방문','다음 방문')
    }[n]
    for i,item in enumerate(items):
        if i>k:break
        x=(502+i*916) if n==24 else 301+i*439
        active=i==k
        f.text(x,356,desc[i],39,M)
        f.line(x-174,461,x+174,461,G if active else GRID,7)
        f.text(x,567,item,47 if n==24 else 37,Y if active else WHITE)
        if i and n!=24:f.arrow(x-258,461,x-191,461,M,5)
    if n==10 and k>=2:f.text(960,774,'닌텐도 64 사이트에 남아 있는 안내',36,M)
    if n==14 and k>=2:f.text(960,772,'예시   ·   표적이 잘 보이는 위치는 어디인가요?',36,G)
    if n==12 and k==3:f.text(960,789,'설명과 검토에도 시간이 듭니다',42,G)

def calendar(f,n,k,u):
    for j,d in enumerate('월화수목금'):
        x=670+225*j
        if n==16 and k==0 and j>0:continue
        f.text(x,228,d,44,Y)
        for i in range(6):
            y=319+81*i
            if not j:f.text(385,y,('일본어','영어','스페인어','프랑스어','독일어','이탈리아어')[i],34,M)
            active=(i<(1 if k<3 else 6)) if n==16 else i<min(6,2*(k+1))
            if n==16 and k==0:active=False
            if n==16 and k==1:active=i==0 and j<=int(5*u)
            f.d.rounded_rectangle((x-90,y-24,x+90,y+24),8,fill=(Y if i==0 else G) if active else GRID)
            if active:f.text(x,y,str(j+1),30,BG)
    note=('대난투 X','평일에 하나씩','새 소식 5편','같은 글을 여섯 언어로') if n==16 else ('일본어와 영어','스페인어와 프랑스어','독일어와 이탈리아어','5편 × 6개 언어 = 30칸')
    f.text(960,843,note[k],41,WHITE)

def posts(f,n,k):
    if n==19:
        f.text(960,259,'2007. 6. 8.   금요일   ·   조작 방법',50,Y)
        if k==0:return
        for i,item in enumerate(('Wii 리모컨 가로 잡기','리모컨 + 눈차크','클래식 컨트롤러','게임큐브 컨트롤러')):
            x=552+(i%2)*816
            y=442+(i//2)*192
            f.d.rounded_rectangle((x-350,y-74,x+350,y+74),20,outline=Y if i==3 and k>=2 else GRID,width=6)
            f.text(x,y,item,43,WHITE if k<2 or i==3 else M)
        if k==3:f.text(960,810,'집에 있는 패드도 쓸 수 있네요',42,G)
    else:
        f.text(960,248,'마리오   ·   2007년',47,M)
        f.line(430,515,1490,515,GRID,8)
        for j,(date,b) in enumerate((('5월 23일','캐릭터 소개'),('9월 6일','특수 기술 추가 소개'))):
            x=526+868*j
            f.dot(x,515,G,17)
            f.text(x,414,date,45,Y)
            if k>j:f.text(x,637,b,45,WHITE)
        if k==3:f.text(960,811,'같은 페이지를 다시 찾는 이유',39,G)

def guide(f,n,k,u,grab):
    sec={1:(163.58,163.58+1.37*u,164.95,164.95),
         2:(159.03,158.56,158.56,158.56),
         8:(158.56,158.56,158.56,158.56),
         9:(164.95,164.95,164.95,164.95),
         13:(164.95,164.95,164.95,164.95),
         22:(157.4,158.3,158.56,158.56),
         23:(157.4,157.4+u*.9,158.3+u*.73,158.65)}[n][k]
    raw=grab('target',sec)
    slide=(0,0,1440,1080)
    face=(469,214,1029,634)
    contextual=(105,250,1065,970)
    if n in (8,9,13):
        for j in range(2):
            x=508+j*904
            if n==13 and j and k<2:continue
            if n==8 and j and k==0:continue
            if n==9 and not j:
                f.text(x,348,'웹 문서 편집',44,G)
                f.text(x,478,'<img src="shot.jpg">',41,WHITE if k>=1 else GRID)
                f.text(x,572,'<p>어디서 쏠까요?</p>',40,WHITE if k>=2 else GRID)
                if k==3:f.text(x,753,'확인 후 공개',40,Y)
                continue
            rect=contextual if j else face
            if n==8:
                if j:rect=(330,227,1210,887)
                elif k<2:rect=slide
                else:rect=(500,414,832,663)
            size=320 if n==8 and k in (1,2) else 712
            f.pic(x-size//2,503-size*3//8,size,size*3//4,raw,rect)
            title='발판과 표적도 함께' if j else '사무스만 확대' if rect!=slide else '원래 화면'
            f.text(x,833,title,43,Y if j else M)
        return
    x=218
    f.pic(x,183,880,660,raw,slide)
    words={
        1:('왼쪽 표적','뛰어오른 다음','사진을 한 장만 고른다면','어디서 멈출까요?'),
        2:('두 번째 예   ·   명중 뒤','어디서 쐈을까?','발판과 오른쪽 표적','발사 위치가 보이는 한 장'),
        22:('팀에서 글을 쓴다면','어디에 서 있나요?','오른쪽 표적을 보세요','이 사진으로 답이 되나요?'),
        23:('짧은 영상을 만든다면','언제 쏘면 될까?','가까워지는 표적','명중 직전의 높이')}[n][k]
    f.text(1490,357,'표적 맞히기',44,G)
    f.text(1490,506,words,43,Y)
    if n==1 and k!=1:
        # Left target before the jump and after the camera has panned right.
        x=382 if k==0 else 353
        f.dot(x,461 if k==0 else 467,G,38,True)
        if k>=2:f.arrow(568,342,524,478,Y,6)
    if n==2 and k<=1:
        count=5 if not k else 6
        f.d.rounded_rectangle((240,203,251+56*count,284),11,outline=G,width=5)
        f.text(1490,661,f'남은 표적   {count}개',45,WHITE)
    if n in (2,22) and k>1:
        f.d.rounded_rectangle((523,512,730,596),11,outline=Y,width=5)
        f.dot(762,481,G,36,True)
    if n==23 and k==3:
        f.pic(1205,588,576,216,raw,(504,403,1080,619))
        f.d.rectangle((1205,588,1781,804),outline=Y,width=4)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==24 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (1,2,8,9,13,22,23):
        f=Frame(TITLES[n-1],'닌텐도 64   ·   사진 선택 실습')
        guide(f,n,k,u,grab)
    else:
        f=Frame(TITLES[n-1],'공식 게시물 요약' if n in (10,19,20) else '운영 방식   ·   설명도')
        if n==3:strip(f,k)
        elif n in (4,5):edge(f,n,k,u)
        elif n in (16,17):calendar(f,n,k,u)
        elif n in (19,20):posts(f,n,k)
        else:route(f,n,k)
    return f.im
