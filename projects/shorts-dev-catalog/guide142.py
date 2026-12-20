"""Readable external labels for the actual Unity warehouse and disguise choices."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score142 as score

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
    ('직접 만든 창고  ·  누가 숨었을까?', 'Our warehouse  ·  Find the robot'),
    ('같은 수레, 다른 운전자', 'Same look, different driver'),
    ('저 등이 깨져도 고를 수 있을까?', 'Can we select a broken lamp?'),
    ('개발 일화를 옮긴 모형', 'A prototype bug, illustrated'),
    ('익숙한 이름, 더 넓은 뜻', 'One word, two meanings'),
    ('공통 양식에 다른 물건', 'Different items, same form'),
    ('한 줄에 다섯 칸', 'Five slots in a row'),
    ('첫 칸 수레  ·  둘째 칸 조명', 'Cart first, lamp second'),
    ('등록한 것을 전부 허용하면?', 'What if every item is allowed?'),
    ('두 번째 칸을 고르면?', 'Try the second slot'),
    ('유리만 빼면 충분할까?', 'What if we exclude only glass?'),
    ('세 번째 칸  ·  보이지 않는 점', 'Slot 3  ·  Invisible marker'),
    ('수레와 켜진 등만 허용', 'Moving cart or lit lamp only'),
    ('등의 상태도 확인', 'Check the lamp state as well'),
    ('실패  ·  번호만 기억', 'Test 1  ·  Save the slot alone'),
    ('수정  ·  확정 직전에 재검사', 'Test 2  ·  Check again at use'),
    ('수레를 선택  ·  첫 장면으로', 'Pick a cart  ·  Back to the start'),
)


def titles(row,lang='ko'):
    if lang not in ('ko','en'):
        raise ValueError(lang)
    v=row['view']
    k=lang=='en'
    s=score.frame(row)
    if v<=2 or v==17:
        tip=('금색 고리  ·  조종하는 로봇','Gold ring  ·  Your robot') if s['overlayRevealsDriver'] else (
            ('위장 전','Before disguise') if s['draw']=='courier' else ('수레 세 대  ·  조종자는 한 명','Three carts  ·  One driver'))
    elif v in (3,4,9,10,14):
        if s['draw']=='glass':
            tip=('조각도 선택됐다','The shards got picked')
        elif s['lamp']=='lit':
            tip=('둘째 칸  ·  불이 켜진 등','Slot 2  ·  A working light')
        elif 2 in s['panel']:
            tip=('파손 후에도 선택 가능','Broken but still selectable')
        else:
            tip=('파손과 동시에 제외','Removed as the lamp breaks')
    elif v in (11,12):
        tip=('점선은 설명용 표시','Dots indicate a hidden point') if s['draw']!='none' else ('가운데  ·  자국만 보인다','Middle  ·  Tracks only')
    elif v in (15,16):
        if row['clock']<72:
            tip=('금색 밑줄  ·  미리 고른 등','Gold underline  ·  Selected lamp')
        elif row['clock']<90:
            tip=('같은 칸  ·  다른 물건','Same slot  ·  Different item')
        elif s['draw']=='glass':
            tip=('유리로 변장해 버렸다','Disguised as broken glass')
        else:
            tip=('파손 확인  ·  변장 취소','Broken lamp  ·  Canceled')
    elif v==13:
        tip=('네 번째 칸  ·  꺼진 등은 제외','Slot 4  ·  Unlit lamp excluded')
    else:
        tip=('수레  ·  등  ·  안내점  ·  꺼진 등  ·  간판','Cart   Lamp   Point   Unlit   Sign') if v!=5 else ('모형  ·  수레와 다른 물건들','Model  ·  Carts and other items')
    return HEADINGS[v-1][k],tip[k]


def clockline(row,lang):
    v=row['view']
    if v<=2:
        return '변장해도 같은 길로 이동' if lang=='ko' else 'The same route in disguise'
    n=len(score.frame(row)['panel'])
    if v in (15,16):
        return (f"시각 {row['clock']}   ·   90에 확정" if lang=='ko'
                else f"Tick {row['clock']}   ·   Confirm at 90")
    return f'초록 테두리   ·   {n}개 선택 가능' if lang=='ko' else f'Green border   ·   {n} available'


@lru_cache(maxsize=2048)
def _fit(text,maximum):
    if set(map(ord,text))-_glyphs():
        raise ValueError(('Unsupported glyph',text))
    for size in range(maximum,37,-1):
        face=font(size)
        x0,y0,x1,y1=face.getbbox(text)
        if x1-x0<=976 and y1-y0<=62:
            return (1080-x0-x1)//2,-(y0+y1)//2,face
    raise ValueError(('Caption too wide',text))


def layout(row,lang):
    a,b=titles(row,lang)
    result=[]
    for text,y,maxsize,color in ((a,47,50,WHITE),(clockline(row,lang),111,42,GOLD),(b,1005,52,MINT)):
        x,dy,face=_fit(text,maxsize)
        result.append((text,x,y+dy,face,color))
    return result


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need native warehouse square')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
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
