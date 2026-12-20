"""Readable external labels for a bookshop visibility experiment."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score161 as score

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


HEADINGS=[["사라진 노란 모자","Where did the cap go?"],["아직 걷고 있을까?","Still walking?"],["창의 중심은 가슴 한가운데","Track the chest"],["거리가 만드는 회색 지도","Distance sets the shade"],["어디까지 열어 줄까?","Where should we cut?"],["경계는 그대로 남는다","The edge stays"],["기준을 낮추면 좁아지는 창","A smaller opening"],["신발과 옆 책까지 보이는 창","Shoes and books in view"],["출발점에 묶어 둔 창","Fixed at the start"],["걸음을 따라가는 창","Follow the shopper"],["파란 책까지 지워 버린 실수","Where are the blue books?"],["화면 위치에 거리까지 비교","Check the depth too"],["손님이 제일 앞에 있다면?","Closer than both shelves"],["그림만 달라진 책장","Same shelf geometry"],["가려진 몸에만 밝은색을","Highlight the hidden body"],["손님 옆의 책을 찾아보세요","Look beside the shopper"],["어디까지 보고 싶나요?","How much should we show?"]]
NOTES={
    'solid':('책장 뒤에 숨은 손님','Shopper behind the shelf'),
    'front':('손님 3 m · 앞 책장 4 m','Shopper 3 m · Shelf 4 m'),
    'mask':('중심 0 · 반지름 240에서 1','Centre 0 · At 240 pixels, 1'),
    'fixed':('창은 왼쪽 · 손님은 오른쪽으로','Window stays · Shopper moves'),
    'bothShelves':('앞뒤에 모두 난 구멍','Both shelves cut'),
    'cut':('주황 책장 뒤로 파란 책이 보여요','Blue books behind orange'),
    'silhouette':('책장은 그대로 · 위치만 표시','Position only · Shelf intact')}


def titles(row,lang):
    k={'ko':0,'en':1}[lang]
    s=score.expected(row)
    tips={6:('0.5 미만만 지워요','Cut below 0.5 only'),
          7:('모자와 신발이 가려져요','Cap and shoes obscured'),
          10:('가슴과 창의 중심이 같은 곳','Chest and window aligned'),
          14:('충돌 설정은 그대로','Collision unchanged')}
    return HEADINGS[row['view']-1][k],tips.get(row['view'],NOTES[s['case']])[k]


def clockline(row,lang):
    s=score.expected(row)
    k={'ko':0,'en':1}[lang]
    if row['view'] in (11,12):
        return ('주황 4 m · 손님 6 m · 파랑 8 m','Orange 4 m · Shopper 6 m · Blue 8 m')[k]
    if s['case']=='mask':
        return ('검정 0 · 회색 0.5 · 흰색 1','Black 0 · Grey 0.5 · White 1')[k]
    if s['case'] in ('cut','bothShelves','fixed'):
        c,r=s['cutoff'],s['radius']
        return (f'기준 {c:g} · 반지름 {r:g} 픽셀',f'Cutoff {c:g} · Radius {r:g} px')[k]
    return ('서점 실험 · 주황 4 m · 파랑 8 m','Bookshop · Orange 4 m · Blue 8 m')[k]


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
    v=row['view']
    s=score.expected(row)
    x,y=map(round,s['centre'])
    if v in (3,4,5,6):
        draw.ellipse((x-10,y-10,x+10,y+10),outline=INK,width=6)
        draw.ellipse((x-8,y-8,x+8,y+8),outline=WHITE,width=3)
    if v==6:
        u=x+120
        draw.polygon([(u-17,y-53),(u+17,y-53),(u,y-15)],fill=GOLD,outline=INK,width=3)
    if v in (11,12,16):
        draw.polygon([(x+75,y-64),(x+109,y-64),(x+92,y-28)],fill=GOLD,outline=INK,width=3)
    return out


def contact_sheet(images,cols=4):
    items=list(images)
    if type(cols)!=int or cols<=0 or not items or any(im.size!=(1080,1080) for im in items):
        raise ValueError('Expected 1080 review panels')
    out=Image.new('RGB',(375*cols,375*((len(items)+cols-1)//cols)),INK)
    for j,pic in enumerate(items):
        out.paste(pic.resize((375,375),Image.Resampling.LANCZOS),(375*(j%cols),375*(j//cols)))
    return out
