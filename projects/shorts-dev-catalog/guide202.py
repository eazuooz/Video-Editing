"""Readable external labels for the two bricks."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score202 as score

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


HEADINGS=[["고양이도 벽을 팠을까?","Did a cat dig into this wall?"],["먼저 왼쪽만 보기","Look at the left brick"],["얇은 무늬의 역할","A mark on the surface"],["무늬를 비추는 상자","A projection box"],["닿은 면이 생길 때","When the box reaches the wall"],["일부만 닿게 하면?","Clip the edges"],["가장자리까지 넓히기","Reveal the whole paw"],["같은 벽의 다른 자리","Slide the same print"],["무늬 하나만 교체","Swap the pattern"],["이번엔 오른쪽 벽돌","Now carve the right brick"],["두께를 재 보면","Measure at the centre"],["정면에서는 같은데","The same outline head-on"],["시선을 기울이면","Tilt the view"],["그림도 줄어 보이지만","Foreshortening is not depth"],["홈이 곧 구멍일까요?","A dent or a hole?"],["끝까지 파 보기","Cut all the way through"],["보이는 것과 판정","What the picture can tell us"],["같은 자국의 세 가지 뜻","Three ways to leave a mark"]]


def titles(row,lang):
    v=row['view']
    k=int(lang=='en')
    a=score.expected(row)
    t=row['clock']
    r=a['solidRight']
    tip=('왼쪽은 그림   ·   오른쪽은 홈','Paint on the left   /   Recess on the right')
    if v==1:tip=('아래 단면을 먼저 보세요','Check the slices below')
    if v in (2,3):tip=('그림 아래의 벽돌  20 cm','20 cm of brick below the ink')
    if v in (4,5):
        x=a['reach']
        if x<0:tip=(f'벽까지   {-x} mm',f'Gap   {-x} mm')
        else:tip=(f'표면 안으로   {x} mm',f'Inside the surface   {x} mm')
    if v in (6,7):tip=(f'투영 폭   {a["width"]*2} mm',f'Projection width   {a["width"]*2} mm')
    if v==8:tip=(f'중심 위치   {a["offset"]} mm',f'Centre position   {a["offset"]} mm')
    if v==9:tip=[('얼룩','Stain'),('긁힘','Scratch'),('발도장','Paw print')][min(2,t//60)]
    if v in (10,11,15,16,17,18):
        tip=(f'남은 두께   200 mm   /   {r} mm',f'Thickness   200 mm   /   {r} mm')
    if v in (13,14):tip=(f'보는 각도   {a["angle"]}도',f'Viewing angle   {a["angle"]} degrees')
    if a['through']:tip=('왼쪽 200 mm   ·   오른쪽 0 mm','Left 200 mm   /   Right 0 mm')
    return HEADINGS[v-1][k],tip[k]


def clockline(row,lang):
    v=row['view']
    k=int(lang=='en')
    if v in (4,5,6,7,8):return ('금색은 투영 범위','Gold marks the projection bounds')[k]
    if v==17:return ('모양 측정   ·   충돌 판정은 별도','Geometry only   /   Collision is separate')[k]
    return ('위는 표면   ·   아래는 확대 단면','Surface above   /   Enlarged slices below')[k]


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
