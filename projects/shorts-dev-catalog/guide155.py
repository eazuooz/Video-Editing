"""Readable external labels for the actual Unity harbour."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score155 as score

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
    ('직접 만든 항구','Our miniature harbor'),
    ('등대지기를 옆으로 돌리면?','Turn the keeper sideways'),
    ('창고에는 깊이가 있어요','The warehouse has depth'),
    ('앞 기둥과 뒤의 인물','Keeper behind the post'),
    ('그림과 입체를 함께','A flat figure in a 3D scene'),
    ('해의 방향을 바꿔 봐요','Change the sunlight'),
    ('높은 나무의 그림자','A taller tree'),
    ('가로등으로 길 밝히기','Lighting the path'),
    ('낮과 밤의 조명','Day and night lighting'),
    ('초점은 등대지기에','Focus on the keeper'),
    ('세 곳에 같은 두 색','Same two colors in three places'),
    ('초점에서 멀어지면?','Away from the focus plane'),
    ('창과 가로등의 빛','Window and lamp light'),
    ('블룸  ·  빛이 번지는 효과','Bloom  ·  A soft glow'),
    ('비네트  ·  가장자리 밝기','Vignette  ·  Edge brightness'),
    ('같은 항구에서 비교','Compare the same harbor'),
    ('세 효과를 함께 켜면?','All three effects together'),
    ('크기는 그대로예요','The size stays the same'),
)
# Short corner brackets outside the feature. No painted marks enter raw capture or measurements.
TARGETS={
    4:(540,516,114,135),5:(540,440,95,57),9:(332,296,103,105),
    10:(332,276,106,99),11:(332,294,104,111),13:(385,602,60,88),
    18:(332,404,124,35),21:(812,353,94,124),24:(838,635,148,58),
    26:(838,635,148,58),31:(540,516,117,136),33:(348,761,67,61),
    34:(332,271,62,58),35:(540,516,88,64),36:(348,761,67,61),
    37:(332,271,62,58),38:(540,516,87,65),40:(293,339,54,49),
    41:(293,339,54,49),42:(700,540,53,55),43:(293,339,54,49),
    51:(348,761,67,61),52:(700,540,55,56),53:(540,516,114,135)}


def titles(row,lang='ko'):
    k={'ko':0,'en':1}[lang]
    i=row['id']
    v=row['view']
    s=score.frame(row)
    if v==1: tip=('16 × 20  ·  등대지기','Keeper  ·  16 × 20 pixels')
    elif v==2: tip=(f"회전 {row['yaw']}도  ·  그림 한 장",f"Single plane  ·  {row['yaw']} degrees")
    elif v==3: tip=('지붕 아래 벽을 보세요','See the wall under the roof')
    elif v==4: tip=('기둥에 가려진 외투','Watch the post hide the coat')
    elif v==5: tip=('평면 인물  ·  입체 창고','Flat keeper  ·  3D warehouse')
    elif v in (6,7):
        h=3 if v==6 else 5
        d=h*row['clock']/120
        tip=((f'지붕 가운데 그림자 이동  {d:.1f} m',f'Roof shadow shift  {d:.1f} m') if v==6 else
             (f'나무 꼭대기 그림자 이동  {d:.1f} m',f'Treetop shadow shift  {d:.1f} m'))
    elif v==8: tip=('등불 켬  ·  가까운 길부터','Lamp on  ·  Look nearby') if s['lit'] else ('등불 끔','Lamp off')
    elif v==9: tip=('우리 모형의 낮','Day in our model') if s['day'] else ('우리 모형의 밤','Night in our model')
    elif v==10: tip=('앞 상자  ·  외투  ·  뒤 지붕','Crate  ·  Coat  ·  Roof')
    elif v==11:
        tip=(('앞 상자','Front crate'),('뒤 지붕','Far roof'),('가운데 외투','Middle coat'))[i-33]
    elif v==12:
        tip=(('앞 상자의 경계','Front crate edge'),('뒤 지붕의 경계','Far roof edge'),
             ('외투의 선은 그대로','Coat stays sharp'))[i-36]
    elif v in (13,14):
        tip=('빛 번짐 끔','Bloom off') if not s['bloom'] else ('빛 번짐 켬','Bloom on')
    elif v==15:
        n=round(100*s['gain'][2])
        tip=(f'가운데 100%   가장자리 {n}%',f'Center 100%   Edge {n}%')
    else:
        tip=('초점 효과  ·  블룸  ·  비네트','Focus  ·  Bloom  ·  Vignette') if s['focus'] else ('세 효과 끔','All three off')
    return HEADINGS[v-1][k],tip[k]


def clockline(row,lang):
    k=lang=='en'
    v=row['view']
    s=score.frame(row)
    if v in (6,7):
        return (('빛은 왼쪽에서','Sun on the left') if s['sun'][0]<0 else
                ('빛은 오른쪽에서','Sun on the right') if s['sun'][0]>0 else ('정면 기준','Centered'))[k]
    if v in (10,11,12):
        return ('앞뒤로 2.4 m씩','2.4 m in front and behind')[k]
    if v in (13,14,15):
        return ('밝은 창은 그대로','Same window light')[k]
    if v>=16:
        return ('카메라와 배치 고정','Fixed camera and layout')[k]
    return ('자체 모형  ·  낮','Our model  ·  Day')[k] if s['day'] else ('자체 모형  ·  밤','Our model  ·  Night')[k]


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
        raise ValueError('Need native harbor square')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    draw=ImageDraw.Draw(out)
    for y in (0,1080-BAND):
        draw.rectangle((0,y,1079,y+BAND-1),fill=INK)
    for text,x,y,face,color in layout(row,lang):
        draw.text((x,y),text,font=face,fill=color)
    if row['view'] in (6,7):
        s=score.frame(row)
        name='warehouse' if row['view']==6 else 'crown'
        a,b=s['shadows'][name]['topOnGround']
        x,y,_=score.model.project(a,0,b)
        r=19
        draw.ellipse((x-r,y-r,x+r,y+r),outline=INK,width=9)
        draw.ellipse((x-r+2,y-r+2,x+r-2,y+r-2),outline=GOLD,width=5)
    elif row['id'] in TARGETS:
        x,y,w,h=TARGETS[row['id']]
        for a in (-1,1):
            for b in (-1,1):
                u,v=x+w*a,y+h*b
                path=[(u-24*a,v),(u,v),(u,v-24*b)]
                draw.line(path,fill=INK,width=10)
                draw.line(path,fill=GOLD,width=5)
    return out


def contact_sheet(images,cols=4):
    items=list(images)
    if type(cols)!=int or cols<=0 or not items or any(im.size!=(1080,1080) for im in items):
        raise ValueError('Expected 1080 review panels')
    out=Image.new('RGB',(375*cols,375*((len(items)+cols-1)//cols)),INK)
    for j,pic in enumerate(items):
        out.paste(pic.resize((375,375),Image.Resampling.LANCZOS),(375*(j%cols),375*(j//cols)))
    return out
