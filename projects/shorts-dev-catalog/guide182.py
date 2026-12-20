"""Readable external labels for the street."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score182 as score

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


HEADINGS=[["빗줄기만 보면","Rain streaks alone"],["높이 5미터","Five metres up"],["한 칸씩 내려가기","Move one tick at a time"],["먼저 닿는 쪽","Who lands first?"],["한꺼번에 닿으면","All at once"],["서로 다른 빗방울","Stagger the drops"],["다시 쓰는 방울","Reuse the drops"],["땅의 반응은?","What does the ground do?"],["어두워진 노면","Darker asphalt"],["바닥 속 가로등","A lamp below the road"],["물이 고인 자리","A shallow puddle"],["번지는 물결","Spreading ripples"],["위로 튀는 물","Splash back up"],["낙하와 충돌","Fall and impact"],["지붕 아래도 비?","Rain under the roof?"],["먼저 닿는 표면","The first surface"],["다시 처음으로","Back to the start"],["비가 닿은 흔적","Where rain lands"]]


def titles(row,lang):
    v=row['view']
    k=int(lang=='en')
    a=score.expected(row)
    if v==4 and row['clock']>=30:
        tip=('왼쪽 30칸 · 오른쪽 '+('40칸' if row['clock']==40 else '낙하 중'),
             'Left 30 ticks · Right '+('40 ticks' if row['clock']==40 else 'falling'))
    elif v in (2,3,4,5):
        t=row['clock']
        tip=(f'60분의 1초씩 · {t}칸 · 도착 {a["hits"]}개',f'Tick {t} at 60 Hz  /  {a["hits"]} arrivals')
    elif v in (6,7):
        tip=('방울 162개 · 시차 두기','162 drops · Staggered timing')
    elif v in (15,16,18):
        tip=(f'지붕 아래 빗방울 {a["under"]}개',f'Drops below the roof  {a["under"]}')
    elif v in (12,13,14):
        tip=(f'물결 {a["rings"]}개 · 물튀김 {a["sparks"]}곳',f'Ripples  {a["rings"]}  /  Splashes  {a["sparks"]}')
    elif row['pool']:
        tip=('고인 물의 경계','Puddle boundary')
    elif row['mirror']:
        tip=('빛이 비치는 지점','Reflected light')
    elif row['wet']:
        tip=('색만 바뀐 바닥','Only the road colour changes')
    else:
        tip=('노면 반응 없음','No surface response')
    return HEADINGS[v-1][k],tip[k]


def clockline(row,lang):
    return ('정류장 빗방울 실험','Rain at a bus stop')[int(lang=='en')]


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
