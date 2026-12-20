"""Bilingual catalogue annotations separate from the native colour masks."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score185 as score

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
    ('숫자로 섬을 되찾을까?','Rebuild an island from a number?'),
    ('시드  ·  처음 넣는 수','Seed  ·  The starting number'),
    ('끝 두 자리를 다시 입력','Feed the last two digits back'),
    ('같은 수로 다시 시작하면','Start with the same seed'),
    ('첫 번째 수  ·  해안','First number  ·  Shore'),
    ('두 번째 수  ·  언덕','Second number  ·  Hill'),
    ('세 번째 수  ·  나무','Third number  ·  Tree'),
    ('네 번째 수  ·  적','Fourth number  ·  Enemy'),
    ('방을 고르고 길을 연결','Pick rooms and link them'),
    ('절차적 콘텐츠 생성  ·  PCG','Procedural content generation'),
    ('나무와 적의 순서만 바꾸면','Reverse the two placements'),
    ('두 섬에 숫자를 나눠 쓰면','One sequence for two islands'),
    ('오른쪽부터 만든다면','Build the right island first'),
    ('왼쪽 섬의 변화','What changed on island A?'),
    ('섬의 위치로 시작값 정하기','A seed for each location'),
    ('섬마다 따로 뽑기','Generate each island separately'),
    ('이번에도 오른쪽부터','Start on the right again'),
    ('섬 안의 순서도 중요해요','Order within an island matters'),
)


def words(row,lang):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    def tr(ko,en):
        return ko if lang=='ko' else en
    i,v,t=row['id'],row['view'],row['tick']
    e=score.expected(row)
    calls=e['frame']['calls']
    title=HEADINGS[v-1][lang=='en']
    sub=tr('직접 만든 예시  ·  시드 17','Our experiment  ·  Seed 17')
    tip=tr('규칙과 순서를 고정','Same rules and order')
    if v==1:
        tip=tr('지형  ·  나무  ·  적','Land  ·  Tree  ·  Enemy')
    elif v in score.MACHINE:
        sub=tr('학습용 계산기  ·  아래는 꺼낸 수','Toy generator  ·  Outputs below')
        if i<=9:
            tip=tr('출발 17','Start at 17') if i==6 else '17 × 21 = 357' if i==7 else (
                '357 + 17 = 374' if i==8 else '374  →  74')
        elif i<=11:
            tip='74 × 21 + 17 = 1,571' if i==10 else '1,571  →  71'
        else:
            tip='71 × 21 + 17 = 1,508' if i==12 and row['tick']<30 else (
                '8 × 21 + 17 = 185' if i==12 else tr('시드 17  ·  네 번 뽑기','Seed 17  ·  Four draws'))
    elif v==5:
        sub=tr('북 0~24  ·  동 25~49  ·  남 50~74  ·  서 75~99','N 0–24  ·  E 25–49  ·  S 50–74  ·  W 75–99')
        tip=tr('가운데 땅 21칸','21 core cells') if not calls else tr(
            '74  →  남쪽에 세 칸 추가','74  →  Add three cells south')
    elif v==6:
        sub=tr('언덕 후보 여덟 곳  ·  북쪽부터 0','Eight sites  ·  North is 0')
        tip=tr('71 ÷ 8  ·  나머지 7','71 ÷ 8  ·  Remainder 7')
    elif v in (7,8):
        sub=tr('배치 후보 0~9  ·  십의 자리','Sites 0–9  ·  Use the tens digit')
        tip=tr('08  →  나무는 0번','08  →  Tree at 0') if v==7 else (
            tr('85  →  적은 8번','85  →  Enemy at 8') if i!=26 else
            tr('먼저 땅을 만들고 배치','Build the land first'))
    elif v==9:
        sub=tr('직접 만든 방 네 종류','Four room types we designed')
        tip=tr('4로 나눈 나머지  ·  2, 3, 0, 1','Remainders after ÷ 4  ·  2, 3, 0, 1')
    elif v in (11,18):
        sub=tr('같은 네 수  ·  74, 71, 08, 85','Same draws  ·  74, 71, 08, 85')
        tip=tr('땅은 같고 자리만 교환','Same land, swapped sites') if row['kind']=='swap' else tr(
            '같은 순서  ·  같은 섬','Same order  ·  Same island')
        if row['clock']<60:
            tip=tr('오른쪽은 08을 적에게','On the right, 08 goes to the enemy')
    elif v in (12,13):
        sub=tr('한 줄로 이어서 여덟 번','Eight draws in one sequence')
        tip='A  →  B     74  71  08  85   /   02  59  56  93' if v==12 else (
            'B  →  A     74  71  08  85   /   02  59  56  93')
    elif v==14:
        sub=tr('산호색 점  ·  물과 땅 또는 높이 변화','Coral marks  ·  Land or height changes')
        tip=tr('달라진 곳  ·  49칸 중 16칸','16 of 49 cells changed')
    elif v==15:
        sub=tr('가로 좌표 0과 1  ·  세로는 0','Horizontal 0 and 1  ·  Vertical 0')
        tip=tr('출발값 17','Start at 17') if i<47 else '17 + 37 = 54'
    else:
        sub=tr('A는 17부터  ·  B는 54부터','A starts at 17  ·  B starts at 54')
        tip=tr('만드는 순서  A → B','Build order  A → B') if v==16 else (
            tr('만드는 순서  B → A','Build order  B → A') if row['clock']<120 else
            tr('두 섬 모두 바뀐 곳 0칸','Both islands  ·  0 cells changed'))
    return title,sub,tip


def boards(row,lang):
    v=row['view']
    if v<10:
        return []
    ko=lang=='ko'
    if v==10:
        names=('첫 시도','다시 생성') if ko else ('First run','Repeat')
    elif v in (11,18):
        tree='나무 먼저' if ko else 'Tree first'
        names=tree,('적 먼저' if ko else 'Enemy first') if row['kind']=='swap' else tree
    elif v==14:
        names=('A 먼저','A 나중') if ko else ('A first','A second')
    else:
        names=('A  ·  왼쪽','B  ·  오른쪽') if ko else ('A  ·  Left','B  ·  Right')
    result=[(s,x,238) for s,x in zip(names,(283,797))]
    if v in (12,13,16,17):
        for p,x in zip(score.expected(row)['panels'],(283,797)):
            result.append(('  '.join(f'{n:02}' for n in p['draws']) or '–',x,818))
    return result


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
        place(s,x,y,47,WHITE if y<500 else GOLD,368 if y<500 else 276,61)
    return labels


def orientation(rgb,row):
    for point,color in (((48,177),(91,216,240)),((1032,906),(255,135,70))):
        if any(abs(a-b)>2 for a,b in zip(rgb.getpixel(point)[:3],color)):
            raise ValueError(('Wrong island orientation or colour',row['id'],point))


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need a square island')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    orientation(out,row)
    draw=ImageDraw.Draw(out)
    for y in (0,1080-BAND):
        draw.rectangle((0,y,1079,y+BAND-1),fill=INK)
    for _,x,y in boards(row,lang):
        width=143 if y>500 else 198
        draw.rectangle((x-width,y-37,x+width,y+37),fill=INK)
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
