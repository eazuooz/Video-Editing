"""Episode 176. Two views of one tower at phone width."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score176 as score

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
    pixel=('실험 화면  ·  가로 720픽셀','Test view  ·  720 pixels wide')
    tower=('같은 탑 하나  ·  카메라 두 대','One tower  ·  Two cameras')
    original=('위는 원본  ·  아래만 효과 적용','Original above  ·  Effect below')
    rows={
        1:(('광장까지 깨진 걸까?','Did the square shatter too?'),
           ('직접 만든 시계탑 실험','Our clock tower test'),original),
        2:(('왼쪽에서도 확인하기','A second look from the left'),tower,
           ('시계 아래에 초록색 문이 있어요','Find the green door under the clock')),
        3:(('색만 빼면 어떻게 될까?','Take away just the color'),original,
           ('문과 시계는 같은 자리에 있어요','The door and clock stay put')),
        4:(('어디서 나눌까?','Where should we divide it?'),
           ('아래의 점선은 안내선이에요','The dotted line below is a guide'),
           ('시계의 한가운데를 지나가요','It runs through the center of the clock')),
        5:(('사선 아래만 밀기','Move only the part below the cut'),pixel,
           ('6시 눈금이 왼쪽 아래로 움직여요','Six o’clock slides down and left')),
        6:(('반대쪽도 밀어 볼까?','Move the other half too?'),pixel,
           ('12시 눈금은 오른쪽 위로 움직여요','Twelve o’clock slides up and right')),
        7:(('흰 눈금 둘의 가로 간격','Horizontal gap between white marks'),pixel,
           ('12시와 6시가 좌우로 48픽셀 차이','Twelve and six are 48 pixels apart')),
        8:(('경계를 칠하면?','Shade the seam'),original,
           ('위치는 그대로  ·  틈만 어둡게','Same shift  ·  Darker seam')),
        9:(('선을 두 개 더하면?','Add two more cuts'),pixel,
           ('선마다 다른 방향으로 밀어요','A different shift along each cut')),
        10:(('같은 순간의 옆모습','A side view at the same instant'),tower,
            ('윗그림에서 지붕과 문을 확인하세요','Check the roof and door above')),
        11:(('정면에서 효과를 끄면?','Switch the effect off'),original,
            ('끝에서 모든 픽셀이 일치해요','Every pixel matches at the end')),
        12:(('후처리란?','What is post-processing?'),original,
            ('다 그린 화면을 다시 손보는 거예요','Edit a picture after it is drawn')),
        13:(('볼록한 유리처럼 보이려면?','How can a picture bulge?'),pixel,
            ('원래보다 안쪽에서 색을 가져와요','Read color closer to the center')),
        14:(('기둥은 휘는데 가장자리는?','The pillar bends. What about the edges?'),pixel,
            ('시계에서 144픽셀 밖은 그대로예요','No shift beyond a radius of 144 pixels')),
        15:(('주변 색을 섞어 읽으면?','Blend neighboring colors'),original,
            ('시계 주변은 또렷하게 남겨요','Keep the clock face sharp')),
        16:(('같은 벽인데 왜 흐릴까?','Why blur part of one wall?'),
            ('벽까지의 깊이는 둘 다 10m','Both wall points are 10 m deep'),
            ('시계에서 멀수록 넓게 섞어요','Blend farther apart away from the clock')),
        17:(('어디서부터 잰 거리일까?','Distance from where?'),
            ('피사계 심도  ·  카메라 기준','Depth of field  ·  Distance from camera'),
            ('우리 실험  ·  화면 속 시계 기준','Our blur  ·  Distance from the clock')),
        18:(('효과를 모두 꺼 볼까요?','Turn off all the effects?'),original,
            ('실제 게임 판정은 알 수 없어요','Game hit detection remains unknown'))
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
    labels=('원본|Original','분할|Split','원본|Original','흑백|Mono','안내선|Guide',
            '아래만|Lower','양쪽|Both','48 px|48 px','경계|Seam','세 선|3 cuts',
            '분할|Split','복원|Reset','흑백|Mono','굴절|Bend','굴절|Bend',
            '흐림|Blur','흐림|Blur','겹치기|Stack','복원|Reset')
    for j,y in enumerate(score.BASE):
        side=row['trials'][j]=='side'
        name='왼쪽|Side' if side else '정면|Front'
        value=labels[v if j else 0]
        if v==7 and not j:
            value='0 px|0 px'
        if v==13 and row['clock']==24:
            name='원본|Source' if not j else '결과|Result'
            value='419.04|419.04' if not j else '432|432'
        yield name.split('|')[lang=='en'],151,y-28,41,(GOLD,BLUE)[j]
        yield value.split('|')[lang=='en'],151,y+30,43,WHITE


def annotate(draw,row):
    # The original image is left untouched. These are explicit guide marks.
    cx,cy=score.LEFT+360,score.BASE[1]-36
    if row['view']==4:
        for t in range(-342,224,21):
            start=(cx+.8*t,cy-.6*t)
            end=(cx+.8*(t+13),cy-.6*(t+13))
            draw.line((start,end),fill=INK,width=9)
            draw.line((start,end),fill=GOLD,width=5)
    if row['view']==7:
        for base,gap,r in ((score.BASE[0],0,38),(score.BASE[1],24,56)):
            for sign in (-1,1):
                x=cx+gap*sign
                y=base-36-r*sign
                start,end=(x,y-12*sign),(x,y-43*sign)
                draw.line((start,end),fill=INK,width=9)
                draw.line((start,end),fill=GOLD,width=5)
    if row['view']==13 and row['clock']==24:
        for base,x in zip(score.BASE,(419.04,432)):
            x+=score.LEFT
            y=base-36
            draw.ellipse((x-11,y-11,x+11,y+11),outline=INK,width=7)
            draw.ellipse((x-10,y-10,x+10,y+10),outline=MINT,width=4)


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
        raise ValueError('Need the square clock tower')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    draw=ImageDraw.Draw(out)
    for y in (0,1080-BAND):
        draw.rectangle((0,y,1079,y+BAND-1),fill=INK)
    for box in plaques(row):
        draw.rounded_rectangle(box,radius=14,fill=INK,outline='#345671',width=3)
    for text,x,y,face,color in layout(row,lang):
        draw.text((x,y),text,font=face,fill=color)
    annotate(draw,row)
    return out


def contact_sheet(images,cols=4):
    items=list(images)
    if type(cols)!=int or cols<=0 or not items or any(im.size!=(1080,1080) for im in items):
        raise ValueError('Expected 1080 review panels')
    out=Image.new('RGB',(375*cols,375*((len(items)+cols-1)//cols)),INK)
    for j,pic in enumerate(items):
        out.paste(pic.resize((375,375),Image.Resampling.LANCZOS),(375*(j%cols),375*(j//cols)))
    return out
