"""Readable external labels for the light gate."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score171 as score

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
    ('어느 쪽이 반격할 수 있을까?','Which dodge earns a counter?'),
    ('피하지 않으면?','What if we stay still?'),
    ('먼저 회피만 눌러 봐요','Try dodging by itself'),
    ('보호는 얼마나 갈까?','How long does protection last?'),
    ('처음 다섯 칸을 금색으로','The first five ticks are gold'),
    ('공격이 오지 않는다면?','What if nothing comes near?'),
    ('청록색 테까지가 감지 범위','The mint rim detects light'),
    ('스치기만 해도 될까?','What if the ring just misses?'),
    ('조금 더 가까이서 출발','Start a little closer'),
    ('마지막 금색 칸을 보세요','Watch the last gold tick'),
    ('불이 켜졌을 때','When the counter lamp lights'),
    ('공격을 누르면?','Now press attack'),
    ('너무 늦게 누르면?','What if we press too late?'),
    ('한 칸 일찍 피하면?','Dodge one tick earlier'),
    ('같은 순간에 감지했는데','The light arrives at the same tick'),
    ('이번에도 보호는 성공','Protection still works'),
    ('눈금 60에서 두 번을 비교','Compare both dodges at tick 60'),
    ('우리가 정한 두 가지 조건','Two rules in our model'),
)


def titles(row,lang='ko'):
    k={'ko':0,'en':1}[lang]
    i,v,t=row['id'],row['view'],row['clock']
    if v==1: tip=('게임의 내부 시간은 미확인','Actual game timing unverified')
    elif v==2: tip=('구슬이 빨개지면 피해','Red means damage')
    elif v==3: tip=('56에서 회피 시작','Dodge starts at tick 56')
    elif v==4: tip=(('1초에 60칸','60 ticks per second') if i==12 else
                   ('금색과 청록색  ·  총 18칸 보호','Gold and mint  ·  18 protected ticks'))
    elif v==5: tip=('금색만으로는 불이 안 켜져요','Gold alone leaves the lamp dark')
    elif v==6: tip=('고리 없음  ·  반격 없음','No ring  ·  No counter')
    elif v==7: tip=('주황색 고리가 테 안으로','The orange ring reaches the rim')
    elif v==8:
        gap=score.expected(row)['gapMm']/10
        tip=(f'몸까지 {gap:g} cm  ·  감지만 성공',f'Gap {gap:g} cm  ·  Detected without a hit')
    elif v==9: tip=(('15 cm 더 가까이  ·  회피 57에서 56','15 cm closer  ·  Dodge at 56, from 57') if i==27 else
                   ('60 감지  ·  62 몸에 닿음','Detected at 60  ·  Contact at 62'))
    elif v==10: tip=('56부터 60까지 금색  ·  감지 60','Gold from 56 to 60  ·  Detected at 60')
    elif v==11: tip=(('반격 기회  ·  아직 누르지 않음','Counter ready  ·  No attack yet') if i!=34 else
                     ('62부터 65까지 피해 차단','Contact blocked from 62 to 65'))
    elif v==12: tip=(('72에서 공격  ·  한 번만 발사','Attack at 72  ·  One pulse') if i<38 else
                     ('기회를 써서 표시등이 꺼져요','Chance used  ·  Lamp off'))
    elif v==13: tip=(('60부터 83까지  ·  24칸','24 ticks  ·  From 60 through 83') if t<84 else
                     ('84에서 공격  ·  이미 만료','Attack at 84  ·  Chance expired'))
    elif v==14: tip=('56 대신 55에서 회피','Dodge at 55 instead of 56')
    elif v==15: tip=('금색 끝 59  ·  감지 60','Gold ends at 59  ·  Detected at 60')
    elif v==16: tip=(('같은 네 칸  ·  피해 차단','Same four ticks  ·  Damage blocked') if i!=50 else
                     ('72에서 공격  ·  발사 없음','Attack at 72  ·  No pulse'))
    elif v==17: tip=(('55에서 회피  ·  청록색  ·  보호만','Dodge at 55  ·  Mint  ·  Protection only')
                     if row['dodge']==55 else
                     ('56에서 회피  ·  금색  ·  반격 가능','Dodge at 56  ·  Gold  ·  Counter ready'))
    else: tip=(('게임의 실제 판정은 미확인','Actual game rules unverified') if i==54 else
               ('보호 18칸  ·  첫 5칸에 감지하면 반격','18 protected  ·  Detect in first 5 to counter'))
    return HEADINGS[v-1][k],tip[k]


def clockline(row,lang):
    t,d=row['clock'],row['dodge']
    press=('회피 없음','No dodge') if d<0 else (f'회피 {d}',f'Dodge {d}')
    return (f'자체 실험  ·  눈금 {t}  ·  {press[0]}',
            f'Our model  ·  Tick {t}  ·  {press[1]}')[lang=='en']


@lru_cache(None)
def labels(inset,lang):
    en=lang=='en'
    items=[(('반격','Counter')[en],330,197,489,251),
           (('공격','Attack')[en],492,197,615,251)]
    if inset:
        items.extend([(('간격 확대','Gap detail')[en],54,510,286,566),
                      (('몸   감지','Body   Rim')[en],54,657,286,712)])
    result=[]
    for text,x0,y0,x1,y1 in items:
        if set(map(ord,text))-_glyphs():
            raise ValueError(text)
        face=font(38)
        a,b,c,d=face.getbbox(text)
        if c-a>x1-x0 or d-b>y1-y0:
            raise ValueError(('Plate text',text,c-a,d-b))
        result.append((text,(x0+x1-a-c)//2,(y0+y1-b-d)//2,face,WHITE))
    return tuple(result)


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
    labels(bool(row['inset']),lang)
    return result


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need native light gate square')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    draw=ImageDraw.Draw(out)
    for y in (0,1080-BAND):
        draw.rectangle((0,y,1079,y+BAND-1),fill=INK)
    for text,x,y,face,color in (*layout(row,lang),*labels(bool(row['inset']),lang)):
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
