"""Readable external labels for the reading room."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score175 as score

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
    ('책을 읽는데 자리도 바꿀까?','Does reading need a different seat?'),
    ('동시에 하는 일 세 가지','Three things at once'),
    ('켜거나 끄거나','Each switch is on or off'),
    ('스위치를 늘려 보면?','What if we add more switches?'),
    ('가능한 조합을 어떻게 찾을까?','Which combinations work?'),
    ('첫째  ·  앉기','First  ·  Sit'),
    ('둘째  ·  마시기','Second  ·  Drink'),
    ('셋째  ·  TV 보기','Third  ·  Watch TV'),
    ('세 조건을 함께 맞춰 봐요','Try meeting all three conditions'),
    ('책 읽기에 필요한 것','What does reading require?'),
    ('지금 바로 읽을 수 있을까?','Can we read right away?'),
    ('무엇만 멈추면 될까?','What needs to stop?'),
    ('마시기는 멈췄는데','The last sip is over'),
    ('먼저 잔을 놓고 책을 잡아요','Put down the cup, then take the book'),
    ('여전히 앉아 있어요','Still sitting'),
    ('두 사람이 하나씩 고르면?','What if two residents each pick one?'),
    ('예약 없이 가면?','What if nobody reserves the stool?'),
    ('출발 전에 자리를 잡아요','Reserve before walking'),
)


def titles(row,lang='ko'):
    k={'ko':0,'en':1}[lang]
    i,v,t=row['id'],row['view'],row['clock']
    if v==1: tip=('심즈 4 발표 주제  ·  화면은 자체 실험','The Sims 4 talk  ·  Our own model')
    elif v==2: tip=(('앉기','Sit'),('앉기와 마시기','Sit and drink'),('앉기와 마시기와 TV','Sit, drink and watch TV'))[i-6]
    elif v==3:
        tip=(('앉기  ·  마시기  ·  TV 순서','Columns  ·  Sit, drink, TV'),
             ('맨 위  ·  모두 끔','Top row  ·  All off'),
             ('두 가지씩 세 번  ·  8가지','Two choices three times  ·  8 settings'))[i-9]
    elif v==4:
        n=row['value']
        tip=(f'스위치 {n}개  ·  {1<<n:,}가지',f'{n} switches  ·  {1<<n:,} settings')
    elif v==5: tip=('필요한 조건부터 맞춰 봐요','Start with what each action needs')
    elif v==6: tip=('의자에 앉은 자세','Seated on the stool')
    elif v==7: tip=('주민의 오른손은 잔  ·  왼손은 빔','Cup in the right hand  ·  Left hand free')
    elif v==8: tip=('점선을 따라 TV 화면으로','Follow the dots to the screen')
    elif v==9: tip=('앉은 자세  ·  오른손에 잔  ·  시선은 TV','Sitting  ·  Cup in hand  ·  Watching TV')
    elif v==10: tip=('금색  ·  양손과 시선이 필요해요','Gold  ·  Both hands and the gaze')
    elif v==11: tip=('빨간 두 칸  ·  오른손과 시선이 겹쳐요','Red  ·  Right hand and gaze both busy')
    elif v==12: tip=('마시기와 시청은 중단  ·  앉기는 유지','Stop sipping and watching  ·  Stay seated')
    elif v==13: tip=('오른손에는 아직 잔이 있어요','The right hand still holds the cup')
    elif v==14:
        tip=(('잔을 내리는 중','Lowering the cup') if t<90 else
             ('두 손이 비었어요','Both hands free') if t<120 else
             ('두 손으로 책을 잡았어요','Both hands on the book'))
    elif v==15: tip=('양손과 시선은 책으로  ·  앉기 유지','Hands and eyes on the book  ·  Still seated')
    elif v==16: tip=(('각자 앉기, 마시기, 몸풀기 중 하나','Each picks one  ·  Sit, drink or stretch')
                     if i<50 else ('3행과 3열  ·  빨간 칸은 둘 다 앉기','3 by 3  ·  Red means both want to sit'))
    elif v==17: tip=(('두 사람 모두 같은 의자로','Both approach the same stool') if t<120 else
                     ('오류  ·  한 자리에 두 명','Conflict  ·  Two on one stool'))
    else:
        tip=(('A는 1.2 m  ·  B는 2.4 m','A starts 1.2 m away  ·  B starts 2.4 m away') if i==54 else
             ('B는 물 마시기, 몸풀기, 대기 순서','B drinks, stretches and waits') if i==55 else
             ('A가 떠나면 B가 예약해요','B reserves when A leaves') if t<300 else
             ('B가 앉았어요  ·  한 번에 한 명','B sits  ·  One at a time'))
    return HEADINGS[v-1][k],tip[k]


def clockline(row,lang):
    v=row['view']
    if row['mode'] in (1,2):
        return ('자체 실험  ·  조건 검사 전','Our model  ·  Before testing conditions')[lang=='en']
    if v<=15:
        return ('자체 실험  ·  눈금 '+str(row['clock']),'Our model  ·  Tick '+str(row['clock']))[lang=='en']
    if v==16:
        return ('자체 실험  ·  행은 A, 열은 B','Our model  ·  Rows A, columns B')[lang=='en']
    return (f'자체 실험  ·  {row["clock"]/60:.2f}초',f'Our model  ·  {row["clock"]/60:.2f} s')[lang=='en']


def lamps(row,lang):
    en=lang=='en'
    if row['view']<=15:
        return ('Posture','Left','Right','Gaze') if en else ('자세','왼손','오른손','시선')
    s=score.expected(row)
    acts=('walk','sits','sips','flex','wait','out','done') if en else ('이동','착석','마심','운동','대기','퇴장','끝')
    who='AB'[s['owner']] if s['owner']>=0 else ('none' if en else '없음')
    hold=('Held '+who if s['owner']>=0 else 'No hold') if en else '예약 '+who
    return ('A '+acts[s['a']],('Seated ' if en else '착석 ')+str(s['count']),hold,'B '+acts[s['b']])


@lru_cache(None)
def labels(items):
    result=[]
    for j,text in enumerate(items):
        if set(map(ord,text))-_glyphs():
            raise ValueError(text)
        f=font(38)
        a,b,c,d=f.getbbox(text)
        if c-a>165 or d-b>57:
            raise ValueError((text,c-a))
        result.append((text,204+j*245-(a+c)//2,207-(b+d)//2,f,WHITE))
    return tuple(result)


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
    a,b=titles(row,lang)
    result=[]
    for text,y,maxsize,color in ((a,47,50,WHITE),(clockline(row,lang),111,42,GOLD),(b,1005,52,MINT)):
        x,dy,face=_fit(text,maxsize)
        result.append((text,x,y+dy,face,color))
    labels(lamps(row,lang))
    return result


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need native reading room square')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    draw=ImageDraw.Draw(out)
    for y in (0,1080-BAND):
        draw.rectangle((0,y,1079,y+BAND-1),fill=INK)
    for text,x,y,face,color in (*layout(row,lang),*labels(lamps(row,lang))):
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
