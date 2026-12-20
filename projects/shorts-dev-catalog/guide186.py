"""Readable external labels for two independent clocks."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score186 as score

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


HEADINGS=[["네 자세","Four poses"],["사이를 채우면","Adding drawings"],["선과 색","Line and colour"],["서 있어도 움직인다","Moving at rest"],["자세 한 장의 시간","Holding a pose"],["더 부드러우면?","What if we smooth it?"],["스물네 장","Twenty-four poses"],["세 칸과 두 칸","Three frames, then two"],["바닥까지 멈추면","Freezing the ground"],["같은 순간에 누르기","One button press"],["세 칸의 차이","Three ticks apart"],["어디를 멈출까?","What should wait?"],["입체도 한 장씩","Stepped turns in 3D"],["두 겹의 거리","Layer separation"],["선의 굵기","Line weight"],["시간을 고르는 일","Choosing the timing"],["전작의 선택","An earlier game's choice"],["그림과 조작","Poses and control"]]


def titles(row,lang):
    v=row['view']
    k=int(lang=='en')
    s=score.expected(row)
    u,l=s['upper'],s['lower']
    t=row['clock']
    if v in (10,11,18):
        def state(item):
            return (('뜸','up') if item['lift'] else ('땅','down'))[k]
        tip=(f'{t}칸 · 위 {state(u)} · 아래 {state(l)}',f'Tick {t} · Top {state(u)} · Bottom {state(l)}')
    elif v in (7,8):
        tip=('스물네 장 · 3칸 + 2칸','24 poses · 3 then 2 frames')
    elif v==13:
        tip=(f"위 {u['yaw']}도 · 아래 {l['yaw']}도",f"Top {u['yaw']}° · Bottom {l['yaw']}°")
    elif v in (9,12):
        tip=('위 바닥도 멈춤 · 아래 계속 이동','Top holds the road · Bottom keeps moving')
    elif v==3:
        tip=('위 선화 · 아래 채색','Top outlines · Bottom colour')
    elif v==4:
        tip=('위 정지 · 아래 숨쉬기','Top still · Bottom breathing')
    elif v==14:
        tip=('위 한 겹 · 아래 그림자 추가','Top one layer · Bottom adds shadow')
    elif v==15:
        tip=('위 일정한 선 · 아래 굵기 변화','Top even line · Bottom varying width')
    else:
        tip=(f"위 초당 {u['rate']}장 · 아래 {l['rate']}장",f"Poses per second · Top {u['rate']} · Bottom {l['rate']}")
    return HEADINGS[v-1][k],tip[k]


def clockline(row,lang):
    if row['caseName']=='jump':return ('11칸에 동시에 입력','Both press at tick 11')[int(lang=='en')]
    return (f"태엽 오리 실험 · {row['clock']}칸",f"Wind-up duck · Tick {row['clock']}")[int(lang=='en')]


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
