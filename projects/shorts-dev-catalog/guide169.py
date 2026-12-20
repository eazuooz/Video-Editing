"""Bilingual catalogue annotations separate from the native colour masks."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score169 as score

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
    ('처음엔 네 가지 밝기','Four shades to start'),
    ('밝고 어두운 점이 모이면','Details in light and dark'),
    ('슈퍼 게임보이  ·  네 가지 표','Super Game Boy  ·  Four palettes'),
    ('네 칸씩 네 줄이면 16색일까?','Four rows of four  ·  16 colours?'),
    ('번호는 그대로  ·  색만 교체','Same indices, new colours'),
    ('게임보이 컬러  ·  15비트','Game Boy Color  ·  15 bits'),
    ('한꺼번에 다 쓸까?','All at once?'),
    ('털에 중간색을 더하면','More shades in the fur'),
    ('윤곽은 그대로  ·  명암은 촘촘하게','Same outline, finer shading'),
    ('점 하나를 네 칸으로 늘리기','One dot copied into four cells'),
    ('같은 크기  ·  다른 세부 묘사','Same size, different details'),
    ('그림은 평면  ·  공간은 입체','Flat picture in a 3D space'),
    ('판을 옆으로 돌리면?','Turn the card edge on'),
    ('몸 자체가 입체라면?','What if the body has depth?'),
    ('같은 여우  ·  같은 각도','One fox, one viewing angle'),
    ('정면에서는 어떻게 보일까?','What about the front view?'),
    ('꼬리 끝으로 배경이 비치면','Stripes through the tail tip'),
    ('명암과 입체의 차이','Shading and solid form'),
)


def words(row,lang):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    def tr(ko,en):
        return ko if lang=='ko' else en
    i,v,k=row['id'],row['view'],row['kind']
    angle=f"{row['clock']*.75:g}°"
    title=HEADINGS[v-1][lang=='en']
    sub=tr('직접 만든 여우  ·  32 × 24칸','Our fox  ·  32 × 24 cells')
    if v==1:
        tip=tr('네 가지 명암  ·  빈칸은 따로','Four shades  ·  Empty cells separate')
    elif v==2:
        tip=tr('코와 발  ·  가장 어두운 칸','Nose and feet  ·  Darkest slot') if i==6 else tr(
            '꼬리 끝  ·  가장 밝은 칸','Tail tip  ·  Brightest slot') if i==7 else tr(
            '점마다 칸 번호를 기록','Each dot refers to a slot')
    elif v in (3,4):
        sub=tr('아래 네 줄은 구역별 색상표 예시','Sample palettes for different areas')
        tip=tr('한 줄에 네 가지 색','Four slots per row') if v==3 else (
            tr('테두리를 제외한 게임 영역','Playfield only  ·  Border excluded') if i==12 else
            tr('첫 칸은 네 줄에서 공유','First colour shared by all four') if i==13 else
            tr('게임 영역 최대  1 + 3 × 4 = 13색','Playfield  ·  Up to 1 + 3 × 4 = 13'))
    elif v==5:
        tip=tr('같은 239칸  ·  회색 표','Same 239 cells  ·  Greys') if k==0 else tr(
            '같은 239칸  ·  새 색상표','Same 239 cells  ·  New colours')
    elif v in (6,7):
        sub=tr('한 색을 고르는 범위','Choices for one colour')
        tip=tr('각 5비트  ·  32 × 32 × 32','5 bits each  ·  32 × 32 × 32') if i<20 else (
            tr('고를 수 있는 색 32,768가지','32,768 possible colours') if i<=21 else
            tr('여우가 쓰는 건 네 색','Our fox uses four colours'))
    elif v in (8,9):
        sub=tr('자체 예시  ·  여우의 239칸 그대로','Our example  ·  Same 239 cells')
        tip=tr('털 2단계  ·  여우 전체 4색','Fur 2 shades  ·  Fox 4 colours') if k==1 else tr(
            '털 6단계  ·  여우 전체 8색','Fur 6 shades  ·  Fox 8 colours')
    elif v==10:
        sub=tr('실험 격자  ·  64 × 48칸','Test grid  ·  64 × 48 cells')
        if k==3:
            title=tr('같은 모형을 다시 찍으면','Sample the same model again')
        tip=tr('단순 확대  ·  여우 956칸','Copied  ·  956 fox cells') if k==6 else tr(
            '다시 그린 여우  ·  969칸','Resampled  ·  969 fox cells')
    elif v==11:
        sub=tr('64 × 48칸  ·  양쪽 모두 8색','Both 64 × 48  ·  Eight colours')
        tip=tr('귀와 꼬리의 가장자리를 비교','Compare the ears and tail') if i<35 else tr(
            '3,072칸 중 256칸의 값이 달라요','256 of 3,072 cells differ')
    elif 12<=v<=14:
        sub=tr('회전대 실험  ·  ','Turntable  ·  ')+angle
        tip=tr('두께가 없는 판을 세워요','An upright card with no thickness') if v==12 else (
            tr('옆에서 본 판의 폭은 0','Edge on  ·  Zero width') if row['clock']==120 else
            tr('카메라를 따라 돌지 않는 판','The card stays fixed to the stage')) if v==13 else tr(
            '입체 여우  ·  삼각형 1,152개','Our solid fox  ·  1,152 triangles')
    elif v in (15,16):
        sub=tr('각 64 × 48칸  ·  회전 ','64 × 48 each  ·  Turn ')+angle
        tip=tr('색이 있는 칸만 세기','Count occupied cells only')
    elif v==17:
        sub=tr('자체 모형  ·  뒤에는 줄무늬','Our model  ·  Stripes behind')
        tip=tr('꼬리 끝 불투명도 ','Tail tip opacity ')+str(row['opacity'])+'%'
    else:
        sub=tr('직접 만든 여우','Our original fox')
        tip=tr('명암 네 단계','Four light levels') if k==0 else tr(
            '같은 윤곽  ·  여덟 색','Same outline  ·  Eight colours') if k==2 else tr(
            '숨은 면까지 만들어 회전','Model the hidden side and turn')
    return title,sub,tip


def boards(row,lang):
    if row['second']<0:
        return []
    if row['view']==11:
        names=('단순 확대','다시 그리기') if lang=='ko' else ('Enlarged','Resampled')
    else:
        names=('평면판','입체 모형') if lang=='ko' else ('Flat card','Solid model')
    counts=score.expected(row)['counts']
    result=[]
    for name,x,hist in zip(names,(268,812),counts,strict=True):
        result.extend([(name,x,275),(str(sum(hist))+('칸' if lang=='ko' else ' cells'),x,808)])
    return result


def titles(row,lang='ko'):
    a,_,b=words(row,lang)
    return a,b


@lru_cache(2048)
def _fit(text,maximum,limit,height):
    if set(map(ord,text))-_glyphs():
        raise ValueError(('Unsupported glyph',text))
    for size in range(maximum,36,-1):
        face=font(size)
        x0,y0,x1,y1=face.getbbox(text)
        if x1-x0<=limit and y1-y0<=height:
            return -(x0+x1)//2,-(y0+y1)//2,face
    raise ValueError(('Text too wide',text))


def layout(row,lang):
    head,sub,tip=words(row,lang)
    labels=[]
    def place(s,x,y,size,color,limit=994,height=62):
        dx,dy,face=_fit(s,size,limit,height)
        labels.append((s,x+dx,y+dy,face,color))
    place(head,540,47,51,WHITE)
    place(sub,540,111,42,GOLD)
    place(tip,540,1005,52,MINT)
    for s,x,y in boards(row,lang):
        place(s,x,y,51,WHITE if y<500 else GOLD,410,61)
    return labels


def orientation(rgb,row):
    for point,color in (((48,177),(91,216,240)),((1032,906),(255,135,70))):
        if any(abs(a-b)>2 for a,b in zip(rgb.getpixel(point)[:3],color)):
            raise ValueError(('Wrong fox stage orientation or colour',row['id'],point))


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need a square fox stage')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    orientation(out,row)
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
