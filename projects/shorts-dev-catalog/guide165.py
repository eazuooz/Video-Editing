"""Bilingual guide for the articulated sleeve bench."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score165 as score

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


HEADINGS=(
    ('손을 제자리에 두려면?','Keep the hand in place'),
    ('어깨가 가까워지면','When the shoulder moves closer'),
    ('팔이 닿지 않는다면?','What if the target is too far?'),
    ('몸통의 높이만 바꿔요','Change just the torso height'),
    ('눈썹과 입만 움직이면?','Move just the brows and mouth'),
    ('조절 장치를 한데 모으면','Group the controls'),
    ('위팔을 들어 올리면?','Lift the upper arm'),
    ('옷을 뼈에 연결하기','Attach clothing to bones'),
    ('팔꿈치의 점은 어디에 붙일까?','What drives a point at the elbow?'),
    ('두 뼈의 영향을 절반씩','Half the influence from each bone'),
    ('소매 끝의 두 점','Two points near the cuff'),
    ('끝점 하나가 위팔에 붙으면?','One point on the wrong bone'),
    ('한 점의 연결만 고치기','Fix a single connection'),
    ('같은 리그  ·  다른 연기','Same rig, different acting'),
    ('망설였다가 따라잡기','A pause, then catch up'),
    ('무릎을 따로 옮기면?','Move the knee on its own'),
    ('팔과 다리를 모듈로 조립','Connect arm and leg modules'),
    ('손은 고정  ·  소매는 팔을 따라','Hand stays put, sleeve follows'),
)


def words(row,lang):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    def tr(ko,en):
        return ko if lang=='ko' else en
    i,v,t=row['id'],row['view'],row['clock']
    head=HEADINGS[v-1][lang=='en']
    state=score.expected(row)
    arms=state['arms']
    f=arms[0] if arms else None
    sub=tr('직접 만든 팔  ·  파랑은 위팔','Our model  ·  Blue upper arm')
    if v==1:
        tip=tr('오른쪽 고리가 손의 목표','Ring on the right  ·  Hand target')
    elif v==2:
        sub=tr('위팔 40 cm  ·  아래팔 40 cm','Upper arm 40 cm  ·  Forearm 40 cm')
        tip=tr('어깨 16 cm 이동  ·  팔꿈치 24 cm 아래','Shoulder 16 cm right  ·  Elbow 24 cm down')
    elif v==3:
        sub=tr('길이를 고정한 팔  ·  최대 80 cm','Fixed lengths  ·  Reach up to 80 cm')
        tip=tr(f"목표까지 {f['miss']:.1f} cm 부족",f"Short of target by {f['miss']:.1f} cm")
    elif v in (4,5,6):
        sub=tr('파랑은 높이  ·  노랑은 눈썹  ·  초록은 입',
               'Blue height  ·  Gold brows  ·  Green mouth')
        if v==4:
            tip=tr('몸통을 누르기','Squash the body') if i==12 else tr('위로 길게 펴기','Stretch it upward')
        elif v==5:
            tip=tr('눈은 제자리에','The eyes stay still') if i==15 else tr(
                '눈썹 기울기','Brow tilt') if i==16 else tr('입꼬리 높이','Mouth corners')
        else:
            tip=tr('움직임을 조절하는 장치','Controls for movement') if i==18 else tr(
                '리그  ·  조절 장치의 묶음','Rig  ·  Set of controls') if i==19 else tr(
                '리깅  ·  장치를 만드는 일','Rigging  ·  Building the controls')
    elif v==7:
        sub=tr('파랑은 위팔  ·  노랑은 아래팔','Blue upper arm  ·  Gold forearm')
        tip=tr('손 고정 해제  ·  팔꿈치는 편 채로','Hand released  ·  Elbow stays straight')
    elif v in (8,9):
        sub=tr('소매 위로 뼈의 위치 표시','Bone overlay on the sleeve')
        tip=tr('소매를 입힌 모형','The model in a sleeve') if i==24 else tr(
            '뼈와 표면의 점을 잇는 스키닝','Skinning links vertices to bones') if v==8 else tr(
            '스켈레탈 메시  ·  뼈가 움직이는 표면','Skeletal mesh  ·  Moved by bones') if i<29 else tr(
            '팔꿈치의 두 점에 주목','Watch the two elbow points')
    elif v==10:
        sub=tr('위팔 50%  ·  아래팔 50%','Upper arm 50%  ·  Forearm 50%')
        tip=tr(f"두 점 사이  {f['seam']:.1f} cm",f"Gap  {f['seam']:.1f} cm")
    elif v in (11,12,13):
        sub=tr('빨간 점만 위팔을 따라가요','Only the red point follows the upper arm') if row['modes'][0]==4 else tr(
            '두 점 모두 아래팔을 따라가요','Both points follow the forearm')
        tip=tr(f"표시한 모서리  {f['cuff']:.1f} cm",f"Marked edge  {f['cuff']:.1f} cm")
    elif v in (14,15):
        sub=tr('같은 뼈와 소매  ·  다른 시작 시간','Same bones and sleeve, different timing')
        tip=tr('리거  ·  장치를 설계','Rigger  ·  Builds the rig') if i==42 else tr(
            '애니메이터  ·  동작을 연출','Animator  ·  Performs with the rig') if i==43 else tr(
            f'시작 후 {t/60:.2f}초',f'Elapsed  {t/60:.2f} s')
    elif v==16:
        sub=tr('별도 실험  ·  두 끝을 고정','Separate rig  ·  Both ends fixed')
        tip=tr('무릎을 옆으로  ·  막대 길이도 증가','Knee moves out  ·  Links get longer')
    elif v==17:
        sub=tr('조립 원리를 설명하는 자체 모형','Our diagram of modular assembly')
        tip=tr('고리에 맞춰 연결','Line up the sockets') if i<53 else tr(
            '언리얼에도 모듈 조립 도구가 있어요','Unreal also has modular rig tools')
    else:
        sub=tr('손 목표와 소매 연결을 함께','Hand target and skinning together')
        tip=tr('손 위치에 맞춰 팔꿈치를 접어요','Bend to keep the hand in place') if i<56 else tr(
            '옷의 점들은 연결된 뼈를 따라요','Cloth points follow their bones')
    return head,sub,tip


def baylabels(row,lang):
    if row['view'] in (14,15):
        arms=score.expected(row)['arms']
        words=('바로','잠시 뒤') if lang=='ko' else ('Start now','Wait first')
        return [(f"{word}   {arms[j]['bend']:.0f}°",275+530*j,290) for j,word in enumerate(words)]
    if row['view']==17:
        a,b=('팔','다리') if lang=='ko' else ('Arm','Leg')
        return [(a,295,211),(b,792,211)]
    return []


def titles(row,lang='ko'):
    a,_,b=words(row,lang)
    return a,b


@lru_cache(2048)
def _fit(text,maximum,limit,height):
    if set(map(ord,text))-_glyphs():
        raise ValueError(('Unsupported glyph',text))
    for size in range(maximum,36,-1):
        face=font(size)
        x0,y0,x1,y1=face.getbbox(text)
        if x1-x0<=limit and y1-y0<=height:
            return -(x0+x1)//2,-(y0+y1)//2,face
    raise ValueError(('Text too wide',text))


def layout(row,lang):
    head,sub,tip=words(row,lang)
    labels=[]
    def place(s,x,y,size,color,limit=994,height=62):
        dx,dy,face=_fit(s,size,limit,height)
        labels.append((s,x+dx,y+dy,face,color))
    place(head,540,47,51,WHITE)
    place(sub,540,111,42,GOLD)
    place(tip,540,1005,52,MINT)
    for s,x,y in baylabels(row,lang):
        place(s,x,y,45,WHITE,416,58)
    return labels


def orientation(rgb,row):
    for point,color in (((48,177),(91,216,240)),((1032,906),(255,135,70))):
        if any(abs(a-b)>2 for a,b in zip(rgb.getpixel(point)[:3],color)):
            raise ValueError(('Wrong arm lab orientation or colour',row['id'],point))


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need a square arm lab')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    orientation(out,row)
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
