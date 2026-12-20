"""A bilingual reading guide for the 134 pilot. No annotation touches the scene."""
from functools import lru_cache
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score134 as score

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
    i,v=row['id'],row['view']
    n=sum(row['counts'])
    h=sum(score.hits(row))
    s=row['sheet']+1
    def tr(a,b):
        return a if lang=='ko' else b
    big=tr(f'큰 원 안  {h} / {n}',f'Inside large circle  {h} / {n}')
    small=tr(f'작은 원 안  {h} / {n}',f'Inside small circle  {h} / {n}')
    if v in (1,17):
        return (tr('수채화 프린터  ·  시작점 확대','Watercolor printer  ·  Close-up') if v==1 else
                tr('처음 두 점  ·  다시 보기','First two dots  ·  Replay'),
                tr('노란 십자가  ·  인쇄부 중심','Yellow cross  ·  Head center') if not n else
                tr('첫 장  ·  파란 잉크 한 점','First sheet  ·  One blue dot') if n==1 else
                tr('같은 시작점  ·  다른 자국','Same start  ·  Different marks'))
    if v==2:
        return tr('계속 찍기  ·  첫 장','Continuous tapping  ·  Sheet 1'),(
            tr(f'찍은 점  {n} / 20',f'Dots printed  {n} / 20') if i==6 else
            tr('노란 길  ·  인쇄부의 이동','Yellow path  ·  Head movement'))
    if v==3:
        return tr(f'같은 길  ·  {s}장째',f'Same path  ·  Sheet {s}'),(
            tr('아래 왼쪽에 겹쳐 보기','Stacked at lower left') if i<=10 else
            tr('같은 길 위에 퍼진 잉크','Ink scatters along the same path'))
    if v==4 or i==15:
        if i==15:
            return tr('보정 없이  ·  큰 원 안','No correction  ·  Inside'),tr('고정 20개  ·  방향 변경 17개','Same 20  ·  Turned 17')
        return (tr('다섯 장  ·  같은 방향','Five sheets  ·  Same direction') if row['caseName']=='fixed0' else
                tr(f'첫 장 유지  ·  {s}장째',f'Keep sheet 1  ·  Sheet {s}'),big)
    if i==16:
        return tr('처음 길 기록','Save the original path'),tr('노란 길  ·  보정 전','Yellow path  ·  Before correction')
    if i==17:
        return tr('초록 선  ·  밀린 만큼 되돌리기','Green  ·  Cancel the drift'),big
    if i in (18,19):
        return tr('새 방향  ·  예전 길로 보정','New direction  ·  Old correction'),(
            tr('둘째 장  ·  왼쪽으로 더 밀림','Sheet 2  ·  Further left') if i==18 else big)
    if i==20:
        return tr('새 길을 미리 안다면?','If we know the new path'),big
    if v==7:
        return tr('첫 장  ·  보정 끄기','Sheet 1  ·  No correction'),(
            tr('큰 원  ·  반지름 6 mm','Big circle  ·  Radius 6 mm') if i<24 else
            tr('주황 원  ·  최대 퍼짐 2 mm','Orange  ·  Up to 2 mm of scatter'))
    if v==8:
        from math import hypot
        d=hypot(row['x'],row['z'])/1000
        return tr(f'중심 사이  {d:.2f} mm',f'Centers  {d:.2f} mm apart'),(
            tr('두 원이 겹침','The two circles overlap') if d<8 else
            tr('두 원이 맞닿음','Circles touch') if d==8 else
            tr('6 + 2 mm보다 멀어짐','Farther than 6 + 2 mm'))
    if v==9:
        return tr('보정 0%  ·  파란 칸이 성공','0% correction  ·  Blue counts'),big
    if v in (10,11):
        pct=75 if v==10 else 100
        return tr(f'같은 퍼짐  ·  보정 {pct}%',f'Same scatter  ·  {pct}% correction'),big
    if v==12:
        return (tr('같은 백 점  ·  큰 원','Same 100 dots  ·  Big ring') if row['ring']==6000 else
                tr('작은 원  ·  반지름 1.2 mm','Small ring  ·  Radius 1.2 mm'),
                small if row['ring']==1200 else big)
    if v==13:
        return (tr('보정 100%  ·  퍼짐 끄기','Full correction  ·  Scatter off') if row['caseName']=='noSpread100' else
                tr('보정 100%  ·  퍼짐 켜기','Full correction  ·  Scatter on'),small)
    if v in (14,15,16):
        short=row['caseName']=='short'
        top=tr('네 점 뒤  ·  0.1초 더 쉬기','After four  ·  Extra 0.1 s') if short else tr('네 점 뒤  ·  0.4초 더 쉬기','After four  ·  Extra 0.4 s')
        if v==16:
            return top,big if i!=52 else tr('큰 원 안  ·  짧게 24  길게 95','Inside  ·  Short 24  Long 95')
        if row['clock']<=35:
            return top,tr(f'보정 없이  {n} / 4',f'No correction  ·  {n} / 4')
        if n==5:
            return top,tr('다섯째  ·  밀림이 남음','Tap 5  ·  Some drift left') if short else tr('다섯째  ·  시작점 복귀','Tap 5  ·  Back at the start')
        return top,tr('한 칸 더 밀리는 중','One more step forward') if row['clock']<45 else tr('잉크 없이 돌아오는 중','Returning without ink')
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
    return row['id'] in (18,19,26,27,45,46,50)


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
