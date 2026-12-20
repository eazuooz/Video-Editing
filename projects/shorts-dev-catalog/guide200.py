"""Readable external labels for a pop-up postcard."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score200 as score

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


TEXT=(
 ('서로 다른 크기의 종이','Two different paper shapes','가까운 틀 40 cm  ·  먼 종이 120 cm','Near frame 40 cm  ·  Far sheet 120 cm'),
 ('시점만 바꾸면?','Move just the eye','두 종이는 그대로예요','The paper stays still'),
 ('그림만 있는 다리','A bridge in a picture','점선은 그림  ·  받치는 면이 없어요','Dashes mark an image with no support'),
 ('돌판 모양을 복사해요','Copy the shape of a slab','원본은 그대로  ·  사본만 자를 거예요','Keep the original  ·  Cut the copy'),
 ('엽서의 네 모서리','Four corners of a postcard','렌즈에서 출발하는 네 줄','Four lines from the lens'),
 ('사각뿔 안의 한 구간','Part of a pyramid','가까운 면과 먼 면을 정해요','Set a near face and a far face'),
 ('위에서 본 자를 범위','Cutting limits from above','가까운 선 1 m  ·  먼 선 3 m','Near line 1 m  ·  Far line 3 m'),
 ('양옆도 잘라요','Trim both sides','앞쪽 폭 1 m  ·  뒤쪽 폭 3 m','Near width 1 m  ·  Far width 3 m'),
 ('5 m 옆 시험대','Next table  ·  5 m away','창살을 그대로 두고 돌판만 넣으면?','What if the bars stay in place?'),
 ('비우지 않고 넣은 돌판','Paste without clearing','바닥이 있어도 가운데가 막혀요','Floor in place  ·  Path still blocked'),
 ('하늘만 담은 엽서','A sky-only postcard','노란 틀 안을 먼저 비워요','Clear the space inside the gold frame'),
 ('창살 다섯 줄의 가운데','Five bars from the front','바깥 두 줄과 위아래 끝은 남아요','Outer bars and ends stay in place'),
 ('통로만 열면?','An opening without a bridge','통로는 열려도 바닥은 없어요','A clear opening with no floor'),
 ('먼저 넣고 나중에 비우면?','Paste first and clear last?','새로 넣은 조각까지 잘려요','The new piece gets cut out too'),
 ('먼저 비우고 나중에 넣기','Clear first, then paste','창살 가운데를 비운 뒤 돌판을 넣어요','Clear the bars, then add the slab'),
 ('두 바닥이 이어졌어요','The banks are connected','엽서에 담긴 길이 2 m  ·  틈 2 m','Captured length 2 m  ·  Gap 2 m'),
 ('아까 막힌 자리를 지나갈까?','Will it get past the bars?','가운데 길을 따라가는 공을 보세요','Follow the marble along the middle'),
 ('같은 자리  ·  다른 엽서','Same place  ·  Different cards','빈 엽서는 통로  ·  돌판은 다리까지','Sky clears the way  ·  Slab adds a bridge'),
)


def titles(r,lang='ko'):
    k={'ko':0,'en':1}[lang]
    a,b,c,d=TEXT[r['view']-1]
    if r['id'] in (7,8):
        a,b='직접 건널 수 있는 길','A path you can cross'
        c,d='원리 비교용 엽서 실험','Our model illustrates the difference'
    if r['id']==36:
        a,b='다시 보기  ·  가운데 세 줄','Replay  ·  Three middle bars'
    return (a,b)[k],(c,d)[k]


def clockline(r,lang):
    f=score.frame(r)
    v=r['view']
    if r['cam']==0:
        difference=f"{f['separationCm']:.1f}".removesuffix('.0')
        tip=(f'화면의 중심 차이 {difference} cm',f'Center offset on screen  ·  {difference} cm')
    elif v in (4,5,6):
        tip=('가까운 쪽은 아래','Near end at the bottom')
    elif v in (7,8):
        a,b=f['sampleDepthsCm']
        tip=(f'렌즈에서 {a:g} ~ {b:g} cm',f'{a:g} to {b:g} cm from lens')
    elif r['cam']==3:
        tip=('가운데 세 줄을 잘랐어요','Three middle bars cut') if f['openCenter'] else (
            '다섯 줄 그대로','Five intact bars')
    else:
        status=f['ball']['status']
        tip={'blocked':('창살에 멈춤','Blocked by a bar'),
             'falling':('공이 떨어져요','Falling'),
             'caught':('아래 받침에 멈춤','Caught on the tray'),
             'across':('건너편 도착','Across the gap'),
             'rolling':('공이 굴러가요','Rolling'),
             'ready':('출발 전','Ready')}[status]
        if status=='ready' and v in (9,14,15,16):
            tip={'unchanged':('창살과 틈','Bars and gap'),
                 'overlap':('창살과 돌판','Bars and slab'),
                 'cleared':('창살 가운데만 비움','Middle cleared'),
                 'erasedLast':('돌판도 사라짐','Slab gone too'),
                 'joined':('돌판이 길을 이음','Slab connects both sides')}[f['phase']]
    en=lang=='en'
    prefix=('자체 실험  ·  ','Model  ·  ')
    if r['cam']==4:
        prefix=('모형 중앙 단면  ·  ','Model center slice  ·  ')
    return prefix[en]+tip[en]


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
        raise ValueError('Need native card square')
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
