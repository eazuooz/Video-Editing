"""Projected robot guide labels, with independent sides for the two controls."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score140 as score
import climb140 as model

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


BLUE='#69dfff'


def words(row,lang='ko'):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    def tr(a,b):
        return a if lang=='ko' else b
    i,k,v=row['id'],row['clock'],row['view']
    s=score.state(row['trials'][0],k)
    count=len(s['supports'])
    if v in (9,10,11):
        right=score.state(3,k)['arms'][0]
        off=100*(right['tip'][0]-right['equilibrium'][0])
        caption=tr('두 몸통 모두 멈춤','Both bodies stay still')
        line=tr('노란 끝만 비교','Compare the yellow tips')
        if k<210:
            reading=tr('아직 둘 다 고정','Both still attached')
        elif v==9:
            reading=tr('오른쪽의 노란 자석만 놓음','Release yellow on the right only')
        else:
            line=tr('오른쪽 점선 원의 중심이 멈출 자리','Right tip rests at the dashed circle’s centre')
            direction=(tr('오른쪽','right') if off>0 else tr('왼쪽','left'))
            reading=(tr(f'가로로 {direction}  {abs(off):.1f}cm',f'{abs(off):.1f} cm to the {direction}')
                     if abs(off)>=.1 else tr('가로 차이  1mm 미만','Horizontal offset below 1 mm'))
        return caption,line,reading
    if v in (12,13,14):
        title=tr('같은 곳을 향해 뻗기','Reach for the same spot')
        setup=tr('양쪽에 천장판이 있음','Both plates in place') if i==36 else tr(
            '오른쪽만 첫 천장판 제거','First ceiling plate removed on right')
        if k<204:
            text=tr('몸통 높이는 둘 다 2.25m','Both bodies at 2.25 m')
        elif k==204:
            text=tr('끝 위치는 같고  ·  왼쪽만 고정 성공','Same tip position  ·  Only left grips')
        elif k<210:
            text=tr('왼쪽만 두 자석이 함께 고정','Only left has both magnets attached')
        elif v==13:
            text=tr('오른쪽은 노란 자석 유지','Right keeps yellow attached')
        else:
            h=s['modules'][0]['center'][1]
            other=score.state(1,k)['modules'][0]['center'][1]
            text=tr(f'앞마디 높이   {h:.2f}m   /   {other:.2f}m',
                    f'Head height   {h:.2f} m   /   {other:.2f} m')
        return title,setup,text
    held=tr(f'붙은 자석  {count}개',f'Magnets fixed  {count}')
    time=tr(f'실험 시계  {k}칸  ·  60칸이 1초',f'Tick {k}  ·  60 ticks per second')
    if v==1:
        return tr('두 자석으로 오르는 점검 로봇','Inspection robot with two magnets'),tr(
            '벽에서 천장까지','Wall to ceiling'),tr('굽은 레일이 방향을 안내해요','The rail guides the turn')
    if v==3:
        moved=sum(a['s']>-j*model.GAP+1e-8 for j,a in enumerate(s['modules']))
        return tr('앞에서 뒤로 차례대로','Front to back'),time,tr(
            f'움직이기 시작한 마디  {moved} / 5',f'Modules that have moved  {moved} / 5')
    if v==6:
        return tr('두 자석이 함께 버티는 시간','How long do both hold?'),time,(
            tr('6칸 뒤 노란 자석 해제','Release yellow after 6 ticks') if k>=210 else
            tr('여섯 칸 동안  ·  0.1초','6 ticks  ·  0.1 seconds'))
    if v==7:
        cm=100*s['arms'][1]['length']
        return tr('파란 끝은 천장에 고정','Blue tip fixed to ceiling'),tr(
            '앞마디와 자석 사이의 거리','Distance from reel to magnet'),tr(
            f'파란 줄  {cm:.1f}cm',f'Blue cable  {cm:.1f} cm')
    if v==8:
        turns=sum(a['heading']<90-1e-5 for a in s['modules'])
        return tr('앞마디가 먼저 방향을 바꿔요','Front module turns first'),time,tr(
            f'돌기 시작한 마디  {turns} / 5',f'Modules that have begun turning  {turns} / 5')
    if v==16:
        on=sum(a['s']>=model.EXIT for a in s['modules'])
        return tr('다음 판으로 한 번 더','Advance to the next plate'),time,tr(
            f'천장 아래 수평 구간  {on} / 5',f'Under the ceiling  {on} / 5')
    if v==17:
        x=s['modules'][0]['center'][0]
        return tr('먼저 붙잡고 그다음 당기기','Grip first, then pull'),held,tr(
            f'앞마디가 벽에서  {x:.2f}m',f'Head is {x:.2f} m from the wall')
    title={2:tr('먼저 벽에 붙는 파란 끝','Blue reaches for the wall'),
           4:tr('역할을 바꿔 한 번 더','Swap roles and climb again'),
           5:tr('이번에는 천장판을 향해','Aim at the ceiling plate'),
           15:tr('다음은 노란 자석 차례','Yellow reaches next')}[v]
    h=s['modules'][0]['center'][1]
    suffix=tr(f'앞마디 높이  {h:.2f}m',f'Head height  {h:.2f} m')
    if v==15:
        x=s['modules'][0]['center'][0]
        suffix=tr(f'앞마디가 벽에서  {x:.2f}m',f'Head is {x:.2f} m from the wall')
    return title,held,suffix


def titles(row,lang='ko'):
    a,_,b=words(row,lang)
    return a,b


def clockline(row,lang):
    return words(row,lang)[1]


def local(row,lang):
    ko=lang=='ko'
    v,k=row['view'],row['clock']
    if len(row['trials'])>1:
        for side,trial in enumerate(row['trials']):
            cx=(278,802)[side]
            s=score.state(trial,k)
            if v<=11:
                name=('고정 유지' if ko else 'Hold both') if not side else (
                    ('놓기 전' if ko else 'Before release') if k<210 else ('노랑 해제' if ko else 'Free yellow'))
            else:
                name=('판 있음' if ko else 'Plate present') if not side or row['id']==36 else (
                    '판 없음' if ko else 'No plate')
            status={1:('파랑 고정','Blue fixed',BLUE),0:('노랑 고정','Yellow fixed',GOLD)}
            label=('둘 다 고정','Both fixed',WHITE) if len(s['supports'])==2 else status[s['supports'][0]]
            yield name,cx,192,43,WHITE,434
            yield label[0 if ko else 1],cx,881,42,label[2],434
    else:
        cx=144 if v>=16 else 936
        for j,arm in enumerate(score.state(0,k)['arms']):
            colour=GOLD if j==0 else BLUE
            y=400+j*181
            label={0:('노랑','Yellow'),1:('파랑','Blue')}[j][0 if ko else 1]
            state={'fixed':('고정','Fixed'),'free':('풀림','Free'),
                   'reach':('뻗기','Reach'),'pull':('감기','Pull')}[arm['mode']][0 if ko else 1]
            yield label,cx,y,39,colour,188
            yield state,cx,y+53,41,WHITE,188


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
    a,m,b=words(row,lang)
    result=[]
    for text,y,maxsize,color in ((a,47,50,WHITE),(m,111,42,GOLD),(b,1005,52,MINT)):
        x,dy,face=_fit(text,maxsize)
        result.append((text,x,y+dy,face,color))
    for label,cx,cy,size,color,limit in local(row,lang):
        face=font(size)
        a,t,r,b=face.getbbox(label)
        if r-a>limit or b-t>50 or set(map(ord,label))-_glyphs():
            raise ValueError(('Status not legible',label))
        result.append((label,cx-(a+r)//2,cy-(t+b)//2,face,color))
    return result


def plaques(row):
    if len(row['trials'])>1:
        for x in (278,802):
            for y in (192,881):
                yield x-219,y-30,x+219,y+30
    else:
        x=144 if row['view']>=16 else 936
        for y in (400,581):
            yield x-94,y-34,x+94,y+87


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need native robot bay')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    draw=ImageDraw.Draw(out)
    for y in (0,1080-BAND):
        draw.rectangle((0,y,1079,y+BAND-1),fill=INK)
    for box in plaques(row):
        draw.rounded_rectangle(box,radius=14,fill=INK,outline='#345671',width=3)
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
