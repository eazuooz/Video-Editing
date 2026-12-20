"""Readable external labels for the actual Unity press and projected key layers."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score146 as score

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
    ('입체 열쇠  ·  어느 선을 그릴까?', 'A 3D key  ·  Which edges?'),
    ('문서 편집기에서 얻은 힌트', 'A word processor gave a clue'),
    ('직접 만든 실험  ·  모양 구하기', 'Our test  ·  Project the key'),
    ('바깥쪽과 구멍 안쪽', 'Outer rim and inner rim'),
    ('굵은 글씨의 원리를 열쇠에', 'Think of printing bold type'),
    ('왼쪽 위로 한 칸', 'One cell up and left'),
    ('반대편은 왜 비었을까?', 'Where is the other edge?'),
    ('대각선 양쪽에 도장 찍기', 'Offset both ways'),
    ('실패  ·  순서만 바꿔 보기', 'Reverse the order'),
    ('한 칸에서 세 칸으로', 'From one cell to three'),
    ('작은 물체  ·  같은 굵기', 'Smaller key, same stroke'),
    ('정말 이어졌을까?', 'Are the edges complete?'),
    ('기준  ·  상하좌우로 한 칸', 'Target  ·  Four neighbours'),
    ('네 방향으로 한 번씩', 'Stamp in four directions'),
    ('네 번 찍고 금색으로 덮기', 'Four stamps, then gold'),
    ('매번 계산할 필요가 있을까?', 'Can we reuse the shape?'),
    ('대각선과 네 방향의 차이', 'Diagonal or four ways?'),
)


def titles(row,lang='ko'):
    if lang not in ('ko','en'):
        raise ValueError(lang)
    k=lang=='en'
    i=row['id']
    s=score.frame(row)
    if s['markGaps']:
        n=len(s['holes'])
        tip=(f'다섯 쌍  ·  빠진 곳 {n}칸',f'Five pairs  ·  {n} gaps')
    elif i==22:
        tip=('오른쪽은 선이 끊긴다','Bare edge on the right')
    elif i in (5,13,26):
        tip=('손잡이 안쪽을 보세요','Look inside the handle')
    elif s['case']=='wrong':
        tip=('검은 면이 금색을 가린다','Black covers gold') if s['calls']>1 else ('금색이 맨 아래','Gold goes first')
    elif s['case']=='wide':
        tip=('톱니 사이를 보세요','Watch the gaps between teeth')
    elif s['case']=='far':
        tip=('선의 두께는 그대로','Same stroke width')
    elif row['view'] in (3,16):
        n=s['transforms']
        tip=(f'모양 계산  ·  {n}회',f'Projections  ·  {n}')
    elif s['steps'][-1]=='face':
        if s['case']=='fixed':
            tip=('네 방향  ·  빈틈 없음','Four ways  ·  No gaps')
        elif s['case']=='single':
            tip=('왼쪽 위만 보인다','Only the top left shows')
        else:
            tip=('대각선으로 두 번, 금색 한 번','Two diagonal copies, then gold')
    else:
        x,y=s['inkOffsets'][-1]
        tip={(-1,0):('왼쪽','Left'),(1,0):('오른쪽','Right'),(0,-1):('위','Up'),(0,1):('아래','Down'),
             (-1,-1):('왼쪽 위','Top left'),(1,1):('오른쪽 아래','Bottom right')}[x,y]
    return HEADINGS[row['view']-1][k],tip[k]


def clockline(row,lang):
    s=score.frame(row)
    n=s['calls']
    total=len(score.model.passes(s['case']))+1
    return f'도장 순서   ·   {total}번 중 {n}번째' if lang=='ko' else f'Stamp   ·   {n} of {total}'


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
        raise ValueError('Need native press square')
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
