"""Readable external labels for the snow experiment."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score198 as score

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


HEADINGS=[["남는 건 발일까요, 자국일까요?","What stays behind?"],["그림자만 남기면?","What if it is just shade?"],["땅과 눈을 나누기","Snow over soil"],["한 지점을 재 보면","Measure one spot"],["무슨 숫자를 적을까?","What number do we store?"],["눈을 위에서 보면","A map of dents"],["발이 닿은 칸만","Only where the sole touches"],["그림을 옆에서 읽기","From map to profile"],["한 걸음 더 가면","Add another step"],["계속 걸으면?","How far does the map go?"],["한 변이 4미터면","Four metres on a side"],["한 변이 1킬로미터면","One kilometre on a side"],["나를 따라오는 지도","A map that travels"],["움직여도 밀리지 않게","Keep the print in place"],["뒤로 빠진 발자국","Past the edge"],["되돌아오면?","Go back to the start"],["그 자리에 서 있어도?","What if we stay still?"],["사라진 이유가 다르다","Two ways to lose a print"]]


def titles(row,lang):
    v=row['view']
    k=int(lang=='en')
    a=score.expected(row)
    d=a['depth']
    tip=(f'눈 두께   {120-d} mm',f'Snow thickness   {120-d} mm')
    if v==2:tip=('닿은 칸  0개','Cells touched   0')
    if v==3:tip=('갈색 땅   높이 변화 0','Soil height change   0')
    if v==4:tip=(f'눈 두께  12 → {(120-d)//10} cm',f'Snow   12 to {(120-d)//10} cm')
    if v==5:tip=('12 - 4 = 8 cm','12 - 4 = 8 cm')
    if v in (6,7,9,10):
        tip=(f'자국이 남은 칸   {a["marked"]}개',f'Marked cells   {a["marked"]}')
    if v==8:tip=(f'눈 두께   120 - {d} = {120-d} mm',f'Snow   120 - {d} = {120-d} mm')
    if v==11:tip=('200 × 200 = 4만 칸','200 × 200 = 40,000 cells')
    if v==12:tip=('50,000 × 50,000 = 25억 칸','50,000 × 50,000 = 2.5 billion cells')
    if v==13:tip=(f'지도 왼쪽 끝   {a["left"]} cm',f'Left edge   {a["left"]} cm')
    if v==14:tip=(f'분홍 표시   왼쪽에서 {a["sampleColumn"]+1}번째 칸',f'Pink marker   column {a["sampleColumn"]+1} from left')
    if v in (15,16):tip=(f'첫 자국   {a["first"]}칸 남음',f'First print   {a["first"]} cells left')
    if v>=17:tip=(f'눌린 깊이   {d} mm',f'Dent depth   {d} mm')
    return HEADINGS[v-1][k],tip[k]


def clockline(row,lang):
    v=row['view']
    k=int(lang=='en')
    if v in (11,12):return ('한 칸 2 cm   ·   깊이만 1바이트','2 cm cells   /   1 byte for depth')[k]
    if 9<=v<=16:return ('위는 눈길 일부   ·   아래는 첫 발 단면','Trail above   /   First track section below')[k]
    return ('위는 눈 표면   ·   아래는 확대 단면','Snow above   /   Enlarged section below')[k]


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
