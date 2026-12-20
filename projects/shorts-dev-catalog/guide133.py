"""Readable external labels for the actual Unity parcel, command strip and timing charts."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score133 as score
import wait133 as model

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
        raise ValueError('Expected ko or en')
    def tr(ko,en):
        return ko if lang=='ko' else en
    k,v=row['clock'],row['view']
    if v in score.CHARTS:
        heading={
            5:tr('한 번 누름  ·  기억 안 함','One tap  ·  No memory'),
            6:tr('3칸 뒤 한 번 더  ·  기억 안 함','Tap again after 3 ticks  ·  No memory'),
            7:tr('한 번 누름  ·  4칸 기억','One tap  ·  Keep for 4 ticks')
        }[v]
        runs=score.table(row)
        ok=runs.count(model.READY)
        late=sum(t>model.READY for t in runs)
        if row['tested']==8 and row['id']==19:
            return heading,tr('노란 시계  ·  33번과 34번에 출발','Yellow clocks  ·  Starts at 33 and 34')
        return heading,tr(f'출발 {ok+late}회   ·   32번에 {ok}회   ·   지각 {late}회',
                          f'{ok+late} starts   ·   {ok} at tick 32   ·   {late} late')
    s=score.frame(row)
    keep=row['keep']
    slots=row['slots']
    if v==1:
        heading=tr('배달 로봇 실험  ·  입력 없음','Delivery robot  ·  No input')
    elif row['id']==14:
        heading=tr('선입력  ·  29번에 눌러 32번에 출발','Input buffering  ·  Tap at 29, go at 32')
    elif v in (15,16):
        heading=tr(f'28번부터 접수  ·  {keep}칸 기억',f'Open at 28  ·  Keep for {keep} ticks')
    elif v>=11:
        heading=tr(f'대기칸 {slots}개  ·  {keep}칸 기억',
                   ('1 slot' if slots==1 else '2 slots')+f'  ·  Keep for {keep} ticks')
    else:
        taps='29, 32' if row['second']>=0 else str(row['first'])
        memory=tr('기억 안 함','No memory') if not keep else tr(f'{keep}칸 기억',f'Keep for {keep} ticks')
        heading=tr(f'입력 시각 {taps}  ·  ',f'Tap at {taps}  ·  ')+memory
    if s['rejected']:
        why=s['rejected'][0]['reason']
        return heading,{
            'early':tr('접수 전  ·  입력 거절','Too early  ·  Tap rejected'),
            'full':tr('이미 한 칸이 차서 두 번째 거절','Slot full  ·  Second tap rejected'),
            'busy':tr('아직 팔을 접는 중  ·  입력 거절','Arms still folding  ·  Tap rejected')
        }[why]
    if s['expired']:
        return heading,(tr('두 번째 만료  ·  첫 이동 중','Second expires during first roll') if s['active'] is not None
                        else tr('기한이 지나 출발 못 함','Expired before dispatch'))
    if s['started']:
        if s['arrived']:
            return heading,tr('도착과 동시에 두 번째 출발','Arrive and start the second roll')
        if s['queue']:
            return heading,tr('첫 번째 출발  ·  두 번째 대기','First goes  ·  Second waits')
        if v==3:
            return heading,tr('두 번째 누름으로 바로 출발','Second tap starts the roll')
        if v==10:
            return heading,tr('0번에 잘못 누른 입력으로 출발','The mistaken tap at 0 starts the roll')
        return heading,tr('기억해 둔 입력으로 출발','Stored tap starts the roll')
    if s['queue']:
        if len(s['queue'])==2:
            return heading,tr('첫 번째와 두 번째 모두 대기','Both requests are waiting')
        if s['active'] is not None:
            return heading,tr('첫 이동 중  ·  두 번째 대기','Rolling  ·  Second still waiting')
        q=s['queue'][0]
        return heading,tr(f'{q["press"]}번 입력  ·  {q["press"]+keep}번까지 유효',
                          f'Tap at {q["press"]}  ·  Valid through {q["press"]+keep}')
    if s['active'] is not None:
        if s['active']==1 and v==12:
            return heading,tr('추가 입력 없이 한 번 더','Another roll without a new tap')
        if v==14:
            return heading,tr('첫 이동 중  ·  대기칸은 비었음','First roll  ·  Both slots empty')
        return heading,tr('옆 벨트로 이동 중','Rolling to the next belt')
    if s['lane']==2:
        return heading,tr('두 번 이동  ·  한 벨트 더 감','Two rolls  ·  One belt too far')
    if s['lane']==1:
        return heading,tr('한 번 이동  ·  가운데 도착','One roll  ·  At the middle belt')
    if v==15 and k>=28:
        return heading,tr('접수 시작  ·  앞선 입력은 거절됨','Open now  ·  Earlier tap was rejected')
    if v in (2,3) and k>=29:
        return heading,tr('남은 입력 없음  ·  제자리','No saved tap  ·  Still here')
    if s['stowed']:
        return heading,tr('팔 접기 완료  ·  출발 가능','Arms folded  ·  Ready to go')
    if s['gateOpen'] is False:
        return heading,tr('접수는 28번부터','Accept taps starting at 28')
    if k<model.DROP:
        return heading,tr('첫 벨트에 상자 내리기','Lowering the parcel')
    if k<model.OPEN:
        return heading,tr('상자는 놓았지만 아직 집게를 여는 중','Parcel down  ·  Grippers opening')
    return heading,tr('팔을 접는 중  ·  아직 이동 불가','Arms folding  ·  Cannot roll yet')


def clockline(row,lang):
    if row['tested']>=0:
        return ('위는 29번 예시  ·  아래는 첫 입력 시각' if lang=='ko'
                else 'Above, trial 29   ·   Below, first tap times')
    k=row['clock']
    return (f'시각 {k}번  ·  32번부터 이동 가능  ·  한 칸 1/60초' if lang=='ko' else
            f'Tick {k}  ·  Ready at 32  ·  1 tick = 1/60 s')


def strip(row,lang):
    if row['tested']>=0:
        return [(120+120*j,str(k),102) for j,k in enumerate(model.TABLE)]
    names=('입력','대기칸','팔 동작','이동') if lang=='ko' else ('Tap','Queue','Arm cycle','Roll')
    return list(zip((136,372,667,930),names,(168,226,280,168)))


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
    face=font(40)
    for cx,text,limit in strip(row,lang):
        x0,y0,x1,y1=face.getbbox(text)
        if x1-x0>limit or y1-y0>55 or set(map(ord,text))-_glyphs():
            raise ValueError(('Control strip label',text))
        result.append((text,cx-(x0+x1)//2,893-(y0+y1)//2,face,WHITE))
    return result


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need native parcel square')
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
