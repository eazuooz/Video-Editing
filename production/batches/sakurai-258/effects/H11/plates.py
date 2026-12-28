"""FX11 · Fixed emission schedules, reported live card count and frame tables."""
from early import CaptureFrame as Frame, BG, G, GRID, M, R, Y, WHITE
from pathlib import Path
import csv
REFERENCE_SECONDS={f'{i:02}':10 if i==17 else 18 for i in range(1,18)}
CUE_FRAMES={}
TITLE=["한 번에 몇 개가 보이나요","수조에서 입자를 세는 법","남아 있는 시간","같은 높이까지 보내려면","네 개씩 묶은 그림","마흔여덟 개를 열두 장으로","같은 순간에 몰릴 때","한꺼번에 남은 수","자리를 바꿔 보세요","크게 그리면 더 쌀까","큰 한 방과 연속 공격","효과가 비켜 줘야 하는 자리","처음의 별로 돌아가면","좌표를 적어 두는 방법","작은 칸을 아껴 쓰기","작은 그림을 담는 큰 칸","입자를 늘리기 전에"]
PARTS=[5,5,5,5,5,5,5,5,5,5,5,5,5,5,4,5,3]
DATA=Path("D:/YamyamProduction/sakurai-258/quality-20261220/captures/H11-full01/shots.csv")
with DATA.open(encoding='utf-8-sig') as table:
    RECORDS={(int(a['k']),int(a['f'])):a for a in csv.DictReader(table)}
TANK=(323,0,1597,1080)

def audio_windows(scene):
    return ()

def example(n,t,k,grab):
    monochrome=n in (1,13,15)
    key='puff' if monochrome else 'spirit'
    name='별의 커비' if monochrome else '슈퍼 스매시브라더스 얼티밋'
    offset,length,slow,points,marks={
        1:(110.60,85,111.06,[110.78,111.18,111.48],['마주친 순간','별이 나타남','흩어진 뒤']),
        11:(51.59,103,52.59,[51.91,52.72,52.91],['처음 타격','다음 타격 직전','다음 타격']),
        12:(51.59,103,51.76,[51.91,52.91],['위아래로 뻗은 빛','가로로 퍼진 빛']),
        13:(110.60,85,111.06,[111.18,111.33,111.48],['첫 배치','다음 배치','바뀐 위치']),
        15:(90.21,91,91.04,[91.00,91.34],['하늘','성문'])}[n]
    side=n in (12,13,15) or t>=3*length+120
    if side:
        f=Frame(TITLE[n-1],name+'  ·  순간 비교')
        for j,pos in enumerate(points):
            w=534 if len(points)==3 else 794
            x=375+585*j if len(points)==3 else 515+890*j
            h=481 if monochrome and len(points)==3 else 496
            if n in (1,13):crop=(208,345,945,1009)
            elif n==15:crop=(32,71,1192,796)
            else:crop=(512,136,1682,868) if n==12 else (368,134,1358,1054)
            f.pic(x-w//2,233,w,h,grab(key,pos),crop)
            f.text(x,182,marks[j],38,Y if j==1 else WHITE)
        if n==12 and k>=1:
            f.arrow(667,556,667,286,G)
            if k>=2:f.arrow(1548,444,1224,317,Y)
        f.note({1:'작은 조각은 어느 방향으로 날아갔나요?',11:'두 빛 사이  ·  약 1초',12:'두 번째 타격까지 눈으로 따라가 보세요.',13:'하얀 별의 위치를 한 장씩 살펴보세요.',15:'바탕이 바뀌어도 작은 별을 찾을 수 있나요?'}[n])
        return f.im
    slowmo=t>=3*length
    f=Frame(TITLE[n-1],name+'  ·  '+('1/3배속' if slowmo else f'기본 속도  {t//length+1} / 3'))
    when=slow+(t-3*length)/180 if slowmo else offset+(t%length)/60
    if monochrome:
        f.pic(337,170,736,662,grab(key,when),(0,0,1200,1080))
        f.text(1410,400,'바닥의 적을 보세요.',38,Y)
        if slowmo:f.text(1410,528,'어디에 별이 생기나요?',37)
    else:
        f.pic(94,184,1152,648,grab(key,when),(0,0,1920,1080))
        f.text(1522,416,'오른쪽 비탈',43,Y)
        f.text(1522,536,'두 번의 충돌',37)
    return f.im

def chart(k,t):
    f=Frame(TITLE[7],'발생 시간표  ·  한 바퀴 2초')
    for side in range(2):
        x=172+882*side
        f.text(x+327,220,['네 곳 동시에','차례로 한 곳씩'][side],44,[Y,G][side])
        for j in range(4):
            y=327+j*77
            f.text(x-39,y,str(j+1),32)
            f.line(x,y,x+654,y,GRID,7)
            a=x+(163*j if side else 0)
            f.d.rectangle((a,y-21,a+152,y+21),fill=[Y,G][side])
        if k>=1:
            pos=x+round(654*((t/3)%120)/120)
            f.line(pos,273,pos,628,WHITE,5)
            f.text(x+327,712,'최대 '+('12개' if side else '48개'),48,[Y,G][side])
    f.note('막대 하나에 12개  ·  함께 살아 있는 구간을 비교합니다.')
    return f.im

def slots(n,k,t):
    if n==14:
        f=Frame(TITLE[13],'한 점의 위치표  ·  설명 예시')
        steps=[(0,0),(1,2),(2,2),(3,-1)]
        for j,(dx,dy) in enumerate(steps):
            x=330+399*j
            active=j==min(k,3) if k<3 else j==(t//45)%4
            for a in range(7):
                f.line(x-150+a*50,320,x-150+a*50,620,GRID,2)
                f.line(x-150,320+a*50,x+150,320+a*50,GRID,2)
            f.dot(x,470,M,6)
            f.dot(x+dx*50,470-dy*50,Y if active else G,20)
            f.text(x,235,str(j+1)+'번',38,Y if active else M)
            f.text(x,694,f'({dx}, {dy})',45)
        f.note('오른쪽이 가로의 양의 방향  ·  위쪽이 세로의 양의 방향')
    else:
        f=Frame(TITLE[15],'그림 칸의 면적  ·  설명 예시')
        for i in range(8):
            for j in range(16):
                x=402+i*36
                y=208+j*36
                mark=3<=i<=4 and 6<=j<=9 and k>=2
                f.d.rectangle((x,y,x+32,y+32),fill=Y if mark else GRID)
        f.text(1216,315,'배정한 칸  8 × 16 = 128',47)
        if k>=2:f.text(1216,447,'작은 점  2 × 4 = 8',47,Y)
        if k>=3:f.text(1216,618,'8 / 128 = 1 / 16',60,G)
        f.note('실제 파일의 압축률과 별개로 격자 안의 면적만 셉니다.')
    return f.im

def render(scene,progress,grab):
    n=int(scene)
    t=round(60*REFERENCE_SECONDS[scene]*progress)
    m=PARTS[n-1]
    marks=CUE_FRAMES.get(scene) or [round(60*REFERENCE_SECONDS[scene]*j/m) for j in range(m)]
    k=sum(t>=c for c in marks[1:])
    if n in (1,11,12,13,15):return example(n,t,k,grab)
    if n==8:return chart(k,t)
    if n in (14,16):return slots(n,k,t)
    f=Frame(TITLE[n-1],'유니티  ·  공기 방울 실험')
    keys,names,note={
      2:([0],['물방울 1개에 판 1장'],'바닥 밸브 4곳'),
      3:([0,1],['수명 2초','수명 1초'],'초당 24개씩 같은 속도로 뿜습니다.'),
      4:([1,2],['기존 속도','속도 2배'],'수명은 양쪽 모두 1초'),
      5:([3,4],['따로 움직임','네 개씩 함께'],'좁게 붙어 있는 네 방울의 간격을 보세요.'),
      6:([4,5],['네 개씩 묶음','판의 경계 표시'],'움직이는 판 12장  ·  보이는 물방울 48개'),
      7:([6,7],['동시에','시작 시각을 나누면'],'한 바퀴는 2초  ·  만든 물방울은 각각 48개'),
      9:([8,9],['한 자리에 5개씩','위치를 분산'],'양쪽 모두 스무 개'),
      10:([10,11],['작은 판','큰 판'],'가로와 세로를 각각 3배로 키우면 면적은 9배' if k>=3 else '물방울을 담은 판의 넓이를 생각해 보세요.'),
      17:([5,9],['함께 움직이기','서로 다른 위치'],'필요한 모양이 실제 화면에 얼마나 남는지 봅니다.')}[n]
    fr=t%240
    if n==7 and k>=3:fr=14
    for j,idx in enumerate(keys):
        x=490+920*j if len(keys)==2 else 723
        f.text(x,201,names[j],37,(Y,G)[j])
        f.pic(x-320,243,640,543,grab('tank',idx*4+fr/60),TANK)
        rec=RECORDS[idx,fr]
        if n==2:
            for i in range(4):f.text(519+136*i,679,str(i+1),29,Y)
            f.text(1395,431,'판 '+rec['active']+'장',52,G)
            f.text(1395,530,'방울 '+rec['bubbles']+'개',44)
        elif n in (3,4,5,7,9):
            f.text(x,756,rec['active']+'장',32,WHITE)
    f.note(note)
    return f.im
