"""Bilingual catalogue annotations separate from the native colour masks."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score173 as score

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
    ('바닥에서 떴을까?','Has the cabinet moved?'),
    ('바닥과 맞닿은 선','Where the base meets the floor'),
    ('위가 열려도 옆은?','Open overhead, blocked beside it?'),
    ('가구가 없는 바닥','An empty floor'),
    ('서랍장을 놓으면','With the cabinet in place'),
    ('서랍장 밑을 열면','Open a gap below'),
    ('측정점을 옮기면','Move the measuring point'),
    ('벽 하나에서 모서리로','From one wall to a corner'),
    ('주변이 막힌 만큼 생기는 그늘','Ambient occlusion'),
    ('정확히 절반일까?','Exactly half?'),
    ('위에서 내려다본 방','A view from above'),
    ('SSAO  ·  화면을 옮기면','SSAO  ·  Move the frame'),
    ('화면 밖의 가구를 놓치면','Missing an off-screen cabinet'),
    ('GTAO  ·  방향별로 살펴보기','GTAO  ·  Looking around'),
    ('RTAO  ·  화면 밖까지 찾으려면','RTAO  ·  Looking beyond the frame'),
    ('같은 위치  ·  다른 검사 범위','One spot, two search areas'),
    ('밑의 틈이 닫히면','Closing the gap'),
    ('어느 쪽이 붙어 보일까?','Which looks firmly planted?'),
)


def words(row,lang):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    def tr(ko,en):
        return ko if lang=='ko' else en
    i,v=row['id'],row['view']
    k=row['kind']
    base=score.lab(k,row['clock'],row['gap'],row['dense'])
    n=base['inside' if row['limited'] else 'full']
    title=HEADINGS[v-1][lang=='en']
    sub=tr('주황 네모  ·  막힌 방향','Orange square  ·  Blocked')
    tip=tr('막힘  ','Blocked  ')+f"{n} / {len(base['mask']):,}"
    on=tr('가림 반영','Shading on') if row['shade'] else tr('가림 끔','Shading off')
    if v in (1,2,18):
        sub=tr('직접 만든 서랍장  ·  밑면 높이 0 cm','Our cabinet  ·  Base at 0 cm')
        tip=tr('바닥  ·  ','Floor  ·  ')+on
    elif v==3:
        sub=tr('노란 점  ·  옆면에서 2 cm','Yellow spot  ·  2 cm from the side')
        tip=tr('바닥의 한 점에서 측정','Measure at one floor point') if i==9 else (
            tr('수직선  ·  바로 위는 열림','Vertical  ·  Open overhead') if i==10 else
            tr('주황 선  ·  옆에서 막힘','Orange ray  ·  Blocked at the side'))
    elif v==4:
        sub=tr('청록 고리  ·  열린 방향','Mint ring  ·  Open')
        tip=tr('반경 50 cm  ·  ','Within 50 cm  ·  ')+tip
    elif v in (6,7,17):
        cm=base['boxes'][1]*100
        label=f'{cm:.1f}'.rstrip('0').rstrip('.')
        sub=tr('밑면 높이  ','Base height  ')+label+' cm' if v!=7 or i==21 else (
            tr('옆면과의 거리  ','Distance to side  ')+f"{row['gap']/10:g} cm")
    elif v==8:
        sub=tr('벽 한 면','One wall') if k=='wall' else tr('직각으로 만난 두 벽','Two walls at a right angle')
    elif v==9:
        sub=tr('앰비언트 오클루전  ·  AO','AO  ·  Same two walls')
        tip=on+tr('  ·  구석에서 24 / 32 막힘','  ·  24 / 32 blocked in the corner')
    elif v==10:
        sub=tr('주황 칸  ·  막힘  /  같은 바닥점','Orange  ·  Blocked at the same spot') if row['dense'] else tr(
            '첫 실험  ·  같은 바닥점','First test  ·  Same floor point')
    elif v in (11,12,14):
        sub=tr('흰 선  ·  화면 범위 1 m × 1 m','White outline  ·  1 m × 1 m view')
        tip=tr('색으로 본 방','Room in colour') if not row['depth'] else (
            tr('밝을수록 가까운 면','Brighter means nearer') if v==11 else (
            tr('깊이 정보가 남은 범위','Area with screen depth') if row['clock']<55 else
            tr('서랍장이 화면 밖으로','Cabinet outside the frame')) if v==12 else
            tr('탐색 방향 예시  ·  깊이만 표시','Example directions  ·  Depth only'))
    elif v in (13,15,16):
        sub=tr('흰 선 왼쪽  ·  화면 안','Left of white edge  ·  In view')
        tip=(tr('화면 안만  ·  ','In view only  ·  ') if row['limited'] else
             tr('입체 공간  ·  ','3D scene  ·  '))+tip
    return title,sub,tip


def boards(row,lang):
    if row['view'] not in (11,12,14):
        return []
    labels=('윗면','바닥') if lang=='ko' else ('Top','Floor')
    return [(labels[0],871,467),(labels[1],871,771)]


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
        place(s,x,y,51,WHITE if y<500 else GOLD,240,61)
    return labels


def orientation(rgb,row):
    for point,color in (((48,177),(91,216,240)),((1032,906),(255,135,70))):
        if any(abs(a-b)>2 for a,b in zip(rgb.getpixel(point)[:3],color)):
            raise ValueError(('Wrong room orientation or colour',row['id'],point))


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need a square room')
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
