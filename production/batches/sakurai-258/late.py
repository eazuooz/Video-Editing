"""D10–18. Corrections on the existing Korean cue clock, before subtitles.

Times passed to grab() refer to the clean v3 review copy, including its intro.
Use the existing Unity captures for motion and the same visual language as D01–09.
"""
from functools import lru_cache
from math import cos, sin, pi
from PIL import Image, ImageDraw
from early import Frame, BG, WHITE, M, G, Y, R, GRID, clamp, ink


def cuts():
    """Absolute frame numbers at 60 fps, end exclusive. D11 dodge is in dodge.py."""
    return {
        10: [(8060, 8544, hardware)],
        11: [(2285, 2674, stick)],
        12: [(389, 679, platform), (5603, 5976, tutorial)],
        13: [(3791, 4433, branches), (12989, 13675, seed)],
        14: [(6679, 7459, handicap), (12272, 13092, lobbies)],
        15: [(6736, 7160, spacing), (8756, 9158, spacing)],
        16: [(9073, 9473, regression), (14273, 14639, changelog)],
        17: [(10361, 10879, transitions)],
        18: [(5209, 5628, projectile), (6588, 7241, pivot)],
    }


def smooth(t):
    v = clamp(t)
    return v * v * (3 - 2 * v)


@lru_cache(10)
def detail(grab, sec, box, size):
    return grab(sec).crop(box).resize(size, Image.Resampling.LANCZOS)


def hardware(f, grab):
    # Stop before both hunger meters have emptied. The two devices are a teaching model.
    source_frame = min(7467, 7070 + f - 8060)
    im = grab(source_frame / 60).copy()
    if source_frame == 7467:
        draw = ImageDraw.Draw(im)
        draw.rectangle((110, 735, 1810, 888), fill=BG)
        label = ink('같은 시간에 멈춰 보면 남은 양이 다릅니다.', 43, WHITE)
        im.paste(label, ((1920-label.width)//2, 801), label)
        for x,c in ((527,G), (1380,Y)):
            draw.rounded_rectangle((x-258,563,x+258,733),radius=13,outline=c,width=5)
    return im


def stick(f, grab):
    a = Frame('스틱을 어느 쪽으로, 얼마나 밀었을까?', '스틱 입력  ·  원리 도식')
    a.line(960,212,960,718)
    u = smooth((f-2291)/176)
    for x, length, label, color in [(506,94,'살짝 기울이기',G),(1414,203,'끝까지 기울이기',Y)]:
        a.text(x,212,label,46,color)
        y = 504
        a.d.ellipse((x-205,y-205,x+205,y+205), outline=GRID, width=6)
        a.line(x-204,y,x+204,y,GRID,3)
        a.line(x,y-204,x,y+204,GRID,3)
        tx, ty = x + round(length*u*.8), y - round(length*u*.6)
        if u > .25:
            a.line(x,y,tx,ty,color,10)
            # Keep the arrowhead out from under the dot at the end of the vector.
            a.d.polygon([(tx-7,ty+5),(tx-25,ty+43),(tx-48,ty+12)], fill=color)
        a.dot(x,y,WHITE,9)
        a.dot(tx,ty,color,20)
        if f>2498:
            a.text(x,756,'짧은 화살표' if length<100 else '긴 화살표',36,color)
    a.note('두 점이 중심에서 같은 방향으로 움직입니다.' if f<2499
           else '화살표의 방향은 이동할 쪽을, 길이는 기울인 정도를 보여 줍니다.')
    return a.im


def platform(f, grab):
    a = Frame('점프 안내가 바로 옆에 있는 이유', '컵헤드  ·  한 번의 점프')
    # Read the actual on-screen cue, airborne pose and landing from one jump.
    for i, (sec, x0, title) in enumerate([(2.60,1050,'점프 안내'), (3.05,891,'버튼을 눌러 점프'), (3.33,728,'발판 위에 착지')]):
        x = 86 + 600*i
        color = Y if i==2 else G
        a.text(x+272,224,title,43,color)
        a.im.paste(detail(grab,sec,(x0,295,x0+649,823),(544,442)), (x,296))
        a.line(x,754,x+544,754,color if f >= 389+i*76 else GRID,8)
    if f>465:
        a.arrow(626,519,691,519,G)
    if f>541:
        a.arrow(1226,519,1291,519,Y)
    a.note('읽은 조작을 바로 써 보고, 어디까지 갔는지 확인합니다.')
    return a.im


def tutorial(f, grab):
    # The original paired capture ends with the right-hand avatar landing at the goal.
    return grab((4550 + f - 5603) / 60).copy()


def branches(f, grab):
    # Move the two-row comparison into the line that explicitly asks to inspect it.
    return grab(min(7753, 7260 + f - 3791) / 60).copy()


def seed(f, grab):
    a = Frame('같은 시드로 다시 실행하면?', '의사난수  ·  같은 생성기와 요청 순서')
    values = (0, 1, 1, 0, 2, 0)  # Match the two Unity runs immediately before this cue.
    a.text(960,217,'같은 순서로 보상을 여섯 번 요청합니다.',39,M)
    for i, y in enumerate((403,635)):
        color = (G,Y)[i]
        a.text(225,y-34,('첫 실행','재현')[i],43,color)
        a.text(225,y+34,'시드 123',37,WHITE)
        a.arrow(362,y,475,y,color)
        for j, value in enumerate(values):
            x = 594 + 224*j
            active = f >= 13022 + j*51 + i*4
            if j:
                a.line(x-148,y,x-76,y,GRID)
            a.d.ellipse((x-73,y-73,x+73,y+73),outline=color if active else GRID,width=5)
            if active:
                a.text(x,y,str(value),59,WHITE)
            if not i:
                a.text(x,y-109,f'{j+1}회',31,M)
            if i and f >= 13340+j*27:
                a.line(x,490,x,548,color,6)
    a.note('첫 실행과 같은 값이 순서대로 나옵니다.' if f<13310 else
           '버그가 난 순서를 다시 따라가며 같은 장면에서 확인할 수 있습니다.')
    return a.im


def handicap(f, grab):
    a = Frame('캐릭터의 능력과 함께 고른 규칙', '대난투  ·  적용 범위')
    # The inner box follows the player. The outer box covers all participants.
    outer = f >= 6880
    a.d.rounded_rectangle((124,207,1796,730),radius=23,outline=Y if outer else GRID,width=6)
    a.d.rounded_rectangle((239,346,960,650),radius=18,outline=G,width=6)
    a.text(599,409,'캐릭터 능력',48,G)
    a.text(599,510,'세피로스의 한쪽 날개',44)
    a.text(599,588,'선택한 캐릭터의 조건에 따라 발동',35,M)
    if outer:
        a.text(960,274,'모두에게 적용되는 경기 규칙',47,Y)
        a.text(1381,409,'참가자들이 함께 결정',44,Y)
        a.text(1381,510,'아이템을 쓸까?',43)
        a.text(1381,588,'비장의 무기 게이지를 켤까?',39)
    a.note('내 캐릭터의 특징입니다.' if not outer else
           '누구를 고르든 이번 경기에는 함께 정한 규칙이 적용됩니다.')
    return a.im


def lobbies(f, grab):
    a = Frame('경기 시작 전에 무엇을 알 수 있을까?', '온라인 로비  ·  설명용 예시')
    for i, (x,color) in enumerate([(499,R),(1421,G)]):
        a.text(x,220,('설정을 숨긴 방','설정을 공개한 방')[i],46,color)
        a.d.rounded_rectangle((x-373,307,x+373,747),radius=19,outline=GRID,width=4)
        a.text(x,374,'친선 경기',42)
        for j,(key,value) in enumerate([('아이템','사용'),('핸디캡','자동')]):
            y=473+74*j
            a.text(x-275,y,key,39,M,'l')
            a.text(x+275,y,value if i else '?',41,color,'r')
        a.line(x-276,608,x+276,608)
        a.d.rounded_rectangle((x-160,634,x+160,719),radius=12,fill=color if f>12420+178*i else GRID)
        a.text(x,675,'참가하기',39,BG if f>12420+178*i else WHITE)
    a.note('같은 경기 조건이라도 한쪽은 참가하기 전에 읽을 수 있습니다.' if f<12740 else
           '말로 맞추기 어려운 약속을 로비에서 먼저 보여 줍니다.')
    return a.im


def spacing(f, grab):
    first = f < 8000
    if first:
        title = '보라색 공격이 닿은 거리에서 근접전까지'
        frames = [(108,320,1450,'멀리서 견제'), (113.5,895,948,'상대 바로 앞')]
        start = 6736
    else:
        title = '두 발 사이가 좁아지면 무엇이 달라질까?'
        frames = [(145,565,1080,'발차기 전'), (147,480,580,'가까이서 막는 순간')]
        start = 8756
    a = Frame(title,'스트리트 파이터 6  ·  화면 속 간격')
    for i,(sec,lo,hi,label) in enumerate(frames):
        x=86+910*i
        color = (G,Y)[i]
        a.text(x+419,222,label,45,color)
        a.im.paste(detail(grab,sec,(180,100,1740,888),(838,423)),(x,280))
        left, right = [x+round((k-180)*838/1560) for k in (lo,hi)]
        if f >= start+150*i:
            for side in (left,right):
                a.line(side,687,side,760,BG,11)
                a.line(side,687,side,760,color,6)
            a.line(left,748,right,748,color,7)
            a.dot(left,687,color,7)
            a.dot(right,687,color,7)
    a.note('바닥에서 두 캐릭터의 앞발 사이를 보세요.' if first else
           '거리가 줄어들자 발차기와 방어가 한곳에서 만납니다.')
    return a.im


def regression(f, grab):
    a=Frame('문을 고친 뒤, 어떤 순서로 확인할까?', '회귀 테스트')
    idx=max(0,sum(f>=k for k in [9146,9201,9255,9371]))
    for i,label in enumerate(('문제 재현','수정','새 빌드','관련 경로 검사','배포')):
        x=231+i*365
        color = Y if i==idx else G if i<idx else M
        a.text(x,242,label,41,color)
        if i>0:
            a.line(x-365,311,x,311,G if i<=idx else GRID,6)
        a.dot(x,311,color,15)
    for i,(x,label,color) in enumerate([(532,'수정 전  ·  다시 닫힌 문',R),(1388,'수정 후  ·  열린 채로 복원',G)]):
        a.im.paste(detail(grab,154,(186+i*784,300,950+i*784,726),(630,351)),(x-315,362))
        a.text(x,750,label,37,color)
    a.note('같은 저장 파일을 다시 열어 이전 경로도 통과할 수 있는지 확인합니다.')
    return a.im


def changelog(f, grab):
    """Keep the two official patch items visible while they are being compared."""
    src = grab(235.1).copy()
    d=ImageDraw.Draw(src)
    left=195 if f<14457 else 980
    d.rounded_rectangle((left,325,left+742,733),radius=18,outline=G if f<14457 else Y,width=6)
    return src


def transitions(f, grab):
    # Two stills from the Unity capture, excluding the old timeline and pause labels.
    area=(285,294,1759,633)
    size=(1474,339)
    before = detail(grab,172.0,area,size)
    after = detail(grab,178.0,area,size)
    a=Frame('같은 두 화면을 이어 보는 두 가지 방법','Unity  ·  전환 비교')
    for i,(y,start,label) in enumerate([(235,10378,'페이드  ·  화면 전체의 밝기가 바뀝니다'),(559,10547,'와이프  ·  경계가 오른쪽으로 움직입니다')]):
        color=(G,Y)[i]
        a.text(960,y-40,label,37,color)
        t=smooth((f-start)/126)
        if i==0:
            buf=Image.blend(before if t<.5 else after,Image.new('RGB',size),1-abs(2*t-1))
        else:
            buf=before.copy()
            marker=round(t*size[0])
            if marker:
                buf.paste(after.crop((0,0,marker,size[1])),(0,0))
            if 0<marker<size[0]:
                ImageDraw.Draw(buf).line((marker,0,marker,size[1]),fill=color,width=8)
        a.im.paste(buf.resize((1130,260),Image.Resampling.BILINEAR),(395,y))
    return a.im


def projectile(f, grab):
    a=Frame('대포에서 나온 탄을 따라가 보세요','별의 커비  ·  같은 발사 장면 확대')
    for i,(sec,x,y,label) in enumerate([(90.2,1042,230,'대포 앞'),(92,708,173,'왼쪽으로 이동한 뒤')]):
        px=86+911*i
        color=(G,Y)[i]
        a.text(px+416,222,label,44,color)
        a.im.paste(detail(grab,sec,(600,89,1432,576),(832,487)),(px,267))
        cx=px+x-600
        cy=267+y-89
        if f>=5209+i*73:
            a.dot(cx,cy,BG,55,True)
            a.dot(cx,cy,color,49,True)
            a.arrow(cx+124,cy+90,cx+51,cy+37,BG,13)
            a.arrow(cx+124,cy+90,cx+51,cy+37,color,7)
    a.note('같은 포탄을 서로 다른 순간에 멈춰 본 장면입니다.' if f<5360 else
           '당시 게임보이 액정에서는 앞선 그림의 잔상이 겹쳐 보이기도 했습니다.')
    return a.im


def pivot(f, grab):
    a=Frame('회전축을 옮기면 몸체 중심이 어떻게 될까?', '피벗  ·  원리 도식')
    shifted=f>=6905
    offset=round(93*smooth((f-6905)/64))
    # Begin a new turn from the same pose. A translated pivot moves the center, not the radius.
    t=smooth((f-6655)/198) if not shifted else smooth((f-6971)/247)
    angle=2*pi*t
    for i,center in enumerate([508,1380]):
        r=offset if i else 0
        px=center+r
        col=(G,Y)[i]
        x=round(px-r*cos(angle))
        y=round(489-r*sin(angle))
        a.text(center,214,'중심에 둔 축' if not r else '오른쪽으로 옮긴 축',44,col)
        a.d.ellipse((x-124,y-124,x+124,y+124),fill='#203a41',outline='#8cabb3',width=5)
        a.line(x,y,x+round(135*sin(angle)),y-round(135*cos(angle)),R,10)
        if r:
            a.d.ellipse((px-r,489-r,px+r,489+r),outline=GRID,width=4)
            a.line(x,y,px,489,M,3)
        a.dot(x,y,WHITE,12)
        a.line(px-29,489,px+29,489,Y,6)
        a.line(px,460,px,518,Y,6)
        a.text(center,762,'중심과 축이 겹칩니다' if not r else '중심이 축 주위를 돕니다',37,col)
    a.line(960,196,960,765)
    a.note('흰 점은 몸체의 중심, 노란 십자는 회전축입니다.')
    return a.im
