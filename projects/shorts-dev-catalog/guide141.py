"""Readable external labels for the four-lens experiment and two-plane decoder."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score141 as score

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


def titles(row,lang='ko'):
    if lang not in ('ko','en'):
        raise ValueError('Need ko or en')
    def tr(a,b):
        return a if lang=='ko' else b
    v,k=row['view'],row['clock']
    slots=len(row['bank'])//16
    if v==1:
        return tr('신호판 실험    ·    위쪽 두 등','Signal panel    ·    Top pair'),tr(
            '왼쪽 위 반짝임을 보세요','Watch the upper-left glint')
    if v in (2,18):
        return tr('초록을 빨강에 포개기','Slide green over red'),(
            tr('색 번호 256칸이 모두 일치','All 256 indices match') if k==60
            else tr('움직이는 비교판  ·  금색 테두리','Gold outline  ·  Moving copy'))
    if v in (3,4):
        return tr('모양 고정   ·   색만 바꾸기','Same pattern  ·  Change colours'),(
            tr('처음에는 모두 빨강','All red at first') if k<60 else
            tr('빨강은 정지    /    초록은 통과','Red for stop    /    Green for go') if k<120 else
            tr('아래 왼쪽에 파랑 추가','Blue on the lower left') if k<180 else
            tr('한 모양   ·   네 가지 색표','One shape   ·   Four palettes'))
    if v==5:
        return tr('색 이름 대신 번호 저장','Store an index for each pixel'),tr(
            '같은 2번   ·   네 가지 색','Index 2    ·    Four colours')
    if v in score.DETAIL:
        return tr('한 타일 확대   ·   첫 등의 왼쪽 위','One tile  ·  Top left of first light'),{
            6:tr('가로 8칸 × 세로 8칸 = 64칸','8 across × 8 down = 64 pixels'),
            7:tr('노란 줄   ·   두 비트를 합친 색 번호','Gold row   ·   Combine two bits'),
            8:tr('128비트 ÷ 8 = 16바이트','128 bits ÷ 8 = 16 bytes')
        }[v]
    if v in (9,10,11):
        return tr('오른쪽은 무늬 저장 칸 16개','Right tray  ·  16 pattern slots'),(
            tr('네 장씩 네 묶음  ·  256바이트','Four sets of four  ·  256 bytes') if v==9 else
            tr(f'화면 그대로    ·    빈칸 {16-slots}개',f'Same image    ·    {16-slots} free slots'))
    if v==12:
        return tr('빈칸에 새 화살표 넣기','Use a slot for a new arrow'),(
            tr('한 장 더 저장   ·   11칸 남음','One more pattern   ·   11 slots left')
            if row['arrow'] else tr('빈칸 12개    ·    새 무늬 준비','12 slots free  ·  Ready for new art'))
    if v==13:
        return tr('왼쪽 첫 칸은 공통 바탕색','First swatch  ·  Shared backdrop'),tr(
            '1 + 3 × 4 = 13가지 색','1 + 3 × 4 = 13 colours')
    if v==14:
        return tr('흰 테두리 한 장만 파랗게?','Blue on just the white square?'),(
            tr('목표 52칸 + 이웃 156칸도 변경','52 intended + 156 neighbours change')
            if k==60 else tr('흰색 8 × 8    /    주황 16 × 16','White 8 × 8    /    Orange 16 × 16'))
    if v in (15,16):
        title=tr('원본 무늬 수정','Edit the shared pattern') if v==15 else tr(
            '초록 등 한 장만 복사해 수정','Edit a separate copy for green')
        return title,(tr('네 곳에서 4칸씩  ·  총 16칸 변경','4 each in 4 lights  ·  16 changes') if v==15 else
                      tr('한 곳만 4칸 변경  ·  16바이트 추가','Only 4 changes  ·  16 extra bytes')) if k==60 else tr(
                          '테두리 안 반짝임 추가 전','Before adding the extra glint')
    return tr('무늬는 256 B에서 64 B로','Patterns  ·  256 B down to 64 B'),tr(
        '무늬만 192바이트 절약','192 bytes saved on patterns')


def subtitle(row,lang):
    def tr(a,b):
        return a if lang=='ko' else b
    v=row['view']
    if v in (1,2,18):
        return tr('왼쪽 위의 빛과 가장자리 비교','Compare the glint and outline')
    if v in (3,4,5):
        return tr('색표의 칸 번호 0, 1, 2, 3','Palette entries 0, 1, 2, 3')
    if v==6:
        return tr('패미컴 기본 배경 방식','Standard NES background')
    if v==7:
        return tr('낮은 비트 + 높은 비트 × 2','Low bit + high bit × 2')
    if v==8:
        return tr('64칸 × 2비트 = 128비트','64 pixels × 2 bits = 128 bits')
    if v in (9,10,11,12,15,16):
        return tr('한 장 16바이트  ·  비교 영역만 표시','16 bytes per tile  ·  Tray excerpt')
    if v==13:
        return tr('0번은 같이 사용  ·  나머지는 세 칸씩','Share entry 0  ·  Pick three more')
    if v==14:
        return tr('기본 배경    ·    16 × 16에 색표 하나','One palette per 16 × 16 block')
    return tr('그림 번호 16 B + 선택 1 B + 색표 16 B','IDs 16 B + choices 1 B + colours 16 B')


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
    for text,y,maxsize,color in ((a,47,50,WHITE),(subtitle(row,lang),111,42,GOLD),(b,1005,52,MINT)):
        x,dy,face=_fit(text,maxsize)
        result.append((text,x,y+dy,face,color))
    def put(cx,y,text,limit,size=39,color=WHITE):
        f=font(size)
        a,b,c,d=f.getbbox(text)
        if c-a>limit or d-b>60 or set(map(ord,text))-_glyphs():
            raise ValueError(('Sidebar label',text))
        result.append((text,cx-(a+c)//2,y-(b+d)//2,f,color))
    v=row['view']
    ko=lang=='ko'
    if v in score.DETAIL:
        put(833,406,'낮음' if ko else 'Low',93,38,MINT)
        put(933,406,'높음' if ko else 'High',93,38,GOLD)
        n=row['shown']
        put(883,871,f'{n} / 16 B',204)
        for j,y in enumerate((766,821,876)):
            label=(('낮음','높음','번호') if ko else ('Low','High','Index'))[j]
            color=(MINT,GOLD,WHITE)[j]
            put(106,y,label,121,38,color)
            for k in range(8):
                low=(row['bank'][2]>>(7-k))&1
                high=(row['bank'][10]>>(7-k))&1
                value=(low,high,low+2*high)[j]
                put(185+66*k,y,str(value) if n>=(3,11,11)[j] else '·',49,40,color)
    elif v in score.RACK:
        n=len(row['bank'])//16
        put(883,400,'저장 칸' if ko else 'Slots',198,39)
        put(883,666,f'{n} / 16',198,43)
        if not row['arrow']:
            put(883,748,f'{16*n} B',198,46,MINT)
            put(883,830,f'빈칸 {16-n}' if ko else f'{16-n} free',194,40,GOLD)
    else:
        for j in range(4):
            put(814+46*j,408,str(j),42,38)
        put(883,827,'색표' if ko else 'Palettes',195,41,GOLD)
    return result


def orientation(rgb):
    for pos,expected in (((1018,190),(65,198,245)),((1018,891),(255,154,62))):
        if any(abs(a-b)>3 for a,b in zip(rgb.getpixel(pos)[:3],expected)):
            raise ValueError(('PNG direction or colour',pos))


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need native signal square')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    orientation(out)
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
