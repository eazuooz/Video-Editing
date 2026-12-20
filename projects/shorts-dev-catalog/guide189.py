"""Episode 189. Repair paths and the inclusive command deadline at phone width."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score189 as score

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
    lab=('직접 만든 점검 로봇 실험','Our repair robot test')
    time=(f'실험 시계  {k}  ·  60이 1초',f'Tick {k}  ·  60 ticks per second')
    cap=('추가 실험  ·  회복은 최대 1칸','Extra test  ·  Recover up to one')
    base=('기본 실험  ·  닿아서 끄면 2칸 회복','Base test  ·  Contact and signal restore two')
    zone=('안전 구역 실험  ·  회복 없음','Safe zone test  ·  No healing')
    rows={
        1:(('체력이 얼마나 줄어들까?','How much health is lost?'),lab,
           ('초록은 체력  ·  주황은 방금 잃은 양','Green is health  ·  Orange is recent loss')),
        2:(('숨으면 회복된다면?','What if shelter restores health?'),time,
           ('지붕 아래 1초 있으면 두 칸 회복','One second under cover restores two')),
        3:(('스위치를 꺼야 한다면?','What if we must disable the switch?'),time,
           ('아래만 제자리에서 신호를 보내요','Only the lower robot sends a signal')),
        4:(('다가갈 필요가 있을까?','Do we have to move closer?'),
           ('스위치를 끄면 2칸 회복','Switch off to recover two'),
           ('멀리서 보내도 신호가 닿아요','The signal also works from a distance')),
        5:(('거리를 조건에 더하면?','Add a distance condition?'),base,
           ('스위치가 꺼져도 위는 안 차요','The top switch turns off without healing')),
        6:(('닿기만 하면 될까?','Is contact enough?'),base,
           ('위는 닿지만 신호를 보내지 않아요','The top robot touches but sends no signal')),
        7:(('틈이 얼마나 남았을까?','How much space is left?'),
           ('접점 확대  ·  닿아서 끄면 2칸','Close view  ·  Contact and signal heal two'),
           ('둘 다 꺼도 아래만 체력이 차요','Both switch off  ·  Only the lower one heals')),
        8:(('피격 뒤 짧은 기회','A brief chance after a hit'),lab,
           ('이 실험에서만 기한을 1초로 정했어요','One second is the limit in this test')),
        9:(('같은 신호  ·  회복량만 다르게','Same signal  ·  Different rewards'),
           ('기본 2칸  ·  아래만 추가 실험 1칸','Two normally  ·  Extra test below gives one'),
           ('기한 안에 신호를 보내요','Signals count through tick 60')),
        10:(('주황은 잃은 양  ·  두 칸','Orange shows the loss of two'),cap,
            ('오른쪽 막대는 기한까지 남은 시간','Right bar  ·  Time left to send a signal')),
        11:(('한 프레임 차이로?','One frame apart?'),cap,
            (f'현재 {k}  ·  60까지 인정  ·  61은 늦어요',
             f'Now {k}  ·  60 counts  ·  61 is too late')),
        12:(('멀리서도 제때 도착하면?','What if a remote signal is on time?'),cap,
            ('둘 다 60에 보내서 한 칸씩 회복','Both send at 60 and regain one')),
        13:(('빨리 나가야 유리할까?','Is it better to rush out?'),base,
            ('45에 불꽃  ·  지붕 아래는 안전해요','Sparks at 45  ·  Safe under the roof')),
        14:(('기다리는 게 나을 때','When waiting helps'),base,
            ('먼저 나간 위만 한 칸 더 잃었어요','Only the early robot lost another point')),
        15:(('갈수록 작아지는 안전 구역','A shrinking safe zone'),zone,
            ('민트색은 길에서 안전한 부분','Mint marks the safe stretch of track')),
        16:(('언제 피해를 입을까?','When does damage apply?'),zone,
            (f'현재 {k}  ·  81에 벗어나고 120에 검사',
             f'Now {k}  ·  Outside at 81  ·  Check at 120')),
        17:(('다 채우려면 얼마나 움직일까?','How far to restore full health?'),
            ('직접 정한 일곱 경로 중 최단 거리','Shortest of seven test paths'),
            ('위는 원격  ·  아래는 닿아서 작동','Remote above  ·  Contact required below')),
        18:(('같은 선택이 늘 유리할까?','Does one choice always win?'),base,
            ('사람의 선택을 측정한 실험은 아니에요','Player choices were never measured'))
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
    pairs={
        1:('충격 전|Before','충격 전|Before') if row['id']==3 else ('충격 후|After','충격 후|After'),
        2:('지붕 아래|Cover','밖으로|Out'),
        3:('기다림|Wait','신호|Signal'),
        4:('원격|Remote','가까이|Close'),
        5:('원격|Remote','접촉|Touch'),
        6:('접촉만|Touch','신호 추가|Signal'),
        8:('로봇 A|Unit A','로봇 B|Unit B'),
        9:('최대 2칸|Up to 2','최대 1칸|Up to 1'),
        10:('60에 신호|At 60','61에 신호|At 61'),
        11:('60에 신호|At 60','61에 신호|At 61'),
        12:('원격|Remote','가까이|Close'),
        13:('먼저|Early','기다림|Wait'),
        14:('먼저|Early','뒤늦게|Later'),
        15:('숨기|Stay','이동|Move'),
        16:('숨기|Stay','이동|Move'),
        17:('0 m|0 m','3 m|3 m'),
        18:('먼저|Early','뒤늦게|Later')
    }
    for j,y in enumerate(score.BASE):
        p=score.state(row,j)
        name=(f"{p['gap']*100:.0f} cm" if v==7 else pairs[v][j].split('|')[lang=='en'])
        if v==16:
            name=(('안쪽','Inside') if p['inside'] else ('바깥','Outside'))[lang=='en']
        yield name,147,y-28,41,(GOLD,BLUE)[j]
        yield f"{p['hp']} / 5",147,y+30,46,WHITE


def status(row,j,lang):
    r=score.state(row,j)
    if r['rule'] in ('shelter','counter'):
        return None
    if row['view']==1:
        pair=('체력 5칸','5 full segments') if r['before'] else ('2칸 잃음','Lost 2')
    elif row['view'] in (15,16):
        pair=('안전 구역 안','Inside zone') if r['inside'] else ('안전 구역 밖','Outside zone')
    elif r['gain']:
        pair=(f"{r['gain']}칸 회복",f"+{r['gain']} restored")
    elif r['off']:
        pair=('꺼짐  ·  회복 0','Off  ·  No gain')
    elif r['penalty']:
        pair=('1칸 더 잃음','Lost 1 more')
    else:
        pair=('스위치 켜짐','Switch on')
    return pair[lang=='en']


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
    for j,y in enumerate(score.BASE):
        text=status(row,j,lang)
        if text:
            dx,dy,face=_fit(text,41,364,49)
            result.append((text,824-dx,y-145-dy,face,WHITE))
    return result


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need the square repair rig')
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
