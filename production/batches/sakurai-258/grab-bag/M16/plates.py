from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=23 else 10 for i in range(1,24)}
TITLES=["찌가 가라앉는 순간","게임을 켜지 않는 밤","십 년간 열린 음악회","같은 무대에 오를 수 있는 게임","도쿄 밖의 객석","두 공연에서 한 사람을 만나면","다섯 사람이 둘러앉은 자리","아이디어로 공연장을 빌릴 수는 없으니까","게임 속 주인공이 들어올 것 같은 순간","손에 남은 코너","후보를 들고 오는 사람","곡 하나가 무대에 오르는 길","노크 앞에 반 초를 비우면?","어디를 보고 계세요?","열다섯 줄짜리 프로그램","무대에 못 오른 곡도 들어야 한다","만석인데 음반이 없다면","마지막 공연의 선택","한 작품에 머물러 보기","한 걸음이 데려오는 기억","메들리는 어디로 데려갈까?","다음 한 자리를 고른다면","무대에 남길 한순간"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)

from math import cos,sin,pi
LEAD={'01':318,'13':498,'22':318}
SOLO_AUDIO_SCENES=tuple(LEAD)
PRESERVE_DYNAMICS=SOLO_AUDIO_SCENES
MUSIC_PREROLL_FRAMES=9
for sid,lead in LEAD.items():
    REFERENCE_SECONDS[sid]+=lead/60


def audio_windows(scene):
    span=round(REFERENCE_SECONDS[scene]*60)
    if scene in ('01','22'):
        return (('memory',0,300/span,0.,5.),)
    if scene=='13':
        return (('memory',0,180/span,0.,3.),('sound',180/span,228/span,.4,1.2),
                ('memory',240/span,390/span,0.,2.5),('sound',420/span,468/span,.4,1.2))
    return ()


def hall(f,n,k,u,t):
    # Geometric cross section. Both rows face a single point on the stage.
    f.d.polygon([(440,199),(1480,199),(1668,518),(252,518)],fill='#1b2c2b')
    for x,d in [(370,-1),(1550,1)]:
        for j in range(5):
            a=x+j*d*42
            f.d.polygon([(a,188),(a+41*d,188),(a+104*d,527),(a+59*d,530)],fill=('#652d33','#994a46')[j%2])
    for x in (627,1293):
        f.line(x,175,x,211,M)
        f.d.polygon([(x-25,207),(x+25,207),(x+37,233),(x-37,233)],fill=Y)
        f.d.polygon([(x-26,239),(x+26,239),(x+168,505),(x-168,505)],fill='#333737')
    on=n==14 and k in (1,2)
    if on:
        f.d.rectangle((727,218,1193,373),fill='#c3eddd')
        f.d.polygon([(727,373),(882,265),(981,346),(1082,273),(1193,373)], fill='#498579')
        f.dot(805,262,'#c88d3d',23)
    else:
        f.text(960,289,'PRESS START' if n in (17,18) else ('첫 곡은?' if n==2 and k>=2 else '연주자'),51,Y)
    for i in range(9):
        x=464+i*124
        if i==4:continue
        if n==2 and i>int((k+u)*5):continue
        f.dot(x,409,WHITE,18)
        f.line(x,435,x,488,G,25)
        f.line(x-40,453,x+32,443,WHITE,8)
        f.line(x+32,432,x+32,483,M)
        f.line(x+11,432,x+53,432,Y,12)
    f.line(245,513,1675,513,Y,9)
    if n!=2 or k:
        f.dot(960,420,Y,22)
        f.line(960,448,960,524,Y,36)
        dy=round(52*cos(t*pi/84))
        f.line(960,459,1019,427+dy,Y,13)
        f.line(1019,427+dy,1054,359+dy,WHITE,5)
        f.line(960,461,902,419+dy,Y,12)
    for j in range(3):
        for i in range(13):
            x=960+(i-6)*(95+10*j)
            y=593+j*68
            active=(i in (5,6) and j==1) or n==17
            c=G if active else '#40514e'
            f.dot(x,y,c,19+j*2)
            f.d.rounded_rectangle((x-31-j*3,y+22,x+31+j*3,y+44),10,fill=c)
    f.text(960,839,{2:('내 자리','첫 연주','옆자리  ·  처음 듣는 게임','함께 들을 첫 곡은?'),
      14:('지휘봉 끝을 보세요','화면을 켜면?','영상이 필요한 순간만','다시 무대로'),
      17:('객석이 찼어요','음반 발매의 어려움','집에서 다시 듣고 싶다면','멀리 있는 사람에게도 닿을까')}[n][k],39,WHITE)


def memory(f,n,k,t,u,grab):
    if n==1:
        if t<318 or k<2:
            f.pic(416,166,1088,612,grab('fish',4+min(6.9,t/60)),FULL)
            f.text(960,832,'낚시찌를 보세요' if t<318 else '방금 어디에 힘이 들어갔나요?',38,Y)
        else:
            f.text(960,487,'객석에서도 떠오를까요?',57,Y)
    elif n==22:
        if t<318:
            f.text(960,502,'무엇이 떠오르세요?',45,M)
        else:
            f.pic(416,166,1088,612,grab('fish',4+min(6.9,(t-318)/60)),FULL)
            f.text(960,832,('첫 5초와 같은 소리','옆자리의 첫 관람객','기다리다가','한꺼번에 풀리는 순간')[k],39,Y)
    else:
        f.pic(416,166,1088,612,grab('kart',43.15+min(8.09,t/60) if k<2 else 6+min(2.1,(k-2+u)*1.08)),FULL)
        f.text(960,833,'손과 함께 기울어지는 풍경' if k<2 else '간판을 보면 떠오르는 길',37,Y)


def knock(f,k,t):
    for i,y in enumerate((344,621)):
        local=t-i*240
        if local<0:continue
        f.text(262,y,'첫 번째' if i==0 else '두 번째',46,WHITE)
        length=180-30*i
        x=495+length*5
        f.line(495,y,1695,y,GRID,5)
        f.d.rectangle((495,y-30,x,y+30),fill='#244642')
        f.d.rectangle((495,y-30,495+min(length,local)*5,y+30),fill=G)
        f.text(848,y-81,'음악',37,G)
        if i and t>=498:
            f.text(1320,y+87,'0.5초',39,Y)
            f.line(x,y+40,1395,y+40,Y)
        for pos in (186,199):
            xx=495+pos*5
            if local>=pos:f.dot(xx,y,Y,17+max(0,10-abs(local-pos)))
        if local>=186:f.text(1510,y-81,'노크',37,Y)
        if local<240:f.line(495+local*5,y-48,495+local*5,y+48,WHITE,6)
    f.text(960,824,'문을 두드리기 직전을 들어 보세요' if t<498 else ('같은 두 번의 노크','두 번째만 음악을 먼저 끊기','짧게 멎는 순간','쉬는 자리도 편곡의 일부')[k],39,Y)


def pathway(f,labels,k,u,foot):
    xs=[282,734,1186,1638]
    for j,x in enumerate(xs):
        if j:
            f.arrow(xs[j-1]+52,478,x-52,478,G if j<=k else GRID,6)
        f.dot(x,478,Y if j==k else G if j<k else M,31,j>k)
        f.text(x,363,labels[j],43,WHITE if j<=k else M)
        if j==k:
            f.dot(x,478,Y,44+round(7*sin(pi*u)),True)
    f.text(960,726,foot,48,Y)

def calendar(f,n,k,u):
    first=2002 if n==8 else 2006
    count=5 if n==8 else 10
    stride=1550/(count-1)
    for j in range(count):
        x=round(180+j*stride)
        active=j<=round((k+u)*count/2)
        f.line(x,423,x,497,G if active else GRID,9)
        f.text(x,560,str(first+j),39,WHITE if active else M)
    f.line(180,460,1730,460,GRID)
    f.line(180,460,180+int(1550*min(1,(k+u)*.5)),460,Y,7)
    if n==8:
        f.text(195,327,'만남',49,G)
        f.text(1725,327,'첫 공연',49,Y)
        f.text(960,726,('시작은 대화','2006 − 2002 = 4년','제작사와 후원사','기획에서 공연으로')[k],45,WHITE)
    else:
        f.text(960,287,'PRESS START    Symphony of Games',58,G)
        f.text(960,739,('게임 음악회','2006년부터 2015년까지','여러 작품을 한 무대에','열 해를 채운 무대')[k] if n==3 else ('처음의 약속','마지막 해','다른 무대를 만날 기회','2015년, 마지막 인사')[k],48,Y)


def programme(f,n,k,u):
    for slot in range(15):
        x=142+(slot%5)*173
        y=247+(slot//5)*184
        f.text(x+59,y,str(slot+1).zfill(2),33,M)
        f.line(x-4,y+48,x+124,y+48,M,4)
        if k>=1 or slot==0:
            for j in range(4):
                visible=n==16 or k==3 or (k>=1 and slot==0)
                if visible:f.dot(x+11+32*j,y+90,G,12)
        if k>=2 and n==16:
            f.dot(x+61,y+135,Y,13,True)
    if n==15:
        top=('한 공연의 순서','한 줄에 여러 곡','메들리','곡을 따로 세면')[k]
        below=('14~16개','하나로 이어서','하나로 이어서','약 60곡')[k]
    else:
        top=('순서가 15개라면','한 순서에 4곡씩','자리마다 후보 1곡 더','후보를 포함하면')[k]
        below=('15칸','15 × 4 = 60곡','60 + 15','75곡 검토')[k]
    f.text(1410,398,top,47,WHITE)
    f.text(1410,567,below,61,Y)
    f.text(960,833,'각 줄의 곡 수를 같게 그린 설명용 예시',34,M)


def group(f,n,k,u):
    if n==7:
        xys=[(960,243),(468,411),(1452,411),(625,695),(1295,695)]
        for j,((x,y),label) in enumerate(zip(xys,('지휘자','작곡가','작곡가','시나리오 작가','게임 디자이너'))):
            if k>=(0,1,1,1,2)[j]:
                f.line(960,492,x,round((492+y)/2),G,5)
                f.text(x,y,label,44,G)
        f.d.ellipse((746,357,1174,627),fill='#203938',outline=Y,width=4)
        f.text(960,490,'공동 기획' if k<3 else '한 무대에?',53,Y)
    elif n==6:
        for i,line in enumerate(('파이널 판타지','대난투 스매시브라더스')):
            x=520+875*i
            f.text(x,343,line,48,WHITE)
            if k>1:
                f.arrow(x,416,960+(2*i-1)*66,621,G,7)
        f.text(960,728,'2002년' if k<3 else '같은 지휘자  ·  다케모토 다이조',49,Y)
    elif n==5:
        for i,city in enumerate(('도쿄','요코하마','오사카','나고야')):
            x=300+i*440
            f.text(x,350,city,51,G if k>=(0,1,1,2)[i] else M)
        if k>=2:
            for i in range(180):
                f.dot(467+(i%30)*34,486+i//30*38,Y if k==3 else GRID,9)
            f.text(960,795,'나고야 첫 공연  ·  1,800명  (점 하나에 10명)' if k==3 else '나고야 첫 공연',44,Y)
    elif n==11:
        for i in range(9):
            x=312+162*i
            active=k<3 or i in (1,4,8)
            c=G if active else GRID
            f.d.rounded_rectangle((x-61,313,x+61,550),23,outline=c,width=5)
            for j in range(7):
                half=15+abs(49*sin((j*4+i+u*5)*.8))
                f.line(x-45+15*j,427-half,x-45+15*j,427+half,c,6)
        f.text(960,735,('어떤 순간을 기억하세요?','후보를 모아','함께 듣고','다시 들을 곡을 고릅니다')[k],47,Y)
    else:
        for i,label in enumerate(('예전 게임','최근 게임')):
            x=483+954*i
            if k==3:
                x=round(x+(1-2*i)*245*min(1,u*2.2))
            f.d.rounded_rectangle((x-185,313,x+185,566),18,outline=(G,Y)[i],width=6)
            f.text(x,439,label,51,(G,Y)[i])
        f.text(960,733,('두 게임을 묶는 조건은?','게임 회사가 달라도','기종이 달라도','한 공연에서 만날 수 있어요')[k],46,WHITE)


def chest(f,n,k,u,t,grab):
    sec=(132.7+1.12*u,133.82+.89*u,134.71+.59*u,135.3+.98*u)[k] if n==19 else (134.71+min(1.89,t/93) if not k else 138.96)
    # Keep the 1440 x 1080 capture at its native aspect.
    frame=grab('kokiri',sec)
    f.pic(145,182,916,687,frame,(0,0,1440,1080))
    if n==19 and k<3:
        f.text(1488,462,'한 게임 안에서도',42,G)
        f.text(1488,558,'기억하는 순간은?',42,WHITE)
    elif n==19 or not k:
        f.pic(1195,408,557,225,frame,(22,903,379,1047))
        f.d.rectangle((1195,408,1752,633),outline=Y,width=5)
        f.text(1474,337,'왼쪽 아래를 보세요',38,Y)
    else:
        f.text(1486,440,'루피를 얻은 길',42,G)
        f.text(1486,569,'상자가 보인 길',42,Y)


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==23 else 4
    lead=LEAD.get(scene,0)
    starts=CUE_FRAMES.get(scene) or [lead+round(i*(span-lead)/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=max(0,t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    tag={1:'동물의 숲  ·  실험용 음악',10:'마리오 카트 8 디럭스',13:'소리 실험  ·  채널 보유 음원',19:'시간의 오카리나  ·  연상 예시',20:'시간의 오카리나  ·  연상 예시',21:'제노블레이드  ·  곡의 순서',22:'음악 기억 실험',23:'오늘의 정리'}.get(n,'감상 예시' if n in (2,14) else 'PRESS START')
    f=Frame(TITLES[n-1],tag)
    if n in (1,10,22):memory(f,n,k,t,u,grab)
    elif n in (2,14,17):hall(f,n,k,u,t)
    elif n in (3,8,18):calendar(f,n,k,u)
    elif n in (4,5,6,7,11):group(f,n,k,u)
    elif n==9:pathway(f,('객석','연주','기억','무대 위 주인공'),k,u,'스기야마 고이치의 음악회를 찾은 관객')
    elif n==12:pathway(f,('선곡','편곡','악보','리허설'),k,u,('어떤 곡을 올릴까?','누가 맡을까?','각자 볼 악보를 준비하고','함께 연주하며 맞춰요')[k])
    elif n==13:knock(f,k,t)
    elif n in (15,16):programme(f,n,k,u)
    elif n in (19,20):chest(f,n,k,u,t,grab)
    elif n==21:pathway(f,('메인 테마','넓은 들판','기계와 밤의 습지','전투'),k,u,('메들리의 순서','Gaur Plain','Mechanical Rhythm   /   Satorl Marsh (Night)','You Will Know Our Names   /   Engage the Enemy')[k])
    elif n==23:
        f.text(960,371,'내가 기억하는 한 장면',64,G)
        if k:
            f.arrow(960,451,960,578,Y,9)
            f.text(960,682,'처음 듣는 사람도 느낄 수 있을까?',56,WHITE)
    return f.im
