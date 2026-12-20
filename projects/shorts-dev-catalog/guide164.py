"""Episode 164. A hanging dish and two carts at phone width."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score164 as score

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
    v,k=row['view'],row['clock']
    wet=('두 수면은 모두 수평이에요','Both water surfaces stay horizontal')
    ground=('초록 점은 접촉  ·  빨간 선은 틈','Green dots for contact  ·  Red for gaps')
    colour=('파랑은 그릇  ·  주황은 받침','Blue dish  ·  Orange stand')
    joint=('바깥 나사 두 개와 가운데 축','Two outer bolts and a central axle')
    fixed=('위는 회전 잠금  ·  아래는 회전 허용','Locked above  ·  Free to pivot below')
    grade=(f'받침 기울기  {min(k,180-k)/3:.1f}%',f'Stand grade  {min(k,180-k)/3:.1f}%')
    rows={
        1:(('왜 한 바퀴만 떴을까?','Why does one wheel lift?'),
           ('자체 모형  ·  같은 턱에서 비교','Our model  ·  The same step'),ground),
        2:(('시작은 비탈에서 요리할 때','It started with cooking on a slope'),
           ('물 1200mL씩  ·  그릇을 옆에서 본 단면','1,200 mL each  ·  Side section'),colour),
        3:(('받침에 고정하면?','What if we fix it to the stand?'),grade,
           ('위쪽 물이 왼쪽 끝에 막 닿아요','Water just reaches the upper left rim') if k==60 else wet),
        4:(('조금 더 기울이면?','Tilt it a little farther?'),grade,
           ('위에서 넘친 물 200mL','200 mL spilled above') if k==90 else
           ('왼쪽 가장자리와 남은 양을 보세요','Watch the left rim and the water left')),
        5:(('아래는 어떻게 수평을 유지할까?','What keeps the lower dish level?'),
           ('그릇 기울기 비교  ·  받침은 둘 다 같은 각도','Dish angles  ·  Same tilt on both stands'),
           ('아래는 축 밑에 무게가 실려요','The lower dish hangs below its axle')),
        6:(('다시 평평하게 놓으면?','Level the stand again?'),grade,
           ('넘친 물은 돌아오지 않아요','Spilled water does not return')),
        7:(('물을 새로 채우고 다시 비교','Refill and repeat'),colour,
           ('아래쪽의 파란 테두리는 수평이에요','The blue rim below stays level')),
        8:(('연결부만 확대해 볼까요?','Zoom in on the joint'),
           ('파랑은 그릇 쪽  ·  주황은 받침 쪽','Blue on the dish  ·  Orange on the stand'),
           ('두 조각 사이의 각도 변화','Change in angle between the two parts')),
        9:(('두 수레는 어디에 붙일까?','Where do the carts attach?'),
           ('파랑에 뒤 수레  ·  주황에 앞 수레','Blue to the rear  ·  Orange to the front'),joint),
        10:(('나사를 조이고도 꺾이는 곳은?','What can turn with both bolts tight?'),joint,
            ('가운데 흰 점이 회전축이에요','The white point is the pivot')),
        11:(('같은 조건에서 다시 출발','Start again under the same conditions'),
            ('턱 높이 18cm  ·  바퀴 반지름 30cm','18 cm step  ·  30 cm wheel radius'),
            ('앞바퀴는 바닥을 따라가게 해요','Guide the front wheel along the ground')),
        12:(('앞바퀴가 올라갈 때','As the front wheel climbs'),fixed,ground),
        13:(('가운데 바퀴 밑의 틈은?','Gap under the middle wheel?'),fixed,ground),
        14:(('가운데가 올라가면?','Now the middle wheel climbs'),fixed,
            ('뒤쪽 바퀴를 보세요','Watch the rear wheel')),
        15:(('이번엔 뒷바퀴 밑의 틈','Gap under the rear wheel'),fixed,
            ('아래는 관절이 반대로 꺾여요','The lower joint bends the other way')),
        16:(('마지막 바퀴도 올라오면?','When the last wheel climbs?'),fixed,
            ('이제 둘 다 세 곳에서 닿아요','Both have three contacts again') if k>=192 else ground),
        17:(('이제 둘 다 축을 풀어 볼게요','Now both pivots are free'),
            ('위는 그릇  ·  아래는 수레','Dish above  ·  Cart below'),
            ('주황 쪽만 기울어져요','Only the orange side tilts')),
        18:(('같은 움직임을 어디에 쓸까?','One motion, two uses'),
            ('수평인 파랑  ·  기울어진 주황','Blue stays level  ·  Orange tilts'),
            ('받침과 앞 수레가 따로 돌아요','The stand and front cart pivot freely'))
    }
    return tuple(pair[lang=='en'] for pair in rows[v])


def titles(row,lang='ko'):
    a,_,b=words(row,lang)
    return a,b


def clockline(row,lang):
    return words(row,lang)[1]


def plaques(row):
    for y in score.BASE:
        yield 32,y-77,271,y+77


def local(row,lang):
    v=row['view']
    def tr(ko,en):
        return ko if lang=='ko' else en
    for j,y in enumerate(score.BASE):
        p=score.state(row,j)
        name=tr('축 잠금','Locked') if not j else tr('회전 허용','Free')
        if v>=17:
            name=tr('수레','Cart') if j else tr('그릇','Dish')
            value=tr('회전 허용','Free')
        elif v in (2,3,4,6):
            value=f"{p['remaining']:.0f} mL"
        elif v in (5,7):
            value=f"{p['blueDeg']:.1f}°"
        elif v in (8,10):
            value=f"{abs(p['angle']):.1f}°"
        elif v==9:
            count=row['slide'].count(60)
            value=tr(f'나사 {count}개',f"{count} bolt" if count==1 else f"{count} bolts")
        elif v in (13,15):
            value=f"{p['gap'][int(v==13)]*100:.1f} cm"
        else:
            value=tr(f"접촉 {p['touching']}곳",f"{p['touching']} of 3")
        yield name,151,y-28,41,(GOLD,BLUE)[j]
        yield value,151,y+30,43,WHITE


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
        dx,dy,face=_fit(text,maxsize,976,60)
        result.append((text,540-dx,y-dy,face,color))
    for text,x,y,size,color in local(row,lang):
        dx,dy,face=_fit(text,size,218,54)
        result.append((text,x-dx,y-dy,face,color))
    return result


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need the square pivot rig')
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
