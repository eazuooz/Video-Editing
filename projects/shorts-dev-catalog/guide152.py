"""Readable external labels for a 3x3 harbour switchboard."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score152 as score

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


HEADINGS=[["단추는 하나","One button"],["동그라미는 왼쪽 문","Circle on the left"],["한 칸 아래로","Down one slot"],["이름만 바꾸면?","Change the name"],["첫 칸부터 찾는다","Find a starting sign"],["이름 · 연결 · 올리기","Name · Link · Lift"],["빈칸에서 멈춘다","A gap breaks the line"],["왼쪽에서 오른쪽으로","Read left to right"],["위에서 아래로","Read from the top"],["꺾이는 줄은 끊긴다","No turns at the link"],["순서도 맞아야 한다","Order matters"],["맞는 줄만 켠다","Keep a valid line"],["불 켜진 문이 반응","The lit gate responds"],["오류 실험 · 옛 연결 유지","Fault · Old route retained"],["수정 · 새로 읽은 연결만","Fix · Only new routes"],["고리 하나에 두 줄","Two lines share a link"],["빈칸 하나가 두 줄을 끊는다","One gap breaks both lines"]]


def titles(row,lang):
    k={'ko':0,'en':1}[lang]
    view=row['view']
    s=score.expected(row)
    if 0<s['shift']<45:
        tip=('이동 중 · 잠시 연결 해제','Sliding · Contacts lifted')
    elif s['output']!=s['mask']:
        tip=('오류 · 왼쪽 연결이 남았다','Fault · Left route is stale')
    elif row['clock']<90:
        tip=('동그라미는 왼쪽 · 마름모는 오른쪽','Circle on left · Diamond on right')
    elif not s['output']:
        tip=('켜진 등이 없어서 둘 다 닫힌다','No lights · Both shut')
    elif s['output']==3:
        tip=('가로와 세로가 동시에 연결된다','Both directions connect')
    elif s['output']==2:
        tip=('오른쪽 마름모만 연결된다','Only the diamond connects')
    else:
        tip=('왼쪽 동그라미만 연결된다','Only the circle connects')
    return HEADINGS[view-1][k],tip[k]


def clockline(row,lang):
    n=score.expected(row)['routes']
    if lang=='ko':
        return f"유효한 줄 {n}개  ·  "+('단추 누름' if row['clock']>=100 else '단추 대기')
    return f"Valid lines {n}  ·  "+('Button held' if row['clock']>=100 else 'Button ready')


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
