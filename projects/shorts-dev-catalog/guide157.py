"""Readable external labels for a pair of matched views."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score157 as score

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


HEADINGS=[["같은 물 모양, 다른 계산","Different simulations"],["흙은 상자 · 물은 공","Dirt as boxes · Water as balls"],["공마다 자리 하나","One position per ball"],["받침 하나를 빼면?","Pull the middle support"],["양쪽 상자는 그대로","The side boxes stay"],["중심보다 먼저 닿는 끝","The edge arrives first"],["작게 튀고 멈춘다","A short bounce"],["위치는 그대로, 모양만 다르게","Same positions, new surface"],["두 공만 확대해 본다면?","Zoom in on two balls"],["가운데 밝기는 두 값의 합","Midpoint · Add both glows"],["밝기 합이 0.8 이상이면 파랑","Blue at 0.8 or higher"],["흐린 부분은 지우고 가까이","Drop the dim edges"],["닿기 전에도 연결","Connected before contact"],["각각은 모자라도 합치면?","Only the sum is enough"],["가운데부터 끊긴다","A split at the midpoint"],["같은 순간을 양쪽에","Same moment in both tanks"],["움직임과 그림을 나눠 보자","Motion and surface"]]


def titles(row,lang):
    k={'ko':0,'en':1}[lang]
    v=row['view']
    s=score.expected(row)
    if s['pair']:
        mid=s['mid']
        tip=(f'가운데  {mid/2:.3f} + {mid/2:.3f} = {mid:.3f}',
             f'Midpoint  {mid/2:.3f} + {mid/2:.3f} = {mid:.3f}')
        # Only print a sum when both displayed addends agree exactly.
        if 2*round(mid/2,3)!=round(mid,3):
            tip=(f'가운데 밝기 합  {mid:.3f}',f'Midpoint sum  {mid:.3f}')
    elif v==17:
        tip=('정지 화면 · 같은 높이에 남은 물','Paused · Compare both heights')
    elif s['gate']:
        tip=('받침을 열기 전 · 네 공은 제자리','Gate shut · All four stay still')
    else:
        tip=('가운데 두 공만 통과','Only two balls pass through')
    return HEADINGS[v-1][k],tip[k]


def clockline(row,lang):
    s=score.expected(row)
    pair=s['pair']
    label=('밝기 합','Light') if s['glow'] else ('물 표면','Water')
    if pair:
        dist=s['x'][1]*2-80
        return (f'공 사이 틈 {dist:g} mm  ·  오른쪽 {label[0]}' if lang=='ko' else
                f'Gap {dist:g} mm  ·  Right: {label[1]}')
    return '왼쪽은 움직임 · 오른쪽은 그림' if lang=='ko' else 'Motion on left · Surface on right'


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
