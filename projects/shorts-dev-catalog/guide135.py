"""A bilingual reading guide for the 135 pilot. No annotation touches the scene."""
from functools import lru_cache
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score135 as score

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
    if v==1:
        return tr('지하 수로 모형  ·  숫자 지도','Canal model  ·  Number grid'),(
            tr('가로 7칸  ·  세로 7칸','7 across  ·  7 down') if i==3 else
            tr('0  물    1  돌','0  Water    1  Stone') if i==4 else
            tr('2  닫힌 수문','2  Closed gate'))
    if v in (2,3):
        return tr('노란 틀 안의 여섯 칸','Six tiles in the yellow frame'),(
            tr('지하 수로  ·  확대','Canal  ·  Close-up') if i==6 else
            tr('빛과 장식 들어 올리기','Lift the light and pins') if i==7 else
            tr('한 층씩 분리','Separate each layer') if i==8 else
            tr('그림을 만드는 여섯 층','Six layers make the picture') if i==9 else
            tr('바탕  ·  윗면  ·  테두리','Base  ·  Tops  ·  Rims') if i==10 else
            tr('앞면  ·  장식  ·  빛','Fronts  ·  Pins  ·  Light'))
    if v==4:
        return tr('아래 왼쪽  ·  옆에서 본 벽','Lower left  ·  Side view'),(
            tr('앞면 표시  ·  높이 4','Front visible  ·  Height 4') if row['face'] else
            tr('앞면만 숨김','Only the front is hidden'))
    if v in (5,17):
        return tr('벽 아래 물길  ·  한 칸 길이 10','Canal under wall  ·  Tile size 10'),(
            tr('노란 칸  ·  배가 들어올 수 있음','Yellow tile  ·  Boat can enter') if t>=300 else
            tr('노란 칸도 막힐까?','Is the yellow tile blocked?'))
    if 6<=v<=8:
        top=(tr('같은 아홉 칸  ·  위는 가림','Same nine tiles  ·  Top hidden') if not row['reveal'] else
             tr('두 칸 위  ·  왼쪽 물  오른쪽 돌','Two up  ·  Water left  Stone right'))
        return top,(
            tr('노란 칸의 마감은?','Which finish for yellow?') if not row['look'] else
            tr('이어지면 두 줄  ·  모형 규칙','Backed wall gets two bands') if i==23 else
            tr('바로 위만 확인  ·  오른쪽 오류','One up  ·  Wrong on right') if row['judge'] and row['look']==1 else
            tr('두 칸 확인  ·  한 줄과 두 줄','Two up  ·  One band and two') if row['look']==2 else
            tr('바로 위만 확인  ·  둘 다 한 줄','One up  ·  One band on each'))
    if v==9:
        n=row['outputs']
        return (tr('우리 수로  ·  돌 한 칸','Our canal  ·  One stone') if i==29 else
                tr('이웃으로 그림 선택','Pick a tile from its neighbors'),
                tr(f'돌 한 칸의 출력  {n} / 5',f'Outputs from one stone  {n} / 5') if i==29 else
                tr('유니티 룰 타일의 예','Unity Rule Tile concept') if i==28 else
                tr('이어지지 않은 쪽에 테두리','Rim on exposed edges'))
    if v==10:
        n=row['pins']
        return tr('두 기기 모형  ·  반대 순서','Two model devices  ·  Reverse order'),(
            tr('같은 세 자리  ·  못 1개  2개  3개','Same sites  ·  1, 2 and 3 pins') if i==32 else
            tr(f'각자 놓은 자리  {n} / 32',f'Sites filled on each  {n} / 32'))
    if v==11:
        return tr('수문 닫힘  ·  빛 한 줄','Closed gate  ·  One beam'),(
            tr('배는 멈추고 빛은 통과','Boat stops  ·  Light gets through') if t>=309 else
            tr('빛만 열린 문으로 읽음','Light alone sees an open gate') if t>=270 else
            tr('왼쪽에서 오른쪽으로','From left to right'))
    if v==12:
        return tr('배와 빛  ·  같은 경계','Boat and light  ·  Same edge'),(
            tr('문 뒤 두 칸은 어두움','Two dark tiles beyond') if row['shadow'] else
            tr('수문 앞에서 멈춤','Stopped at the gate'))
    if v==13:
        return (tr('손잡이 돌리기','Turn the handle') if t<270 else tr('3  열린 수문','3  Open gate'),(
            tr('지도에서 열린 물길','Open passage on the map') if i==41 else
            tr(f"경로  {row['steps']} / 4칸",f"Route  {row['steps']} / 4 steps") if i==42 else
            tr('문이 열릴까?','Will the gate open?') if t<270 else
            tr('아래 왼쪽  ·  작은 지도','Lower left  ·  Mini-map')))
    if v==14:
        return tr('지도는 열림  ·  경로 네 칸','Map open  ·  Four steps'),(
            tr('충돌만 닫힌 문으로 판정','Collision still sees a closed gate') if i>43 else
            tr('수문 앞에서 멈춤','Stopped at the gate') if t>=309 else
            tr('배도 지나갈까?','Can the boat pass?'))
    if v==15:
        return tr('같은 출발  ·  같은 속도','Same start  ·  Same speed'),(
            tr('같은 자리 통과','Past the old stop') if t>309 else
            tr('모두 열린 수문을 읽음','All read an open gate') if t>=270 else
            tr('문을 열기 전','Before the gate opens'))
    if v==16:
        return tr('계획한 길과 실제 이동','Planned route and actual trip'),(
            tr('네 칸 이동  ·  출구 도착','Four steps  ·  At the exit') if t==390 else
            tr(f'지나온 거리  {(t-270)/30:.1f}칸',f'Travelled  {(t-270)/30:.1f} tiles'))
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
    return (row['judge'] and row['look']==1) or row['view'] in (11,14)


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
