"""Episode 180. Material and ray experiments at phone width."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score180 as score

FONT=Path('C:/Windows/Fonts/malgunbd.ttf')
INK='#081828'
WHITE='#fff9ed'
BLUE='#65dcff'
MINT='#80f5c8'
GOLD='#ffce67'
BAND=150


@lru_cache(None)
def font(n):
    return ImageFont.truetype(str(FONT),n)


@lru_cache(1)
def _glyphs():
    with TTFont(str(FONT),lazy=True) as face:
        return frozenset(face.getBestCmap())


def words(row,lang='ko'):
    if lang not in ('ko','en'):
        raise ValueError('Unknown language')
    v=row['view']
    bench=('직접 만든 실험  ·  반지름 1m','Our test  ·  Radius 1 m')
    classic=('같은 구  ·  같은 기본 색','Same sphere  ·  Same base color')
    ray=('왼쪽은 정면  ·  오른쪽은 옆에서 본 경로','Front view at left  ·  Ray path at right')
    swatch=('오른쪽은 최댓값을 맞춘 반사색','Right  ·  Glint colors scaled to equal peaks')
    mirror=('별도 실험  ·  거울 공에서 한 번 반사','Mirror test  ·  One bounce')
    k=row['clock']
    rows={
        1:(('반짝이면 금속일까?','Does shiny mean metal?'),bench,
           ('둘 다 같은 흰 조명을 받아요','Both get the same white light')),
        2:(('색과 명암에 밝은 점을 더하면?','Add a bright spot to the shading'),classic,
           ('아래만 퐁 방식의 반짝임을 더했어요','Phong highlight on the lower ball only')),
        3:(('창문이 비친 것처럼','A hint of a window'),classic,
           ('아래에만 창 모양 무늬를 더했어요','Window pattern on the lower ball only')),
        4:(('빛이 바뀔 때마다 다시 칠할까?','Repaint it for every light?'),classic,
           ('공은 고정하고 아래 조명만 옮겨요','Fixed balls  ·  Only the lower light moves')),
        5:(('밝은 점은 어디로 갈까?','Where will the glint go?'),
           ('오른쪽은 위에서 본 조명 방향','Light direction seen from above'),
           ('아래의 밝은 점을 따라가 보세요','Follow the lower highlight')),
        6:(('왜 거기서 반짝일까?','Why does that spot shine?'),
           ('오른쪽은 위에서 본 빛의 경로','Right  ·  Light path from above'),
           ('노랑은 들어오는 빛  ·  민트는 눈으로','Yellow comes in  ·  Mint reaches the eye')),
        7:(('거칠기만 바꾸면?','Change just the roughness'),
           ('같은 금속  ·  정면에서 비춘 빛','Same metal  ·  Light from the front'),
           ('아래는 더 넓고 흐리게 퍼져요','A wider, dimmer glint below')),
        8:(('반짝임의 가로 폭 재기','Measure the width of the glint'),
           ('빨강 반사 성분  ·  각자 최고값의 절반','Red reflection  ·  Half of each peak'),
           ('금색 선은 폭  ·  곡선 높이는 맞췄어요','Gold shows width  ·  Peaks scaled to fit')),
        9:(('거칠기가 같아도 다를까?','Same roughness, different glints?'),
           ('거칠기 0.36  ·  정면에서 비춘 흰빛','Roughness 0.36  ·  White light in front'),swatch),
        10:(('반짝임에도 색이 있을까?','Can the glint have a color?'),swatch,
            ('이 금속은 반사하는 빛에 색을 입혀요','This metal tints the reflected light')),
        11:(('같은 빛을 옮겨 보면?','Move the same light'),classic,
            ('재질은 그대로  ·  빛의 방향만 바꿔요','Same materials  ·  Vary light direction')),
        12:(('물리 기반 렌더링  ·  PBR','Physically based rendering'),
            ('같은 조명  ·  다른 재질','Same light  ·  Different materials'),
            ('빛에 어떻게 반응할지 계산해요','Calculate how a surface responds')),
        13:(('비치는 물체를 돌리면?','Rotate the reflected object'),mirror,
            ('아래 판만 제자리에서 돌아요','Only the lower card turns in place')),
        14:(('두 판을 함께 옮기면?','Slide both cards'),mirror,
            ('위는 첫 모습  ·  아래는 지금 모습','First reflection above  ·  Live below')),
        15:(('어느 점을 보고 있을까?','Which point are we looking at?'),ray,
            ('판을 가운데로  ·  아래의 원을 보세요','Card centered  ·  Watch the lower ring')),
        16:(('빨간색은 어디서 왔을까?','Where did the red come from?'),ray,
            ('아래의 민트색 선이 빨간 판에 닿아요','The lower mint ray reaches the card')),
        17:(('판의 끝을 벗어나면?','What if the ray misses?'),
            (f'모형 시계  {k}칸  ·  60칸이 1초',f'Tick {k}  ·  60 ticks per second'),
            ('아래 선이 아직 판에 닿아요','Lower ray still hits the card') if k<90 else
            ('지금은 판의 테두리에 닿아요','The ray touches the very edge') if k==90 else
            ('아래 원의 중심이 빨강을 벗어났어요','No red at the center of the lower ring')),
        18:(('광선을 따라가는 레이 트레이싱','Ray tracing  ·  Follow a ray'),
            ('위는 재질  ·  아래는 빛이 온 곳','Material above  ·  Light source below'),
            ('이 실험으로 게임 속 방식은 몰라요','This test cannot identify the game code'))
    }
    return tuple(pair[lang=='en'] for pair in rows[v])


def titles(row,lang='ko'):
    a,_,b=words(row,lang)
    return a,b


def clockline(row,lang):
    return words(row,lang)[1]


def plaques(row):
    for y in score.BASE:
        yield 32,y-77,271,y+77


def local(row,lang):
    v=row['view']
    names={'paint':'명암|Shade','phong':'퐁|Phong','studio':'창 무늬|Window',
           'plastic':'플라스틱|Plastic','metal':'금속|Metal','rough':'금속|Metal',
           'frozen':'첫 반사|First','trace':'현재|Live','turn':'회전|Turn'}
    for j,y in enumerate(score.BASE):
        state=score.state(row,j)
        name=names[state['name']]
        value=f"{state['angle']:.0f}°"
        if v==1:
            name=('공 B|Ball B' if j else '공 A|Ball A')
        if v==6:
            value='경로|Path' if j else '접점|Spot'
        if v in (7,9,10,12):
            value=str(state['rough'])
        if v==8:
            value=f"{100*state['width']:.0f} cm"
        if v==13:
            name='회전|Turn' if j else '고정|Still'
            value=f"{state['yaw']:.0f}°"
        elif 14<=v<=17 or (v==18 and j):
            value='거울 공|Mirror'
            if v==17 and j:
                value='닿음|Hit' if state['hit'] else '빗나감|Miss'
        if v==18:
            name='광선|Ray' if j else '재질|Surface'
            value='거울 공|Mirror' if j else '금속|Metal'
        yield name.split('|')[lang=='en' and '|' in name],151,y-28,41,(GOLD,BLUE)[j]
        yield value.split('|')[lang=='en' and '|' in value],151,y+30,43,WHITE


def annotate(draw,row):
    # The ring leaves the exact test pixel and the passing edge visible.
    if row['view'] in (15,16,17,18):
        x,y=score.CX,score.BASE[1]-10.5-score.RADIUS*.5
        for radius,color,width in ((20,INK,9),(18,MINT,5)):
            draw.ellipse((x-radius,y-radius,x+radius,y+radius),outline=color,width=width)


@lru_cache(maxsize=2048)
def _fit(text,maximum,limit,height):
    if set(map(ord,text))-_glyphs():
        raise ValueError(('Unsupported glyph',text))
    for size in range(maximum,36,-1):
        face=font(size)
        a,t,b,u=face.getbbox(text)
        if b-a<=limit and u-t<=height:
            return (a+b)//2,(t+u)//2,face
    raise ValueError(('Caption too wide',text))


def layout(row,lang='ko'):
    a,m,b=words(row,lang)
    result=[]
    for text,y,maxsize,color in ((a,45,49,WHITE),(m,110,43,GOLD),(b,1005,51,MINT)):
        dx,dy,face=_fit(text,maxsize,976,60)
        result.append((text,540-dx,y-dy,face,color))
    for text,x,y,size,color in local(row,lang):
        dx,dy,face=_fit(text,size,218,54)
        result.append((text,x-dx,y-dy,face,color))
    return result


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need the square optical bench')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    draw=ImageDraw.Draw(out)
    for y in (0,1080-BAND):
        draw.rectangle((0,y,1079,y+BAND-1),fill=INK)
    for box in plaques(row):
        draw.rounded_rectangle(box,radius=14,fill=INK,outline='#345671',width=3)
    for text,x,y,face,color in layout(row,lang):
        draw.text((x,y),text,font=face,fill=color)
    annotate(draw,row)
    return out


def contact_sheet(images,cols=4):
    items=list(images)
    if type(cols)!=int or cols<=0 or not items or any(im.size!=(1080,1080) for im in items):
        raise ValueError('Expected 1080 review panels')
    out=Image.new('RGB',(375*cols,375*((len(items)+cols-1)//cols)),INK)
    for j,pic in enumerate(items):
        out.paste(pic.resize((375,375),Image.Resampling.LANCZOS),(375*(j%cols),375*(j//cols)))
    return out
