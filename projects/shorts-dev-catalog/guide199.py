"""Bilingual catalogue annotations separate from the native colour masks."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score199 as score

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
    ('같은 순간을 다른 각도에서','One moment, two angles'),
    ('멈춘 화면과 다시 달리는 차','A still frame and a fresh run'),
    ('출발할 때 무엇을 적어 둘까?','What goes into our record?'),
    ('언제 키를 누를까?','When do we press left?'),
    ('같은 틱에 들어온 두 키','Two keys in the same tick'),
    ('출발부터 한 틱씩 비교','Check every state from the start'),
    ('6 m 지점에서 길이 갈린다','A switch at six metres'),
    ('출발점만 살짝 옮기면?','Move just the start'),
    ('같은 키로 다른 길을 가는 이유','Same inputs, different rails'),
    ('누르는 순서만 바꾸면?','Reverse two presses'),
    ('차 중심이 벌어지는 거리','How far apart are the centres?'),
    ('두 차 모두 30틱에 왼쪽 키','Both press left at tick 30'),
    ('초당 계산 횟수를 바꾸면?','Change the simulation rate'),
    ('같은 수를 다르게 묶으면?','Same numbers, new grouping'),
    ('32비트 부동소수점 계산','32-bit floating point'),
    ('정수 밀리미터로 계산하면?','Whole millimetres'),
    ('정수만으로 충분할까?','Are integers enough?'),
    ('같은 경주를 다른 자리에서','One race from two seats'),
)


def words(row,lang):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    def tr(ko,en):
        return ko if lang=='ko' else en
    i,v,t,k=(row[n] for n in ('id','view','clock','tick'))
    cars=score.expected(row)
    f=[c['model'] for c in cars]
    title=HEADINGS[v-1][lang=='en']
    now=f'{t}'+tr('틱',' ticks')
    sub=tr('장난감 차  ·  ','Toy car  ·  ')+now
    def side(a):
        return dict(left=tr('왼쪽','Left'),right=tr('오른쪽','Right'),**{'':tr('진입 전','Approach')})[a['lane']]
    if v==1:
        tip=tr('관중석','Grandstand') if cars[0]['view']=='stand' else tr('위에서 재생','Replay from above')
    elif v==2:
        sub=tr('왼쪽은 정지  ·  오른쪽은 재생','Still on left  ·  Replay on right')
        tip=tr('바닥의 체크무늬를 보세요','Watch the checkered line')
    elif v in (3,4,5):
        sub=tr('갈림길 트랙  ·  계산은 초당 60번','Split track  ·  60 updates per second')
        if v==3:
            tip=tr('앞으로 초당 3 m','Forward at 3 m/s') if i<11 else tr('키를 누르거나 뗀 순간 6개','Six key changes')
        else:
            name={-1:tr('왼쪽','Left'),0:tr('키 뗌','No key held'),1:tr('오른쪽','Right')}[f[0]['steer']]
            tip=now+(f'  ·  {t/60:.2f} s' if v==4 else '')+'  ·  '+name
    elif v==6:
        sub=tr('처음과 재생  ·  위치와 속도','Live run and replay  ·  Position and speed')
        tip=tr('모형의 일치한 상태  ','Matching states  ')+f'{t+1} / 211'
    elif v==7 or i==24:
        sub=tr('점은 차 중심  ·  경계선은 0 mm','Dot at centre  ·  Boundary at 0 mm')
        tip=tr('왼쪽이면 왼쪽 길','Left of zero goes left') if t<120 else tr('경계에 닿음  ·  오른쪽','Exactly zero  ·  Right')
    elif v==8:
        sub=tr('확대 눈금  ·  한 칸은 1 mm','Enlarged scales  ·  1 mm per mark')
        tip=tr('출발점 차이  ','Starting gap  ')+f"{abs(f[0]['x']-f[1]['x'])} mm"
    elif v==9:
        sub=tr('출발점만 1 mm 차이  ·  ','Start 1 mm apart  ·  ')+now
        tip=tr('센서까지  ','Until the switch  ')+f"{(6000-f[0]['z'])/1000:g} m" if t<120 else (
            side(f[0])+'   /   '+side(f[1])+f"  ·  {abs(f[0]['x']-f[1]['x'])} mm")
    elif v==10:
        sub=tr('75틱  ·  나중에 누른 키 우선','Tick 75  ·  Last press wins')
        tip=now if t<75 else tr('화살표  ·  선택한 방향','Arrows show steering')
    elif v==11:
        sub=tr('같은 출발점  ·  ','Same start  ·  ')+now
        tip=tr('가로 간격  ','Lateral gap  ')+f"{abs(f[0]['x']-f[1]['x'])} mm"
    elif v in (12,13):
        sub=tr('막대 끝이 30틱  ·  누름','Press at the end of the bar  ·  Tick 30')
        tip=tr('경과 시간  ','Elapsed  ')+f'{t/60:.2f} s' if t<120 else tr('같은 2초  ·  갈라진 길','Two seconds  ·  Different rails')
    elif v in (14,15,16):
        rounded=v==15 and (i>45 or k>=30)
        sub=(tr('숫자마다, 더할 때마다 반올림','Round each number and each sum') if rounded else
             tr('별도 예시  ·  수학의 정확한 값','A separate example  ·  Exact sums') if v!=16 else
             tr('이 모형의 한 걸음은 정수 mm','Our steps fit whole millimetres'))
        tip=(tr('0은 오른쪽  ·  음수는 왼쪽','Zero goes right  ·  Negative goes left') if rounded else
             tr('0을 센서에 넣으면 오른쪽','Zero would take the right rail'))
    elif v==17:
        if i==51:
            sub=tr('두 차 모두 정수  ·  키 순서만 다름','Both use integers  ·  Order differs')
            tip=tr('같은 시각  ·  ','Same time  ·  ')+now
        else:
            title=tr('다른 방법  ·  상태도 저장','Another option  ·  Save states')
            sub=tr('각 틱의 가로 위치 예시','Side position at selected ticks') if i==52 else tr(
                '각 틱의 옆 속도 예시','Side speed at selected ticks')
            tip=tr('별도 예시  ·  위치도 저장','Example  ·  Save positions too') if i==52 else tr(
                '별도 예시  ·  속도도 저장','Example  ·  Save speeds too')
    else:
        sub=tr('시작과 키와 규칙이 같은 두 주행','Same start, inputs and rules')
        tip=now+tr('  ·  같은 차 중심','  ·  Same car position')
    return title,sub,tip


def boards(row,lang):
    def tr(ko,en):
        return ko if lang=='ko' else en
    i,v,t,k=(row[n] for n in ('id','view','clock','tick'))
    cars=score.expected(row)
    f=[c['model'] for c in cars]
    if v in (14,15,16):
        result=[]
        for j,y in enumerate((347,667)):
            sign=v==15 and (i>45 or k>=30) and j==1
            if v==16:
                expr=('(100 + 200) - 300','100 + (200 - 300)')[j]
                out='0 mm'
            else:
                expr=('(0.1 + 0.2) - 0.3','0.1 + (0.2 - 0.3)')[j]
                out=tr('약 ','About ')+'-0.00000000745 m' if sign else '0 m'
            result.extend([(expr,540,y-63),(out,442,y+59)])
        return result
    if v in (3,4,5):
        if i==9 or (i==10 and k<30):
            return [(s,274,338+116*j) for j,s in enumerate((
                tr('출발 (0, 0) mm','Start (0, 0) mm'),tr('옆 속도 0','Side speed 0'),
                tr('전진 3 m/s','Forward 3 m/s'),tr('한 틱 1/60초','Step 1/60 s')))]
        rows=[(tr('틱과 입력','Tick and key'),274,260)]
        for j,(stamp,key,down) in enumerate(score.model.EDGES):
            side=tr('왼' if key=='L' else '오른',key)
            action=tr(' 누름',' down') if down else tr(' 뗌',' up')
            rows.append((f'{stamp}  {side}{action}',295,327+79*j))
        return rows
    if len(cars)==1:
        return []
    if len(cars)==4:
        rows=[]
        for j,car in enumerate(cars):
            x=171+j*246
            rows.append((str(car['t'])+tr('틱',' ticks'),x,235))
            val=f[j]['x'] if i==52 else f[j]['vx']
            unit='mm' if i==52 else 'mm/s'
            rows.append((f'{val} {unit}',x,798))
        return rows
    if v in (2,18):
        values=(tr('관중석','Stand')+'  120',tr('위','Top')+f'  {t}') if v==2 else (
            tr('관중석','Stand'),tr('위에서 재생','Replay above'))
    elif v==6:
        values=(tr('처음','Live')+f"  {f[0]['x']} mm",tr('재생','Replay')+f"  {f[1]['x']} mm")
    elif v in (8,9,11):
        values=[f"{a['x']} mm" for a in f]
    elif v==10 or i==51:
        values=[tr('왼 → 오른','L → R') if c['kind']!='reverse' else tr('오른 → 왼','R → L') for c in cars]
    else:
        values=[f"{a['hz']} Hz  ·  {a['step']}"+tr('틱',' ticks') for a in f]
    return [(values[j],280+520*j,201) for j in range(2)]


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
    for s,x,y in boards(row,lang):
        v=row['view']
        limit=598 if 14<=v<=16 else 318 if 3<=v<=5 else 222 if y in (235,798) else 422
        place(s,x,y,46,WHITE if y<500 else GOLD,limit,61)
    return labels


def orientation(rgb,row):
    for point,color in (((48,177),(91,216,240)),((1032,906),(255,135,70))):
        if any(abs(a-b)>2 for a,b in zip(rgb.getpixel(point)[:3],color)):
            raise ValueError(('Wrong race orientation or colour',row['id'],point))


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need a square race')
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
