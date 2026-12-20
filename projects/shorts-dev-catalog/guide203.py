"""Bilingual catalogue annotations separate from the native colour masks."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score203 as score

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
    ('달리면서 그림을 바꾸면?','Switch views on the move'),
    ('미로에 들어온 배달차','Our courier enters the maze'),
    ('미로를 따로 돌리면?','Run two separate mazes'),
    ('왼쪽 차가 밟은 두 표식','Two triggers on the left'),
    ('같은 시각에 얼마나 다를까?','Compare at the same instant'),
    ('다른 판으로 넘어가면?','Jump between simulations'),
    ('계산은 한 번만','Run just one simulation'),
    ('한 묶음의 값을 둘이 읽는다','Both views read the same state'),
    ('도트  ·  한 칸에 한 가지 색','Pixels  ·  One colour per cell'),
    ('입체  ·  차체 위의 지붕','3D  ·  A roof on the chassis'),
    ('두 장 중에 고르기','Choose between two pictures'),
    ('같은 판에서 그림만 바꾸면?','Switch pictures in one maze'),
    ('같은 자리에서 읽은 지붕색','Roof colours at the same point'),
    ('두 지붕색을 반씩 섞으면?','Mix equal parts of each colour'),
    ('달리면서 서서히 바꾸기','Fade while the cart moves'),
    ('체력도 반씩 섞일까?','Does health blend too?'),
    ('전환 방식을 바꿔도 같을까?','Do all display modes agree?'),
    ('움직임이 이어지는 이유','Why motion continues'),
)


def words(row,lang):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    def tr(ko,en):
        return ko if lang=='ko' else en
    e=score.expected(row)
    i,v,t=row['id'],row['view'],row['clock']
    f=e['sample']
    a,b,s=f['pixel'],f['solid'],f['shown']
    w=f['weight60']
    title=HEADINGS[v-1][lang=='en']
    sub=tr('직접 만든 미로  ·  ','Our maze  ·  ')+str(t)+tr('틱',' ticks')
    tip=tr('가로 위치  ','Side position  ')+f"{s['x']//10} cm"
    if v==1:
        tip=tr('도트에서 입체로','From pixels to 3D')
    elif v==2:
        tip=tr('체력 세 칸으로 출발','Three points at the start') if i<8 else tr(
            '빨간 선  ·  발판  ·  문','Red line  ·  Pad  ·  Door')
    elif v==3:
        sub=tr('오른쪽만 0.5초 정지','Pause the right simulation for 0.5 s')
        tip=tr('놓친 계산  ','Missed updates  ')+str(a['step']-b['step'])
    elif v==4:
        sub=tr('위 막대  ·  문이 열린 정도','Upper bars  ·  Door travel')
        tip=(tr('빨간 선  ·  체력 한 칸 감소','Red line  ·  Lose one point') if i==12 else
             tr('발판에서 잠금 해제','The pad unlocks the door') if i==13 else
             tr('왼쪽 문 이동  ','Left door travel  ')+f"{a['door']//10} cm")
    elif v==5:
        sub=tr('같은 시각  ·  가로 위치 비교','One instant  ·  Horizontal position')
        tip=tr('두 차의 간격 90 cm','The carts are 90 cm apart') if i<17 else tr(
            '왼쪽은 열림  ·  오른쪽은 닫힘','Left door open  ·  Right door shut')
    elif v==6:
        sub=tr('계산이 어긋난 두 판','Two simulations out of step')
        tip=tr('가로 위치  ','Horizontal position  ')+f"{s['x']//10} cm"+tr('  ·  체력 ','  ·  HP ')+str(s['hp'])
    elif v in (7,8):
        sub=tr('공통 상태  ·  ','One shared state  ')+str(t)+tr('틱',' ticks')
        tip=tr('같은 체력  ','Same health  ')+str(a['hp']) if v==7 else tr(
            '문을 민 거리  ','Door travel  ')+f"{a['door']//10} cm"
    elif v==9:
        sub=tr('한 칸의 길이 12 cm','Each cell is 12 cm wide')
        tip=tr('칸의 중심에서 색을 읽는다','Read the colour at each centre')
    elif v==10:
        sub=tr('같은 위치에 둥근 차체','Round body at the same position')
        tip=tr('지붕 높이 48 cm','Roof height 48 cm') if i<32 else tr(
            '시점 기울이기  ·  문 두께 12 cm','Tilt the view  ·  Door thickness 12 cm')
    elif v==11:
        sub=tr('한 번의 계산  ·  두 가지 그림','One update  ·  Two pictures')
        tip=tr('두 화면을 나란히','Both views side by side') if e['split'] else tr(
            '도트 화면만 표시','Show the pixel view')
    elif v==12:
        sub=tr('전환 전후  ·  체력 두 칸 유지','Two points before and after')
        if i==38:
            tip=tr('한 걸음  ·  87 cm 에서 90 cm로','One step  ·  87 cm to 90 cm')
    elif v==13:
        sub=tr('정지한 150틱  ·  같은 중심점','Freeze tick 150  ·  Same centre')
        tip=tr('도트의 주황  ·  입체의 청록','Pixel orange  ·  3D turquoise') if e['split'] else tr(
            '아래는 빨강 값  ·  가운데가 결과','Red values  ·  Result in the middle')
    elif v==14:
        sub=tr('도트  ·  섞은 값  ·  입체','Pixel  ·  Mix  ·  3D')
        tip=tr('빨강 240과 48','Red values 240 and 48') if i==42 else (
            tr('입체 비율  ','3D share  ')+f'{100*w/60:.0f}%' if i==43 else
            tr('결과  ·  빨강 144  초록 184  파랑 136','Result  ·  R 144   G 184   B 136'))
    elif v in (15,16):
        sub=tr('지붕의 빨강 값  ·  가운데가 결과','Red on the roof  ·  Mix in the middle')
        tip=tr('입체 비율  ','3D share  ')+f'{100*w/60:.0f}%' if v==15 or i==48 else tr(
            '체력 두 칸  ·  문 열림','Two health points  ·  Door open')
    elif v==17:
        sub=tr('도트와 입체  ·  즉시 전환과 혼합','Pixel, 3D, instant switch and fade')
        tip=tr('일치한 상태  ','Matching states  ')+f'{t+1} / 241'
    elif v==18:
        sub=tr('자체 미로로 보는 예시','Our own maze example')
        tip=tr('위치와 체력은 한 곳에서','One source of position and health') if i<56 else tr(
            '색을 섞어도 진행은 그대로','Blend the colours, keep the progress')
    return title,sub,tip


def boards(row,lang):
    def tr(ko,en):
        return ko if lang=='ko' else en
    e=score.expected(row)
    f=e['sample']
    v=row['view']
    if e['split']:
        rows=[]
        for j,s in enumerate((f['pixel'],f['solid'])):
            rows.append(('HP',91+520*j,203))
            label=tr('도트','Pixels') if j==0 else tr('입체','3D')
            extra=str(s['step'])+tr('회',' steps') if v==3 else (
                f"{s['x']//10} cm" if v in (5,7,8) else
                tr('열림','Open') if s['door']==1800 else tr('닫힘','Shut') if not s['latched'] else
                tr('해제','Unlocked') if not s['door'] else tr('동작','Opening'))
            if v in (11,13,17):
                extra=str(s['step'])+tr('틱',' ticks')
            rows.append((label+'  '+extra,300+500*j,862))
        return rows
    rows=[(tr('체력','HP'),310,203),(tr('문','Door'),925,203)]
    if 13<=v<=16:
        rows.extend((str(n),310+245*j,863) for j,n in enumerate((240,f['centre']['rgb'][0],48)))
    else:
        style=tr('도트','Pixels') if f['weight60']==0 else tr('입체','3D')
        if v==6:
            style=tr('왼쪽 판','Left maze') if f['weight60']==0 else tr('오른쪽 판','Right maze')
        rows.append((style+'  ·  '+str(f['shown']['step'])+tr('틱',' ticks'),540,861))
    return rows


def game_titles(shot,lang='ko'):
    """Mandatory top band on every frame if the MOD candidate is later cleared."""
    if shot not in ('G1','G2') or lang not in ('ko','en'):
        raise ValueError('Expected a MOD shot and language')
    if lang=='ko':
        return '헤일로 MOD 영상',('본편의 그래픽 전환 기능은 공식 안내 기준' if shot=='G1' else
                                '모퉁이를 돌 때의 위치를 보세요')
    return 'Halo MOD footage',('View switching is a documented base game feature' if shot=='G1' else
                                'Watch the position through the turn')


def game_layout(shot,lang='ko'):
    labels=[]
    for j,text in enumerate(game_titles(shot,lang)):
        dx,dy,face=_fit(text,42 if j else 51,994,62)
        labels.append((text,540+dx,47+64*j+dy,face,WHITE if j else GOLD))
    return labels


def titles(row,lang='ko'):
    if isinstance(row,str):
        return game_titles(row,lang)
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
        limit=(70 if s=='HP' else 135) if y==203 else 94 if y==863 else 335 if x!=540 else 585
        place(s,x,y,45,WHITE if y<500 else GOLD,limit,60)
    return labels


def orientation(rgb,row):
    for point,color in (((48,177),(91,216,240)),((1032,906),(255,135,70))):
        if any(abs(a-b)>2 for a,b in zip(rgb.getpixel(point)[:3],color)):
            raise ValueError(('Wrong maze orientation or colour',row['id'],point))


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need a square maze')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    if isinstance(row,str):
        draw=ImageDraw.Draw(out)
        draw.rectangle((0,0,1079,BAND-1),fill=INK)
        for text,x,y,face,color in game_layout(row,lang):
            draw.text((x,y),text,font=face,fill=color)
        return out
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
