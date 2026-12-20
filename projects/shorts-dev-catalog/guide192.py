"""Readable external labels for a moving observer and two bells."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score192 as score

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
    ('걸으면서 앞을 보려면?','Face forward while moving?',
     '왼쪽 지도  ·  흰 화살표가 몸의 앞','Map  ·  White arrow shows facing'),
    ('시간의 오카리나의 Z 주목','Z-targeting in Ocarina of Time',
     '종과 로봇은 원리 설명용 모형','Our courtyard illustrates the idea'),
    ('주목하기와 풀기','Focus on and off',
     '선택한 종 위의 흰 고리를 보세요','Watch for a ring above the chosen bell'),
    ('어느 종이 가까울까?','Which bell is closer?',
     '우리 규칙  ·  가까운 종부터','Our rule  ·  Nearest first'),
    ('단번에 방향 전환','Turn instantly',
     '한 눈금에 90도','90 degrees in one tick'),
    ('나눠서 방향 전환','Spread out the turn',
     '한 눈금에 3도씩  ·  30번','3 degrees per tick  ·  30 steps'),
    ('일반 이동  ·  오른쪽','Free movement  ·  Right',
     '지도의 분홍 자취는 직선','The pink trail runs straight'),
    ('주목한 채 오른쪽으로','Focus on  ·  Move right',
     '첫 종을 보면서 옆으로 걸어요','Step sideways facing the first bell'),
    ('이번엔 왼쪽으로','Now go left',
     '같은 원을 따라 돌아와요','Retrace the arc'),
    ('앞으로 갔다가 뒤로','Forward and back',
     '물러설 때도 종을 바라봐요','Face the bell even when backing up'),
    ('다른 종을 향해 전진','Advance on the other bell',
     '지도는 고정  ·  오른쪽 종으로 전진','Fixed map  ·  Advance toward the right bell'),
    ('표식을 지우면?','Hide the marker',
     '아직 시점이 움직이지 않았어요','The camera has not turned yet'),
    ('나비가 위치를 알려 준 방법','How Navi showed the target',
     '위치 안내를 흰 고리로 표현했어요','A white ring illustrates the cue'),
    ('어떤 대상인지 알려 줘요','Show which target it is',
     '안뜰에서는 색과 모양을 써요','In our court we use color and shape'),
    ('시점이 돌기 전에도','Before the camera turns',
     '노란 원은 첫 종  ·  청록 세모는 둘째 종','Gold circle  ·  First     Teal triangle  ·  Second'),
    ('색 없이 구별해요','Tell them apart without color',
     '원은 낮은 소리  ·  세모는 높은 소리','Circle  ·  Low tone     Triangle  ·  High tone'),
    ('언제 종을 울릴 수 있을까?','When is the bell in range?',
     '우리 규칙  ·  2 m 이내','Our rule  ·  Within 2 m'),
    ('첫 종을 향해 옆걸음','Step sideways facing the first bell',
     '몸은 종 쪽  ·  발은 옆으로','Face the bell  ·  Step to the side'),
)


def titles(row,lang='ko'):
    k={'ko':0,'en':1}[lang]
    a,b,c,d=TEXT[row['view']-1]
    return (a,b)[k],(c,d)[k]


def clockline(row,lang):
    f=score.frame(row)
    v=row['view']
    en=lang=='en'
    bell=f['focus']
    text=('주목 꺼짐','Focus off') if not bell else (
        ('첫 종 주목','First bell') if bell=='A' else ('둘째 종 주목','Second bell'))
    if v==4:
        text=('앞 3 m   ·   오른쪽 4 m','Ahead 3 m   ·   Right 4 m')
    if v in (5,6):
        a=round(f['yaw'])
        text=(f'시점 {a}도',f'Camera {a} degrees')
    if v in (7,8,9,10,11,18):
        d=f['distancesCm']['B' if v==11 else 'A']/100
        name=('둘째 종','Second bell') if v==11 else ('첫 종','First bell')
        text=(f'{name[0]}까지 {d:.2f} m',f'{name[1]}  ·  {d:.2f} m')
    if v==12:
        text=('표식 끔','Marker hidden')
    if v==16:
        text=('첫 종  ·  낮은 소리','First  ·  Low tone') if bell=='A' else ('둘째 종  ·  높은 소리','Second  ·  High tone')
    if v==17:
        d=f['cue']['rangeCm']/100
        status=('울릴 수 있음','In range') if f['cue']['inReach'] else ('아직 멀어요','Too far')
        text=(f'{d:.2f} m  ·  {status[0]}',f'{d:.2f} m  ·  {status[1]}')
    return ('자체 실험  ·  ','Model  ·  ')[en]+text[en]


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

    f=score.frame(row)
    key=score.INPUTS.index(f['key'])
    text=(('대기','오른쪽','왼쪽','앞','뒤'),('Idle','Right','Left','Up','Down'))[lang=='en'][key]
    x,dy,face=_fit(text,44)
    result.append((text,x+409,224+dy,face,WHITE))
    return result


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need native courtyard square')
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
