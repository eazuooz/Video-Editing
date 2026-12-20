"""Readable external labels for the independent striping robot. Guides follow RGB measurement."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score145 as score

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


def titles(row,lang='ko'):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    def tr(a,b):
        return a if lang=='ko' else b
    v,i,k=row['view'],row['id'],row['clock']
    f=score.frame(row)
    if v==1:
        return tr('도장 로봇  ·  자체 실험','Floor painter  ·  Our test'),tr(
            '무슨 모양이어야 할까?','What shape would work?')
    if v==2:
        return tr('상자의 앞은 어느 쪽일까?','Which end is the front?'),(
            tr('반 바퀴 돌려도 같은 윤곽','Half a turn  ·  Same outline') if i==8 else
            tr('왼쪽일까, 오른쪽일까?','Left or right?'))
    if v in (3,11):
        t=tr('앞쪽에 작은 노즐 달기','Fit a nozzle on the front') if v==3 else tr(
            '칠할 때  ·  앞쪽이 보여야 해요','Painting  ·  Show the front')
        return t,(tr('노즐이 오른쪽으로 30 cm','Nozzle extends 30 cm to the right') if k==30 else
                  tr('몸통의 모양과 색은 그대로','Same body shape and colour'))
    if v in (4,5):
        return tr('위에서 본 같은 색의 로봇','Matching colours from above'),(
            tr('로봇은 지금 어디에 있을까?','Where is the robot now?') if k>=90 else
            tr('칠한 곳에 들어가면 경계가 사라져요','The outline fades into the stripe'))
    if v==6:
        return tr('위치는 그대로   ·   색 차이 0','Same place   ·   No colour difference'),(
            tr('노란 선은 위치 안내','Yellow marks show the position') if i!=20 else
            tr('표시를 빼면 바닥과 같은 색','Remove the marks  ·  Colours match'))
    if v==7:
        return tr('위치를 고정하고 비스듬히 보기','Same position  ·  Tilt the view'),(
            tr('윗면이 띠 너머로 보여요','The top extends past the stripe') if i==23 else
            tr('어두운 옆면이 드러나요','The dark side shows'))
    if v in (8,9):
        return tr('몸통 높이만 바꾸기','Vary the height alone'),(
            tr('바로 위에서는 여전히 색 차이 0','Overhead  ·  Still a match') if not row['angle'] else
            tr('옆면은 처음의 9배','Side area is now 9 times as large') if k==60 else
            tr('높아질수록 옆면도 커져요','A taller body shows more side') if k else
            tr('낮은 몸통  ·  얇은 옆면','Low body  ·  Thin visible edge'))
    if v==10:
        return tr('높이는 그대로   ·   윗면 색 비교','Same height  ·  Change the top'),(
            tr('밝은 덮개는 위에서도 보여요','A light cover shows from above') if f['case']=='bright'
            else tr('바닥과 같은 청록색','Teal blends into teal'))
    if v==12:
        return tr('접는 자세와 펼친 자세','Folded and upright'),(
            tr('숨을 때는 낮게','Stay low to hide') if not k else
            tr('노즐보다 몸을 먼저 세워요','Raise the body before the nozzle'))
    if v==13:
        return tr('작업 자세  ·  흰 노즐','Painting mode  ·  White nozzle'),(
            tr('점선은 칠하는 폭 표시','Dashes mark the painted width') if i==41 else
            tr('몸을 세우고 노즐을 꺼내요','Extend the nozzle when upright'))
    if v==14:
        return tr('폭 1.2 m로 바닥 칠하기','Painting a 1.2 m strip'),(
            tr('1.2 m × 3 m = 3.6 m²','1.2 m × 3 m = 3.6 m²') if k==240 else
            tr('몸통 아래에 칠한 곳도 포함','Include paint under the body'))
    if v==15:
        return tr('위에서 보며 노즐만 접기','Overhead  ·  Retract only the nozzle'),(
            tr('몸을 낮추기 전에도 색 차이 0','Colours match even before lowering')
            if k==270 else tr('흰 노즐만 드러나요','Only the white nozzle shows'))
    if v==16:
        return tr('사선에서 보며 몸통 접기','Angled view  ·  Lower the body'),(
            tr('얇은 옆면은 남아요','A thin side is still visible') if k==300 else
            tr('몸을 낮추면 옆면이 줄어요','Lowering the body reduces the side'))
    if v==17:
        return tr('접은 몸통  ·  그림자만 바꾸기','Folded  ·  Toggle the shadow'),(
            tr('그림자가 위치를 알려 줘요','The shadow gives it away') if f['shadows'] else
            tr('그림자를 끄면 색 차이 0','Shadow off  ·  Colours match'))
    return tr('한 로봇  ·  두 가지 자세','One robot  ·  Two poses'),(
        tr('숨을 때는 납작하게','Fold down to hide') if k>=270 else
        tr('칠할 때는 앞쪽을 뚜렷하게','Show the front while painting'))


def subtitle(row,lang):
    ko=lang=='ko'
    angle=row['angle']
    name=('사선 약 53도' if angle else '바로 위') if ko else ('Angled 53°' if angle else 'Overhead')
    shadow=score.frame(row)['shadows']
    state=('그림자 켬' if shadow else '그림자 끔') if ko else ('Shadow on' if shadow else 'Shadow off')
    return name+'    ·    '+state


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
    for text,y,maxsize,color in ((a,47,50,WHITE),(subtitle(row,lang),111,42,GOLD),(b,1005,52,MINT)):
        x,dy,face=_fit(text,maxsize)
        result.append((text,x,y+dy,face,color))
    cm=round(score.frame(row)['height']*100)
    s=(f'높이 {cm} cm' if lang=='ko' else f'Height {cm} cm')
    face=font(39)
    a,b,c,d=face.getbbox(s)
    if c-a>300 or d-b>52 or set(map(ord,s))-_glyphs():
        raise ValueError('Height label')
    result.append((s,618-(a+c)//2,209-(b+d)//2,face,WHITE))
    return result


def orientation(rgb):
    for pos,expected in (((1011,201),(65,198,245)),((1011,898),(255,154,62))):
        if any(abs(a-b)>3 for a,b in zip(rgb.getpixel(pos)[:3],expected)):
            raise ValueError(('PNG calibration or orientation',pos))


def cues(row):
    """Screen-space explanations only. No simulated spray, eyes or movement trails."""
    from math import hypot
    i=row['id']
    bounds=score.bounds(row)
    marks=[]
    def line(a,b):
        marks.append((a,b))
    def corners(rect):
        l,t,r,b=rect
        for x,sx in ((l-8,1),(r+8,-1)):
            for y,sy in ((t-8,1),(b+8,-1)):
                line((x,y),(x+sx*min(25,(r-l)/3),y))
                line((x,y),(x,y+sy*min(25,(b-t)/3)))
    def arrow(a,b):
        x,y=a
        dx,dy=b[0]-x,b[1]-y
        r=hypot(dx,dy)
        if r<12:
            return
        dx,dy=dx/r,dy/r
        line(a,b)
        for sign in (-1,1):
            line(b,(b[0]-15*dx-10*dy*sign,b[1]-15*dy+10*dx*sign))
    l,t,r,b=bounds[8]
    if i==7:
        arrow((l-99,540),(l-14,540))
        arrow((r+99,540),(r+14,540))
    if i in (11,35,45):
        corners(bounds[10])
    if i in (18,19):
        # A single silhouette with an attached nozzle.
        a,upper,right,lower=bounds[10]
        edge=[(l,t),(r,t),(r,upper),(right,upper),(right,lower),(r,lower),(r,b),(l,b),(l,t)]
        for u,v in zip(edge,edge[1:]):
            line(u,v)
    if i==22:
        arrow((l-100,b+30),(l-8,b+30))
    if i==23:
        arrow((l-110,t+22),(l-8,t+22))
    if i in (27,28,49):
        a,high,right,low=bounds[9]
        x=right+29
        line((x,high),(x,low))
        for y in (high,low):
            line((x-12,y),(x+12,y))
    if i in (41,42):
        f=score.frame(row)
        x,y,z=f['nozzleXYZ']
        u,v=score.project(row,x,y,z)
        for end in (-.6,.6):
            a,b=score.project(row,x,0,end)
            for j in range(4):
                line((u+(a-u)*j/4,v+(b-v)*j/4),
                     (u+(a-u)*(j+.54)/4,v+(b-v)*(j+.54)/4))
    if i in (43,44):
        x0,z0,x1,z1=score.frame(row)['patch']
        l,b=score.project(row,x0,0,z0)
        r,_=score.project(row,x1,0,z0)
        y=b+50
        line((l,y),(r,y))
        for x in (l,r):
            line((x,y-14),(x,y+14))
    if i==53:
        arrow((l+90,b+115),(l+90,b+36))
    return marks


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need a 1080 square')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    orientation(out)
    draw=ImageDraw.Draw(out)
    for y in (0,1080-BAND):
        draw.rectangle((0,y,1079,y+BAND-1),fill=INK)
    segments=cues(row)
    for color,width in ((INK,12),(GOLD,6)):
        for segment in segments:
            draw.line(segment,fill=color,width=width)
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
