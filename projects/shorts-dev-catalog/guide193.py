"""Episode 193. Upper view, side section and linked measurement at phone width."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score193 as score

FONT=Path('C:/Windows/Fonts/malgunbd.ttf')
INK='#081828'
WHITE='#fff9ed'
BLUE='#65dcff'
MINT='#80f5c8'
GOLD='#ffce67'
BAND=150


@lru_cache(None)
def font(n):
    return ImageFont.truetype(str(FONT),n)


@lru_cache(1)
def _glyphs():
    with TTFont(str(FONT),lazy=True) as face:
        return frozenset(face.getBestCmap())


def words(row,lang='ko'):
    if lang not in ('ko','en'):
        raise ValueError('Unknown language')
    i,v=row['id'],row['view']
    trial=('자체 실험  ·  유리 바닥 뗏목','Our test  ·  Glass-bottom raft')
    section=('아래는 옆 단면  ·  파란 선은 수면','Side view below  ·  Blue line is water')
    panel=('주황은 가림판  ·  파랑은 수면','Amber panel  ·  Blue water')
    depth=('판 뒤에 있는 수면만 생략','Hide only water behind the panel')
    cover=('가림판과 겹친 곳은 모두 생략','Hide all water under the mask')
    table={
        1:(('뗏목 안으로 들어온 파도','Waves inside the raft'),trial,section),
        2:(('넓게 이어진 파도 격자','One continuous wave mesh'),
           ('격자선 일부만 표시  ·  한 주기 2초','Selected grid lines  ·  Two-second cycle'),
           ('꼭짓점은 위아래로  ·  물결은 옆으로','Points move up and down  ·  Waves travel')),
        3:(('물결이 어디서 끊길까?','Where does the surface stop?'),section,
           ('가운데를 잘라 보면 한 줄로 이어져요','One surface runs through the raft')),
        4:(('안쪽 폭에 맞춘 가림판','A panel as wide as the opening'),
           ('위치 확인용  ·  폭 4 m','Location guide  ·  4 m wide'),
           ('판의 색을 빼도 위치는 알아요','We keep its position even when invisible')),
        5:(('화면에서 겹치는 곳만 가리면?','Mask by screen overlap?'),
           panel if i==15 else cover,
           ('마스킹은 어디에 그릴지 정하는 일','Masking chooses where to draw')),
        6:(('뗏목 밖에도 생긴 빈틈','A gap outside the raft'),cover,
           ('앞쪽 물까지 사라졌어요','We lost water in front too')),
        7:(('카메라만 낮추면?','Lower only the camera'),cover,
           ('같은 지점  ·  수면의 높이도 같아요','Same point  ·  Same water level')),
        8:(('카메라와 판 사이에 있는 물','Water between us and the panel'),panel,
           ('앞쪽인데 화면에선 겹쳐요','In front but inside the mask')),
        9:(('카메라에서 무엇이 더 가까울까?','Which is closer to the camera?'),panel,
           ('흰 선을 따라 왼쪽부터 보세요','Follow the white ray from the left')),
        10:(('판이 먼저인 경우','Panel first'),panel,
            ('뒤쪽 물만 건너뛸게요','Skip water behind the panel')),
        11:(('물이 먼저인 경우','Water first'),cover if i<35 else depth,
            ('물이 더 가까우면 남겨야 해요','Keep the water when it is closer')),
        12:(('거리가 같으면?','Equal distances?'),depth,
            ('여기서는 같은 거리면 그려요','In this test a tie keeps the water')),
        13:(('시야를 낮춰 다시 확인','Check the lower angle again'),depth,
            ('앞은 남고 안쪽은 가려져요','Keep the front  ·  Hide the inside')),
        14:(('같은 지점을 세어 봐요','Count the same points'),
            ('25 cm 간격  ·  20 x 24개','25 cm apart  ·  20 x 24 points'),
            ('화면 화소 수가 아닌 수면 위 표본','Fixed points on the water surface')),
        15:(('앞바다에서 빠진 곳은?','How many points in front were lost?'),cover if i<47 else depth,
            ('앞 64개가 다시 보여요','All 64 points return') if i==47 else
            ('주황색은 빠진 앞쪽 지점','Orange marks missing points in front')),
        16:(('뒷벽에 원래 가렸던 점','Already behind the back wall'),
            ('보라색은 벽에 가린 126개','Purple  ·  126 points behind the wall'),
            ('가림판으로 빠진 수와 따로 세요','Count wall occlusion separately')),
        17:(('가려진 파도도 움직일까?','Do hidden waves keep moving?'),depth,
            ('아래 파란 선은 계속 움직여요','The blue line below keeps moving')),
        18:(('같은 파도  ·  다른 표시','Same wave  ·  Different display'),
            ('가림 끔  ·  수면 표시','Mask off  ·  Show water') if i==55 else depth,
            ('바뀐 건 그리는 조건이에요','Only the drawing rule changed'))
    }
    return tuple(pair[lang=='en'] for pair in table[v])


def titles(row,lang='ko'):
    a,_,b=words(row,lang)
    return a,b


def local(row,lang):
    r=score.state(row)
    m=row['mode']
    name=(('가림 끔','Mask off'),('화면 겹침','Overlap'),('거리 비교','Depth'))[m]
    label={'front':('물 먼저','Water first'),'equal':('같은 거리','Equal'),
           'behind':('판 먼저','Panel first'),'miss':('안 겹침','No overlap')}[r['order']]
    result=('표시','Draw') if r['visible'] else ('생략','Skip')
    shade=MINT if r['visible'] else '#ff906c'
    if row['id']<12:
        label=('옆 단면','Side view')
        result=(f"{round(100*r['level'])} cm",)*2
        name=('수면 높이','Height')
    elif row['dots']:
        pos=row['dots']
        label=(None,('전체','Total'),('뗏목 안','Inside'),('앞바다','In front'),('뒷벽 차폐','Wall'))[pos]
        count=(0,480,96,64,126)[pos]
        result=(f'{count}개',str(count))
        name=(None,('표본','Points'),('안쪽 표본','Inside'),
              ('다시 표시','Restored') if m==2 else ('빠짐','Lost'),('별도 집계','Separate'))[pos]
        shade=(None,WHITE,GOLD,MINT if m==2 else '#ff906c','#d7bcff')[pos]
    elif row['id'] in range(30,36):
        name=('약 84 cm','About 84 cm')
    elif row['view']==4:
        label=('설명용','Guide')
        name=('판 표시','Panel') if row['outline'] else ('판 숨김','Hidden')
        result=('물 표시','Water on')
    elif row['view'] in (7,13):
        value=round(score.model.camera(row['slopeMilli']/1000)['downDegrees'],1)
        name=(f'각도 {value:g}도',f'{value:g} deg')
    for pair,y,size,color in ((name,720,42,GOLD),(label,788,44,WHITE),(result,856,48,shade)):
        yield pair[lang=='en'],y,size,color


@lru_cache(maxsize=2048)
def _fit(text,maximum,limit,height):
    if set(map(ord,text))-_glyphs():
        raise ValueError(('Unsupported glyph',text))
    for size in range(maximum,36,-1):
        face=font(size)
        a,t,b,u=face.getbbox(text)
        if b-a<=limit and u-t<=height:
            return (a+b)//2,(t+u)//2,face
    raise ValueError(('Caption too wide',text))


def layout(row,lang='ko'):
    a,m,b=words(row,lang)
    result=[]
    for text,y,maxsize,color in ((a,45,49,WHITE),(m,110,43,GOLD),(b,1005,51,MINT)):
        dx,dy,face=_fit(text,maxsize,980,60)
        result.append((text,540-dx,y-dy,face,color))
    for text,y,size,color in local(row,lang):
        dx,dy,face=_fit(text,size,289,56)
        result.append((text,877-dx,y-dy,face,color))
    return result


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need the square raft view')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    draw=ImageDraw.Draw(out)
    for y in (0,1080-BAND):
        draw.rectangle((0,y,1079,y+BAND-1),fill=INK)
    draw.rounded_rectangle((715,669,1039,910),radius=20,fill=INK,outline='#38668a',width=4)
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
