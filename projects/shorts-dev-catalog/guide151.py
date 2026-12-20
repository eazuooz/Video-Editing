"""Readable external labels for the actual Unity wood block clock."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score151 as score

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
    ('언제부터 움직일까?', 'When should we start?'),
    ('리듬 세상 제작진의 고민', 'The Rhythm Heaven question'),
    ('두 번 듣고 다음 박자에', 'Two taps, then your turn'),
    ('분당 120박  ·  한 박자 반 초', '120 BPM  ·  0.5 s per beat'),
    ('왼쪽  ·  불이 켜지면 출발', 'Left waits for the light'),
    ('초당 60장  ·  이동에 3장', '60 fps  ·  3 frames of travel'),
    ('오른쪽  ·  미리 박자 세기', 'Right counts ahead'),
    ('출발과 누름은 다른 순간', 'Starting and landing'),
    ('불빛만 가려 봐요', 'Cover just the light'),
    ('불이 보일 때까지 기다리면?', 'What if we wait to see it?'),
    ('가려도 두 소리 간격은 그대로', 'Same taps behind the cover'),
    ('도쿄에서 춤을 배운 제작진', 'Dance lessons in Tokyo'),
    ('세 장 먼저  ·  세 장 나중', 'Three frames either way'),
    ('흰 선이 정박', 'White line marks the beat'),
    ('오른쪽 소리만 늦추면?', 'Delay only the cues on the right'),
    ('간격은 같고 시작은 달라요', 'Same gap, later start'),
    ('달라져도 박자 세기', 'Keep counting through a change'),
    ('같은 막대  ·  다른 출발', 'Same rods, different starts'),
)
NAMES={
    'watch':('불 보고 출발','Wait for light'),
    'count':('박자 세기','Count ahead'),
    'early':('일찍 누르기','Earlier press'),
    'late':('늦게 누르기','Later press'),
    'lag':('소리 0.1초 지연','Cues 0.1 s late'),
}
TIPS=(
    ('정박에 불이 켜집니다','Light comes on at the beat'),
    ('직접 만든 장치로 비교','Our own demonstration'),
    ('나무 두 번  ·  세 번째는 누름','Two taps  ·  Press on the third'),
    ('소리  ·  반 초  ·  소리  ·  반 초  ·  불','Tap, wait 0.5 s, tap, wait 0.5 s, light'),
    ('왼쪽 막대 아래 틈을 보세요','Watch the gap under the left rod'),
    ('3 / 60초  =  0.05초','3 / 60 s  =  0.05 s'),
    ('한 번 더 같은 간격을 더해요','Add the same gap once more'),
    ('오른쪽이 닿을 때 불이 켜져요','Right lands as the light turns on'),
    ('나무판과 버튼은 그대로','Blocks and buttons stay visible'),
    ('가려진 0.1초  +  이동 0.05초','Hidden after beat 0.1 s + travel 0.05 s'),
    ('오른쪽은 불을 볼 필요가 없어요','Right can press without the light'),
    ('초기 제작진 일부의 경험','Some of the original team'),
    ('흰 선보다 왼쪽은 빠름','Left of line means early'),
    ('반 박자 0.25초  ·  오차 0.05초','Half a beat 0.25 s  ·  Error 0.05 s'),
    ('정박은 그대로 두고 소리만 이동','Only the cue times change'),
    ('두 소리 간격은 둘 다 반 초','Both pairs are 0.5 s apart'),
    ('장치는 설명용 모형입니다','This is our own model'),
    ('이동 시간은 둘 다 0.05초','Both rods travel for 0.05 s'),
)


def titles(row,lang='ko'):
    k={'ko':0,'en':1}[lang]
    i=row['id']
    tip=TIPS[row['view']-1]
    if i==52:
        tip=('신작  ·  리듬 놀이 80가지 이상','At least 80 games in the new title')
    return HEADINGS[row['view']-1][k],tip[k]


def lanes(row,lang):
    k={'ko':0,'en':1}[lang]
    now=row['clock']*400
    out=[]
    for mode,s in zip(score.pair(row['view']),score.expected(row)):
        name=NAMES[mode.replace('covered_','')][k]
        if s['pressed']:
            n=abs(s['error'])//24
            status=('정박','On time')
            if n:
                status=(f'0.{n//10:02}초 빠름',f'{n} ms early') if s['error']<0 else (
                        f'0.{n//10:02}초 늦음',f'{n} ms late')
        elif now==s['command']:
            status=('지금 출발','Starting')
        elif s['travel']:
            status=('내려가는 중','Moving down')
        elif s['hidden'] and mode=='covered_watch':
            status=('불빛이 가려짐','Light hidden')
        else:
            status=(f"예고 {s['heard']}번",f"Taps heard  {s['heard']}")
        out.append((name,status[k]))
    return out


@lru_cache(maxsize=1024)
def _fit(text,maxsize,width):
    if set(map(ord,text))-_glyphs():
        raise ValueError(('Missing glyph',text))
    for size in range(maxsize,37,-1):
        face=font(size)
        a,b,c,d=face.getbbox(text)
        if c-a<=width and d-b<=58:
            return -(a+c)//2,-(b+d)//2,face
    raise ValueError(('Outside guide',text))


def layout(row,lang):
    title,tip=titles(row,lang)
    specs=[(title,540,42,50,976,WHITE),(tip,540,1039,43,976,WHITE)]
    for x,(name,status),color in zip((286,794),lanes(row,lang),(GOLD,MINT)):
        specs.extend(((name,x,110,44,448,color),(status,x,970,48,448,color)))
    out=[]
    for text,x,y,size,width,color in specs:
        dx,dy,face=_fit(text,size,width)
        out.append((text,x+dx,y+dy,face,color))
    return out


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need native clock square')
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
