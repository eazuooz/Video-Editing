"""Readable external labels for a model wash station."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score196 as score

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
 ('물감 놀이터  ·  벽 한 면','Paint yard  ·  Wall alone','얼마나 파래졌을까요?','How much turned blue?'),
 ('벽을 칸으로 나눠요','Divide the wall into cells','색을 기억하는 그림 한 장','One map stores the colors'),
 ('가운데서 사방으로','A splash from the center','큰 도장 하나와 작은 방울 24개','One big stamp and 24 small drops'),
 ('작은 방울을 빼면?','Remove the small drops?','가운데 도장은 같아요','Same stamp in the middle'),
 ('어느 칸을 칠할까?','Which cells get paint?','작은 점은 한 칸의 중심','Small dot  ·  Center of a cell'),
 ('두 방울의 틈','The gap between drops','진한 부분만 보여 줘요','Only the strongest part shows'),
 ('가운데서 멀어질수록','Away from each center','아래 그림은 옆에서 본 값의 높이','Below  ·  Heights show the values'),
 ('두 값을 더하면?','Add both values?','노란 선  ·  6 이상만 칠해요','Gold line  ·  Show paint at 6 or more'),
 ('붙었다 떨어지는 메타볼','Metaballs join and split','사이가 약해지면 다시 갈라져요','A weaker bridge breaks apart'),
 ('이제 벽과 바닥을 함께 재요','Now count both surfaces','같은 크기의 칸  ·  위는 벽  ·  아래는 바닥','Equal cells  ·  Wall above, floor below'),
 ('같은 자리에 두 번','Stamp the same place twice','두 번째에 새로 칠한 칸은 0개','Second stamp  ·  No new cells'),
 ('오른쪽으로 40 cm','Shift 40 cm right','노란 테두리가 겹친 칸이에요','Gold outlines show the overlap'),
 ('색만 덮어쓰면?','Paint over the blue?','한 칸에는 마지막 색 하나만','Each cell keeps only its last color'),
 ('벽에 한 번 더','One more on the wall','벽과 바닥의 같은 위치도 따로 세요','Wall and floor count separately'),
 ('칸 크기를 바꿔 보면?','Try smaller cells','같은 도장  ·  달라지는 경계 추정','Same stamps  ·  A different estimate'),
 ('벽부터 씻어요','Rinse the wall first','물줄기 뒤로 깨끗한 칸이 남아요','Cells clear behind the jet'),
 ('깨끗한 벽을 한 번 더','Rinse the clean wall again','한 겹 물감  ·  새로 지운 칸 0개','One layer  ·  No new cells cleared'),
 ('이번엔 바닥을 씻어요','Now wash the floor','남은 물감의 비율을 보세요','Watch the painted area shrink'),
)


def titles(row,lang='ko'):
    k={'ko':0,'en':1}[lang]
    a,b,c,d=TEXT[row['view']-1]
    if row['view']==11 and row['clock']<60:
        c,d='처음 도장은 32칸','First stamp  ·  32 cells'
    if row['view']==12 and row['clock']>=90:
        c,d='노란 테두리 8칸  ·  새로 24칸','8 overlap in gold  ·  24 new cells'
    if row['view']==13 and row['clock']>=120:
        c,d='파랑 24칸  ·  주황 32칸','24 blue cells  ·  32 orange cells'
    return (a,b)[k],(c,d)[k]


def clockline(row,lang):
    en=lang=='en'
    f=score.frame(row)
    v=row['view']
    if v<=5:
        n=f['wallCount']
        label=(f'벽 {n} / 200칸  ·  {n/2:g}%',f'Wall {n} / 200  ·  {n/2:g}%')
    elif v in (6,9):
        gap=f"{f['gapCm']:.1f}".removesuffix('.0')
        count=3 if row['triple'] else 2
        label=(f'방울 {count}개  ·  중심 간격 {gap} cm',f'{count} drops  ·  Centers {gap} cm apart')
    elif v==7 or row['run']==3:
        a=f"{f['each'][0]:.1f}".removesuffix('.0')
        label=(f'가운데에서 각각 {a}',f'At the midpoint  ·  {a} each')
    elif v==8:
        label=('가운데  ·  4 + 4 = 8','Midpoint  ·  4 + 4 = 8')
    else:
        n,all_cells,percent=f['marked'],f['cells'],f['percent']
        base=(f"{row['cell']} cm  ·  " if v==15 else '')
        label=(f'{base}남은 칸 {n} / {all_cells}  ·  {percent:g}%',
               f'{base}Painted {n} / {all_cells}  ·  {percent:g}%')
    return ('자체 실험  ·  ','Model  ·  ')[en]+label[en]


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
        raise ValueError('Need native yard square')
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
