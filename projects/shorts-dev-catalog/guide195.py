"""Bilingual catalogue annotations separate from the native colour masks."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score195 as score
import swing195 as model
from math import dist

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
    ('줄은 옆에, 곰은 앞으로?','Hook to the side, swing straight?'),
    ('갈 방향부터 정하면','First choose a direction'),
    ('같은 상자를 멀리 놓으면','Move the same box farther away'),
    ('어디에 걸까?','Where should we hook on?'),
    ('앞으로 가기 좋은 점은?','Which point best fits our aim?'),
    ('곰을 당기는 두 힘','Two forces on the bear'),
    ('진자 운동  ·  옆에서 본 길','Pendulum  ·  Side view'),
    ('위에서 본 오른쪽 스윙','Right swing from above'),
    ('반대로 왼쪽에 걸면','Hook on the left instead'),
    ('화면의 줄과 계산의 중심','Drawn cord and simulated pivot'),
    ('중심만 진행선 위에 두면','Put the pivot on the centreline'),
    ('출발 전에 조금 돌리면','Choose a slight turn before release'),
    ('중심을 고리까지 되돌리면','Put the pivot back at the hook'),
    ('고리가 너무 낮으면','What if the hook is too low?'),
    ('회전 중심을 올리면','Raise the pivot'),
    ('보이는 줄 길이를 재면','Measure the visible cord'),
    ('중심을 너무 올리면','Can the pivot be too high?'),
    ('앞으로 곧장 간 이유','Why the bear went straight'),
)
FACES=(('안쪽','Inner'),('아래','Bottom'),('앞쪽','Front'))


def words(row,lang):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    def tr(ko,en):
        return ko if lang=='ko' else en
    v,i,k=row['view'],row['id'],row['kind']
    f=score.expected(row)
    title=HEADINGS[v-1][lang=='en']
    sub=tr('노란 실선  ·  화면의 줄     청록 점선  ·  계산용','Gold cord on screen  ·  Mint guide to pivot')
    tip=tr('우리 그네  ·  옆 이동 0 m','Our swing  ·  No sideways motion')
    if v==1:
        sub=tr('직접 만든 곰 인형 그네','Our own toy swing')
    elif v in (2,3):
        d=row['depth']
        n=1 if i==6 else 1+2*(row['tick']//20) if i==7 else 7
        hits=sum(model.ray(d,j)['hit'] is not None for j in range(-(n//2),n//2+1))
        sub=tr(f'상자까지 앞쪽 {d} m  ·  한 변 40 cm',f'Box centre {d} m ahead  ·  40 cm sides')
        ray_label='1 ray' if n==1 else f'{n} rays'
        tip=tr(f'광선 {n}개  ·  적중 {hits}개',f'{ray_label}  ·  {hits} hits') if i<8 else tr(
            f'선 간격 {30*d} cm  ·  적중 {hits} / 7',f'Gap {30*d} cm  ·  Hits {hits} / 7')
    elif v==4:
        sub=tr('멀리 있는 상자를 확대','Far box enlarged')
        tip=tr('출발점에서 보이는 세 면','Three faces visible from the start')
    elif v==5:
        sub=tr('방향 50  ·  길이 30  ·  기울기 20','Direction 50  ·  Length 30  ·  Angle 20')
        tip=tr('앞쪽에 가까울수록 높은 점수','More points for facing forward') if i==15 else (
            tr('목표 길이 5 m  ·  목표 각도 약 53°','Target length 5 m  ·  Angle about 53°') if i==16 else
            tr('안쪽 면 선택  ·  약 87점','Inner face wins  ·  About 87 points'))
    elif v in score.SIDE:
        sub=tr('노란 줄 끝이 곧 회전 중심','The hook is also the pivot')
        tip=tr('정지 상태에서 출발','Released from rest') if i==18 else (
            tr('빨강  ·  중력','Red  ·  Gravity') if i==19 else
            tr('빨강  ·  중력     청록  ·  장력','Red  ·  Gravity     Mint  ·  Tension') if i==20 else
            tr('일정한 줄 길이  ·  5.39 m','Constant cord length  ·  5.39 m'))
    elif v in score.PLAN:
        sub=tr('위에서 본 길  ·  흰 가로선은 옆 거리','Top view  ·  White bar marks sideways travel')
        side=f['pivot'][0]
        tip=(tr('최저점은 왼쪽 2 m','Lowest point  ·  2 m left') if side<0 else
             tr('최저점은 가운데','Lowest point on the centreline') if side==0 else
             tr(f'최저점은 오른쪽 {side:g} m',f'Lowest point  ·  {side:g} m right'))
    elif v==10:
        tip=tr('한 점에 겹친 고리와 중심','Hook and pivot together') if k=='attached' else tr(
            '고리는 그대로  ·  중심만 가운데','Same hook  ·  Pivot on the centreline')
    elif v==11:
        tip=tr('화면 5.39 m  ·  계산 5 m','Drawn cord 5.39 m  ·  Simulated 5 m')
    elif v in (14,15):
        sub=tr('고리 높이 2.75 m  ·  곰 반지름 25 cm','Hook height 2.75 m  ·  Bear radius 25 cm')
        if k=='low':
            tip=tr('바닥 아래로 내려갈 경로','Path would enter the floor') if f['clearance']>=0 else tr(
                '바닥선 침범  ·  충돌 처리 전 예측','Below floor  ·  Uncorrected path')
        else:
            tip=tr('중심을 1.5 m 위로  ·  여유 25 cm','Pivot up 1.5 m  ·  Clearance 25 cm')
    elif v in (16,17):
        sub=tr('고리에서 곰 중심까지의 실제 거리','Distance from hook to bear centre')
        tip=tr('계산 길이 3.75 m  ·  일정','Fixed simulated length  ·  3.75 m') if v==16 else (
            tr('중심을 고리보다 7.25 m 위로','Pivot 7.25 m above the hook') if row['clock']<89 else
            tr('최저점에서 길이 35.3% 감소','At the bottom  ·  Cord 35.3% shorter'))
    return title,sub,tip


def boards(row,lang):
    i,v=row['id'],row['view']
    if v in (4,5):
        def caption(c):
            label=FACES[c][lang=='en']
            if v==4:
                return label
            d=model.candidates()[c]
            points=d['direction'] if i==15 else d['direction']+d['length']+d['tilt']*(
                min(1,row['tick']/30) if i==16 else 1)
            return f'{label}   {points:.2f}'
        return [(caption(j),802,296+188*j) for j in range(3)]
    if v in (16,17):
        f=score.expected(row)
        start=dist(model.START,f['latch'])
        words=('출발','지금') if lang=='ko' else ('Start','Now')
        return [(f'{words[j]}   {length:.2f} m',820,273+115*j)
                for j,length in enumerate((start,f['visible']))]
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
        place(s,x,y,51,WHITE if y<500 else GOLD,384,60)
    return labels


def orientation(rgb,row):
    for point,color in (((48,177),(91,216,240)),((1032,906),(255,135,70))):
        if any(abs(a-b)>2 for a,b in zip(rgb.getpixel(point)[:3],color)):
            raise ValueError(('Wrong swing orientation or colour',row['id'],point))


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need a square swing')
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
