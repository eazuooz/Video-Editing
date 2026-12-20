"""Bilingual catalogue annotations separate from the native colour masks."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score181 as score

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
    ('입체 마을에 그림 주민이 살면','Flat courier in a 3D town'),
    ('그림 한 장을 세우면','One upright drawing'),
    ('옆으로 돌아가면','Looking from the side'),
    ('그림을 붙인 쪽은 한 면','Ink on one side only'),
    ('발밑을 축으로 판을 회전','Pivot the card at the feet'),
    ('뒤에서도 얼굴이 보인다?','A face on the back?'),
    ('한 사람  ·  네 가지 그림','One courier, four views'),
    ('언제 그림을 바꿀까?','When does the drawing change?'),
    ('같은 판에 가까이 가면','Moving closer to the same card'),
    ('디딘 발이 움직이지 않으려면','Keeping a planted foot still'),
    ('그림을 맨 위에 덮으면','Drawing the courier on top'),
    ('어느 쪽이 더 가까울까?','Which surface is closer?'),
    ('기둥에 얼마나 가려질까?','How much does the pillar hide?'),
    ('기둥만 길 뒤로 옮기면','Move the pillar behind the path'),
    ('이번엔 카메라만 회전','Only the camera moves'),
    ('입체 공간과 평면 그림','Flat pictures in a 3D space'),
    ('그림과 마을을 조합하는 도구','Tools for combining 2D and 3D'),
    ('그림 방향과 가림은 따로','Facing and occlusion'),
)
NAMES=(('앞','왼쪽','뒤','오른쪽'),('Front','Left','Back','Right'))


def words(row,lang):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    def tr(ko,en):
        return ko if lang=='ko' else en
    f=score.expected(row)
    i,v=row['id'],row['view']
    title=HEADINGS[v-1][lang=='en']
    face=NAMES[lang=='en'][score.FACES.index(f['face'])]
    angle=f"{f['camera']['yaw']:g}°"
    sub=tr('카메라 회전  ','Camera orbit  ')+angle
    tip=tr('선택한 그림  ·  ','Drawing  ·  ')+face
    if v==1:
        sub=tr('직접 만든 마을과 배달원','Our own town and courier')
        tip=tr('2.5D 표현의 한 예','One example of 2.5D')
    elif v==2:
        sub=tr('한 칸은 가로세로 8 cm','Each cell is 8 cm square')
        tip=tr('가로 14칸  ×  세로 20칸','14 cells wide  ×  20 high')
    elif v in (3,5):
        sub=(tr('고정판','Fixed card') if v==3 else tr('빌보드','Billboard'))+'  ·  '+sub
        tip=tr('아랫변의 화면 폭  ','Base on screen  ')+f"{f['width']:.1f} px"
    elif v==4:
        tip=tr('옆면  ·  폭 0 px','Edge on  ·  Width 0 px') if f['edge'] else tr(
            '뒷면  ·  그림 없음','Back of card  ·  No drawing')
    elif v==6:
        tip=tr('빌보드  ·  같은 얼굴 한 장','Billboard  ·  One face throughout')
    elif v==8:
        sub=tr('진행 방향과 시점 차이  ','Relative angle  ')+angle
    elif v==9:
        sub=tr('수평 거리 ','Horizontal distance ')+f"{f['camera']['radius']:.2f} m"
        tip=tr('판 높이 160 cm  ·  화면 ','Height 160 cm  ·  On screen ')+str(round(f['height']))+' px'
    elif v==10:
        sub=tr('청록 점  ·  바닥에 디딘 자리','Mint dot  ·  Ground contact')
        tip=tr('5틱에 한 칸  ·  8 cm','One cell every 5 ticks  ·  8 cm')
    elif v in (11,12,13,14):
        sub=tr('그림을 맨 위에 표시','Draw over every surface') if v==11 else (
            tr('산호색  ·  가린 칸의 중심','Coral  ·  Hidden cell centres') if v==13 else
            tr('가까운 면부터 보이게','Nearest surface wins'))
        tip=tr('앞에 있는 기둥을 무시','Pillar in front ignored') if v==11 else (
            tr('보이는 중심  ','Visible centres  ')+f"{f['visible']} / {f['opaque']}" if v!=13 else
            tr('보임 ','Seen ')+str(f['visible'])+tr('  ·  가림 ','  ·  Hidden ')+str(len(f['blocked']))+
            tr('  ·  합계 ','  ·  Total ')+str(f['opaque']))
    elif v in (15,18):
        tip=face+tr(' 그림  ·  보이는 중심  ',' view  ·  Visible centres  ')+f"{f['visible']} / {f['opaque']}"
    elif v==16:
        sub=tr('마을은 직접 만든 예시','Original village example')
    elif v==17:
        sub=tr('화면은 자체 마을 실험','Our own village experiment')
        tip=tr('투 더 문  ·  RPG Maker','To the Moon  ·  RPG Maker') if i<53 else tr(
            'RPG MAKER U2U  ·  2.5D 소개','RPG MAKER U2U  ·  2.5D preview')
    return title,sub,tip


def boards(row,lang):
    if row['view'] not in (7,8,17):
        return []
    return [(name,315+146*j,905) for j,name in enumerate(NAMES[lang=='en'])]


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
        place(s,x,y,40,WHITE,132,42)
    return labels


def orientation(rgb,row):
    for point,color in (((48,177),(91,216,240)),((1032,906),(255,135,70))):
        if any(abs(a-b)>2 for a,b in zip(rgb.getpixel(point)[:3],color)):
            raise ValueError(('Wrong village orientation or colour',row['id'],point))


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need a square village')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    orientation(out,row)
    draw=ImageDraw.Draw(out)
    for y in (0,1080-BAND):
        draw.rectangle((0,y,1079,y+BAND-1),fill=INK)
    if boards(row,lang):
        draw.rectangle((244,881,823,929),fill=INK)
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
