"""Episode 197. Door camera, split carriage and separate wall check at phone width."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score197 as score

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
    i,v,k=row['id'],row['view'],row['clock']
    trial=('자체 실험  ·  온실과 설원','Our test  ·  Greenhouse to snow')
    view=('위는 문을 보는 눈  ·  아래는 옆모습','Door view above  ·  Side views below')
    ticks=(f'실험 시계 {k}  ·  60틱이 1초',f'Tick {k}  ·  60 ticks per second')
    lights=('앞쪽은 노랑  ·  뒤쪽은 민트색','Gold in front  ·  Mint at the rear')
    rail=('위에서 본 반 초 동안의 이동 방향','Top view  ·  Half a second of travel')
    width=('수레 폭 60 cm  ·  오른쪽으로 40 cm', '60 cm wide  ·  40 cm right of center')
    owner=(('위치 기준은 온실 쪽','Position tracked in greenhouse') if k<48 else
           ('위치 기준은 설원 쪽','Position tracked in snowfield'))
    rows={
        1:(('문 너머엔 다른 공간','Another place through the door'),trial,view),
        2:(('보는 일과 건너가는 일','Seeing and crossing'),view,lights),
        3:(('고정한 그림이라면?','What if we freeze the picture?'),
           ('실패 예시  ·  설원 카메라 고정','Failed test  ·  Fixed snow camera'),
           ('시선을 옮겨도 빨간 등은 가운데','The red light stays in the middle')),
        4:(('두 카메라를 맞추면?','What if the cameras match?'),
           ('입구 기준 위치와 방향을 출구로','Match position and direction at the exit'),
           ('빨간 등이 문 안에서 움직여요','The red light moves in the doorway')),
        5:(('문 너머가 보이는 범위','How much can we see through the door?'),
           ('설원 카메라 전체 폭','Full width of the snow view') if i==15 else
           ('입구로 이어지는 시야만 표시','Keep only rays through the opening'),
           ('오른쪽 주황 등을 보세요','Watch the orange light on the right') if i==15 else
           ('문 밖의 주황 등은 안 보여요','The orange light is outside the opening')),
        6:(('수레가 두 대로 보인다면?','Why are there two trolleys?'),
           ('실패 예시  ·  양쪽에 전부 표시','Failed test  ·  Two full drawings') if row['duplicate'] else trial,
           ('불빛이 여섯 개씩 보이면 오류예요','Six lights on each side means an error')),
        7:(('문턱에 닿는 순간','At the threshold'),ticks,
           ('수레 길이 120 cm  ·  한 틱에 5 cm','120 cm long  ·  5 cm each tick')),
        8:(('한 몸을 문에서 나눠 그려요','Split one body at the door'),lights,
           ('양쪽 길이의 합은 항상 120 cm','Both pieces always add up to 120 cm')),
        9:(('수레 가운데가 넘어갈 때','When the center crosses'),ticks,owner),
        10:(('수레 위 카메라로 보기','Ride on the trolley'),ticks,
            ('가운데 노란 등을 보세요','Watch the yellow light in the center')),
        11:(('남은 뒷부분은?','What about the tail?'),ticks,
            ('60틱에 뒷끝까지 넘어가요','The tail clears at tick 60')),
        12:(('방향을 안 돌리면?','What if direction stays the same?'),rail,
            ('빨강  ·  선로를 벗어나는 방향','Red  ·  Across the track')),
        13:(('수레와 속도를 함께 돌려요','Turn the trolley and its velocity'),rail,
            ('민트색  ·  오른쪽으로 90도 회전','Mint  ·  Turn right by 90 degrees')),
        14:(('보여도 막힐 수 있어요','A view through a solid wall'),
            ('벽을 연 폭 0 cm  ·  빨강은 막힌 곳','No opening  ·  Red marks the wall'),
            ('36틱에 앞끝이 닿으면 정지','Stop at first contact on tick 36')),
        15:(('벽을 100 cm만 열었어요','Open just 100 cm of the wall'),width,
            ('오른쪽 끝 20 cm가 벽에 걸려요','20 cm on the right hits the wall')),
        16:(('벽을 200 cm 열면?','Open 200 cm of the wall'),width,
            ('오른쪽에 30 cm가 남아요','30 cm of clearance on the right')),
        17:(('30도 경사  ·  모터로 속력 유지','30 degree slope  ·  Motor drive'),
            ('선로를 따라 초속 3 m','3 m per second along the track'),
            ('0.8초에 높이 1.2 m 상승','Rise 1.2 m in 0.8 seconds')),
        18:(('보이는 길과 움직이는 길','The view and the route'),trial,
            ('포털 렌더링과 이동에 같은 기준','Match portal rendering and movement'))
    }
    return tuple(a[lang=='en'] for a in rows[v])


def titles(row,lang='ko'):
    a,_,b=words(row,lang)
    return a,b


def local(row,lang):
    f=score.model.frame(row['clock'],row['width'])
    for j,side in enumerate('AB'):
        name=(('온실','Greenhouse'),('설원','Snow'))[j][lang=='en']
        piece=next((a for a in f['slices'] if a['side']==side),None)
        if row['duplicate'] or row['view']==8:
            n=6 if row['duplicate'] else len(piece['marks']) if piece else 0
            value=(f'불빛 {n}개',f'{n} lights')[lang=='en']
        else:
            length=piece['lengthCm'] if piece else 0
            value=f'{length} cm'
        yield name+'  '+value,281+517*j,MINT if not j else BLUE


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
    for text,x,color in local(row,lang):
        dx,dy,face=_fit(text,43,483,55)
        result.append((text,x-dx,640-dy,face,color))
    return result


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Expected the square gate view')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    draw=ImageDraw.Draw(out)
    for y in (0,1080-BAND):
        draw.rectangle((0,y,1079,y+BAND-1),fill=INK)
    draw.rectangle((28,606,1051,673),fill=INK)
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
