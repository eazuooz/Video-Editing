"""Readable external labels for two toy waterways."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score163 as score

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
    ('거북이와 새','Turtle and bird'),
    ('버튼만 빌리면?','Borrow just the button'),
    ('표시와 반응','Signal and response'),
    ('물결만 생긴 새','Ripples but no paddling'),
    ('젓는 기능을 더하면?','Add the paddling action'),
    ('물 위에서만 전진','Paddle only on water'),
    ('물길이 끝나면?','At the end of the water'),
    ('어떤 기능이 필요할까요?','Which parts must transfer?'),
    ('대여와 동작은 따로','Loan and action timers'),
    ('늦게 누르면?','A late press'),
    ('변신하면 바뀌는 기술','Abilities that change with form'),
    ('어느 동작으로 복귀할까요?','Which action comes back?'),
    ('잘못 돌아온 걷기','Wrong return action'),
    ('빌리기 전 동작을 저장해요','Save the original action'),
    ('같은 순간에 다시 누르면?','Press again together'),
    ('착지한 뒤의 위치','Position after landing'),
    ('원래 날갯짓과 비교','Compare the original flap'),
    ('빌린 뒤에도 자기 동작으로','Back to their own actions'),
)
NAMES=(('날갯짓','Flap'),('걷기','Walk'),('수영','Swim'))
LABELS=(
    ('거북이','Turtle'),('새','Bird'),('표시만','Signal only'),('함께 빌림','Full loan'),
    ('물 위','Water'),('마른 곳','Land'),('짧은 물길','Short canal'),('일찍 누름','Early'),
    ('늦게 누름','Late'),('잘못 복귀','Wrong'),('자기 동작','Original'),
    ('빌리지 않음','No loan'),('빌린 뒤','After loan'))
LANES=((0,1),(0,2),(0,2),(0,2),(0,3),(4,5),(4,6),(2,3),(7,8),(7,8),
       (0,1),(0,9),(0,9),(9,10),(9,10),(9,10),(11,12),(0,1))


def titles(row,lang='ko'):
    k={'ko':0,'en':1}[lang]
    v=row['view']
    a,b=score.pair(row)
    x,y=a['xCm']/100,b['xCm']/100
    def metres(q):
        return f'{q:.2f}'.rstrip('0').rstrip('.')
    if v in (1,2,4,5,6,7,8,13,16):
        tip=(f'위 {metres(x)} m   아래 {metres(y)} m',f'Top {metres(x)} m   Bottom {metres(y)} m')
    elif v==3:
        tip=('물결 표시와 젓는 동작','Ripple signal and paddle action')
    elif v==9:
        tip=('대여 2초  ·  한 동작 1초','2 s loan  ·  1 s action')
    elif v==10:
        t=max(0,150-row['clock'])
        tip=(f'대여 잔여 {t/60:.2f}초   아래 {metres(y)} m',f'Loan left {t/60:.2f} s   Bottom {metres(y)} m')
    elif v in (15,17):
        tip=(f"높이  위 {a['yCm']} cm   아래 {b['yCm']} cm",f"Height  Top {a['yCm']} cm   Bottom {b['yCm']} cm")
    else:
        first,second=[NAMES[score.SLOTS.index(s['slot'])][k] for s in (a,b)]
        tip=(f'위 {first}   아래 {second}',f'Top {first}   Bottom {second}')
    return HEADINGS[v-1][k],tip[k]


def clockline(row,lang):
    k=lang=='en'
    top,bottom=[LABELS[i][k] for i in LANES[row['view']-1]]
    return (f'자체 모형  ·  위 {top}   아래 {bottom}',f'Model  ·  Top {top}   Bottom {bottom}')[k]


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
        raise ValueError('Need native canal square')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    draw=ImageDraw.Draw(out)
    for y in (0,1080-BAND):
        draw.rectangle((0,y,1079,y+BAND-1),fill=INK)
    for text,x,y,face,color in layout(row,lang):
        draw.text((x,y),text,font=face,fill=color)
    # The two button panels sit beyond the longest path. Keep all text
    # outside the character and its visible ring, even at the final landing.
    k=lang=='en'
    for j,st in enumerate(score.pair(row)):
        y=420+360*j
        if row['view'] in (9,10):
            words=('대여','동작') if not k else ('Loan','Action')
            for n,word in enumerate(words):
                draw.text((946,y-97+84*n),word,anchor='mm',font=font(38),fill=WHITE)
        else:
            word=NAMES[score.SLOTS.index(st['slot'])][k]
            draw.text((946,y-89),word,anchor='mm',font=font(40),fill=WHITE)
        # One-metre reference ticks correspond to world X on the near rail.
        for step in (0,1,2,3,4):
            draw.text((222+120*step,y+116),str(step),anchor='mm',font=font(38),fill=WHITE,
                      stroke_width=3,stroke_fill=INK)
        draw.text((785,y+116),'m',anchor='mm',font=font(38),fill=WHITE,
                  stroke_width=3,stroke_fill=INK)
    return out


def contact_sheet(images,cols=4):
    items=list(images)
    if type(cols)!=int or cols<=0 or not items or any(im.size!=(1080,1080) for im in items):
        raise ValueError('Expected 1080 review panels')
    out=Image.new('RGB',(375*cols,375*((len(items)+cols-1)//cols)),INK)
    for j,pic in enumerate(items):
        out.paste(pic.resize((375,375),Image.Resampling.LANCZOS),(375*(j%cols),375*(j//cols)))
    return out
