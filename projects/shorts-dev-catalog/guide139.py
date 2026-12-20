"""A bilingual reading guide for the 139 pilot. No annotation touches the scene."""
from functools import lru_cache
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score139 as score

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
    pair=tr('위 정면  ·  아래 옆면','Front above  ·  Side below')
    plan=tr('위에서 본 모형  ·  오른쪽이 뒤','Top view  ·  Back is to the right')
    if v==1:
        return tr('공 받기 모형  ·  정면','Catch model  ·  Front'),(
            tr('놓침  ·  받침 뒤로 통과','Miss  ·  Behind the tray') if t>31 else
            tr('이 순간, 받았을까?','Did it land on the tray?') if t==30 else
            tr('같은 자리로 떨어지는 공','A vertical drop'))
    if v==2:
        return pair,(tr('실제 틈  5 cm','Actual gap  5 cm') if i==8 else
                     tr('받침 뒤에 있는 공','Ball behind the tray') if row['measure'] else
                     tr('같은 순간  ·  다른 각도','Same instant  ·  Different angle'))
    if row['plan']:
        if v==4:
            z=score.m.frame('aimed',t)['tray'][2]
            return plan,tr(f'받침 이동  {z:.1f} cm',f'Tray moved  {z:.1f} cm')
        if v==7:
            return plan,tr('조준 안내 켬','Aim guide on') if row['arrow'] else tr('조준 안내 끔','Aim guide off')
        return plan,(
            tr('이동  0 cm  ·  놓침','Moved  0 cm  ·  Miss') if row['judge'] else
            tr('방향 표시만 켬','Arrow only') if row['arrow'] else
            tr('어디로 옮길까?','Which way should it move?'))
    if v==4:
        return pair,tr('중심 간격  35 cm  ·  접촉','35 cm apart  ·  Contact') if t>=29 else tr('낙하 중','Falling')
    if v==5:
        return pair,(
            tr('중심 간격  40 cm  ·  접촉','40 cm apart  ·  Contact') if row['judge'] else
            tr('받침 30 cm  +  공 10 cm','Tray 30 cm  +  Ball 10 cm') if row['measure'] else
            tr('중심 높이가 같을 때','Centers at the same height'))
    if v==6:
        return pair,(tr('정면에서 작게 보이는 틈','Depth is compressed in front') if row['accent'] else
                     tr('중심 간격  45 cm  ·  틈  5 cm','45 cm apart  ·  Gap 5 cm'))
    if v==7:
        return pair,tr('화면에서 두 윤곽이 겹칠까?','Do the shapes overlap?')
    if v==8:
        return pair,(
            tr('실제 틈 5 cm  ·  보조로 성공','Gap 5 cm  ·  Assisted catch') if row['judge'] else
            tr('노란 구간  ·  앞뒤 여유 10 cm','Yellow  ·  Depth allowance 10 cm') if row['rangeBand'] else
            tr('우리 모형의 추가 규칙','Extra rule in our model'))
    if v==9:
        if i==29:
            return tr('위 옆면  ·  아래 배치도','Side above  ·  Plan below'),tr('좌우 오차 45 cm  ·  제외','45 cm sideways  ·  No help')
        return tr('이번엔 옆면으로 판정','Judge from the side'),(
            tr('겹치지 않음  ·  제외','No overlap  ·  No help') if row['judge'] else
            tr('아래는 같은 순간의 정면','Front view below'))
    if v==10:
        return pair,(
            tr('중심 간격 90 cm  ·  한도 초과','90 cm apart  ·  Out of range') if i==32 else
            tr('중심 간격 90 cm  ·  한도 50 cm','90 cm apart  ·  Limit 50 cm') if i==31 else
            tr('겹쳐만 보이면 될까?','Is overlap enough?'))
    if v==11:
        return pair,(
            tr('공 중심이 가려짐  ·  제외','Center blocked  ·  No help') if row['ray'] else
            tr('가림판 설치','Screen in place') if row['board'] else
            tr('중심 간격  45 cm','45 cm apart'))
    if v==12:
        return pair,(
            tr('51 cm  ·  한도 초과','51 cm  ·  Out of range') if i==38 else
            tr('50 cm  ·  보조로 성공','50 cm  ·  Assisted catch') if row['judge'] else
            tr('한도  50 cm  ·  포함될까?','Limit  50 cm  ·  Included?'))
    if row['mode']:
        top={13:tr('땅에서만 점프','Ground only'),14:tr('바닥 위 16 cm 이내  ·  즉시 허용','Up to 16 cm high  ·  Jump now'),
             15:tr('점프 버퍼  ·  최대 3프레임','Jump buffer  ·  Up to 3 frames'),
             16:tr('왼쪽 즉시  ·  오른쪽 저장','Left instant  ·  Right queued')}[v]
        rule=tr('착지 예정 30','Landing due at 30')
        if t>=28:
            rule=(tr('입력  ·  점프 없음','Press  ·  No jump') if v==13 else
                  tr('공중에서 출발','Launch in air') if v==14 else
                  tr('입력 저장 중','Press queued') if v==15 and t<30 else
                  tr('착지하며 출발','Launch on landing') if v==15 else
                  tr('동시에 누름','Press together') if t==28 else
                  tr('왼쪽 상승  ·  오른쪽 하강','Left rising  ·  Right falling') if t==29 else
                  tr('출발  28  /  30','Takeoff  28  /  30'))
        return top,tr(f'{t}프레임  ·  ',f'Frame {t}  ·  ')+rule
    if v==17:
        return pair,(
            tr('같은 틈 5 cm  ·  보조로 성공','Same 5 cm gap  ·  Assisted catch') if row['helped'] else
            tr('틈 5 cm  ·  접촉만 보면 놓침','Gap 5 cm  ·  No contact, a miss') if row['judge'] else
            tr('처음과 똑같은 낙하','Repeat the first drop'))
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
    return row['judge'] and row['trial'] in (2,3,6,7,8,9,11) or row['id']==41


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
