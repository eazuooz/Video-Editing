"""Readable external labels for the actual Unity firefly card."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score149 as score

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


# First line names the question, second is the specific action or readout.
HEADINGS=(
    ('모리모토의 회고','Morimoto recalls'),
    ('남았던 공간  ·  300바이트','Free space  ·  300 bytes'),
    ('우리 그림  ·  반딧불','Our firefly badge'),
    ('한 칸에 1바이트씩','A byte per square'),
    ('배경도 한 가지 색','Count the background'),
    ('스위치로 색 고르기','Switches select a color'),
    ('한 자리가 한 비트','One bit per switch'),
    ('네 칸을 한 바이트에','Four squares per byte'),
    ('번호에 색 입히기','A color for each number'),
    ('이름  ·  반딧불','Name  ·  반딧불'),
    ('한 장에 필요한 공간','Space for one card'),
    ('지우고 다시 읽기','Clear and reload'),
    ('한 바이트를 빼면?','Remove one byte?'),
    ('저장하면 바로 등장할까?','Does storage mean a sighting?'),
    ('왼쪽 저장  ·  오른쪽 등장','Left saves  ·  Right shows'),
    ('잡지의 뮤 선물 행사','The Mew giveaway'),
    ('똑같은 두 장은?','Can we fit two copies?'),
    ('저장과 만남은 따로','Saving and meeting'),
)
TIPS=(
    ('첫 포켓몬의 개발 일화','The first Pokémon games'),
    ('점검 도구를 빼기 전','Before tool removal'),
    ('비어 가는 눈금은 예시','Illustrative free space'),
    ('아래 눈금 전체가 300바이트','The full scale is 300 bytes'),
    ('뮤의 실제 크기는 미상','Exact size unspecified'),
    ('여기부터 직접 만든 표식','Our example begins here'),
    ('한 줄에 32칸','32 across'),
    ('세로로 32줄','32 rows'),
    ('32 × 32  =  1,024','32 × 32  =  1,024'),
    ('들어간 칸만 표시','Only stored squares appear'),
    ('300칸에서 멈춤','Room for 300 squares'),
    ('나머지 724칸은 못 담아요','724 squares left out'),
    ('남색도 한 칸씩 저장','Navy counts too'),
    ('파랑  ·  민트  ·  노랑','Blue  ·  Mint  ·  Yellow'),
    ('모두 네 가지','Four colors in all'),
    ('꺼짐 0  ·  켜짐 1','Off 0  ·  On 1'),
    ('왼쪽과 오른쪽 두 자리','A pair of switches'),
    ('00  ·  01  ·  10  ·  11','00  ·  01  ·  10  ·  11'),
    ('0 또는 1','Either 0 or 1'),
    ('한 칸의 색  =  두 비트','Two bits pick one color'),
    ('눈금이 가리키는 네 칸','Four squares at the marks'),
    ('그림 순서대로 네 쌍','Four pairs in picture order'),
    ('여덟 자리  =  한 바이트','8 bits  =  1 byte'),
    ('1,024 ÷ 4  =  256','1,024 ÷ 4  =  256'),
    ('그림 번호 256바이트','256 bytes of color numbers'),
    ('빨강  ·  초록  ·  파랑','Red  ·  Green  ·  Blue'),
    ('4가지 색 × 3바이트','4 colors × 3 bytes'),
    ('이름을 함께 보관해요','Save the name too'),
    ('UTF-8  ·  한 글자에 3바이트','UTF-8  ·  3 bytes each here'),
    ('길이를 담는 두 바이트','2 bytes for length'),
    ('그림 256  +  색 12','Picture 256  +  Colors 12'),
    ('길이 2  +  이름 9','Length 2  +  Name 9'),
    ('300에서 279를 빼면','300 minus 279'),
    ('그림을 지우기 전','Before clearing'),
    ('색 번호 네 개씩 풀기','Read four colors at a time'),
    ('이름도 반딧불 그대로','Name matches  ·  반딧불'),
    ('마지막 한 바이트','The last byte'),
    ('이름에 9바이트가 필요해요','Name requires 9 bytes'),
    ('길이를 먼저 확인해요','Check the length first'),
    ('변경 뒤에는 재검사','Test again after a change'),
    ('회고  ·  뮤는 이미 저장됨','Mew was already stored'),
    ('처음엔 만날 방법이 없었대요','No intended encounter at first'),
    ('반딧불 한 장은 저장됨','One firefly card saved'),
    ('오른쪽 스위치를 보세요','Watch the right switch'),
    ('그림은 그대로예요','Same card, same size'),
    ('당첨자와 응모 건수','Winners and entries'),
    ('받을 사람 20명','20 winners'),
    ('응모 약 78,000건','Around 78,000 entries'),
    ('한 장에 279바이트','279 bytes per card'),
    ('279 × 2  =  558','279 × 2  =  558'),
    ('둘째 장은 거절','Second card rejected'),
    ('한 장은 온전히 복원','One complete card'),
    ('같은 카드  ·  등장 끄기','Same card  ·  Switch off'),
    ('같은 카드  ·  다시 켜기','Same card  ·  Switch on'),
)


def titles(row,lang='ko'):
    if lang not in ('ko','en'):
        raise ValueError(lang)
    j=lang=='en'
    return HEADINGS[row['view']-1][j],TIPS[row['id']-3-2*(row['id']>52)][j]


def readout(row,lang):
    i=row['id']
    s=score.expected(row)
    n,u=s['visible'],s['used']
    if i<=5:
        a=('설명용 눈금  ·  점검 공간','Example  ·  Space for tools')
    elif i<=7:
        a=(f'빈자리  {300-u}바이트',f'Free  {300-u} bytes')
    elif i<=14 or i==37:
        a=(f'표시  {n:,} / 1,024칸',f'Shown  {n:,} / 1,024')
    elif i<18:
        a=(f"색 {s['swatches']}가지",f"Colors  {s['swatches']}")
    elif i<23:
        a=('한 자리  ·  두 가지','1 bit  ·  2 choices') if i==18 else ('두 자리  ·  네 가지','2 bits  ·  4 choices')
    elif i<26:
        a=('파랑  민트  노랑  노랑','Blue  Mint  Yellow  Yellow') if s['sample'] else ('네 가지 색의 번호','The four color codes')
    elif i==35:
        a=('21바이트 남음','21 bytes left')
    elif i==38:
        a=('1,024칸 모두 일치','All 1,024 squares match')
    elif not s['valid']:
        a=('읽기 중단  ·  8 / 9바이트','Stopped  ·  8 of 9 bytes')
    elif i==42:
        a=('9바이트로 복구','Restored to 9 bytes')
    elif 43<=i<=44:
        a=('반딧불 실험  ·  등장 끔','Firefly demo  ·  Hidden')
    elif 45<=i<=47 or i>=57:
        a=('279바이트  ·  등장 켬','279 bytes  ·  Visible') if s['lit'] else ('279바이트  ·  등장 끔','279 bytes  ·  Hidden')
    elif 48<=i<=50:
        a=('모리모토 회고  ·  그림은 예시','Interview  ·  Model illustration')
    elif s['need']>300:
        a=('558바이트 필요  ·  한도 300','Need 558 bytes  ·  Limit 300')
    else:
        a=(f'사용  {u} / 300바이트',f'Used  {u} / 300 bytes')
    return a[lang=='en']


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
    for text,y,maxsize,color in ((a,47,50,WHITE),(readout(row,lang),111,42,GOLD),(b,1005,52,MINT)):
        x,dy,face=_fit(text,maxsize)
        result.append((text,x,y+dy,face,color))
    return result


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need native card square')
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
