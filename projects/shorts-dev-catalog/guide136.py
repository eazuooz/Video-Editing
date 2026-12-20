"""Readable external labels for the silent bell rig, level plots and onset rulers."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score136 as score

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
    v=row['view']
    if v<=4:
        m=row['tenths']/10
        title=tr('종과 두 개의 표시등','Bell and two indicators') if v==1 else tr(
            f'거리 {m:g} m   ·   소리 343 m/s',f'{m:g} m away   ·   Sound at 343 m/s')
        w=score.wave(row)
        if not w:
            return title,tr('종을 치기 전  ·  무음 실험','Before the strike  ·  Silent model')
        if not w['audibleOnsetReached']:
            return title,tr('빛은 도착  ·  소리는 아직','Flash received  ·  Sound pending')
        return title,{2:tr('6장 뒤   ·   0.1초','After 6 frames   ·   0.1 s'),
                      3:tr('60장 뒤   ·   1초','After 60 frames   ·   1 s'),
                      4:tr('400 ÷ 343    약 1.17초','400 ÷ 343    About 1.17 s')}[v]
    if v<=7:
        title=tr('음압이 줄어든 양  ·  계산 예시','Level drop  ·  Calculation')
        if v==7:
            title=tr('음압이 줄어든 양  ·  같은 거리','Level drop  ·  Same distances')
        return title,{
            5:tr('1 m에 비해 약 52 dB 감소','About 52 dB below the 1 m level'),
            6:tr('거리 10배    ·    20 dB 감소','10 times farther    ·    20 dB down'),
            7:tr('설계 예시    ·    8 dB만 감소','Design choice    ·    Just 8 dB down')}[v]
    if v in (8,9):
        return tr('두 성분의 크기  ·  낮은 쪽이 기준','Two tones  ·  Low tone as reference'),(
            tr('높은 쪽은 6 dB 작게','High tone 6 dB down') if v==8 else
            tr('고음만 18 dB 더 낮춤','Only the high tone drops 18 dB more'))
    if v in (15,16):
        return tr('귀 모양은 이 모형에 없어요','Ear shapes are outside this model'),(
            tr('방향에 따라 음색도 달라져요','Tone can change with direction') if v==15 else
            tr('귀 모양은 사람마다 달라요','Ear shapes vary between people'))
    name=('정면','오른쪽','정뒤','왼쪽')[row['direction']] if lang=='ko' else (
        'Ahead','Right','Behind','Left')[row['direction']]
    title=tr(f'종 위치  ·  {name} 34.3 m',f'Bell  ·  {name}, 34.3 m')
    if v==10:
        return title,tr('파랑  왼쪽    /    주황  오른쪽','Blue left    /    Orange right')
    if v==11:
        return title,tr('오른쪽이 0.5 ms 먼저','Right arrives 0.5 ms earlier')
    if v==12:
        return title,(tr('왼쪽이 24샘플 먼저','Left arrives 24 samples earlier') if row['direction']==3
                      else tr('한 장 800샘플    /    차이 24샘플','800 per frame    /    Gap of 24'))
    if v==13:
        return title,tr('정면   ·   양쪽 동시 도착','Ahead   ·   Simultaneous arrival')
    if v==14:
        return title,tr('정뒤도 0   ·   시차만으론 구별 불가','Also zero   ·   Timing alone fails')
    return title,tr('여기서는 도착 시간만 계산','Here we model only arrival times')


def subtitle(row,lang):
    v=row['view']
    k=row['clock']
    def tr(ko,en):
        return ko if lang=='ko' else en
    if v<=4:
        return tr('빛은 즉시 도착  ·  초당 60장','Instant flash  ·  60 frames/s') if k<0 else tr(
            f'친 순간부터 {k}장    ·    초당 60장',f'{k} frames since strike   ·   60 fps')
    if v<=7:
        return tr('반사 없는 점음원   ·   단위 dB','Point source, no reflections  ·  dB') if v<7 else tr(
            '34.3 m에서 343 m로    ·    단위 dB','34.3 m to 343 m    ·    dB')
    if v in (8,9):
        return tr('임의로 정한 값    ·    단위 dB','Illustrative levels    ·    dB')
    if v in (15,16):
        return tr('귓바퀴 모식도    ·    아래는 두 센서','Ear sketch    ·    Two probes below')
    if v==10:
        return tr('정면은 위쪽    ·    수신부 확대','Up is forward   ·   Sensors enlarged')
    if v==11 and row['id']==33:
        return tr('센서 간격 17.15 cm','Sensor gap 17.15 cm')
    return tr('첫 도착부터 센 샘플  ·  초당 48,000','Samples from first arrival  ·  48 kHz')


def axes(row,lang):
    ko=lang=='ko'
    v=row['view']
    if v<=4:
        return (('빛','소리') if ko else ('Light','Sound')),((210,'0'),(510,'30'),(810,'60'),(910,'70'))
    labels={
        5:('1 m','400 m'),
        6:('34.3 m','343 m'),
        7:('물리식','설계값') if ko else ('Physics','Design'),
        8:('440 Hz','3520 Hz'),9:('440 Hz','3520 Hz')
    }.get(v,('왼쪽','오른쪽') if ko else ('Left','Right'))
    lo,hi=score.chart(row)[1:]
    return labels,tuple(zip((280,580,880),(f'{lo:g}',f'{(lo+hi)/2:g}',f'{hi:g}')))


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
    def stamp(cx,y,text,limit,size,color):
        face=font(size)
        x0,y0,x1,y1=face.getbbox(text)
        if x1-x0>limit or y1-y0>60 or set(map(ord,text))-_glyphs():
            raise ValueError(('Instrument label',text))
        result.append((text,cx-(x0+x1)//2,y-(y0+y1)//2,face,color))
    labels,ticks=axes(row,lang)
    v=row['view']
    for j,(label,y) in enumerate(zip(labels,score.ROWS)):
        c=(WHITE,MINT) if v<=4 else (MINT,GOLD) if v<=9 else ('#77d1ff','#ffae76')
        stamp(113 if v<=4 else 148,y,label,151 if v<=4 else 206,40,c[j])
    for x,s in ticks:
        stamp(x,882,s,94,39,WHITE)
    if v<=4:
        stamp(111,882,'장' if lang=='ko' else 'Frames',148,38,GOLD)
    elif v>=10:
        gap=abs(score.stereo(row)['leftMinusRight'])
        stamp(580,737,f'차이 {gap}샘플' if lang=='ko' else f'Gap {gap} samples',292,38,WHITE)
    else:
        stamp(148,882,'dB',150,40,WHITE)
    return result


def orientation(rgb):
    # Check the exported PNG's orientation before adding any labels, in
    # addition to the two-colour GPU readback and the depth-mask centres.
    for pos,expected in (((992,189),(65,198,245)),((992,899),(255,154,62))):
        sample=rgb.getpixel(pos)
        if any(abs(a-b)>3 for a,b in zip(sample[:3],expected)):
            raise ValueError(('Orientation or colour calibration',pos,sample))


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need native bell square')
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
