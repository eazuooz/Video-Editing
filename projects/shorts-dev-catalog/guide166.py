"""Readable external labels for a pair of matched views."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score166 as score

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


HEADINGS=[["같은 춤 · 다른 앞치마","One dance · Two aprons"],["입체를 돌려도 사진은 정면","A turn and a front view"],["관절을 잇고 옷을 입힌다","Joints and costume"],["어깨에서 팔꿈치로, 다시 손으로","Shoulder · Elbow · Hand"],["작은 칸으로 찍은 요리사","From a model to pixels"],["네모 한 칸의 경계는?","Look at the edges"],["한 자세에서 나오는 두 장","Two images from one pose"],["빛이 바뀌면?","What changes with the light?"],["한 장씩 이어 보는 춤","Play a series of pictures"],["다시 뽑은 앞치마","Change the apron"],["두 손은 같은 곳에","The hands still match"],["손목에 붙인 주방 장갑","Move the oven glove"],["한 박자 안에서 늦게 들기","A later lift"],["꼭대기에 닿는 시간","When the hand peaks"],["같은 순서, 다른 그림","Same order · New poses"],["준비를 길게, 내리치기는 짧게","Longer lift · Faster drop"],["다시 뽑은 그림으로 비교","Compare the new sequence"]]


def titles(row,lang):
    k={'ko':0,'en':1}[lang]
    v,i=row['view'],row['id']
    a,b=score.expected(row)
    t=row['clock']
    if v==6:
        tip=('왼쪽은 경계색 혼합 · 오른쪽은 끔','Blended on left · Crisp on right')
    elif v==8:
        tip=('왼쪽에서 비추는 빛' if i==24 else '오른쪽에서 비추는 빛',
             'Light from the left' if i==24 else 'Light from the right')
    elif v==9:
        index=b['moment']//10+1
        tip=(f'오른쪽 12장 중 {index}번째',f'Right · Picture {index} of 12')
    elif v==12:
        tip=('장갑은 왼쪽 요리사에게' if i==36 else '장갑은 오른쪽 요리사에게',
             'Glove on the left cook' if i==36 else 'Glove on the right cook')
    elif v>=13:
        tip=('왼쪽은 0.50초 · 오른쪽은 0.75초에 최고점','Peaks at 0.50 s and 0.75 s')
        if v in (15,17):
            tip=('0.50초와 0.75초 동작의 표본','Samples of the two lifts')
    elif v==3:
        tip=('뼈와 관절 · 옷을 입힌 모형','Skeleton · Dressed cook')
    elif v in (2,4,5):
        tip=('왼쪽은 입체 · 오른쪽은 48 × 48','Model on left · 48 × 48 on right')
    elif v==7:
        tip=('오른쪽은 표면 방향' if i==23 else '같은 자세의 그림 두 장',
             'Surface directions on right' if i==23 else 'Two matching pictures')
    else:
        tip=('민트색과 빨간색 · 같은 동작','Mint and red · One dance')
    return HEADINGS[v-1][k],tip[k]


def clockline(row,lang):
    t,v=row['clock'],row['view']
    if v==8:
        return '색에 조명 적용 · 표면의 방향' if lang=='ko' else 'Shaded colour · Surface normals'
    if v==6:
        return '한 칸에 16곳 · 한 칸에 한 곳' if lang=='ko' else '16 samples vs 1 per pixel'
    return (f'요리사 실험 · {t/60:.2f}초' if lang=='ko' else f'Cook demo · {t/60:.2f} s')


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
