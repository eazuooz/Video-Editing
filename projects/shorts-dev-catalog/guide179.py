"""Readable external labels for a net under impact."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score179 as score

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
    ('골망이 뚫릴까?','Will the ball get through?'),
    ('처음 자리를 넘으면 통과일까?','Is crossing the starting plane enough?'),
    ('작은 틀에서 시작해요','Start with a small frame'),
    ('무엇을 고정할까?','Which points stay put?'),
    ('같은 점으로 만든 천','Cloth from the same points'),
    ('가운데 한 줄을 따라가요','Follow one central cord'),
    ('먼저 위치를 예상해요','Predict a new position'),
    ('양 끝을 당겨 길이를 고쳐요','Correct the length'),
    ('얼마나 늘어나도 될까?','How much stretch should we allow?'),
    ('덜 늘어나는 그물','Less stretch'),
    ('더 잘 늘어나는 그물','More stretch'),
    ('끊어지는 규칙을 따로 더해요','Add a separate rule for breaking'),
    ('펴 놓아도 손상은 남아요','Reset the shape but keep the wear'),
    ('세 번째  ·  끊어지면 통과할까?','Shot 3  ·  Does a tear mean a pass?'),
    ('네 번째  ·  같은 그물','Shot 4  ·  Same net'),
    ('이번엔 매번 새 그물','A fresh net each time'),
    ('새 그물에 마지막 공을 쏘면?','Last shot on a fresh net'),
    ('같은 속도  ·  다른 결과','Same speed, different results'),
)


def titles(row,lang='ko'):
    k={'ko':0,'en':1}[lang]
    i,v,t=row['id'],row['view'],row['clock']
    if v==1: tip=('게임의 파손 규칙은 미확인','Game breakage rules unverified')
    elif v==2: tip=('공의 뒤쪽까지 지나야 통과','The whole ball must clear the net')
    elif v==3:
        tip=(('기둥 두 개','Two posts'),('위와 아래를 이어요','Join the top and bottom'),
             ('6행 6열  ·  점 36개','6 rows of 6  ·  36 points'))[i-9]
    elif v==4:
        tip=(('금색  ·  고정점 20개','Gold  ·  20 fixed points'),
             ('청록색  ·  움직이는 점 16개','Mint  ·  16 movable points'),
             ('틀 안쪽을 잇는 줄 40개','40 cords inside the frame'))[i-12]
    elif v==5: tip=('면은 보이기만 해요  ·  공은 줄에 닿아요','The sheet is visual  ·  Cords stop the ball')
    elif 6<=v<=9:
        length=100*score.expected(row)['length']
        tip=(f'주황색 줄 {length:.1f} cm  ·  기준 18 cm',f'Orange cord {length:.1f} cm  ·  Rest 18 cm')
    elif v==10: tip=('가장 깊을 때 약 12 cm','Peak depth about 12 cm')
    elif v==11: tip=('가장 깊을 때 약 17 cm','Peak depth about 17 cm')
    elif v==12:
        tip=(('오른쪽 막대  ·  가장 큰 손상','Right bar  ·  Most damaged cord'),
             ('6 N을 넘는 부분만 쌓아요','Only pull above 6 N adds wear'),
             ('누적 1 N·s가 되면 끊어져요','A cord snaps at 1 N·s of wear'))[i-36]
    elif v==13: tip=('위치만 초기화  ·  끊어진 줄 0개','Reset the shape  ·  No broken cords')
    elif v==14: tip=(('네 줄이 끊겨도 공은 돌아와요','Four breaks  ·  The ball rebounds') if t>=10 else
                     ('화살표는 공의 진행 방향','The arrow tracks ball direction'))
    elif v==15: tip=(('가운데 네 줄이 비었어요','Four central cords missing') if i==45 else
                     ('공 전체가 지나갔어요','The whole ball is through') if t>=6 else
                     ('공 뒤쪽을 보세요','Watch the back of the ball'))
    elif v==16: tip=('매번 손상 0에서 시작','Start each shot with zero damage')
    elif v==17: tip=('끊어진 줄 0개  ·  되돌아옴','No breaks  ·  The ball rebounds')
    else: tip=('위는 손상 누적  ·  아래는 새 그물','Top  ·  Worn net     Bottom  ·  Fresh net')
    return HEADINGS[v-1][k],tip[k]


def clockline(row,lang):
    v,t,shot=row['view'],row['clock'],row['shot']
    if v in (3,4,5):
        line=('자체 실험  ·  작은 그물','Our model  ·  Tabletop net')
    elif 6<=v<=9:
        j=row['stage']
        line=(('자체 실험  ·  원래 위치','Our model  ·  At rest') if j<0 else
              ('자체 실험  ·  예상 위치','Our model  ·  Prediction') if j==0 else
              (f'자체 실험  ·  XPBD 보정 {j}회',f'Our model  ·  XPBD pass {j}'))
    elif v in (10,11):
        d=100*score.frame(row)['depth']
        line=(f'자체 실험  ·  4 m/s  ·  지금 {d:.1f} cm',f'Our model  ·  4 m/s  ·  Now {d:.1f} cm')
    elif v==18:
        line=(f'자체 실험  ·  6 m/s  ·  눈금 {t}',f'Our model  ·  6 m/s  ·  Tick {t}')
    elif 13<=v<=17:
        line=(f'자체 실험  ·  {shot}번째  ·  {shot+2} m/s',f'Our model  ·  Shot {shot}  ·  {shot+2} m/s')
    else:
        line=('자체 실험  ·  중력 없음  ·  4 m/s','Our model  ·  No gravity  ·  4 m/s')
    return line[lang=='en']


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


def split_labels(lang):
    items=[]
    for text,y in zip(('Worn','Fresh') if lang=='en' else ('손상 누적','새 그물'),(260,638)):
        if set(map(ord,text))-_glyphs():
            raise ValueError(text)
        face=font(42)
        a,b,c,d=face.getbbox(text)
        if c-a>188 or d-b>56:
            raise ValueError(text)
        items.append((text,155-(a+c)//2,y-(b+d)//2,face,y))
    return items


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need native net square')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    draw=ImageDraw.Draw(out)
    for y in (0,1080-BAND):
        draw.rectangle((0,y,1079,y+BAND-1),fill=INK)
    for text,x,y,face,color in layout(row,lang):
        draw.text((x,y),text,font=face,fill=color)
    if row['mode']==score.SPLIT:
        for text,x,y,face,cy in split_labels(lang):
            draw.rectangle((50,cy-37,260,cy+37),fill=INK)
            draw.text((x,y),text,font=face,fill=GOLD)
    return out


def contact_sheet(images,cols=4):
    items=list(images)
    if type(cols)!=int or cols<=0 or not items or any(im.size!=(1080,1080) for im in items):
        raise ValueError('Expected 1080 review panels')
    out=Image.new('RGB',(375*cols,375*((len(items)+cols-1)//cols)),INK)
    for j,pic in enumerate(items):
        out.paste(pic.resize((375,375),Image.Resampling.LANCZOS),(375*(j%cols),375*(j//cols)))
    return out
