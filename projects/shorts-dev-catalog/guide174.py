"""Readable external labels for the courier."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score174 as score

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


HEADINGS=[["벽이 길이 된다?","When a wall turns into a path"],["먼저 해 볼 행동은?","What will you try first?"],["비워 둔 길","Space to try"],["60cm 턱","A 60 cm step"],["같은 점프, 더 높은 문","Same jump · Higher gate"],["뛰는 힘은 같다","Same launch speed"],["다른 버튼을 쓸 이유","A reason to try a button"],["아래로 떨어진 뒤","A drop below the exit"],["한 번으로는 부족해","One jump falls short"],["벽에 닿는 순간","Meeting the wall"],["바닥까지 얼마나 걸릴까?","Time back to the floor"],["벽에서 나오는 단서","A wall you can use"],["다시 누르면?","Jump once more"],["한 번만 차면?","A single kick"],["두 번째 벽차기","Second kick"],["실패해도 괜찮은 곳","Room to miss"],["같은 벽에 다시 도전","Back to the same wall"],["시도할 수 있는 구조","A place to practice"]]


def titles(row,lang):
    k={'ko':0,'en':1}[lang]
    a=score.expected(row)
    t=row['clock']/60
    if row['id'] in (33,34,35):
        slide=row['id']!=33
        msg=('벽에서 감속','Slide') if slide else ('그대로 낙하','Fall')
        tip=(f'{msg[0]} · {t:.2f}초',f'{msg[1]} · {t:.2f} s')
    elif a['goal']:
        tip=('도착','Delivered')
    elif a['gate']:
        tip=('신호를 보내서 문을 낮춘다','Lower the gate by sending a signal') if row['caseName']=='pulse' else (
            f"턱 {a['height']:.1f} m · 점프 1.5 m",f"Gate {a['height']:.1f} m · Jump 1.5 m")
    elif a['launch']:
        tip=('벽을 차고 반대편으로','Kick away from the wall')
    elif a['dust']:
        tip=('벽을 타고 내려오는 중','Sliding down the wall')
    else:
        tip=(f"현재 {a['y']:.2f} m · 출구 3.7 m",f"Height {a['y']:.2f} m · Exit 3.7 m")
    return HEADINGS[row['view']-1][k],tip[k]


def clockline(row,lang):
    return ('배달 로봇 실험','Courier demo')[int(lang=='en')]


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
        raise ValueError('Need native experiment square')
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
