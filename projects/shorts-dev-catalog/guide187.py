"""Bilingual catalogue annotations separate from the native colour masks."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score187 as score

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
    ('구멍 위는 왜 남을까?','Why does the top stay up?'),
    ('같은 자리에 바꿔 놓기','A swap in place'),
    ('누른 곳이 달라도','What if the tap moves?'),
    ('데칼  ·  표면에 붙인 무늬','Decal  ·  A surface pattern'),
    ('먼지로 순간을 가리면','Cover the swap with dust'),
    ('누른 쪽만 빼내려면','Release just the side we tap'),
    ('연결을 끊는 조건','What breaks a link?'),
    ('미리 나눈 열한 조각','Eleven precut pieces'),
    ('두 점 사이의 경계','A boundary between two points'),
    ('보로노이 분할','Voronoi partition'),
    ('다섯 점을 한꺼번에 옮기기','Move all five points together'),
    ('왜 열다섯 조각일까?','Why fifteen pieces?'),
    ('무엇이 바닥에 붙어 있을까?','Which parts touch the floor?'),
    ('왼쪽 한 조각을 빼면','Take out one piece on the left'),
    ('위에서 바닥까지 따라가기','Trace a path to the floor'),
    ('오른쪽 길까지 끊으면','Cut the path on the right'),
    ('왜 한 덩어리로 내려올까?','Why do they fall together?'),
    ('아치에 남은 길','Paths left in our arch'),
)


def words(row,lang):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    def tr(ko,en):
        return ko if lang=='ko' else en
    i,v,t=row['id'],row['view'],row['clock']
    title=HEADINGS[v-1][lang=='en']
    f=score.state(row['kind'],t)['frame']
    n=len(f['fixed'])
    links=10-len(f['cut'])
    paths=int(t<30)+int(t<90)
    sub=tr('청록 선  ·  연결     빨간 X  ·  끊김','Mint line  ·  Link     Red X  ·  Cut')
    tip=tr(f'위에서 바닥까지  ·  {paths}갈래',f'Paths from top to floor  ·  {paths}')
    if v==1:
        sub=tr('티어다운  ·  작은 부피 단위인 복셀','Teardown  ·  Small volumes called voxels')
        tip=tr('자체 실험  ·  두께 18 cm 장식 아치','Our test  ·  A toy arch 18 cm thick')
    elif v==2:
        sub=tr('초당 60틱  ·  30틱에 교체','60 ticks per second  ·  Swap at tick 30')
        tip=tr(f'{t}틱  ·  ',f'Tick {t}  ·  ')+(tr('외피 하나','One shell') if t<30 else
            tr('같은 자리의 11조각','11 pieces in place') if t==30 else tr('준비한 동작','Preset motion'))
    elif v in (3,6):
        sub=tr('노란 고리  ·  누른 곳','Yellow ring  ·  Tap location')
        tip=(tr('미리 정한 가운데 한 조각','Same centre piece in both') if v==3 else
             tr('56 cm 안의 연결 중점 찾기','Find link midpoints within 56 cm') if t<30 else
             tr('양쪽 실험에서 각각 한 조각 해제','One piece released in each test'))
    elif v==4:
        cm=round(100*f['decals'][0]['radius']) if f['decals'] else 0
        sub=tr(f'자국 반지름  ·  {cm} cm',f'Mark radius  ·  {cm} cm')
        tip=tr('모양 그대로  ·  구멍 0개','Shape intact  ·  No new hole')
    elif v==5:
        sub=tr('교체를 잠시 가리는 연출','An effect that briefly hides the swap')
        tip=(tr('교체 직전','Before the swap') if t<30 else
             tr('먼지와 파편  ·  12틱','Dust and chips  ·  12 ticks') if f['dust'] else
             tr('효과가 끝나도 같은 동작','Same motion after the dust clears'))
    elif v==7:
        sub=tr('같은 자리  ·  주변 연결 등급 2','Same spot  ·  Nearby links need level 2')
        tip=(tr('실험용 신호의 단계만 바꾸기','Only the signal level changes') if t<30 else
             tr('왼쪽 유지  ·  오른쪽 한 조각 해제','Left holds  ·  One release on the right'))
    elif v==8:
        sub=tr('흰 점  ·  미리 놓은 자리','White dots  ·  Original sites')
        tip=tr('왼쪽 한 판을 확대해 볼까요?','Zoom in on one left panel') if i==26 else tr(
            '안쪽 통로를 빼고 남은 판','The panels around the opening')
    elif v==9:
        sub=tr('왼쪽 한 판 확대','One left panel enlarged')
        tip=(tr('두 점을 이은 흰 선','Join the dots in white') if i==27 or i==28 and row['tick']<30 else
             tr('검은 경계  ·  두 점까지 같은 거리','Black edge  ·  Equal distance to both'))
    elif v==10:
        sub=tr('각 점에 가장 가까운 영역만 남기기','Keep the area nearest to each point')
        tip=tr('점 2개  ·  영역 2개','2 points  ·  2 regions') if row['points']==2 else (
            tr('점마다 다른 네 점과 비교  ·  5 × 4','Each point checks four others  ·  5 × 4') if i==31 else
            tr('점 5개  ·  한 판 안에 5개 영역','5 points  ·  5 regions in one panel'))
    elif v==11:
        sub=tr('점 사이 간격과 판 크기는 같게','Same spacing and same panel size')
        tip=(tr('왼쪽 판의 다섯 점','Five points on the left panel') if row['host']==1 else
             tr('오른쪽으로 2.8 m 이동','Shift 2.8 m to the right'))
    elif v==12:
        sub=tr('흰 테두리 안의 한 판만 다시 나누기','Recut just the panel outlined in white')
        tip=tr('그대로 10개 + 새로 5개 = 15개','10 unchanged + 5 new = 15')
    elif v==13:
        sub=tr('처음 아치  ·  11조각과 연결 10개','Original arch  ·  11 pieces and 10 links')
        tip=tr('노란 받침 두 개만 바닥에 고정','Only the two yellow feet are pinned')
    elif v==14:
        tip=tr(f'바닥과 이어진 조각  ·  {n} / 11',f'Connected to floor  ·  {n} / 11')
    elif v==15:
        sub=tr('노란 선  ·  위에서 오른쪽 받침까지','Yellow path  ·  Top to right foot')
    elif v==16:
        if t>=90:
            tip=tr('위쪽 7조각  ·  바닥까지 길 0개','7 upper pieces  ·  0 paths to floor')
    elif v==17:
        sub=tr('위쪽 7조각 사이에 남은 연결 6개','6 links remain between 7 upper pieces')
        tip=tr('앞으로 꺼낸 뒤 함께 내린 모형','Model  ·  Slide forward, then drop')
    elif v==18:
        sub=tr(f'우리 실험에 남은 연결  ·  {links} / 10',f'Links left in our test  ·  {links} / 10')
    return title,sub,tip


def boards(row,lang):
    v=row['view']
    if v==4:
        return [('확대' if lang=='ko' else 'Detail',874,316)]
    if v in (11,12):
        return [('한 판 확대' if lang=='ko' else 'Panel detail',786,270)]
    if v not in score.DUAL:
        return []
    names=(('신호 1','신호 2'),('Signal 1','Signal 2')) if v==7 else (
        (('끊기 직전','두 번째 해제'),('Before','2nd release')) if v==17 else
        (('왼쪽 누름','오른쪽 누름'),('Tap left','Tap right')))
    return [(s,x,235) for s,x in zip(names[lang=='en'],(286,794))]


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
        place(s,x,y,51,WHITE if y<500 else GOLD,355,60)
    return labels


def orientation(rgb,row):
    for point,color in (((48,177),(91,216,240)),((1032,906),(255,135,70))):
        if any(abs(a-b)>2 for a,b in zip(rgb.getpixel(point)[:3],color)):
            raise ValueError(('Wrong arch orientation or colour',row['id'],point))


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need a square arch')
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
