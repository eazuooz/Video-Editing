"""A bilingual reading guide for the 143 pilot. No annotation touches the scene."""
from functools import lru_cache
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score143 as score

FONT = Path('C:/Windows/Fonts/malgunbd.ttf')
INK, WHITE, MINT, CORAL = '#102638','#f4fbff','#7cf2dc','#ffab95'
BAND = 150


@lru_cache(None)
def font(size):
    return ImageFont.truetype(str(FONT),size)


@lru_cache(1)
def _glyphs():
    with TTFont(str(FONT),lazy=True) as face:
        return frozenset(face.getBestCmap())


def titles(row,lang='ko'):
    if lang not in ('ko','en'):
        raise ValueError('Unknown language')
    i,v,t=row['id'],row['view'],row['clock']
    def tr(a,b):
        return a if lang=='ko' else b
    k=tr(f'{t}번',f'Frame {t}')
    if v in (1,3):
        return tr('관절 인형  ·  옆에서 본 점프','Jointed model  ·  Side view'),(
            k+tr('  ·  무릎 굽히기','  ·  Bend') if t<=5 else
            k+tr('  ·  발판 밀기','  ·  Push') if t<=15 else
            k+tr('  ·  공중','  ·  In the air') if t<45 else k+tr('  ·  착지','  ·  Landing'))
    if v in (2,16):
        return tr('출발 발판  ·  발끝 확대','Takeoff  ·  Feet up close'),k+(
            tr('  ·  일찍 뗀 발','  ·  Early lift') if row['a']==2 and t>12 else
            tr('  ·  마지막 접지','  ·  Last contact') if t==15 else
            tr('  ·  처음 뜬 순간','  ·  First air frame') if t==16 else
            tr('  ·  발판 밀기','  ·  Push'))
    if v==4:
        return (tr('위  ·  15번 대신 12번','Top  ·  Take 12 instead of 15') if row['a']==2 else
                tr('같은 점프  ·  일곱 장씩','Same jump  ·  Seven poses each'),
                tr('아래  ·  15번 유지','Bottom  ·  Keep frame 15') if row['a']==2 else
                k+tr('  ·  노란 점은 고른 자세','  ·  Gold marks the poses'))
    if v==5:
        return (k+tr('  ·  위는 12번 다음 30번','  ·  Top joins 12 to 30'),
                tr('위 앞발 6.7 cm  ·  아래 접지','Top foot up 6.7 cm  ·  Bottom down') if t==15 else
                tr('아래는 15번 다음 30번','Bottom joins 15 to 30'))
    if v==6:
        return tr('한 장만 교체  ·  같은 시계','One swap  ·  Same clock'),k+(
            tr('  ·  함께 착지','  ·  Both land') if t==45 else
            tr('  ·  허리 높이 96 cm','  ·  Both hips at 96 cm') if t==30 else
            tr('  ·  위와 아래 비교','  ·  Compare the jumps'))
    if v==7:
        return tr('위  ·  세 장 교체    아래  ·  유지','Top  ·  Three swaps   Bottom  ·  Kept'),k+(
            tr('  ·  아래만 착지','  ·  Only bottom lands') if t==45 else
            tr('  ·  아래 정점','  ·  Bottom peaks') if t==30 else
            tr('  ·  위 정점','  ·  Top peaks') if t==24 else
            tr('  ·  점프 높이 비교','  ·  Compare heights'))
    if v==8:
        return tr('도착 발판  ·  세 장 교체 비교','Landing  ·  Three swaps above'),(
            tr('아래 45번  ·  위 55번에 착지','Landing  ·  Below 45   Above 55') if t==55 else
            k+tr('  ·  위는 아직 공중','  ·  Top still airborne'))
    if v==9:
        return tr('왼쪽 인형  ·  오른쪽 그림','Left model  ·  Right drawing'),(
            tr('회색  ·  흐려진 가장자리','Gray  ·  Faint edge') if row['faint'] else
            k+tr('  ·  같은 자세','  ·  Same pose'))
    if v==10:
        return tr('15번  ·  발바닥 확대','Frame 15  ·  Sole close-up'),(
            tr('회색  ·  흐린 칸','Gray  ·  Weak cells') if row['faint'] else
            tr('바닥에 닿은 흰 칸  0개','White cells on floor  0'))
    if v==11:
        if i==35:
            return tr('왼쪽 위  ·  떨어진 세 칸','Top left  ·  Three isolated cells'),(
                tr('흐린 점 확인','Check the faint speck') if row['showSpeck'] else
                tr('몸과 떨어진 점 제외','Disconnected speck removed'))
        return tr('몸에 이어진 칸만 복원','Restore connected cells'),(
            tr('연두색  ·  되살린 칸','Green  ·  Restored cells') if row['refill'] else
            tr('바닥에 닿은 흰 칸  18개','White cells on floor  18') if row['b']==7 else
            tr('진한 칸만 남긴 상태','Strong cells only'))
    if v==12:
        return tr('30번  ·  점프 정점','Frame 30  ·  Peak'),(
            tr('복원한 241칸 포함  ·  760칸','760 cells  ·  241 restored') if row['refill'] else
            tr('흰 칸  519개','519 white cells') if row['b']==6 else
            tr('흰 칸  760개','760 white cells') if row['b']==7 else
            tr('처음 그림','Original drawing'))
    if v==13:
        return tr('인형과 한 장씩 맞춘 그림','Model and matching drawings'),(
            k+tr('  ·  로토스코핑 원리','  ·  Rotoscoping') if i==41 else
            k+tr('  ·  같은 순간','  ·  Same instant'))
    if v in (14,15):
        aligned=row['b']==5
        return (tr('종이 기준점  ·  정렬 후','Page mark  ·  Aligned') if aligned else
                tr('종이 기준점  ·  정렬 전','Page mark  ·  Unaligned'),
                k+tr('  ·  발끝 47열 고정','  ·  Toe fixed in column 47') if aligned else
                k+tr(f"  ·  발끝 {37+row['pin'][0]}열",f"  ·  Toe column {37+row['pin'][0]}"))
    if v==17:
        return tr('처음 점프  ·  복원한 그림','First jump  ·  Restored drawing'),k+(
            tr('  ·  마지막 접지','  ·  Last contact') if t==15 else
            tr('  ·  처음 뜬 순간','  ·  First air frame') if t==16 else
            tr('  ·  착지','  ·  Landing') if t==45 else
            tr('  ·  같은 동작','  ·  Same motion'))
    raise ValueError(i)


@lru_cache(1024)
def _text(s):
    if set(map(ord,s))-_glyphs():
        raise ValueError(('Missing glyph',s))
    for size in range(53,40,-1):
        face = font(size)
        a,b,c,d = face.getbbox(s)
        if c-a<=980 and d-b<=BAND-48:
            return (1080-a-c)//2,(BAND-b-d)//2,face
    raise ValueError(('Caption too wide',s))


def warning(row):
    return row['b'] in (4,6) or row['a'] in (2,3)


def layout(row,lang='ko'):
    labels = []
    for j,s in enumerate(titles(row,lang)):
        x,y,face = _text(s)
        tone = CORAL if warning(row) else MINT
        labels.append((s,x,y+j*(1080-BAND),face,tone if j else WHITE))
    return labels


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Expected a 1080 square')
    labels = layout(row,lang)
    out = rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    draw = ImageDraw.Draw(out)
    for j,(s,x,y,face,colour) in enumerate(labels):
        base = j*(1080-BAND)
        draw.rectangle((0,base,1079,base+BAND-1),fill=INK)
        draw.text((x,y),s,font=face,fill=colour)
    return out


def contact_sheet(images,cols=4):
    frames = list(images)
    if (not frames or type(cols)!=int or cols<1
            or any(im.size!=(1080,1080) for im in frames)):
        raise ValueError('Expected annotated 1080 squares')
    size = 375
    out = Image.new('RGB',(cols*size,((len(frames)+cols-1)//cols)*size),INK)
    for i,im in enumerate(frames):
        tile = im.resize((size,size),Image.Resampling.LANCZOS)
        out.paste(tile,(i%cols*size,i//cols*size))
    return out
