"""Readable external labels for the robot lawn."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score183 as score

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
    ('무엇이 벤 자리를 기억할까?','What remembers the cut?'),
    ('오른쪽은 위에서 본 지도','Right  ·  The lawn from above'),
    ('지나가는 칸을 하얗게','Paint the path white'),
    ('뿌리 아래를 보세요','Check the cell under the root'),
    ('풀 끝과 뿌리가 다른 칸일 때','When the tip and root disagree'),
    ('매번 지우면?','Clear the map every frame?'),
    ('흰 칸을 남겨 두면?','Keep the white cells?'),
    ('두 번째 길을 내요','Cut a second path'),
    ('길 사이에 남은 풀','The grass between the paths'),
    ('풀마다 따로 기록할까?','A record for each plant?'),
    ('그리면서 읽는 그림','A picture we update and sample'),
    ('이번엔 눈밭이에요','Try the same idea in snow'),
    ('발바닥 아래를 낮춰요','Lower the snow under the sole'),
    ('밝을수록 깊어져요','Brighter marks sink deeper'),
    ('발이 먼저 떠나도','When the foot moves on'),
    ('두 발을 모두 들어요','Lift both feet'),
    ('찍힌 모양은 어디에 남을까?','Where do the prints stay?'),
    ('왼쪽은 감시 화면  ·  오른쪽은 지도','Left  ·  Monitor     Right  ·  Trail'),
)


def titles(row,lang='ko'):
    k={'ko':0,'en':1}[lang]
    v=row['view']
    if v==1: tip=('노란색 로봇이 지나간 자리를 보세요','Watch the path behind the robot')
    elif v==2: tip=('가로 64칸  ·  세로 48칸','64 cells across  ·  48 deep')
    elif v==3: tip=('검정은 긴 풀  ·  흰색은 짧은 풀','Black means tall  ·  White means short')
    elif v==4: tip=('첫길의 노란 점  ·  36 cm에서 8 cm로','Yellow marker  ·  From 36 cm to 8 cm')
    elif v==5: tip=('노란 점은 뿌리  ·  파란 점은 원래 끝','Yellow root  ·  Blue mark under the old tip')
    elif v==6: tip=('지나간 뒤에는 다시 36 cm','Back to 36 cm after the robot leaves')
    elif v==7: tip=('로봇이 떠나도 첫길은 8 cm','First path stays at 8 cm')
    elif v==8: tip=('첫길을 두고 둘째 길을 더해요','Keep the first path and add another')
    elif v==9: tip=('두 길 사이는 36 cm','Between the paths  ·  Still 36 cm')
    elif v==10: tip=('192포기가 지도 한 장을 읽어요','192 plants read one map')
    elif v==11: tip=('실행 중에 그릴 수 있는 렌더 텍스처','Render texture  ·  Draw while running')
    elif v==12: tip=('새 지도에 첫 발자국을 찍어요','First print on a fresh map')
    elif v==13: tip=('왼쪽은 첫 자국을 확대한 모습','Left  ·  Detail of the first print')
    elif v==14: tip=('가장자리 3 cm  ·  앞 6 cm  ·  뒤 9 cm','Edge 3 cm  ·  Front 6 cm  ·  Heel 9 cm')
    elif v==15: tip=('다음 발자국은 같은 지도에','Add each print to the same map')
    elif v==16: tip=('두 발을 들어도 여섯 자국','Six prints after both feet lift')
    elif v==17: tip=('발 모형을 숨겨도 지도는 남아요','Hide the feet  ·  Keep the map')
    else: tip=('두 번째 시점과 누적한 흔적을 비교해요','Another view beside the stored trail')
    return HEADINGS[v-1][k],tip[k]


def clockline(row,lang):
    f=score.frame(row)
    count=f['prints'] if row['scene']==2 else f['short']
    if row['scene']==2:
        return (f'자체 실험  ·  발자국 {count}개',f'Our model  ·  Prints {count}')[lang=='en']
    return (f'자체 실험  ·  짧은 풀 {count} / 192',f'Our model  ·  Short plants {count} / 192')[lang=='en']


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

    result.extend(instruments(row,lang))
    return result


@lru_cache(None)
def _plate(text,cx,cy):
    if set(map(ord,text))-_glyphs():
        raise ValueError(text)
    face=font(38)
    a,b,c,d=face.getbbox(text)
    if c-a>253 or d-b>47:
        raise ValueError(('Plate overflow',text,c-a,d-b))
    return text,cx-(a+c)//2,cy-(b+d)//2,face,WHITE


def instruments(row,lang):
    en=lang=='en'
    if row['scene']==2:
        label=('첫 자국 확대','First print')[en]
        names=('Edge','Front','Heel') if en else ('테두리','앞','뒤꿈치')
    else:
        label=(('감시 화면','Monitor') if row['feed'] else ('뿌리 위치','Root cells'))[en]
        if row['bent']:
            names=('Root','Old tip','Gap') if en else ('뿌리','원래 끝','사이')
        else:
            names=('First','Gap','Next') if en else ('첫길','사이','둘째')
    items=[_plate(label,190,192)]
    for i,(name,value) in enumerate(zip(names,score.readings(row))):
        items.append(_plate(f'{name} {value} cm',527,224+i*69))
    return items


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need native lawn square')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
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
