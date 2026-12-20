"""Readable external labels for a clockwork mail depot."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score167 as score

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
    ('우체부의 배달 시간표','The delivery deadline'),
    ('길이 비었을 때','A clear path'),
    ('상자를 돌아가면?','Going around the crate'),
    ('주인이 치우길 기다리면?','Waiting for the owner'),
    ('기다린 쪽의 도착 시각','Arrival after waiting'),
    ('상자 열세 개와 우체부','Thirteen crates and a courier'),
    ('상자를 벽처럼 놓으면?','Fixed crates block the way'),
    ('집게로 첫 상자 들기','Lifting the first crate'),
    ('상자를 놓고 한 걸음','Set it down, then step'),
    ('두 번째 상자는 어디로?','Where can the next crate go?'),
    ('한 칸을 여는 시간','Time to clear one tile'),
    ('세 번째 상자도 뒤로','Move the third crate back'),
    ('마지막 한 칸','The last tile'),
    ('상자를 다시 세어 봐요','Count the crates again'),
    ('빈칸까지 채우면?','Fill the last free tile'),
    ('집게가 닿는 범위','How far the grabber reaches'),
    ('스타듀 밸리 1.6 공식 변경','Official Stardew Valley 1.6 notes'),
    ('이 실험으로 알 수 있는 범위','Limits of our model'),
)
TARGETS={4:(955,568,73,121),5:(810,644,67,57),9:(490,610,71,94),
         13:(490,610,71,94),20:(170,516,71,59),22:(170,516,71,59),
         29:(170,644,71,59),38:(810,610,71,94),45:(170,482,71,94)}


def titles(row,lang='ko'):
    k={'ko':0,'en':1}[lang]
    i,v=row['id'],row['view']
    if v==1: tip=('빨간 우체통 옆까지 4초','Reach the mailbox in 4 seconds')
    elif v==2: tip=('한 칸 0.5초','0.5 seconds per tile') if i==6 else ('직진 4걸음  ·  2초','Straight  ·  4 steps in 2 s')
    elif v==3: tip=('위로 돌아서 6걸음  ·  3초','Detour  ·  6 steps in 3 s')
    elif v==4:
        tip=(('첫걸음은 같아요','Same first step'),('주인을 기다리는 시간 2초','Wait 2 s for the owner'),
             ('주인이 옮기는 시간 0.5초','Owner moves it in 0.5 s'))[i-12]
    elif v==5: tip=('마감까지 왔지만 한 걸음 남아요','One step short at the deadline') if i==15 else ('우회 3초  ·  대기 경로 4.5초','Detour 3 s  ·  Wait route 4.5 s')
    elif v==6: tip=('15칸  ·  상자 13개  ·  빈칸 1개','15 tiles  ·  13 crates  ·  1 open tile')
    elif v==7: tip=('닿는 곳은 지금 자리와 위 한 칸','Only one open tile is reachable')
    elif v==8: tip=('청록색 빈칸까지 들어 옮겨요','Lift it to the mint tile')
    elif v==9: tip=('상자를 놓아 앞을 비워요','Clear the next tile') if i==27 else ('한 걸음 뒤에 남는 빈칸','The step leaves a tile open')
    elif v==10: tip=('왼쪽 빈칸으로','To the open tile on the left') if i==30 else ('높이 1.8 m  ·  머리 위 여유 45 cm','Lift to 1.8 m  ·  Clearance 45 cm')
    elif v==11: tip=('집게 0.5초 + 걷기 0.5초','Lift 0.5 s + step 0.5 s')
    elif v==12: tip=('지나온 칸을 다시 써요','Reuse the tile behind')
    elif v==13: tip=('마지막 상자를 뒤로','Move the last crate back') if i!=41 else ('4초에 닿으면 정시예요','4 seconds counts as on time')
    elif v==14: tip=('처음 13개  ·  도착 후 13개','13 before  ·  13 after')
    elif v==15: tip=('상자 14개  ·  내릴 곳 없음','14 crates  ·  Nowhere to put one')
    elif v==16: tip=('집게는 머리 위로 지나가요','The grabber carries it overhead')
    elif v==17: tip=('부수던 상자를 밀어내도록 변경','Shove chests instead of breaking them')
    else: tip=('빈칸이 없을 때 게임 결과는 미확인','Full board in the game  ·  Unverified')
    return HEADINGS[v-1][k],tip[k]


def clockline(row,lang):
    if row['view']==17:
        return ('공식 기록 소개  ·  화면은 자체 모형','Patch notes  ·  Model shown')[lang=='en']
    if row['view'] in (6,7,15,18):
        return ('자체 모형  ·  상자 수와 빈칸 비교','Our model  ·  Crates and open tiles')[lang=='en']
    sec=score.elapsed(row)/60
    status=('도착','Arrived') if row['arrived']>=0 else ('배달','Trip')
    return (f'자체 모형  ·  {status[0]} {sec:.2f}초   마감 4초',
            f'Our model  ·  {status[1]} {sec:.2f} s   Limit 4 s')[lang=='en']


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
        raise ValueError('Need native mail square')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    draw=ImageDraw.Draw(out)
    for y in (0,1080-BAND):
        draw.rectangle((0,y,1079,y+BAND-1),fill=INK)
    for text,x,y,face,color in layout(row,lang):
        draw.text((x,y),text,font=face,fill=color)
    if row['id'] in TARGETS:
        x,y,w,h=TARGETS[row['id']]
        for a in (-1,1):
            for b in (-1,1):
                u,v=x+a*w,y+b*h
                path=[(u-a*21,v),(u,v),(u,v-b*21)]
                draw.line(path,fill=INK,width=11)
                draw.line(path,fill=GOLD,width=6)
    return out


def contact_sheet(images,cols=4):
    items=list(images)
    if type(cols)!=int or cols<=0 or not items or any(im.size!=(1080,1080) for im in items):
        raise ValueError('Expected 1080 review panels')
    out=Image.new('RGB',(375*cols,375*((len(items)+cols-1)//cols)),INK)
    for j,pic in enumerate(items):
        out.paste(pic.resize((375,375),Image.Resampling.LANCZOS),(375*(j%cols),375*(j//cols)))
    return out
