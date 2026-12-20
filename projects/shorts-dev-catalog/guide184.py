"""Episode 184. Street visibility, preparation time and fixed traffic at phone width."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score184 as score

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
    v=row['view']
    bench=('직접 만든 도로  ·  교차 차량은 같은 경로','Our test  ·  Same crossing traffic')
    colors=('지도  ·  노랑은 요청  ·  민트는 표시','Map  ·  Yellow requests  ·  Mint shows')
    work=('왼쪽 막대는 교차로 건물 준비율','Left bar  ·  Intersection block progress')
    count=('오른쪽 여덟 칸  ·  준비 중인 곳도 포함','Eight slots  ·  Includes work in progress')
    example=('설명용 모형  ·  엔진 성능 실측은 아님','Illustration only  ·  No engine benchmark')
    rows={
        1:(('빨간 차가 일부러 막을까?','Does the red car target us?'),bench,
           ('왼쪽은 운전석  ·  오른쪽은 지도','Driver view at left  ·  Map at right')),
        2:(('빠르면 차가 늘어날까?','More traffic at higher speed?'),
           ('맞은편 26대  ·  같은 간격  ·  같은 속도','26 oncoming cars  ·  Same spacing and speed'),
           ('숫자는 2초 동안 지나친 맞은편 차','Oncoming cars passed in two seconds')),
        3:(('멈추면 시간이 생길까?','Can a pause buy time?'),work,
           ('아래 차만 1초 정지  ·  충돌은 없어요','One second stop below  ·  No crash')),
        4:(('도시를 한꺼번에 올려 두면?','Keep the whole city loaded?'),count,
           ('구역 하나는 길이 30m  ·  모두 여덟 곳','Eight blocks  ·  Each 30 m long')),
        5:(('어디부터 불러올까?','Where do we start loading?'),colors,
           ('아래 노란 선이 교차로에 닿으면 시작','Start when yellow reaches the crossing')),
        6:(('실제로 쓸 수 있는 거리는?','How far can we drive while loading?'),colors,
           ('30m에서 요청  ·  10m에서 필요','Request at 30 m  ·  Needed at 10 m')),
        7:(('준비에 2초가 걸린다면?','Suppose loading takes two seconds'),work,
           ('같은 자리까지  ·  위는 2초, 아래는 1초','Same stretch  ·  2 s above, 1 s below')),
        8:(('교차로의 노란 건물은 어디에?','Where is the yellow building?'),work,
           ('아래 건물은 진입 0.5초 뒤에 나타나요','Below  ·  Appears 0.5 s after entry')),
        9:(('요청 다음에 멈추면?','Stop after the request?'),work,
           ('아래는 표시 지점까지 2초 확보','Below  ·  Two seconds before display')),
        10:(('같은 1초라도 언제 멈췄을까?','Same one second  ·  When did we stop?'),work,
            ('아래는 요청 전에 멈춰서 여전히 늦어요','Below  ·  Too early to help this request')),
        11:(('멈추지 않고 제때 보이려면?','Ready on time without stopping?'),colors,
            ('초속 20m  ·  아래는 50m 앞에서 요청','20 m/s  ·  Lower view requests at 50 m')),
        12:(('더 멀리 보여야 한다면?','What if we need a longer view?'),
            ('두 차 모두 30m 앞에서 요청','Both request at 30 m'),
            ('표시 거리 20m면 준비 시간은 0.5초','At 20 m visibility we have just 0.5 s')),
        13:(('얼마나 앞서 요청할까?','How far ahead should we request?'),
            ('초속 20m  ·  준비 시간 2초','20 m/s  ·  Two seconds to prepare'),
            ('달릴 거리 40m와 표시 거리 20m를 합쳐요','40 m of travel plus 20 m of visibility')),
        14:(('더 멀리 준비하는 비용','The cost of looking farther ahead'),count,
            ('이 길에서 최대 3칸과 4칸','Peak on this route  ·  3 and 4 slots')),
        15:(('월드 스트리밍','World streaming'),count,
            ('아래는 지나온 칸을 차례로 비워요','Below  ·  Release blocks left behind')),
        16:(('언리얼 엔진  ·  월드 파티션','Unreal Engine  ·  World Partition'),example,
            ('이동하며 필요한 격자 칸을 불러와요','Load the grid cells needed as we move')),
        17:(('유니티  ·  비동기 씬 추가','Unity  ·  Async additive loading'),example,
            ('기존 씬을 두고 다음 씬을 더할 수 있어요','Add a scene while keeping the current one')),
        18:(('정지가 도움이 될 때도 있지만','A stop can help in some cases'),bench,
            ('게임의 사고 유도를 입증하지는 못해요','This cannot prove deliberate crashes'))
    }
    return tuple(pair[lang=='en'] for pair in rows[v])


def titles(row,lang='ko'):
    a,_,b=words(row,lang)
    return a,b


def clockline(row,lang):
    return words(row,lang)[1]


def plaques(row):
    for y in score.BASE:
        yield 32,y-77,263,y+77


def local(row,lang):
    v=row['view']
    def tr(a,b):
        return a if lang=='ko' else b
    for j,y in enumerate(score.BASE):
        r=score.state(row,j)
        name=tr('속도','Speed')
        value=f"{r['speed']} m/s"
        if v==2:
            name=value
            value=tr(f"{r['passed']}대",f"{r['passed']} cars")
        if v in (3,9,10,18):
            name={'pause':tr('요청 후','After'),'before':tr('요청 전','Before'),
                  'fast':tr('계속 이동','Moving')}[r['name']]
            value=tr('정지 중','Paused') if r['speed']==0 else f"{r['progress']:.0%}"
        if v in (4,5,14,15,16,17):
            name=tr('전체','All') if not r['ahead'] else f"{r['ahead']} m"
            value=tr(f"{r['slots']}칸",f"{r['slots']} slots")
        if v in (6,7):
            name=value
            value=f"{(r['k']-r['request'])/60:.1f} s"
        if v==8:
            name=tr('미리 준비','Ready') if not j else tr('이동 중','Driving')
            value=f"{r['progress']:.0%}"
        if v in (11,12,13):
            name=tr('표시','Visible') if v==12 else tr('요청','Request')
            value=f"{r['sight'] if v==12 else r['ahead']} m"
        yield name,147,y-28,41,(GOLD,BLUE)[j]
        yield value,147,y+30,43,WHITE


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
        dx,dy,face=_fit(text,size,213,54)
        result.append((text,x-dx,y-dy,face,color))
    return result


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need the square driving bench')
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
