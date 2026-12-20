"""Readable external labels for the courier."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score178 as score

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


HEADINGS=[["발밑을 보세요","Watch the boot"],["세 장의 인사","Three poses"],["사이를 채우면","Filling the gaps"],["손보다 먼저","Before the hand moves"],["사람의 움직임을 기록하면","Recording movement"],["어디서 이어 붙일까?","Where should we join?"],["자세만 비교하면","Pose alone"],["갈 방향까지","Add the intended path"],["툭 튀는 이유","Why the jump?"],["여덟 칸에 나눠서","Across eight ticks"],["동작을 찾고 잇기","Search and blend"],["동작을 배운 모델","Learning from motion"],["어디에 쓰였을까?","In production"],["이제 발밑으로","Back to the ground"],["몸을 따라가는 발","The drifting boot"],["발을 붙인 채로","Keep the foot planted"],["크게 흔들면","Push the gesture"],["같은 움직임, 다른 무게","Same shift, different weight"]]


def titles(row,lang):
    v=row['view']
    k=int(lang=='en')
    a,b=row['left'],row['right']
    if v in (2,3):
        tip=('세 자세만  /  사이 채우기','Three poses  /  In-between poses')
    elif v in (4,5):
        tip=('직접 만든 표본 3개  /  9개','Hand-set samples   3  /  9')
    elif v in (9,10,11):
        tip=('한 번에 72 mm  /  여덟 번에 나눠서','72 mm at once  /  Over eight ticks')
    elif v==17:
        tip=('작은 인사  /  큰 인사','Small wave  /  Wide wave')
    elif score.RIGHT[v-1]=='path':
        name={'west':('왼쪽','left'),'pause':('정지','stay'),'east':('오른쪽','right')}[b['choice']]
        tip=('자세만 정지  /  경로까지 '+name[0],'Pose only  stay  /  With path  '+name[1])
    else:
        mm=a['toe']-b['toe']
        tip=(f'발 이동  {mm} mm  /  0 mm',f'Boot travel  {mm} mm  /  0 mm')
    return HEADINGS[v-1][k],tip[k]


def clockline(row,lang):
    return ('우체부 동작 실험','Courier motion test')[int(lang=='en')]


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
