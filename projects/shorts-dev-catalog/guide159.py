"""Readable external labels for the surveyor pilot."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score159 as score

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
    ('안개 속 측량사','Surveyor in the fog'),
    ('열 수 있는 상자','A crate you can open'),
    ('깊이를 기록해요','Record depth'),
    ('우의 왼쪽의 두 점','Two pixels at the coat edge'),
    ('깊이로 찾은 외곽선','Outlines from depth'),
    ('접힌 곳을 놓쳤어요','A missing fold'),
    ('위에서 본 주름 단면','Fold seen from above'),
    ('법선으로 찾은 주름','The fold from normals'),
    ('두 기준을 합치면?','Combine both tests'),
    ('완만한 꺾임은?','What about a gentler turn?'),
    ('배경의 선  ·  하이파이 러시','Environment lines  ·  Hi-Fi Rush'),
    ('사람만 한 겹 더','A copy of the surveyor'),
    ('검은 앞면을 빼면?','Hide the black front faces'),
    ('부풀린 뒷면의 폭','Width of the exposed rim'),
    ('인물의 선  ·  길티기어 Xrd','Character outlines  ·  Guilty Gear Xrd'),
    ('기둥을 앞에 세우면?','A post in front'),
    ('이동하는 측량사','Following the surveyor'),
    ('몸의 윤곽과 옷의 주름','Silhouette and fold'),
)
TARGETS={6:(910,744,121,109),7:(910,744,121,109),8:(910,744,121,109),
         12:(380,560,50,57),13:(380,560,50,57),14:(380,560,50,57),
         18:(540,560,64,68),19:(540,560,64,68),20:(540,560,64,68),
         26:(540,560,64,68),27:(380,560,50,57),31:(460,560,46,62),32:(460,560,46,62),
         43:(374,560,44,59),44:(706,560,44,59),47:(540,560,64,68),
         49:(700,560,46,59),50:(374,560,44,59),54:(540,560,64,68),55:(540,560,64,68)}


def titles(row,lang='ko'):
    k={'ko':0,'en':1}[lang]
    v,i=row['view'],row['id']
    mode=score.model.CASES[row['mode']]
    if v==1: tip=('선 켬','Lines on') if mode=='both' else ('선 끔','Lines off')
    elif v==2: tip=('상자만 표시','Crate highlighted') if row['select'] else ('선택 표시 끔','Highlight off')
    elif v==3: tip=('가까우면 밝게  ·  멀면 어둡게','Light is near  ·  Dark is far') if row['depthMap'] else ('원래 색','Original colors')
    elif v==4: tip=('배경 8 m  ·  우의 4 m','Backdrop 8 m  ·  Coat 4 m') if i==14 else ('배경 8 m','Backdrop 8 m') if i==13 else ('가로로 이웃한 두 점','Horizontal neighbors')
    elif v==5: tip=('나무 2곳  ·  우의 2곳','Tree 2 edges  ·  Coat 2 edges') if i==17 else ('깊이 차이 50 cm 초과','Depth step over 50 cm')
    elif v==6: tip=('주름 양쪽 깊이  3.205 m','Both depths  3.205 m') if i==20 else ('가운데 주름에는 선이 없어요','No line at the center fold')
    elif v==7: tip=('화살표가 면의 방향이에요','Arrows show surface normals') if i>21 else ('접힌 두 면','Two faces of the fold')
    elif v==8: tip=('법선 차이 90도','Normals 90 degrees apart') if i==24 else ('방향 차이 60도 초과','Turn over 60 degrees')
    elif v==9: tip=('깊이 4곳 + 주름 1곳','4 depth edges + 1 fold') if mode=='both' else ('바깥과 배경은 같은 방향','Outer panel and backdrop face alike')
    elif v==10: tip=('깊이 차이 5 mm  ·  방향 차이 45도','5 mm apart  ·  45 degree turn')
    elif v==11: tip=('깊이와 법선  ·  자체 숲 예시','Depth and normals in our forest')
    elif v==12: tip=('복사본의 앞면도 표시','Copy with front faces') if row['width'] else ('측량사만 복사해요','Copy just the surveyor')
    elif v==13: tip=('앞면으로 가려진 몸','Front faces hide the body') if row['front'] else ('뒷면만 남긴 복사본','Back faces only')
    elif v==14:
        w=row['width']
        tip=(f'왼쪽 {w}화소  ·  오른쪽 {w}화소',f'Left {w} px  ·  Right {w} px')
    elif v==15: tip=('주름은 빠졌어요','No inner fold line') if i==47 else ('부풀린 뒷면  ·  자체 모형','Expanded back faces on our model')
    elif v==16: tip=('왼쪽 12화소  ·  오른쪽 0화소','Left 12 px  ·  Right 0 px') if mode=='blocked' else ('기둥을 놓기 전','Before the post')
    elif v==17: tip=('나무에는 선이 없어요','No outline on the tree')
    else: tip=('깊이와 법선  ·  주름까지','Depth and normals reveal the fold') if mode=='both' else ('뒷면  ·  몸의 둘레만','Back faces show the silhouette')
    return HEADINGS[v-1][k],tip[k]


def clockline(row,lang):
    k=lang=='en'
    if row['view'] in (4,5,6,8,9,10,14,16):
        return ('자체 모형  ·  양쪽 눈금 사이 한 줄','Our model  ·  One row between ticks')[k]
    return ('직접 만든 숲 모형','Our forest model')[k]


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
        raise ValueError('Need native forest square')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    draw=ImageDraw.Draw(out)
    for y in (0,1080-BAND):
        draw.rectangle((0,y,1079,y+BAND-1),fill=INK)
    for text,x,y,face,color in layout(row,lang):
        draw.text((x,y),text,font=face,fill=color)
    if row['view'] in (4,5,6,8,9,10,14,16):
        for x,d in ((42,1),(1038,-1)):
            draw.polygon([(x,540),(x+34*d,560),(x,580)],fill=GOLD,outline=INK,width=4)
    if 21<=row['id']<=24:
        # Top-down view of the two sloping panels. The camera is below the V.
        draw.rounded_rectangle((802,266,1038,485),20,fill=INK,outline=WHITE,width=3)
        draw.line([(832,300),(920,388),(1008,300)],fill=WHITE,width=10,joint='curve')
        if row['id']>=22:
            for s in (-1,1):
                x=920+s*34
                draw.line([(x,354),(x+62*s,416)],fill=GOLD,width=8)
                draw.polygon([(x+70*s,424),(x+39*s,416),(x+62*s,393)],fill=GOLD)
    if row['id'] in TARGETS:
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
