"""Readable external labels for a drummer theater."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score204 as score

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
 ('도트 악사의 한 박자','One beat on our stage','옷을 입어도 동작이 이어질까?','Will the motion survive a costume change?'),
 ('몸만 네 장','Four body drawings','그림 한 장에 12틱  ·  1초에 60틱','12 ticks per drawing  ·  60 ticks per second'),
 ('같은 순간에 모자만 교체','A hat swap in one pose','북채와 손의 위치를 보세요','Watch the hand and the drumstick'),
 ('그림판 사이를 벌리면','Pull the layers apart','뒤 자락  ·  몸  ·  앞섶  ·  모자','Tails  ·  Body  ·  Front  ·  Hat'),
 ('발밑의 표시에 맞춰요','Match the marks at the feet','한 자리에 포개면 한 명이 보여요','Aligned layers make one musician'),
 ('겉옷 바꾸기','A new coat','겉옷 앞뒤만 교체  ·  몸과 모자 유지','Change both panels  ·  Keep body and hat'),
 ('옷은 첫 그림에 고정','Keep the clothes on pose one','팔을 들 때 소매는 어디로 갈까요?','Will the sleeve move up too?'),
 ('손목과 소매가 어긋나요','A cuff out of place','흰 원은 손목  ·  노란 원은 소매 끝','White ring for wrist  ·  Gold for cuff'),
 ('옷도 같은 번호로','Give the coat the same pose','두 원이 한 자리에 모여요','The two marks meet'),
 ('몸과 옷을 함께 넘기기','Advance the layers together','네 자세가 한 바퀴 돌아요','Four poses complete the cycle'),
 ('어디가 가려질까요?','What disappears?','뒤 자락을 나중에 그리면 다리가 숨어요','Tails on top hide the legs'),
 ('뒤 자락은 몸보다 먼저','Tails go behind the body','같은 자리에서 다리가 다시 보여요','The leg comes back into view'),
 ('앞섶까지 몸 뒤에 두면?','Put the front panel behind too?','가슴 장식이 몸에 가려져요','The body hides the chest detail'),
 ('앞섶은 몸 위에','Front panel over the body','다리도 가슴 장식도 보여요','We can see the leg and the trim'),
 ('모자 5개와 겉옷 10벌','5 hats and 10 coats','한 칸이 옷차림 하나  ·  모두 50가지','One square per outfit  ·  50 combinations'),
 ('네 자세에 필요한 그림 수','Drawings for four poses','몸 4장  ·  모자 20장  ·  겉옷 앞뒤 80장','4 body  ·  20 hat  ·  80 coat drawings'),
 ('겉옷 한 벌을 더하면','Add one more coat','통째로 5 × 4  ·  겉옷만 2 × 4','Whole figure 5 × 4  ·  Coat only 2 × 4'),
 ('새 옷도 네 자세로','Four poses for the new coat','동작과 앞뒤 순서 모두 확인해요','Check the motion and the layer order'),
)


def titles(r,lang='ko'):
    k={'ko':0,'en':1}[lang]
    a,b,c,d=TEXT[r['view']-1]
    if r['id'] in (33,34):
        c,d='정강이가 보이는지 살펴보세요','Keep an eye on the shin'
    if r['id']==39:
        c,d='가슴에 있는 장식을 찾아보세요','Watch the trim on the chest'
    return (a,b)[k],(c,d)[k]


def clockline(r,lang):
    f=score.frame(r)
    i,v=r['id'],r['view']
    number=f['index']+1
    if v in (4,5):
        tip=('옆에서 본 순서' if r['spread'] else '정면에서 포갠 모습',
             'Side view of layers' if r['spread'] else 'Layers aligned')
    elif v in (7,8,9,10):
        sleeve=1+next(q['index'] for q in f['layers'] if q['part']=='front')
        if v in (8,9):
            n=int(f['cuffError'])
            tip=(f'몸 {number}  ·  옷 {sleeve}  ·  차이 {n}칸',
                 f'Body {number}  ·  Coat {sleeve}  ·  Gap {n}')
        else:
            tip=(f'몸 {number}번  ·  옷 {sleeve}번',f'Body {number}  ·  Coat {sleeve}')
    elif 11<=v<=14:
        probe='shin' if v<13 else 'chest'
        name=f['probes'][probe]
        tip={'back':('다리 위로 뒤 자락','Tails cover the leg'),
             'body':('정강이가 보여요','Leg visible') if probe=='shin' else
                    ('가슴에 몸만 보여요','Only the chest is visible'),
             'front':('가슴에 앞섶이 보여요','Front panel visible')}[name]
    elif v==15:
        h,c=r['hat']+1,r['coat']+1
        tip=(f'모자 {h}번  ·  겉옷 {c}번',f'Hat {h}  ·  Coat {c}')
    elif v in (16,17):
        a,b=score.board(r)
        if i==51:
            tip=('새로 그릴 그림만 세요','Count only the new drawings')
        elif i in (48,52) and r['tick']<60:
            tip=(f'온몸 그림 세는 중  ·  {a}장',f'Counting full figures  ·  {a}')
        elif i in (49,53) and r['tick']<60:
            tip=(f'부위별 그림 세는 중  ·  {b}장',f'Counting separate layers  ·  {b}')
        elif not b:
            tip=(f'위  ·  온몸 그림 {a}장',f'Top  ·  {a} full figures')
        else:
            tip=(f'위 통째로 {a}장  ·  아래 분리 {b}장',
                 f'Top whole {a}  ·  Bottom layers {b}')
    else:
        tip=(f'자세 {number} / 4',f'Pose {number} of 4')
    k={'ko':0,'en':1}[lang]
    return ('자체 실험  ·  ','Model  ·  ')[k]+tip[k]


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
        raise ValueError('Need native stage square')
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
