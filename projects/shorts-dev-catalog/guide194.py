"""Readable external labels for the conveyor."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score194 as score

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


HEADINGS=[["빵 여섯 개를 옮기려면","A line of six loaves"],["똑같이 흐르는 두 줄","Same motion, two records"],["위쪽은 위치를 기록","Top row tracks positions"],["한 번에 1센티미터","One centimetre per tick"],["1초를 예순 번으로","Sixty ticks in one second"],["빵이 2만 개라면","Imagine 20,000 loaves"],["바뀌지 않는 숫자는?","What stays constant?"],["길이를 재는 법","Measure empty space"],["출구 앞의 빈칸","Space at the outlet"],["입구 쪽은 더 길게","More space at the inlet"],["두 곳만 바꾸는 조건","When two changes suffice"],["그래서 지금 어디에?","Where is the loaf?"],["두 번째 위치 찾기","Find the next position"],["한 줄을 그리는 비용","The cost of drawing a line"],["출구를 닫으면?","Block the exit"],["다음 빈틈 찾기","Find the next open gap"],["기억해 두면 되는 곳","Remember where to resume"],["몇 배 빨라질까?","How much faster?"]]


def titles(row,lang):
    v=row['view']
    k=int(lang=='en')
    a=score.expected(row)
    t=row['clock']
    x,y=a['lead'],a['tail']
    p=a['front'][0]
    tip=(f'왼쪽 빈칸 {y}cm   ·   오른쪽 빈칸 {x}cm',f'Inlet {y} cm   /   Outlet {x} cm')
    if v in (1,2,3):tip=(f'맨 앞 빵 끝   {p}cm',f'First loaf front   {p} cm')
    if v==4:tip=(f'선두 210 → {p}cm   ·   덧셈 {6*t}번',f'Front 210 to {p} cm   /   {6*t} additions')
    if v==5:tip=(f'{t}틱 × 6개 = {t*6}번',f'{t} ticks × 6 loaves = {t*6}')
    if v==6:tip=(f'{t}틱 × 2만 개 = {20000*t:,}번',f'{t} ticks × 20,000 = {20000*t:,}')
    if v==7:tip=('빵 사이 간격   15  ·  12  ·  6  ·  18  ·  9 cm','Gaps   15  /  12  /  6  /  18  /  9 cm')
    if v==8:tip=('노란 막대의 길이  9cm','Yellow bar length  9 cm')
    if v==11:tip=(f'위 {6*t}번   ·   아래 {2*t}번',f'Top {6*t}   /   Bottom {2*t} updates')
    if v==12:tip=(f'출구 360 - {x} = {p}cm',f'Outlet 360 - {x} = {p} cm')
    if v==13:tip=('270 - 20 - 9 = 241cm','270 - 20 - 9 = 241 cm')
    if v==14:
        n=2*(row['id']%3)+row['tick']//60
        tip=(f'{n+1}번째 빵 끝  {a["front"][n]}cm',f'Loaf {n+1} front   {a["front"][n]} cm')
    if v in (15,16,17):
        values='  ·  '.join(map(str,a['gaps'][::-1]))
        tip=('빵 사이 간격   '+values+' cm','Gaps   '+values+' cm')
    if v==18:tip=('당시 벨트 전체 예상치   5~10배','Estimated for belts   5 to 10 times')
    return HEADINGS[v-1][k],tip[k]


def clockline(row,lang):
    k=int(lang=='en')
    if row['view']==6:return ('2만 개 중 6개만 예시','Illustration with 6 of 20,000')[k]
    if row['view']in (15,16,17):
        if row['clock']>=75:return ('모두 정지','All stopped')[k]
        if row['clock']>=15:return ('출구 도착  ·  빈틈이 줄어들어요','At the stop   /   Gaps close')[k]
        return ('오른쪽에 멈춤판','Stop on the right')[k]
    return ('위는 위치   ·   아래는 빈틈','Positions above   /   Gaps below')[k]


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
