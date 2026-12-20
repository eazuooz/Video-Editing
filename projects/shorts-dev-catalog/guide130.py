"""A bilingual reading guide for the 130 pilot. No annotation touches the scene."""
from functools import lru_cache
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score130 as score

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
        raise ValueError(lang)
    r = score.expected(row)
    k,v,s = row['clock'],row['view'],row['stage']
    a,b,t = r['upper'],r['lower'],r['active']
    def tr(ko,en):
        return ko if lang=='ko' else en
    def frozen():
        return tr(f'누른 화면  ·  {a}번',f'What I tapped  ·  Tick {a}')
    def live():
        return tr(f'서버 현재  ·  {k}번',f'Live server  ·  Tick {k}')
    if v==1:
        return tr(f'내 화면  ·  {a}번',f'My screen  ·  Tick {a}'),live()
    if v==2:
        return tr(f'최근 받은 위치  ·  {a}번',f'Last update  ·  Tick {a}'),tr(
            f'서버 {k}번  ·  1초에 60칸',f'Server {k}  ·  60 ticks per second')
    if v in (3,4):
        steps = k-30
        stops = steps-r['movedTop']
        who = tr('서버','Server') if v==3 else tr('이어 그리기','Blended')
        return tr(f'받은 대로  ·  {steps}번 중 {stops}번 정지',
                  f'Latest  ·  {stops} holds in {steps} steps'),tr(
            f"{who}  ·  {r['movedBottom']}번 이동",f"{who}  ·  {r['movedBottom']} moves")
    if v==5:
        return tr(f'내 화면  ·  {a}번',f'My screen  ·  Tick {a}'),tr(
            f'24번과 27번 사이  ·  {a-24}/3',f'From 24 to 27  ·  {a-24}/3')
    if v==6:
        return (frozen() if k==31 else tr(f'내 화면  ·  {a}번',f'My screen  ·  Tick {a}')),live()
    if v==7:
        return frozen(),tr(f'서버 {k}번  ·  입력 이동 {k-31}/3',
                           f'Server {k}  ·  Tap in transit {k-31}/3') if k<34 else tr(
                           '서버 34번  ·  입력 도착','Server 34  ·  Tap arrives')
    if v==8:
        return tr('화면 25번  ·  폭 60 cm','Screen 25  ·  Width 60 cm'),tr(
            '서버 34번  ·  중심 차이 90 cm','Server 34  ·  Centers 90 cm apart')
    if v in (9,10):
        return tr(f'위치 기록  ·  {a}번',f'Recorded position  ·  Tick {a}'),live()
    if v==11:
        return (frozen() if k>=31 else tr('내 화면  ·  24번','My screen  ·  Tick 24')),tr(
            f'서버 {k}번  ·  '+('완전히 가림' if r['hidden'] else '일부만 가림'),
            f'Server {k}  ·  '+('Fully covered' if r['hidden'] else 'Partly covered'))
    if v==12:
        return (tr('위치 기록  ·  25번','Recorded position  ·  Tick 25') if k==34 else frozen()),tr(
            f'서버 {k}번  ·  '+('입력 도착' if k==34 else '이미 가려짐'),
            f'Server {k}  ·  '+('Tap arrives' if k==34 else 'Already hidden'))
    if v==13:
        return tr(f'제때 도착  ·  화면 {a}번',f'On time  ·  Showing {a}'),tr(
            f'27번이 늦으면  ·  화면 {b}번',f'Update 27 is late  ·  Showing {b}')
    if v==14:
        return frozen(),tr('34번에 조회  ·  24번 기록','Checked at 34  ·  Record 24')
    if v in (15,16):
        return frozen(),tr(f"남은 기록  ·  {r['first']}번부터 {k}번",
                           f"Records left  ·  {r['first']} through {k}")
    if v==17:
        return tr(f'이어 그린 위치  ·  {a}번',f'Blended position  ·  Tick {a}'),tr(
            f'실제 기록  ·  {b}번',f'Recorded position  ·  Tick {b}')
    if v==18:
        return tr('화면  ·  왼쪽 끝 약 -43 cm  ·  점 -40 cm','Screen  ·  Edge near -43 cm  ·  Tap -40 cm'),tr(
            '기록  ·  왼쪽 끝 -30 cm  ·  점 -40 cm','Record  ·  Edge -30 cm  ·  Tap -40 cm')
    raise ValueError(v)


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
        tone = CORAL if row['view'] in (8,16,18) else '#ffcb7a'
        labels.append((s,x,y+j*(1080-BAND),face,tone if j else MINT))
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
