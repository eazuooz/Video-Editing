"""Bilingual catalogue annotations separate from the native colour masks."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score191 as score

FONT=Path('C:/Windows/Fonts/malgunbd.ttf')
INK='#0b1a2c'
WHITE='#fff9ec'
GOLD='#ffd875'
MINT='#80efdf'
BAND=150


@lru_cache(None)
def font(n):
    return ImageFont.truetype(str(FONT),n)


@lru_cache(1)
def _glyphs():
    with TTFont(str(FONT),lazy=True) as face:
        return frozenset(face.getBestCmap())


HEADINGS=(
    ('불이 스스로 꺼질까?','Can a fire put itself out?'),
    ('움직임과 상태는 어떻게 다를까?','Motion and state'),
    ('나무판이 금속에 닿으면','Wood lands on metal'),
    ('무엇이 상태를 바꿀까?','What changes a state?'),
    ('같은 열  ·  다른 재료','Same heat, different materials'),
    ('둘 다 나무라면?','What if both are wood?'),
    ('불 위에 얼음을 두면','Ice above the fire'),
    ('열이 닿기까지','How long until the heat arrives?'),
    ('얼음을 녹이는 한 틱','One more tick to melt the ice'),
    ('불로 데워도 같을까?','Does a flame work too?'),
    ('언제 불이 꺼질까?','When does the fire go out?'),
    ('시간만 지나면 꺼질까?','Is waiting enough?'),
    ('다른 길로 같은 결과','Two ways to the same result'),
    ('금속도 젖을까?','Can metal get wet?'),
    ('젤다 야숨의 금속  ·  비교 그림','Metal in Breath of the Wild'),
    ('누가 먼저 도착할까?','Which arrives first?'),
    ('처음 온실로 돌아가면','Back to our greenhouse'),
    ('물이 닿아서 바뀐 상태','What changes on contact?'),
)


def words(row,lang):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    def tr(ko,en):
        return ko if lang=='ko' else en
    i,v,t=row['id'],row['view'],row['clock']
    title=HEADINGS[v-1][lang=='en']
    samples=score.expected(row)
    a=samples[0] if samples else {}
    b=samples[-1] if samples else {}
    sub=tr('직접 만든 온실  ·  실험용 규칙','Our greenhouse  ·  Toy rules')
    tip=tr(f'{t}틱',f'Tick {t}')
    def dose(f):
        return f"{f['dose']} / 30"
    if v==1:
        tip=tr('위에 얼음  ·  아래에 나무판','Ice above  ·  Wood below')
    elif v==2:
        sub=tr('야숨 제작진의 구분  ·  온실로 비교','A Zelda concept in our greenhouse')
        tip=tr('받침에 닿기 전','Approaching the stand') if not a['seated'] else (
            tr('두 판 모두 멈춤','Both boards stop') if t<24 else
            tr('위치가 같아도 상태는 다름','Same position, different states'))
    elif v==3:
        sub=tr('우리 온실  ·  열 신호 없음','Our greenhouse  ·  No heat pulse')
        tip=tr(f"받침까지  {a['top']} mm",f"Gap to stand  ·  {a['top']} mm") if t<12 else tr(
            '금속에 닿음  ·  마른 상태 유지','On metal  ·  Still dry')
    elif v==4:
        sub=tr('야숨의 원소 예시를 온실에서 비교','Zelda elements illustrated in our test')
        tip=tr('나무와 물','Wood and water') if t<24 else (
            tr('불이 붙은 나무','Wood catches fire') if t<65 else
            tr('물방울 낙하','Water falls') if t<95 else tr('물이 닿아 꺼짐','Water puts out the fire'))
    elif v in (5,6):
        sub=tr('아래 열 신호  ·  24틱에 한 번','One pulse below at tick 24')
        tip=tr('열을 주기 전','Before heating') if t<24 else tr('마른 나무만 점화','Only dry wood lights')
    elif v==7:
        sub=tr('온실 실험  ·  위로 이동하는 열 신호','Our test  ·  Heat signal rising')
        tip=tr('주황 화살표  ·  열이 닿은 높이','Orange arrows  ·  Reach of the heat')
    elif v==8:
        sub=tr('초당 60틱  ·  왼쪽 막대는 가열 시간','60 ticks per second  ·  Left bar counts heat')
        tip=tr('점화 직전','Just before ignition') if t<24 else tr(
            f'점화 후 {t-24}틱  ·  위까지 12틱',f'{t-24} ticks since ignition  ·  12 to ice')
    elif v==9:
        sub=tr('막대 한 칸  ·  위 히터로 한 틱 가열','One bar segment per heated tick')
        tip=tr('두 얼음 모두 고체','Both blocks still solid') if t<65 else tr(
            '왼쪽은 얼음  ·  오른쪽은 물','Ice on the left, water on the right')
    elif v==10:
        sub=tr('막대 한 칸  ·  불로 한 틱 가열','One segment per tick heated by the fire')
        tip=tr('얼음이 받은 열  ·  ','Heating ticks  ·  ')+dose(a)
    elif v==11:
        sub=tr('물방울 아랫끝부터 판까지','From the bottom of the drop to the board')
        tip=tr(f"남은 거리  {a['drop']} mm  ·  타는 중",f"{a['drop']} mm to go  ·  Still burning") if a['lit'] else tr(
            '95틱에 물이 닿아 꺼짐','Water puts it out at tick 95')
    elif v==12:
        sub=tr('같은 열  ·  얼음 유무만 변경','Same heat  ·  Only the ice changes')
        tip=tr('같은 시간까지 비교','Compare at the same time') if t<95 else tr(
            '얼음이 없던 오른쪽은 계속 탐','Without ice, the right side stays lit')
    elif v==13:
        sub=tr('같은 높이  ·  같은 순간 낙하','Same height  ·  Same release time')
        tip=tr('65틱에 물방울 출발','Drops leave at tick 65') if t<95 else tr(
            '95틱에 양쪽 모두 꺼짐','Both fires go out at tick 95')
    elif v==14:
        sub=tr('두 금속판 모두 점화 안 됨','Neither metal plate catches fire')
        tip=tr('오른쪽만 위에서 가열','Heat from above on the right only') if t<95 else tr(
            '오른쪽 금속판만 젖음','Only the right plate gets wet')
    elif v==15:
        sub=tr('금속의 성질  ·  온실과 별도 사례','A separate example from Zelda')
        tip=tr('회로의 빈틈을 잇는 금속','Metal can close a gap in a circuit') if i!=47 else tr(
            '뇌우 때는 장비가 위험할 수도','Metal gear can be a risk in a storm')
    elif v==16:
        sub=tr('우리 규칙  ·  95틱에 물이 닿음','Our rule  ·  Water arrives at tick 95')
        tip=tr('점화 직전','Before either pulse') if t<94 else (
            tr('94틱  ·  왼쪽만 점화','Tick 94  ·  Left lights up') if t==94 else
            tr('95틱  ·  동시에 오면 물 먼저','Tick 95  ·  Water wins the tie'))
    elif v==17:
        sub=tr('우리 실험  ·  마른 나무와 얼음','Our test  ·  Dry wood and ice')
        tip=tr('열이 닿기 전','Before heat reaches the ice') if t<36 else (
            tr('얼음 가열 중','Heating the ice') if t<65 else tr('녹은 물이 판으로','Water falling toward the board'))
    elif v==18:
        tip=tr('물이 닿기 한 틱 전','One tick before contact') if t<95 else (
            tr('불은 꺼져도 남은 열은 이동','Flame out  ·  Heat still travelling') if t<107 else
            tr('젖은 나무  ·  소화 예약 없음','Wet wood  ·  No shutdown timer'))
    return title,sub,tip


def boards(row,lang):
    v=row['view']
    if not row['right'] and v!=15:
        return []
    if v==9:
        words=[f"{f['dose']} / 30" for f in score.expected(row)]
    else:
        words={
            2:(('충돌만','충돌과 열'),('Contact','Contact + heat')),
            5:(('마른 나무','금속'),('Dry wood','Metal')),
            6:(('마른 나무','젖은 나무'),('Dry wood','Wet wood')),
            12:(('얼음 있음','얼음 없음'),('With ice','No ice')),
            13:(('녹인 물','직접 준 물'),('Meltwater','Poured water')),
            14:(('히터 끔','히터 사용'),('No heater','With heater')),
            15:(('끊어진 회로','뇌우'),('Circuit gap','Storm')),
            16:(('94틱에 열','95틱에 열'),('Heat at 94','Heat at 95')),
        }[v][lang=='en']
    return [(label,x,204) for label,x in zip(words,(282,798))]


def titles(row,lang='ko'):
    a,_,b=words(row,lang)
    return a,b


@lru_cache(2048)
def _fit(text,maximum,limit,height):
    if set(map(ord,text))-_glyphs():
        raise ValueError(('Unsupported glyph',text))
    for size in range(maximum,36,-1):
        face=font(size)
        x0,y0,x1,y1=face.getbbox(text)
        if x1-x0<=limit and y1-y0<=height:
            return -(x0+x1)//2,-(y0+y1)//2,face
    raise ValueError(('Text too wide',text))


def layout(row,lang):
    head,sub,tip=words(row,lang)
    labels=[]
    def place(s,x,y,size,color,limit=994,height=62):
        dx,dy,face=_fit(s,size,limit,height)
        labels.append((s,x+dx,y+dy,face,color))
    place(head,540,47,51,WHITE)
    place(sub,540,111,42,GOLD)
    place(tip,540,1005,52,MINT)
    for s,x,y in boards(row,lang):
        place(s,x,y,51,WHITE if y<500 else GOLD,385,60)
    return labels


def orientation(rgb,row):
    for point,color in (((48,177),(91,216,240)),((1032,906),(255,135,70))):
        if any(abs(a-b)>2 for a,b in zip(rgb.getpixel(point)[:3],color)):
            raise ValueError(('Wrong greenhouse orientation or colour',row['id'],point))


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need a square greenhouse')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    orientation(out,row)
    draw=ImageDraw.Draw(out)
    for y in (0,1080-BAND):
        draw.rectangle((0,y,1079,y+BAND-1),fill=INK)
    for text,x,y,face,color in layout(row,lang):
        draw.text((x,y),text,font=face,fill=color)
    return out


def contact_sheet(images,cols=4):
    items=list(images)
    if type(cols)!=int or cols<=0 or not items or any(im.size!=(1080,1080) for im in items):
        raise ValueError('Expected 1080 review panels')
    out=Image.new('RGB',(375*cols,375*((len(items)+cols-1)//cols)),INK)
    for j,pic in enumerate(items):
        out.paste(pic.resize((375,375),Image.Resampling.LANCZOS),(375*(j%cols),375*(j//cols)))
    return out
