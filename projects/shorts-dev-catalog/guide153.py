"""Episode 153. Two views, then two alternatives, then the horizontal slice."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score153 as score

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
    def tr(ko,en):
        return ko if lang=='ko' else en
    i,v,k=row['id'],row['view'],row['clock']
    clock=tr(f'실험 시계  {k}칸  ·  1초에 60칸',f'Lab clock  {k} ticks  ·  60 per second')
    story=tr('원작 개발 일화  ·  설명용 로봇','Original game story  ·  Our robot model')
    if v==1:
        return story,tr('브렌던 그린의 설명','Brendan Greene’s account'),tr(
            '원래 목표는 수류탄 쳐내기','The idea was to bat away grenades')
    if v==2:
        return story,tr('부딪히는 범위를 남겨 두면?','What if the collision shape stays active?'),tr(
            '등에 메고 있어도 판정이 남아요','It still counts when worn on the back')
    if v==3:
        return tr('우리 실험은 표지판과 페인트공','Our sign and paintball test'),tr(
            '위는 뒤에서  ·  아래는 옆에서','Rear view above  ·  Side view below'),(
            tr('분홍 공은 왼쪽에서 출발','Pink ball starts on the left in side view') if i==11 else
            tr('같은 로봇을 두 방향에서 봐요','One robot from two directions'))
    if v==4:
        return tr('처음 부딪히는 곳에서 정지','Stop at first contact'),tr(
            '표지판은 그대로  ·  몸만 검사','Sign still attached  ·  Only the body counts'),tr(
            '두 화면은 같은 공을 보여 줘요','Both views show the same ball')
    if v==5:
        return tr('뒤에서 공이 사라지면 막은 걸까?','Out of sight  ·  Did it stop?'),clock,(
            tr('같은 순간  ·  아래쪽 공을 보세요','Same instant  ·  Check the lower view') if k>=23 else
            tr('위쪽 분홍 공을 보세요','Watch the pink ball up top'))
    if v==6:
        return tr('옆에서 본 같은 순간','The same instant from the side'),clock,(
            tr('몸에 닿아 멈춤','The ball stops at the body') if k==28 else
            tr('공은 판과 몸 사이에 있어요','The ball is between the sign and the body'))
    if v==7:
        return tr('이제 둘 다 옆에서 비교','Both tests from the side'),tr(
            '같은 로봇  ·  같은 판  ·  같은 위치','Same robot, sign and position'),(
            tr('아래만 판도 검사해요','Only the lower test checks the sign too') if i==23 else
            tr('아직은 둘 다 몸만 검사','Both still check just the body'))
    if v==8:
        return tr('공은 둘 다 초속 3m로 출발','Both balls start at 3 m/s'),clock,(
            tr('아래만 판에서 멈춰요','Only the bottom ball stops at the sign') if k==20 else
            tr('위는 몸만  ·  아래는 판과 몸','Top checks body  ·  Bottom checks both'))
    if v==9:
        return tr('맨 먼저 닿는 곳이 달라요','Different first contacts'),clock,(
            tr('위는 몸에  ·  아래는 판에','Top hits body  ·  Bottom hits sign') if k==28 else
            tr('아래는 이미 멈췄어요','The lower ball has already stopped'))
    if v==10:
        return tr('두 공의 정지 위치 비교','Compare the stopping points'),tr(
            '눈금 한 칸 10cm  ·  공 중심 기준','Each mark is 10 cm  ·  Ball centres'),tr(
            '거리 차이 40cm  ·  시간 차이 8칸','40 cm apart  ·  8 ticks apart')
    section=tr('위에서 본 단면  ·  오른쪽으로 진행','Slice from above  ·  Moving right')
    if v==11:
        return tr('보이는 끝까지 막을까?','Does it stop the ball at the trim?'),(
            section if i>=35 else tr('이제 두 실험 모두 판도 검사','Now both tests include the sign')),(
            tr('판의 끝을 확대했어요','Close view of the edge') if i>=35 else
            tr('공을 옆으로 조금 옮겨요','Shift the path a little to the side'))
    if v==12:
        return tr('겉모양과 충돌 범위','Visible shape and collision area'),section,tr(
            '점선에서 초록색 끝까지 3cm','3 cm from the dashes to the green edge')
    if v==13:
        return tr('공의 중심만 보면 둘 다 밖','Both centres pass outside'),section,(
            tr('흰 선  ·  공의 반지름 5cm','White line  ·  5 cm radius') if i==41 else
            tr('가운데 흰 점이 공의 중심','The white dot marks the centre'))
    if v==14:
        return tr('위쪽 중심은 경계에서 3cm 밖','Top centre  ·  3 cm beyond the edge'),section,(
            tr('둥근 부분이 먼저 닿아요','The curve touches the corner first') if k>=21 else
            tr('모서리와 공 사이를 보세요','Watch the gap at the corner'))
    if v==15:
        return tr('아래쪽 중심은 경계에서 6cm 밖','Bottom centre  ·  6 cm beyond the edge'),section,(
            tr('반지름이 5cm라서 1cm 차이','6 cm minus a 5 cm radius leaves 1 cm') if i==47 else
            tr('아래 공은 점선만 겹쳐요','The lower ball overlaps just the trim'))
    if v==16:
        return tr('같은 판  ·  다른 경로','Same sign  ·  Different paths'),section,(
            tr('아래만 몸에 닿아요','Only the lower ball hits the body') if k==28 else
            tr('아래 공은 모서리를 지나가요','The lower ball passes the corner'))
    if v==17:
        return tr('판이 먼저 닿아야 막을 수 있어요','The sign must be hit first'),section,tr(
            '위는 모서리  ·  아래는 몸','Top hits corner  ·  Bottom hits body')
    return tr('뜻밖에 생긴 방어법','An unexpected defence'),tr(
        '처음의 비교를 다시 옆에서','Side view  ·  Replay of the first comparison'),tr(
        '배틀그라운드 개발 일화  ·  설명용 모형','Original game story  ·  Our test model')


def titles(row,lang='ko'):
    a,_,b=words(row,lang)
    return a,b


def clockline(row,lang):
    return words(row,lang)[1]


def plaques(row):
    for y in score.BASE:
        yield 32,y-77,271,y+77


def local(row,lang):
    i=row['id']
    def tr(ko,en):
        return ko if lang=='ko' else en
    for j,y in enumerate(score.BASE):
        p=score.state(row,j)
        if p['camera']==score.SECTION:
            name=tr('중심 거리','Centre') if i<=47 else tr('먼저 닿음','First hit')
            value=('3 cm','6 cm')[j] if i<=47 else (
                tr('모서리','Corner') if p['target']==2 else
                tr('몸','Body') if p['target']==1 else tr('진행 중','Moving'))
        elif i<=20 or i in (33,34):
            name=tr('뒤에서','Rear') if not j else tr('옆에서','Side')
            value=(tr('표지판','Sign') if i<=5 else tr('판 검사','Sign on') if p['active'] else
                   tr('가림','Hidden') if not j and p['blocked'] else
                   tr('몸에 닿음','Body hit') if p['target'] else tr('장식','Decor'))
        else:
            name=tr('판 검사','Sign on') if p['active'] else tr('장식','Decor')
            if 30<=i<=32:
                value=tr(f"{p['first']}칸",f"{p['first']} ticks")
            else:
                value=(tr('몸에 닿음','Body hit') if p['target']==1 else
                       tr('판에 닿음','Sign hit') if p['target']==2 else
                       tr('진행 중','Moving') if row['clock'] else tr('준비','Ready'))
        yield name,151,y-28,41,MINT if p['active'] else BLUE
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
        raise ValueError('Need the square paint test')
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
