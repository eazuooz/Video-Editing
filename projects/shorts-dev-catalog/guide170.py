"""Readable external labels for the star sorter."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score170 as score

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


HEADINGS=[["왜 255일까?","Why 255?"],["한 칸은 얼마일까?","One place"],["두 번째 별은 어디로 갈까?","The second star"],["둘 다 켜면?","Two lights on"],["왼쪽으로 가면?","One place to the left"],["여덟 칸을 다 켜면?","All eight on"],["왜 무늬는 256개일까?","Why 256 patterns?"],["하나 더 넣으면?","One more star"],["넘어간 1은 어디에?","Where does the 1 go?"],["낮은 여덟 칸만 남기면?","Keep only eight bits"],["입구를 닫으면?","Close the gate"],["수가 그림을 제어한다면?","When a count draws"],["그림 그릴 횟수가 0이면?","Start from zero"],["언제 멈출까?","Stamp, then test"],["0에서 하나를 빼면?","Zero minus one"],["먼저 확인하면?","Test before stamping"],["아직 칸이 남았다면?","A rule at 100"],["무엇을 정한 걸까?","Capacity and rewards"]]


def titles(row,lang):
    k={'ko':0,'en':1}[lang]
    s=score.expected(row)
    i,v=row['id'],row['view']
    lamps=s['bits']
    shown=s['visible']
    total=sum(bit<<j for j,bit in enumerate(lamps))+256*s['ninth']
    if s['stamps']>=0:
        tip=(f"찍은 수 {s['stamps']}개 · 남은 수 {shown}",f"Printed {s['stamps']} · Counter {shown}")
    elif s['reward']:
        tip=('100개 모음 · 보상 1개','100 collected · 1 reward')
    elif s['blocked']:
        tip=('입구 닫힘 · 255 유지','Gate closed · Still 255')
    elif s['carry']:
        tip=('맨 왼쪽으로 1이 넘어간다','A carry leaves the eight bits')
    elif s['ninth']:
        tip=('아홉 번째 자리 · 256','Ninth place · 256')
    elif shown!=total:
        tip=('스위치가 바뀌는 중','Switching places')
    elif i in (21,22,23):
        tip=(f'0부터 255까지 · 현재 {shown}',f'0 through 255 · Now {shown}')
    elif i in (18,19,20):
        tip=('127 + 128 = 255' if i==20 else '1 + 2 + 4 + 8 + 16 + 32 + 64 = 127',)*2
    elif i==30 or i==31:
        tip=('아홉 번째 자리를 저장하지 않음','The carry is discarded')
    elif i in (34,35,50,51):
        tip=('상한만으로 내부 구조는 알 수 없다','A cap does not reveal the code')
    else:
        tip=(f'표시된 수  {shown}',f'Display  {shown}')
    return HEADINGS[v-1][k],tip[k]


def clockline(row,lang):
    mode=row['mode']
    d={'wrap':('낮은 여덟 자리','Keep eight bits'),'stop':('가득 차면 멈춤','Stop when full'),
       'extend':('한 칸 더 연결','An extra switch'),'award':('100번째에 보상','Reward at 100'),
       'print':('찍고 빼고 확인','Print · Subtract · Check'),'guard':('찍기 전에 확인','Check before printing')}
    return d.get(mode,('별 분류기 실험','Star sorter'))[int(lang=='en')]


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
