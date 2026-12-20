"""Readable external labels for the actual Unity warehouse and fixed event markers."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score137 as score
import hearing137 as model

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
    def tr(ko,en):
        return ko if lang=='ko' else en
    v,k=row['view'],row['clock']
    s=score.frame(row)
    e=s['lastEvent']
    if v==1:
        return tr('창고 실험  ·  소리를 어떻게 들을까?','Warehouse test  ·  How to hear?'),tr(
            '파랑  경비차     /     주황  배달차','Blue patrol   /   Orange delivery')
    if v==2:
        return tr('바퀴 축이 틈을 지날 때','When the axle crosses the seam'),(
            tr('위치 (3, 0)    ·    범위 8 m','Spot (3, 0)    ·    Range 8 m') if e else
            tr('아직 틈에 닿기 전','Approaching the seam'))
    if v==3:
        count=row['shown']
        return tr('금색 원  ·  소리 난 자리','Gold ring  ·  Noise location'),(
            tr(f'한 칸 1 m    ·    {count}칸 = {count} m',f'Each step 1 m    ·    {count} steps = {count} m')
            if count else tr('위치와 범위만 읽어 길 재기','Use the event to measure a path'))
    if v in (4,5,6,9,13):
        speed=model.SPEED[s['mode']]
        mode={4:tr('조용히','Quiet'),5:tr('보통','Normal'),6:tr('빠르게','Fast'),
              9:tr('옆문 열림  ·  빠르게','Door open  ·  Fast'),
              13:tr('옆문 닫힘  ·  빠르게','Door shut  ·  Fast')}[v]
        title=mode+tr(f'   /   통과 속도 {speed} m/s',f'   /   Crossing at {speed} m/s')
        if not e:
            return title,tr('같은 틈을 향해 이동','Approaching the same seam')
        d,r=e['distance'],e['range']
        if d is None:
            return title,tr('범위 12 m    ·    길 없음    ·    대기','Range 12 m   ·   No path   ·   Idle')
        if not e['heard']:
            return title,tr('길 6 m  >  범위 4 m    ·    대기','Path 6 m  >  Range 4 m   ·   Idle')
        return title,tr(f'길 {d} m  <  범위 {r} m    ·    감지',f'Path {d} m  <  Range {r} m   ·   Heard')
    if v==7:
        return tr('보통 속도  ·  벽과 옆문 추가','Normal speed  ·  Add a wall and door'),(
            tr('옆문 쪽으로 두 칸','Two steps toward the door') if row['shown']==2 else
            tr('직선 6 m    ·    벽에 막힘','Direct 6 m    ·    Blocked'))
    if v==8:
        return tr('옆문 열림  ·  보통 속도','Door open  ·  Normal speed'),(
            tr('길 10 m  >  범위 8 m    ·    대기','Path 10 m  >  Range 8 m   ·   Idle')
            if row['id']>24 else tr('2 m  +  6 m  +  2 m  =  10 m','2 m  +  6 m  +  2 m  =  10 m'))
    if v==10:
        return tr('경비차 확대  ·  첫 모퉁이까지','Patrol close-up  ·  First corner'),(
            tr('왼쪽은 뒤로    ·    오른쪽은 앞으로','Left wheel back    ·    Right forward')
            if k<117 else tr('방향 전환 끝    ·    위로 2 m','Turn complete    ·    Up 2 m'))
    if v==11:
        return tr('문을 가로질러 6 m','Across the doorway  ·  6 m'),(
            tr('주황 차는 틈에서 3 m 아래','Orange cart is 3 m below the seam')
            if k!=357 else tr('경비차가 문을 지나는 순간','Patrol at the doorway'))
    if v==12:
        return tr('어디에서 멈출까?','Where will it stop?'),(
            tr('소리 난 곳에 정차    ·    배달차와 3 m','At the seam  ·  3 m from the cart')
            if k==597 else tr('금색 원  ·  소리 난 자리','Gold ring  ·  Noise location'))
    if v in (14,15):
        title=tr('너트 던지기  ·  첫 착지만 기록','Nut toss  ·  Only first impact counts')
        if e:
            return title,tr('착지 (1, 2)    ·    범위 8 m','Impact (1, 2)    ·    Range 8 m')
        if k<model.RELEASE:
            return title,tr('출발 전  ·  배달차 위','Ready  ·  On the cart')
        cm=round(100*(s['nut']['y']-model.NUT_RADIUS))
        return title,tr(f'바닥까지 {cm} cm    ·    기록 없음',f'{cm} cm clear    ·    No event')
    if v==16:
        return tr('착지한 곳과 멈춘 곳','Impact and resting spot'),(
            tr('1 m 더 굴러도  ·  기록은 그대로','Rolls 1 m farther  ·  Same event')
            if k==150 else tr('금색 원  ·  첫 착지점','Gold ring  ·  First impact'))
    if v==17:
        return tr('문을 거쳐 첫 착지점까지','Through the door to first impact'),tr(
            '길 6 m  <  범위 8 m    ·    감지','Path 6 m  <  Range 8 m   ·   Heard')
    if v==18:
        return tr('기억한 위치 (1, 2)','Saved location (1, 2)'),(
            tr('첫 착지점에 정차  ·  너트와 1 m','At first impact  ·  1 m from nut')
            if k==432 else tr('금색 원으로 접근','Approaching the gold ring'))
    raise ValueError('Unexpected view')


def clockline(row,lang):
    k=row['clock']
    e=score.frame(row)['lastEvent']
    if not e:
        return f'시각 {k}번   ·   초당 60번   ·   기록 없음' if lang=='ko' else f'Tick {k}   ·   60 Hz   ·   No event'
    at=e['tick']
    return (f'시각 {k}번   ·   {at}번에 1회 기록' if lang=='ko'
            else f'Tick {k}   ·   One event at {at}')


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
        raise ValueError('Need native warehouse square')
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
