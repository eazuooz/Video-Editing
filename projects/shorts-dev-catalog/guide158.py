"""Guide rails and bay labels for an original warehouse tank experiment."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score158 as score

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
    ('옆으로 길던 상자가 섰다?','How did the box stand up?'),
    ('창고 실험  ·  고정된 받침 네 개','Our tank  ·  Four fixed supports'),
    ('상자 크기를 정하는 세 방향','Three dimensions of a box'),
    ('옆에서 본 몸체 단면','Tank section from the side'),
    ('높이와 길이만 맞바꾸면?','Swap height and length'),
    ('부피도 바뀌었을까?','Did the volume change?'),
    ('짧은 밑면에 모두 닿을까?','Will all four pads still touch?'),
    ('같은 받침  ·  다른 옆모습','Same supports, different profiles'),
    ('낯선 모양에서 얻은 아이디어','An idea from an odd shape'),
    ('우연히 얻은 모양의 새 역할','A new role for an accidental shape'),
    ('어떤 실수였을까?','What went wrong?'),
    ('이번엔 통째로 돌리기','Rotate the whole tank'),
    ('몸체만 보고 맞힐 수 있을까?','Can you tell the bodies apart?'),
    ('앞마개를 드러내면?','Now reveal the front cap'),
    ('앞쪽을 감싼 주황색 띠','Orange band near the front'),
    ('받침과 체결점은 맞을까?','Do the mounts line up?'),
    ('닿는 것과 맞는 것의 차이','Touching versus lining up'),
    ('같은 옆모습  ·  두 가지 원인','One profile, two possible causes'),
)


def words(row,lang):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    def tr(ko,en):
        return ko if lang=='ko' else en
    i,v,t=row['id'],row['view'],row['clock']
    head=HEADINGS[v-1][lang=='en']
    sub=tr('자체 실험  ·  창고 탱크','Our test  ·  Storage tank')
    if v==1:
        tip=tr('먼저 옆모습만 볼게요','Start with just the profile')
    elif v==2:
        tip=tr('오른쪽이 탱크 앞쪽','The tank faces right') if i==6 else tr(
            '흰 고리로 받침 중심을 투시','Rings reveal hidden support centres')
    elif v==3:
        sub=tr('상자 몸체  ·  마개 제외','Box only  ·  Cap excluded')
        tip=(tr('파랑  ·  폭 3 m','Blue  ·  Width 3 m'),
             tr('노랑  ·  높이 2 m','Yellow  ·  Height 2 m'),
             tr('빨강  ·  길이 6 m','Red  ·  Length 6 m'))[row['axis']-1]
    elif v in (4,5):
        sub=tr('한 칸은 가로세로 1 m','Each square is 1 m on a side')
        tip=tr('길이 6 m  ·  높이 2 m','Length 6 m  ·  Height 2 m') if t<60 or v==4 else tr(
            '길이 2 m  ·  높이 6 m','Length 2 m  ·  Height 6 m')
    elif v==6:
        sub=tr('폭 × 높이 × 길이  ·  단위 m','Width × height × length in metres')
        tip=tr('어느 쪽이 더 클까요?','Which one is bigger?') if i==18 else tr(
            '둘 다 36세제곱미터','Both are 36 cubic metres')
    elif v==7:
        sub=tr('흰 고리  ·  가려진 중심까지 표시','Rings reveal all support centres')
        tip=tr('짧은 쪽에도 받침 네 개가 닿아요','Four pads still touch the short base')
    elif v==8:
        sub=tr('앞마개를 제외한 옆모습','Side view without the cap')
        tip=tr('긴 치수가 위로 갔어요','The long dimension now runs up')
    elif v in (9,10):
        sub=tr('제작진의 회고  ·  그림은 자체 모형','Developer story  ·  Our own model')
        tip=tr('낯선 모양을 그대로 살렸어요','They kept the unusual shape') if v==9 else tr(
            '실수에서 새 아이디어로','A mistake led to a new idea')
    elif v==11:
        sub=tr('제작진도 원인은 불확실','The developers were unsure')
        tip=tr('둘 다 가능한 모양이에요','Both can give this shape')
    elif v==12:
        a=abs(round(score.expected(row)['vessels'][0]['angle']))
        sub=tr('폭 3 m  ·  높이 2 m  ·  길이 6 m 고정','Local size stays at 3 × 2 × 6 m')
        tip=tr('먼저 들어 올리기','Lift clear of the supports') if i==36 else (
            tr(f'돌아간 각도  {a}도',f'Rotation  {a} degrees') if i==37 else tr(
                '같은 받침에 내려놓기','Lower onto the same supports'))
    elif v==13:
        sub=tr('본체만  ·  같은 배율','Body only  ·  Same scale')
        tip=tr('가로 2 m  ·  위로 6 m','2 m across  ·  6 m up')
    elif v==14:
        tip=tr('마개를 보기 전','Before revealing the cap') if not row['detail'] else tr(
            '왼쪽은 옆으로  ·  오른쪽은 위로','Left points right  ·  Right points up')
    elif v==15:
        tip=tr('띠가 꼭대기로 따라갔어요','The band follows the cap to the top')
    elif v in (16,17):
        sub=tr('흰 고리  ·  받침 중심을 투시','Rings show the support centres') if row['marks']==1 else tr(
            '흰 고리는 받침  ·  점은 체결점','Rings for supports, dots for mounts')
        tip=(tr('네 받침은 같은 자리','Four supports in the same places') if row['marks']==1 else
             tr('왼쪽은 네 점이 모두 일치','All four mounts line up on the left') if v==16 else
             tr('오른쪽은 네 곳에 닿아도 일치 0개','Right  ·  Four contacts, zero matches'))
    else:
        tip=tr('윤곽만으로 원인은 알 수 없어요','The outline alone cannot tell us why') if not row['detail'] else tr(
            '상자 모양은 같아도 앞은 달라요','Same box shape, different front')
    return head,sub,tip


def bays(row,lang):
    if len(row['modes'])==1:
        return ()
    if row['view']==6:
        return ('3 × 2 × 6','3 × 6 × 2')
    if row['view']==11:
        return ('치수 순서?','회전?') if lang=='ko' else ('Size order?','Rotation?')
    labels=('원래 모양','치수 교환','통째 회전') if lang=='ko' else ('Original','Swapped','Rotated')
    return tuple(labels[k] for k in row['modes'])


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
    for j,s in enumerate(bays(row,lang)):
        place(s,score.CENTRES[j],201,44,GOLD if row['selected']==j+1 else WHITE,404,56)
    return labels


def orientation(rgb,row):
    for point,color in (((48,177),(91,216,240)),((1032,906),(255,135,70))):
        if any(abs(a-b)>2 for a,b in zip(rgb.getpixel(point)[:3],color)):
            raise ValueError(('Wrong warehouse orientation or colour',row['id'],point))


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need a square warehouse')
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
