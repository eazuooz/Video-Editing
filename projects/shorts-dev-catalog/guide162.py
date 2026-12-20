"""Bilingual labels for three lanes or paired diagram and hand projections."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score162 as score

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
    ('세 거리에서 요요를 부르면?','Recall from three distances'),
    ('같은 속도  ·  초속 4 m','Constant speed  ·  4 m/s'),
    ('처음에 속도를 내는 시간','Time to build up speed'),
    ('9 m  ·  남은 거리는?','9 m  ·  How far to go?'),
    ('제작자가 설명한 기준  ·  1.5초','Developer’s threshold  ·  1.5 s'),
    ('9 m  ·  기준을 넘을 때만','9 m  ·  Over the threshold'),
    ('5 m  ·  딱 1.5초라면?','5 m  ·  Exactly 1.5 s?'),
    ('모두 1.5초에 도착시키면?','Force a 1.5 s return for all?'),
    ('1 m  ·  가까운 쪽의 손해','1 m  ·  A longer wait up close'),
    ('세 거리  ·  긴 시간만 줄이기','Shorten only the long trip'),
    ('왔는데 왜 안 보일까?','Why can’t we see it coming?'),
    ('정면에서 겹치는 두 원','Two discs in a straight line'),
    ('옆으로 비켜 오는 길','A sideways bend'),
    ('길어져도 늦지 않는 이유','A longer route in the same time'),
    ('두 원이 떨어지는 순간','When are the discs apart?'),
    ('9 m 직선  ·  잡기 전 90장','9 m straight  ·  90 frames'),
    ('9 m 곡선  ·  잡기 전 90장','9 m curve  ·  90 frames'),
    ('시간과 경로를 따로 바꾸면','Timing and path do different jobs'),
)


def seconds(t):
    return f'{t/60:.2f}'.rstrip('0').rstrip('.')


def words(row,lang):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    def tr(ko,en):
        return ko if lang=='ko' else en
    i,v,t=row['id'],row['view'],row['clock']
    head=HEADINGS[v-1][lang=='en']
    sub=tr('자체 실험  ·  기호는 크게 표시','Our model  ·  Enlarged symbols')
    data=score.expected(row)['lanes']
    if v==1:
        tip=tr('왼쪽은 손  ·  주황색은 요요','Hand on the left  ·  Orange yo-yo')
    elif v==2:
        tip=tr('1 m는 0.25초  ·  9 m는 2.25초','1 m in 0.25 s  ·  9 m in 2.25 s') if t==135 else tr(
            '같이 출발  ·  가까울수록 먼저 도착','Same start time  ·  Nearer arrives first')
    elif v==3:
        tip=tr('아래는 0에서 초속 4 m까지','Below  ·  From rest to 4 m/s')
    elif v==4:
        tip=tr('1 m에 0.5초  +  8 m에 2초','0.5 s for 1 m  +  2 s for 8 m')
    elif v==5:
        sub=tr('아래 숫자는 요요의 기본 예상 시간','Below  ·  Predicted times for our yo-yos')
        tip=tr('1.5초보다 긴 건 9 m뿐','Only 9 m takes longer than 1.5 s') if i==17 else tr(
            '모두 같은 시간에 도착해야 할까?','Must every trip take the same time?')
    elif v==6:
        tip=tr('아래만 2.5초에서 1.5초로','Below  ·  From 2.5 s to 1.5 s')
    elif v==7:
        tip=tr('기준을 넘지 않아 그대로','At the threshold  ·  No change')
    elif v==8:
        tip=tr('짧은 거리도 1.5초 걸려요','Even the shortest trip takes 1.5 s')
    elif v==9:
        tip=tr('고정하면 1초 더 기다려요','A fixed time adds one second') if i==29 else tr(
            '같은 거리에서 시간 비교','Compare times over the same distance')
    elif v==10:
        tip=tr('9 m만 1초 단축','Only 9 m saves a second') if i==32 else tr(
            '1.5초는 고정 시간이 아닌 기준','1.5 s is a threshold')
    else:
        f=data[0]
        sub=tr('자체 요요  ·  9 m를 1.5초에','Our yo-yo  ·  9 m in 1.5 s')
        if v==11:
            tip=tr('파란 원 뒤에 요요가 있어요','The blue disc hides the yo-yo') if t>=60 else tr(
                '아래쪽에서 요요를 찾아보세요','Can you spot it below?')
        elif v==12:
            tip=tr('반지름  ·  손 12 cm    요요 8 cm','Radius  ·  Hand 12 cm    Yo-yo 8 cm')
        elif v==13:
            tip=tr('같은 출발점과 도착점','Same start and finish')
        elif v==14:
            tip=tr('하늘색 점과 같은 만큼 전진','Same forward progress as the blue dot')
        elif v==15:
            tip=tr('중심 사이가 20 cm를 넘어야 분리','Centres over 20 cm apart')
        elif v in (16,17):
            n,m=f['separateCount'],f['examined']
            tip=tr(f'완전히 분리  ·  {m}장 중 {n}장',f'Fully apart  ·  {n} of {m} frames')
        else:
            tip=tr('더 빨리  ·  더 잘 보이게','A shorter wait  ·  A clearer return')
    return head,sub,tip


def rows(row,lang):
    def tr(ko,en):
        return ko if lang=='ko' else en
    v,t=row['view'],row['clock']
    data=score.expected(row)['lanes']
    if len(data)==1:
        upper=tr('옆에서  ·  기호 확대','Side  ·  Enlarged symbols') if row['modes'][0]==3 else tr(
            '위에서  ·  기호 확대','Above  ·  Enlarged symbols')
        lower=tr('손 뒤에서  ·  크기 비율 유지','Behind the hand  ·  True size ratio')
        if v>=15:
            mark=tr('분리','Clear gap') if data[0]['separated'] else tr('겹침','Overlap')
            if data[0]['caught']:
                mark=tr('도착','Caught')
            lower=tr('손 뒤에서','Behind the hand')+'   ·   '+mark
        return [(upper+'   ·   '+seconds(t)+' s',220,WHITE),(lower,573,MINT)]
    items=[]
    for j,f in enumerate(data):
        mode=row['modes'][j]
        distance=row['metres'][j]
        label=(('일정한 속도','고정 시간','기본 가속','기준 적용') if lang=='ko' else
               ('Constant','Fixed time','Basic','Threshold'))[mode]
        if v==1:
            s=f'{distance} m'
        elif v==5:
            s=tr(f'{distance} m    예상 {seconds(f["catchTick"])}초',
                 f'{distance} m    Predicted {seconds(f["catchTick"])} s')
        else:
            time=seconds(min(t,f['catchTick']))
            state=tr('도착','Caught') if f['caught'] else tr('경과','Elapsed')
            start=label if len(data)==2 else f'{distance} m'
            s=f'{start}   ·   {state} {time} s'
            if v in (3,4):
                s+='   ·   '+(f'{abs(f["vz"]):.1f} m/s' if v==3 else tr(
                    f'남은 거리 {f["z"]:.1f} m',f'{f["z"]:.1f} m left'))
        color=GOLD if row['focus']==j else MINT if f['caught'] else WHITE
        items.append((s,score.Y[len(data)][j]-106,color))
    return items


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
    for s,y,color in rows(row,lang):
        place(s,540,y,43,color,909,57)
    return labels


def orientation(rgb,row):
    for point,color in (((48,177),(91,216,240)),((1032,906),(255,135,70))):
        if any(abs(a-b)>2 for a,b in zip(rgb.getpixel(point)[:3],color)):
            raise ValueError(('Wrong yo-yo workbench orientation or colour',row['id'],point))


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need a square yo-yo workbench')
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
