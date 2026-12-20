"""A bilingual reading guide for the 129 pilot. No annotation touches the scene."""
from functools import lru_cache
from math import hypot
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import flock129 as model
import score129 as score

FONT = Path('C:/Windows/Fonts/malgunbd.ttf')
INK, WHITE, MINT, CORAL = '#091c2a','#f4fbff','#7cf2dc','#ffab95'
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
        raise ValueError('Expected ko or en')
    i,v,k = row['id'],row['view'],row['clock']
    def tr(ko,en):
        return ko if lang=='ko' else en
    rows = score.track(v)[k]
    at = tr('자체 실험','Our model')
    if v in (1,2,3,20):
        top = {1:tr('왼쪽 둘만 오른쪽으로 출발','Only two start at an angle'),
               2:tr('이웃의 방향만 따라가기','Match nearby headings only'),
               3:tr('끝의 새를 범위 밖으로','Last bird out of reach'),
               20:tr('누가 먼저 방향을 바꿀까?','Who turns first?')}[v]
        if v==1:
            return at,top
        if v==3:
            return top,tr('반경 2 m 안에 이웃 0마리','Within 2 m   ·   No neighbours')
        counts = sum(model.bearing(p)>1 for p in rows[2:])
        return top,tr(f'나머지 셋 중 {counts}마리 회전  ·  1도 초과',
                      f'{counts} of 3 turned over 1 degree')
    if v in (10,11):
        top=tr('세 규칙만 켜기','Three rules only') if v==10 else tr('같은 출발에 목적지 추가','Same start plus a target')
        deg = model.bearing(rows[-1])
        side = tr('오른쪽','right') if deg>=0 else tr('왼쪽','left')
        return top,tr(f'{k/60:.1f}초  ·  끝의 새 {side} {abs(deg):.1f}도',
                      f'{k/60:.1f} s  ·  Last bird {abs(deg):.1f} deg {side}')
    if v==12:
        return tr('노란 새가 받는 요청','Requests for yellow'),[
            tr('피하기와 목적지','Separate and seek'),
            tr('빨강은 피하기  ·  노랑은 목적지','Red avoids  ·  Gold seeks'),
            tr('파랑은 방향  ·  연두는 모으기','Blue aligns  ·  Lime regroups')][i-33]
    if v in (17,18,19):
        q=score.PROBE
        return {
            48:tr('30마리가 각자 29마리를 확인','30 birds check 29 others each'),
            49:tr('30 × 29 = 870회','30 × 29 = 870 checks'),
            50:tr('여기는 49마리','49 birds here'),
            51:tr('한 칸의 폭은 2 m','Each square is 2 m wide'),
            52:tr('같은 칸만 보면 놓치는 이웃','Across the line but still close'),
            53:tr('내 칸과 그 둘레까지 9칸','My cell and eight around it'),
            54:tr('마지막에는 원 안만','Keep only birds within the circle'),
            55:tr('거리 기준은 2 m 이하','At most 2 m away'),
            56:tr('전체 거리 검사 횟수','Distance tests for the flock'),
            57:tr('모든 이웃 목록 일치','Identical neighbour lists')}[i],(
            tr('아래 예시는 49마리','49 in the scene below') if i<50 else
            tr('49 × 48 = 2,352회','49 × 48 = 2,352 checks') if i==50 else
            tr('노란 새가 들어 있는 칸','Cell holding the yellow bird') if i<53 else
            tr(f"후보 {len(q['candidates'])}마리  ·  이웃 {len(q['neighbours'])}마리",'15 candidates  ·  4 neighbours') if i<56 else
            tr('2,352회에서 480회로  ·  격자 생성 제외','2,352 to 480  ·  Grid build excluded'))
    top=tr(*{
        4:('가까운 채로 직진','Keep flying straight'),
        5:('첫째  ·  가까우면 피하기','1   Separate when close'),
        6:('바깥을 향해 그대로','Keep diverging'),
        7:('둘째  ·  방향 맞추기','2   Align headings'),
        8:('이미 멀어졌다면?','Already far apart?'),
        9:('셋째  ·  가운데로 모이기','3   Steer toward the centre'),
        13:('밀기와 당기기가 같은 크기','Equal push and pull'),
        14:('두 힘을 더하면 0','The sum is zero'),
        15:('피하는 데 먼저 쓰기','Avoid first'),
        16:('남은 만큼만 모이기','Regroup with what remains')}[v])
    if v==15:
        return top,tr('처음 한도 2  ·  남은 양 0 m/s²','Initial limit 2  ·  Left 0 m/s²')
    if v==13:
        return top,tr('왼쪽 2  ·  오른쪽 2 m/s²','Left 2  ·  Right 2 m/s²')
    if v in (6,7):
        deg=model._metrics(rows)['maxHeadingGap']
        return top,tr(f'방향 차이 {deg:.1f}도',f'Heading gap {deg:.1f} degrees')
    cm=round(100*model._metrics(rows)['minDistance'])
    return top,tr(f'{k/60:.2f}초  ·  간격 {cm} cm',f'{k/60:.2f} s  ·  Gap {cm} cm')


@lru_cache(1024)
def _text(s):
    if set(map(ord,s))-_glyphs():
        raise ValueError(('Missing glyph',s))
    for size in range(48,37,-1):
        face = font(size)
        a,b,c,d = face.getbbox(s)
        if c-a<=980 and d-b<=BAND-48:
            return (1080-a-c)//2,(BAND-b-d)//2,face
    raise ValueError(('Caption too wide',s))


def layout(row,lang='ko'):
    labels = []
    for j,s in enumerate(titles(row,lang)):
        x,y,face = _text(s)
        tone = CORAL if row['view'] in (4,6,8,13,14) else MINT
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
