"""Two observer panels. All words sit on the rails of the original plaza."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score148 as score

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
    ('같은 광장  ·  두 관찰자','One plaza, two observers'),
    ('상대가 바뀔 때마다 검사','Check each pair of objects'),
    ('물체에 소속을 붙이기','Give each object a group'),
    ('보이기  ·  막기  ·  조준하기','See, block, target'),
    ('첫 시도  ·  모습만 숨기기','First try  ·  Hide the vehicles'),
    ('빈 길을 달려 보면?','Is this lane really clear?'),
    ('분홍 차의 위치를 비교하세요','Find Pink on the lower screen'),
    ('세 가지 모두 소속 확인','Check groups for all three rules'),
    ('같은 길로 다시 출발','Try the same route again'),
    ('같은 별실  ·  파랑과 노랑','Blue and Gold in the same room'),
    ('별실과 광장  ·  노랑과 분홍','Gold and Pink in separate groups'),
    ('줄무늬 발판  ·  광장 소속','Striped pad  ·  Plaza only'),
    ('신호탑  ·  두 곳에 모두 소속','Beacon  ·  Both groups'),
    ('초록 깃발  ·  별실 소속','Green flag  ·  Room only'),
    ('두 탐사차를 광장으로','Bring the two rovers back'),
    ('채널  ·  만나는 사람 나누기','Channels  ·  Who can meet?'),
    ('위상  ·  퀘스트가 바꾼 풍경','Phasing  ·  Who sees the flag?'),
    ('소속을 되돌리면?','What if we restore the groups?'),
)


def words(row,lang):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    def tr(ko,en):
        return ko if lang=='ko' else en
    v,i,t,m=row['view'],row['id'],row['clock'],row['mode']
    r=score.expected(row)
    split=m in (1,2)
    head=HEADINGS[v-1][lang=='en']
    sub=tr('자체 실험   ·   왼쪽은 허용 여부','Our test  ·  Checks show permissions')
    if row['drive'] and not row['aim']:
        sub=tr('위쪽 자  ·  노랑은 명령, 파랑은 실제 위치','Top ruler  ·  Yellow command, blue position')
    elif row['aim']:
        sub=tr('조준 시도   ·   노랑은 성공, 빨강은 실패','Target test  ·  Yellow yes, red no')
    elif v in (1,2,3):
        sub=tr('자체 실험   ·   흰 모서리는 검사 대상','Our test  ·  White corners mark the object')
    if v==1:
        tip=tr('위는 파란 차, 아래는 분홍 차','Blue above, Pink below') if not split else tr(
            '두 탐사차만 별실로','Only Blue and Gold enter the room')
    elif v==2:
        tip=(tr('파랑과 분홍, 서로를 검사','Blue and Pink check each other'),
             tr('두 차가 노란 차를 검사','Both check Gold'),
             tr('이번에는 신호탑을 검사','Now check the beacon'))[i%3]
    elif v==3:
        tip=tr('세 차는 모두 광장에 있어요','All three vehicles share the plaza')
    elif v==4:
        tip=tr('두 화면에서 모두 보여요','Visible on both screens') if i==12 else (
            tr('조준도 가능해요','Each can target the other') if i==14 else
            tr('앞면이 닿아 멈춰요','The bumpers meet') if r['blocked'] else
            tr('파란 차가 출발해요','Blue sets off'))
    elif v==5:
        tip=tr('파랑과 노랑이 함께 이동할 차례','Blue and Gold are about to switch') if not split else tr(
            '서로 안 보여도 막기와 조준은 켜짐','Hidden, but blocking and aiming remain')
    elif v in (6,7):
        tip=(tr('빈자리에 조준 고리가 떠요','A targeting ring in an empty lane') if row['aim'] else
             tr('빨간 선에 멈춘 파란 차','Blue stops at the red line') if r['blocked'] else
             tr('위쪽에 분홍 차가 안 보여요','Pink is hidden above'))
    elif v==8:
        tip=tr('모습만 숨긴 상태','Only the image is filtered') if m==1 else tr(
            '양쪽 모두 막기와 조준이 꺼져요','Neither side blocks or targets the other')
    elif v==9:
        tip=(tr('같은 자리인데도 지나가요','Same spot, no collision') if t>=75 else
             tr('앞면이 멈췄던 눈금을 지나가요','Blue passes the old stop') if t>48 else
             tr('이번에는 막기 꺼짐','This time, no blocking'))
    elif v==10:
        tip=tr('아래는 노란 차가 보는 화면','Gold is the lower observer now') if i<32 else tr(
            '두 차가 서로 조준해요','Both rovers can lock on')
    elif v==11:
        tip=tr('아래는 다시 분홍 차의 화면','Pink is back below') if i==33 else tr(
            '서로 조준할 수 없어요','No lock in either direction')
    elif v==12:
        tip=tr('같은 발판이 양쪽에 보여요','Both see the same pad') if not split else tr(
            '광장에 남아 아래에서만 보여요','The pad stays with Pink in the plaza')
    elif v==13:
        tip=tr('양쪽에서 보이는 신호탑','Both see the beacon') if not row['aim'] else tr(
            '같은 탑에 고리가 두 곳 모두 떠요','Both lock onto the same beacon')
    elif v==14:
        tip=tr('보여도 원래 조준할 수 없어요','Visible, but never a valid target')
    elif v==15:
        tip=tr('지금은 다른 소속','Still apart') if split else tr(
            '다시 만나고 조준도 돼요','Visible and targetable again')
    elif v==16:
        tip=(tr('같은 자리에서도 만나지 않아요','Same coordinates, separate groups') if r['coincident']
             else tr('분홍 차 자리로 파란 차 이동','Move Blue to Pink’s spot') if split
             else tr('같은 광장에서 출발','Start together in the plaza'))
    elif v==17:
        tip=tr('완료한 두 차만 별실로','Only the two finishers enter the room') if split else tr(
            '퀘스트를 마치기 전','Before finishing the quest')
    else:
        tip=tr('위쪽에만 초록 깃발','Only Blue’s screen shows the flag') if split else tr(
            '깃발은 사라지고 길과 상자는 그대로','The flag goes away. The road and crate stay.')
    return head,sub,tip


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
    ko=lang=='ko'
    cars=('파랑','노랑','분홍','발판','탑','깃발') if ko else ('Blue','Gold','Pink','Pad','Tower','Flag')
    colors=('#87caff','#ffcf69','#ffacc9')
    r=score.expected(row)
    for j,y in enumerate(score.BASE):
        v,k=row['viewers'][j],row['targets'][j]
        outside=r['groups'][v]==1
        room=('광장' if outside else '별실') if ko else ('Plaza' if outside else 'Room')
        place(cars[v]+' '+room,150,y-133,40,colors[v],216,52)
        place(('대상 ' if ko else 'To ')+cars[k],150,y-74,39,WHITE,210,50)
        for a,text in enumerate(('보임','막음','조준') if ko else ('See','Block','Aim')):
            place(text,177,y-16+62*a,40,WHITE,139,48)
    return labels


def orientation(rgb,row):
    r=score.expected(row)
    for j,y in enumerate(score.BASE):
        v=row['viewers'][j]
        expected=(31,67,86) if r['groups'][v]==1 else (80,57,103)
        if any(abs(a-b)>2 for a,b in zip(rgb.getpixel((49,y-133))[:3],expected)):
            raise ValueError(('Wrong plaza, orientation or colour',row['id'],j))


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need a square native plaza')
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
