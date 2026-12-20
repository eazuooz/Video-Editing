"""Bilingual catalogue annotations separate from the native colour masks."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score177 as score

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
    ('창틀을 지나갈 수 있을까?','Can it cross the edge?'),
    ('새싹이의 작은 창','A window for our sprout'),
    ('테두리와 배경을 따로','Border and background'),
    ('알파  ·  얼마나 불투명할까?','Alpha  ·  How opaque?'),
    ('어떤 창이 앞에 있을까?','Which window is on top?'),
    ('투명한 곳도 눌릴까?','Can a clear area catch a click?'),
    ('몸에 맞춘 클릭 범위','A hit area shaped like the pet'),
    ('클릭을 전부 넘기면','Let every click through'),
    ('키 알림은 별개','A separate key press signal'),
    ('두 손을 번갈아 들기','Alternating leaf hands'),
    ('중심에서 얼마나 멀까?','Offset from the centre'),
    ('가로 세 칸  ·  세로 세 칸','Three by three'),
    ('눈과 손을 따로 고르면','Independent eyes and hands'),
    ('시선이 흔들리는 이유','Why does the gaze flicker?'),
    ('갈 때와 올 때 다른 기준','Different thresholds each way'),
    ('같은 포인터  ·  전환 횟수','Same pointer  ·  Gaze changes'),
    ('걸음과 시선, 키 알림','Steps, gaze and key presses'),
    ('창 밖으로 이어진 걸음','Walking beyond the frame'),
)


def words(row,lang):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    def tr(ko,en):
        return ko if lang=='ko' else en
    i,v,k=row['id'],row['view'],row['kind']
    e=score.expected(row)
    f=e['f']
    state=f['state']
    dx,dy=state['offset']
    title=HEADINGS[v-1][lang=='en']
    sub=tr('가상 화면  ·  480 × 270','Toy desktop  ·  480 × 270')
    tip=tr('보이는 칸  ','Visible cells  ')+f"{f['visible']:,} / {f['pixels']:,}"
    if v==2:
        tip=tr('독립 창  ·  88 × 88칸','Separate window  ·  88 × 88')
    elif v==3:
        sub=tr('멈춰서 확대  ·  작업창 위','Paused over the work window')
        tip={'panel':tr('테두리와 배경','Border and background'),
             'bare':tr('테두리만 제거','Border removed'),
             'clear':tr('배경까지 투명하게','Background made clear')}[k]
    elif v==4:
        sub=tr('배경 알파 0  ·  몸 알파 ','Background 0  ·  Body ')+('0.5' if k=='half' else '1')
        rgb='  '.join(map(str,f['probes']['center']['rgb']))
        tip=tr('몸 가운데 RGB  ','Centre RGB  ')+rgb
    elif v==5:
        sub=tr('새싹이 창이 뒤','Sprout behind') if k=='behind' else tr(
            '새싹이 창이 앞','Sprout in front')
    elif 6<=v<=8:
        mode={'rect':tr('네모 전체','Rectangle'),'shape':tr('몸만','Body only'),'pass':tr('전부 통과','Pass through')}[f['rule']]
        spot={'empty':tr('빈 곳','Blank area'),'center':tr('몸 가운데','Body centre'),'fixed':tr('고정점','Fixed point')}[row['point']]
        sub=mode+'  ·  '+spot
        tip=tr('클릭  →  새싹이','Click  →  Sprout') if e['target']=='pet' else tr(
            '클릭  →  작업창','Click  →  Work window')
    elif v in (9,10,11,12,13,17):
        hand={'rest':tr('쉼','Rest'),'left':tr('왼손','Left leaf'),'right':tr('오른손','Right leaf')}[state['gesture']]
        sub=tr('모의 알림  ·  ','Toy signal  ·  ')+str(row['clock'])+tr('틱',' ticks')
        tip=hand+tr('  ·  클릭은 통과','  ·  Clicks pass through')
        if v==10:
            tip=hand+tr('  ·  12틱 뒤에 쉼','  ·  Rest after 12 ticks')
        if v in (11,12):
            sub=tr('가상 포인터  ·  새싹이 기준','Virtual pointer relative to sprout')
            tip=tr('가로 ','Across ')+f'{dx:+d}'+tr('  ·  세로 ','  ·  Down ')+f'{dy:+d}'
        if v==13:
            sub=tr('방향 아홉 가지  ·  손 세 자세','Nine directions  ·  Three gestures')
        if v==17 and e['target']=='work':
            tip=hand+tr('  ·  클릭은 작업창으로','  ·  Clicks go to work window')
    elif v in score.TWINS:
        sub=tr('중심에서 오른쪽 ','To the right  ')+str(dx)+tr('칸',' px')
        tip=tr('오른쪽 보기 22  ·  정면 복귀 14','Look right at 22  ·  Return at 14')
        if v==14:
            tip=tr('왼쪽 모형의 기준  ·  18칸','Left model threshold  ·  18 px')
        if v==16:
            tip=tr('72~96틱  ·  같은 입력','Ticks 72–96  ·  Same input')
    return title,sub,tip


def boards(row,lang):
    ko=lang=='ko'
    if row['view'] in score.WIDE or row['id']==26:
        return [('게임 창' if ko else 'Game',288,863),('작업창' if ko else 'Work',792,863)]
    if row['view'] in score.TWINS:
        labels=('기준 한 개','기준 두 개') if ko else ('One threshold','Two thresholds')
        amounts=score.changes(row['clock'])
        return [(labels[0],282,244),(labels[1],798,244)]+[
            (str(n)+('회' if ko else ' changes' if n!=1 else ' change'),x,814)
            for n,x in zip(amounts,(282,798))]
    if 9<=row['view']<=17:
        return [('시선' if ko else 'Gaze',867,273),('양손' if ko else 'Hands',867,787)]
    return []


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
        place(s,x,y,48,WHITE if y<500 else GOLD,393 if row['view'] in score.TWINS else 232,60)
    return labels


def orientation(rgb,row):
    for point,color in (((48,177),(91,216,240)),((1032,906),(255,135,70))):
        if any(abs(a-b)>2 for a,b in zip(rgb.getpixel(point)[:3],color)):
            raise ValueError(('Wrong desktop orientation or colour',row['id'],point))


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need a square desktop')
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
