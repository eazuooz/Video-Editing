"""Episode 172. Strike timing and feedback at phone width."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score172 as score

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
    clock=(f'모형 시계  {k}칸  ·  60칸이 1초',f'Rig clock  {k}  ·  60 ticks per second')
    sound=('효과음 계획  ·  초록은 바람  ·  주황은 북','Planned cues  ·  Green swish  ·  Orange beat')
    position=('숫자는 북과 채의 가장 짧은 거리','Values show the gap to the drum')
    same=('자체 실험  ·  두 채가 닿는 시각은 같아요','Our test  ·  Both strike at the same time')
    rows={
        1:(('어느 쪽이 더 힘차 보일까?','Which hit looks stronger?'),
           ('직접 만든 축제 북 실험','Our own festival drum test'),
           ('두 채의 출발 자세를 보세요','Compare the starting poses') if k<24 else same),
        2:(('속도 차이일까?','Did one swing faster?'),
           ('닿기 직전 두 채 모두 초속 약 4.91m','Both approach at about 4.91 m/s'),position),
        3:(('맞은 곳을 빛으로 표시하기','Light up the point of contact'),clock,
           ('아래쪽 북면만 세 칸 동안 밝아져요','A three-tick flash on the lower drum')),
        4:(('히트스톱  ·  닿은 자세를 잠깐 유지','Hit stop  ·  Hold the contact pose'),clock,
           ('아래쪽은 같은 자세를 네 칸 더 유지','Four extra ticks in the lower view')),
        5:(('오른쪽 시계도 멈췄을까?','Does the clock stop too?'),clock,
           ('위는 25칸, 아래는 29칸에 떨어져요','Separation at tick 25 above, 29 below')),
        6:(('채가 친 방향으로 반응하기','Move in the direction of the strike'),clock,
           ('아래 북만 오른쪽으로 밀려요','Only the lower drum slides right')),
        7:(('북이 제자리로 돌아오는 동안','As the drum returns'),clock,
           ('이 실험에서 가장 멀리 밀린 거리 10cm','Peak slide in this test  ·  10 cm')),
        8:(('카메라만 잠깐 움직이면?','A brief camera movement?'),clock,
           ('주황색 등과 오른쪽 시계를 비교하세요','Compare the lantern with the clock')),
        9:(('북의 이동 거리도 달라졌을까?','Does the drum slide farther?'),
           ('숫자는 바닥을 기준으로 잰 거리','Slide measured against the floor'),
           ('기준은 금색 눈금  ·  간격 10cm','Gold marks on the base  ·  10 cm apart')),
        10:(('목표까지 남은 점수','Points left to earn'),clock,
            ('초록 막대는 맞는 즉시 100에서 70으로','Green drops from 100 to 70 on contact')),
        11:(('얼마나 줄었는지 남겨 두기','Show the size of the drop'),
            ('초록은 남은 점수  ·  노랑은 줄어든 부분','Green for points left  ·  Yellow for the drop'),
            ('점수는 70 그대로  ·  노란 부분만 줄어요','The score stays at 70 as yellow shrinks')),
        12:(('맞은 곳에서 색종이 여덟 장','Eight pieces of confetti'),clock,
            ('북과 채가 멈춰도 종이는 움직여요','The paper moves during the hold')),
        13:(('휘두를 때와 맞을 때','The swing and the strike'),sound,
            ('바람은 18칸  ·  북은 24칸에 예정','Swish at 18  ·  Beat scheduled for 24')),
        14:(('북을 비껴가면?','What if the mallet misses?'),sound,
            ('위쪽은 닿지 않아 북소리 신호도 없어요','No contact above, so no beat cue')),
        15:(('위쪽 북소리만 늦춘다면?','Delay only the upper beat?'),sound,
            ('위는 30칸  ·  아래는 24칸에 예정','Beat planned for 30 above, 24 below')),
        16:(('0.1초 늦으면 얼마나 떨어질까?','How far apart after a 0.1 s delay?'),sound,
            ('위쪽 북소리 차례  ·  이미 약 17.5cm 간격','Upper beat due  ·  Gap already 17.5 cm') if k==30 else position),
        17:(('같은 타격에 반응을 더하면?','Add the cues to the same hit?'),same,
            ('목표에서 줄어든 점수는 둘 다 30점','Both hits reduce the target by 30')),
        18:(('어느 차이가 가장 잘 보일까?','Which cue stands out?'),clock,
            ('무게감은 직접 비교해 보세요','Compare how the two hits feel'))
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
    v,k=row['view'],row['clock']
    def tr(ko,en):
        return ko if lang=='ko' else en
    for j,y in enumerate(score.BASE):
        p=score.state(row,j)
        name=tr('반응 추가','Cues') if j else tr('기본','Basic')
        value=tr('접촉','Touch') if p['touching'] else tr('분리','Apart')
        if v in (2,16):
            name=(tr('제때','On time') if j else tr('지연','Delay')) if v==16 else tr('간격','Gap')
            value=f"{100*p['gap']:.1f} cm"
        if v==3:
            name=tr('빛 추가','Flash') if j else tr('빛 없음','No flash')
        elif v in (4,5):
            name=tr('정지 추가','Hold') if j else tr('정지 없음','No hold')
            value=tr('정지 중','Held') if p['held'] else value
        elif v in (6,7,9):
            name=(tr('카메라 이동','Shake') if j else tr('고정 시점','Fixed')) if v==9 else (
                tr('밀림','Slide') if j else tr('제자리','Still'))
            value=f"{100*(p['center'][0]-.23):.1f} cm"
        elif v==8:
            name=tr('카메라','Camera')
            value=tr('이동 중','Moving') if any(p['cameraOffset']) else tr('고정','Still')
        elif v in (10,11):
            name=tr('늦은 표시','Trail') if j else tr('즉시 표시','Instant')
            value=tr(f"{p['remaining']}점",f"{p['remaining']} pts")
        elif v==12:
            name=tr('종이 추가','Paper') if j else tr('종이 없음','No paper')
        elif v in (13,14,15):
            when=score.sound_cues(p['name']).get('drum')
            name=tr('북 신호','Beat cue')
            value=tr('없음','None') if when is None else tr(f'{when}칸',f'Tick {when}')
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
        raise ValueError('Need the square festival stage')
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
