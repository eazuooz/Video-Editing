"""Readable external labels for two identical mechanical couriers."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score147 as score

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
    ('같은 표적까지 두 칸','Two spaces to the target'),
    ('위쪽 시계가 멈춘 이유는?','Why did the top clock stop?'),
    ('명령이 올 때까지 기다린다','Wait for the next order'),
    ('생각할 때 적도 멈춘다면?','If enemies waited for you'),
    ('같은 장치로 두 방식 비교','Same machine, two clocks'),
    ('한 턴을 열 눈금으로','Ten ticks per turn'),
    ('들어 올리기  ·  한 눈금','Lift  ·  one tick'),
    ('두 칸 이동  ·  스무 눈금','Two spaces  ·  twenty ticks'),
    ('망치 뻗기  ·  네 눈금','Extend  ·  four ticks'),
    ('표적이 켜질 때까지','Until contact'),
    ('시계를 누가 넘길까?','Who advances time?'),
    ('우리 시계는 초당 스무 눈금','Our clock ticks 20 times a second'),
    ('한 번 찍으면 언제 닿을까?','One order  ·  when will it hit?'),
    ('같은 시계를 다른 간격으로 본다면?','Two views of the same clock'),
    ('찍기, 다가가기, 치기','Choose, approach, strike'),
    ('위쪽에 남은 명령을 주면?','Finish the orders up top'),
    ('언제 시간이 흘렀나요?','When did time pass?'))


def titles(row,lang):
    k={'ko':0,'en':1}[lang]
    upper,lower=score.expected(row)
    if row['view']==14:
        tip=('판정 1.25초  ·  화면은 75와 76프레임','Hit at 1.25 s  ·  Frames 75 and 76')
    elif row['view'] in (6,7,8,9,10):
        tip=('준비 1  +  이동 20  +  타격 4','Lift 1  +  Move 20  +  Strike 4')
    elif upper['hit']:
        tip=('같은 위치에서 같은 눈금에 닿았다','Same place and tick at impact')
    elif lower['hit']:
        tip=('아래는 1.25초에 닿았다','Lower hit registered at 1.25 s')
    else:
        tip=('위는 명령을 기다리고 아래는 간다','Top waits  ·  Bottom keeps going')
    return HEADINGS[row['view']-1][k],tip[k]


def clockline(row,lang):
    a,b=score.expected(row)
    labels=('위 30장','아래 60장','Top 30 fps','Bottom 60 fps') if row['view']==14 else (
        '위 수동','아래 자동','Manual','Auto')
    t,u=labels[:2] if lang=='ko' else labels[2:]
    unit='동작 비용' if lang=='ko' else 'Cost'
    return f"{unit} · {t} {a['ticks']}/25   ·   {u} {b['ticks']}/25"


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
        raise ValueError('Need native experiment square')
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
