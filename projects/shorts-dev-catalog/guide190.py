"""Readable external labels for the brick tile."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score190 as score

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


HEADINGS=[["같은 벽돌 두 장","Two identical bricks"],["색만 칠한다면","Paint alone"],["면이 향한 방향","Which way is out?"],["모서리를 기울이면","Tilting the edges"],["보라색 그림의 정체","Why the purple map?"],["색에서 방향으로","Reading direction"],["두 그림을 겹치면","Applying the map"],["왼쪽에서 비추기","Light from the left"],["직접 받는 빛","Direct light"],["빛만 움직이면","Move the light"],["거꾸로 읽는 실수","A flipped channel"],["납작한 그림에도","On a flat sprite"],["한 장마다 한 쌍","A pair for each drawing"],["옆으로 돌려 보면","Turn it sideways"],["진짜 옆면과 비교","A real side face"],["남는 폭","Width at an angle"],["어디까지 그릴까?","Where geometry matters"],["빛과 윤곽","Light and outline"]]
KEYS=[('색','Paint'),('평면','Flat'),('법선 표시','Normals'),('방향 그림','Normal map'),
      ('방향 읽기','Directions'),('법선 맵 적용','Mapped'),('좌우 반전','Flipped'),
      ('얇은 판','Flat tile'),('옆면 추가','Solid tile'),('방향 있는 배지','Mapped pin'),('그림 배지','Flat pin')]


def titles(row,lang):
    v=row['view']
    k=int(lang=='en')
    t=row['clock']
    modes=row['caseName'].split(':')
    a,b=[score.frame(m,t)for m in modes]
    if v in (14,15,16,18):
        d=a['yaw10']/10
        x,y=a['width'],b['width']
        tip=(f'{d:g}도   왼쪽 {x}mm  ·  오른쪽 {y}mm',f'{d:g}°   Left {x} mm  /  Right {y} mm')
    elif v in (7,8,9,10):
        x,y=b['left']['percent'],b['right']['percent']
        tip=(f'오른쪽 판의 직접광   {x}  ·  {y}',f'Right tile  /  Direct light   {x}  ·  {y}')
    elif v in (5,6):
        tip=('빨강은 좌우  ·  파랑은 앞쪽','Red for sideways  /  Blue for forward')
    elif v==3:tip=('앞을 향한 세 막대의 방향 표시','Three markers point forward')
    else:
        light=('왼쪽','Left') if t<30 else ('오른쪽','Right') if t>30 else ('정면','Front')
        tip=(light[0]+'에서 오는 빛','Light from the '+light[1].lower())
    return HEADINGS[v-1][k],tip[k]


def clockline(row,lang):
    k=int(lang=='en')
    a,b=(KEYS[m][k]for m in score.expected(row)['modes'])
    return ('왼쪽  '+a+'     오른쪽  '+b,'Left  '+a+'     Right  '+b)[k]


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
