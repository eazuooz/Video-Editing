"""Episode 160. Camping line and rail in section at phone width."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score160 as score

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
    clock=(f'자체 실험  ·  {k/60:.2f}초',f'Our model  ·  {k/60:.2f} s')
    hit=('빨간 부분은 난간에 들어간 줄','Red shows overlap with the rail')
    rows={
        1:(('밧줄은 어떻게 난간에 걸릴까?','How does a rope catch on a rail?'),clock,hit),
        2:(('계산할 곳에 점 찍기','Mark the points we track'),
           ('두 줄 모두 처음 길이는 3m','Both ropes start at 3 m'),
           ('왼쪽 끝부터 세어 보세요','Count from the left end')),
        3:(('점과 점 사이가 한 칸','One span between each pair'),
           ('13개 점을 이으면 12칸','13 points make 12 spans'),
           ('왼쪽 노란 점만 고정해요','Only the yellow point is fixed') if i==11 else
           ('처음에는 한 칸이 25cm','Each span starts at 25 cm')),
        4:(('그냥 떨어뜨리면 얼마나 늘어날까?','How far will the rope stretch?'),clock,
           ('왼쪽 첫 칸을 보세요  ·  둘 다 난간 끔','Watch the first span  ·  Rail ignored')),
        5:(('간격을 25cm로 맞추기','Restore the 25 cm spacing'),
           ('한 칸 확대  ·  양쪽 다 움직여요','One enlarged span  ·  Both ends move'),
           ('위는 당기고 아래는 밀어내요','Pull in above  ·  Push apart below')),
        6:(('길이만 맞추면 될까?','Is spacing enough?'),clock,hit),
        7:(('난간 밖으로만 밀면?','What if we only push out?'),clock,
           ('아래쪽 줄의 전체 길이를 보세요','Watch the total length below')),
        8:(('한 칸에 두 가지 문제가 생겨요','Two problems in one span'),
           ('별도 예시  ·  25cm 한 칸 확대','Separate example  ·  One 25 cm span'),
           ('왼쪽만 묶었어요','Only the left end is fixed')),
        9:(('난간 밖으로 밀어내기','Push out of the rail'),
           ('처음에 8cm 들어간 상태','Initial overlap of 8 cm'),
           ('아래쪽 두 점 사이가 짧아져요','The lower span gets shorter')),
        10:(('다시 25cm로 맞추면?','Restore the 25 cm spacing?'),
            ('왼쪽을 고정하고 오른쪽만 이동','Hold the left end, move the right'),
            ('아래쪽 빨간 부분이 돌아와요','Red overlap returns below')),
        11:(('두 가지를 한 번 더 반복하면?','Repeat both steps?'),
            ('난간 밖으로 밀기  ·  간격 맞추기','Push out  ·  Restore spacing'),
            ('오른쪽 끝이 들어간 깊이 비교','Compare overlap at the right end')),
        12:(('줄 전체로 돌아오면?','Back to the full rope'),clock,
            ('간격과 접촉을 고치는 횟수만 바꿔요','Only the number of passes changes')),
        13:(('25cm에서 가장 벗어난 한 칸','Largest error from 25 cm'),clock,
            ('노란 선 사이의 한 칸을 비교해요','Compare the span between yellow bars') if k==60 else
            ('1초에서 멈춰 볼게요','Freeze at one second')),
        14:(('점만 밀어내면 충분할까?','Is it enough to move the points?'),clock,
            ('왼쪽부터 일곱 번째 칸을 보세요','Watch the seventh span from the left')),
        15:(('두 점이 다 밖에 있어도','Even with both points outside'),
            ('0.4초 장면  ·  일곱 번째 칸 확대','At 0.4 s  ·  Seventh span enlarged'),
            ('위쪽 줄 가운데에 빨간 부분이 보여요','Red overlap between the points above')),
        16:(('점과 점 사이도 살펴보면?','Check between the points too?'),
            ('초록 점  ·  난간에 가장 가까운 위치','Green dot  ·  Closest point to the rail'),
            ('아래는 0.001mm도 안 들어가요','Less than 0.001 mm of overlap below')),
        17:(('난간을 지나 늘어지는 끝부분','Watch the end hang past the rail'),clock,
            ('두 줄 모두 점 사이까지 검사해요','Both check the spans between points')),
        18:(('난간에 묶은 곳이 있을까?','Is the line tied to the rail?'),clock,
            ('노란 점만 고정  ·  초록 끝은 자유롭게','Yellow stays put  ·  Green moves freely'))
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
        value=f"{p['length']:.2f} m"
        name={'length':tr('간격만','Spacing'),'gravity':tr('중력만','Gravity'),
              'contact':tr('접촉만','Contact'),'alternate':tr('둘 다','Both'),
              'wide':tr('긴 칸','Long'),'narrow':tr('짧은 칸','Short')}.get(p['name'])
        if v==2:
            name=tr('점 개수','Points')
            value=str(row['lit'])
        elif v==3:
            name=tr('칸 개수','Spans')
            value=str(row['lit'])
        elif v==5:
            value=f"{p['length']*100:.1f} cm"
        elif 8<=v<=11:
            name=tr('간격','Spacing') if v<=9 else tr('침투 깊이','Overlap')
            value=(f"{p['length']*100:.1f} cm" if v<=9 else f"{p['penetration']*1000:.1f} mm")
        elif v in (12,13,17,18):
            name=(tr('16회','16 passes') if j else tr('1회','1 pass'))
            if v==13:
                value=f"{p['maxError']*1000:.2f} mm"
        elif v in (14,15,16):
            name=tr('칸도 검사','Spans too') if j else tr('점만 검사','Points')
            if v==14:
                value=tr('16회','16 passes')
            elif j:
                value='<0.001 mm'
            else:
                value=f"{p['penetration']*1000:.2f} mm"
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
        raise ValueError('Need the square camp rig')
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
