"""Readable external labels for a virtual train pane."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score188 as score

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


TEXT=(
    ('야간 열차의 창문','Night train windows','아래 여섯 창을 같은 각도로 봐요','Six panes from the same angle'),
    ('불을 가리면?','Black out the pane?','창 한 장에 무엇을 담을까요?','What fits on one pane?'),
    ('유리에 붙인 사진','Photo on glass','아래 눈은 움직여도 의자는 고정','Moving eye below  ·  Chair stays put'),
    ('상자 안쪽 다섯 면','The five inner faces','왼벽과 오른벽  ·  위아래  ·  뒷벽','Left and right  ·  Top and bottom  ·  Back'),
    ('벽에 그린 의자','Chair painted on the wall','의자와 조명이 겹친 채로 움직여요','Chair and light move together'),
    ('유리 가운데를 지나는 선','Through the center of the glass','아래 단면도  ·  눈에서 창을 지나 안쪽으로','Diagram  ·  Eye to pane to room'),
    ('먼저 닿는 벽 찾기','Which wall comes first?','선이 다른 벽에 먼저 닿는 순간을 보세요','Watch the line reach the side first'),
    ('반대로 걸어 보면?','Walk the other way','창 가운데 점은 그대로예요','Same point on the pane'),
    ('눈높이를 바꾸면?','Change eye height','아래는 옆에서 자른 그림','Below  ·  Side cutaway'),
    ('한 점씩 색을 찾아요','Find a color for each point','위쪽 흰 테두리 안을 보세요','Watch inside the white ring'),
    ('인테리어 매핑','Interior mapping','아래는 큐브맵의 여섯 방향을 펼친 예','Below  ·  Cube map layout, six directions'),
    ('다른 예  ·  입체 방을 공유해요','Another way  ·  Share 3D rooms','창 여섯 개  ·  의자 배치 세 가지','Six panes  ·  Three layouts'),
    ('의자를 벽 앞에 두면?','Put a chair in front','아래 선이 멈추는 곳을 보세요','Watch where the line stops'),
    ('다시 벽에 그린 의자','Paint the chair again','조명 가운데는 여전히 가려져요','Center of the light still hidden'),
    ('등받이 끝을 보세요','Watch the edge of the chair','아래는 조명 중심 주변을 확대한 모습','Below  ·  Close-up around the light center'),
    ('시점을 조금 더 오른쪽으로','Move a little farther right','확대창 가운데를 보세요','Watch the center of the close-up'),
    ('창 위에서 얼마나 움직였을까?','Shifts on the pane','위 막대는 등받이  ·  아래 막대는 조명','Upper bar  ·  Chair     Lower bar  ·  Light'),
    ('위는 입체 의자','Top  ·  Solid chair','아래 왼쪽은 사진  ·  오른쪽은 벽 그림','Below  ·  Photo left, wall painting right'),
)
NAMES={'left':('왼쪽 벽','Left wall'),'right':('오른쪽 벽','Right wall'),
       'floor':('바닥','Floor'),'ceiling':('천장','Ceiling'),'back':('뒷벽','Back wall')}


def titles(row,lang='ko'):
    k={'ko':0,'en':1}[lang]
    a,b,c,d=TEXT[row['view']-1]
    return (a,b)[k],(c,d)[k]


def clockline(row,lang):
    v=row['view']
    f=score.frame(row)
    en=lang=='en'
    if v in (7,8,9):
        name=NAMES[f['center']['wall']][en]
        z=f"{f['center']['wallZCm']:.1f}".removesuffix('.0')
        label=(f'{name}  ·  깊이 {z} cm',f'{name}  ·  Depth {z} cm')[en]
    elif v in (15,16):
        seen=f['lampCenterVisible']
        state=(('가림','Hidden'),('보임','Visible'))[seen][en]
        label=(f'눈 위치 오른쪽 {row["clock"]*2} cm  ·  조명 중심 {state}',
               f'Eye {row["clock"]*2} cm right  ·  Center {state}')[en]
    elif v==17:
        a,b=[round(f[k][0],1) for k in ('chairCm','lampCm')]
        label=(f'등받이 {a:g} cm  ·  조명 {b:g} cm',f'Chair {a:g} cm  ·  Light {b:g} cm')[en]
    elif v in (1,12):
        k=row['layout']+1
        label=(f'위 창의 배치 번호 {k}',f'Upper pane  ·  Layout {k}')[en]
    elif v==2:
        label=(('어두운 유리','Dark pane'),('정면 사진','Front view'))[f is not None][en]
    elif v==10:
        label=('창 위의 흰 고리','White ring on glass')[en]
    else:
        label=(f'눈 위치 오른쪽 {f["eyeCm"][0]} cm',f'Eye {f["eyeCm"][0]} cm right')[en]
    return ('자체 실험  ·  ','Model  ·  ')[en]+label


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

    if row['view'] in (1,12):
        for i,k in enumerate((1,2,3,1,2,3)):
            x,dy,face=_fit(str(k),44)
            result.append((str(k),x+222+i*146-540,877+dy,face,GOLD))
    return result


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need native train square')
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
