"""A bilingual reading guide for the 128 pilot. No annotation touches the scene."""
from functools import lru_cache
from math import hypot
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import aisle128 as model
import score128 as score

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


@lru_cache(1)
def _trials():
    return model.report()


def titles(row,lang='ko'):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    i,v,k = row['id'],row['view'],row['clock']
    if row!=score.pose(i,row['tick']):
        raise ValueError('Wrong walker frame')
    def tr(ko,en):
        return ko if lang=='ko' else en
    def distance(a=0,b=1):
        return hypot(row['xs'][a]-row['xs'][b],row['zs'][a]-row['zs'][b])
    def passed(start,count,line):
        return sum(row['xs'][j]*row['dx'][j]+row['zs'][j]*row['dz'][j]>=line-model.EPS
                   for j in range(start,start+count))
    def length(n):
        return f'{round(n,2):g} m'

    d = distance()
    diameter = 2*model.RADIUS
    lateral = abs(row['xs'][0]-row['xs'][1])
    if v==1:
        return (tr('직접 만든 두 안내 로봇','Our two guide robots'),
                tr('같은 쪽으로 비키면?','What if both step the same way?'))
    if v==2:
        return (tr('발밑 원의 반지름 30 cm','Footprint radius  ·  30 cm'),
                tr('중심 거리 60 cm 이하면 접촉','Contact at 60 cm or less between centres'))
    if v==3:
        return (tr('처음 중심 거리  ','Starting distance  ')+length(d),
                tr('각자 초속 2 m로 직진할 계획','Each plans to walk at 2 m/s'))
    if v in (4,5,6):
        head = tr('제동 없는 예측','Unbraked prediction') if v!=6 else tr('상대 운동 예측','Relative motion')
        head += tr(f'  ·  {k/model.HZ:.2f}초',f'  ·  {k/model.HZ:.2f} s')
        if v==6 and i==16:
            return head,tr('내 원을 고정하면 상대는 초속 4 m','From here the other moves at 4 m/s')
        if k==30:
            return head,tr('두 중심이 겹침  ·  최단 거리 0 m','Centres coincide  ·  Minimum 0 m')
        return head,tr('두 중심 사이  ','Between centres  ')+length(d)
    if v==7:
        return (tr('화살표마다 1초 동안 갈 거리','Where each step leads in one second'),
                tr('가리키는 쪽이 이동 방향','The arrow points the way') if i!=20
                else tr('짧아질수록 덜 이동','Shorter arrow, less distance'))
    if v==8:
        if i<23:
            return (tr('다음 걸음을 미리 검사','Check the next step first'),
                    tr('원이 닿는 직진 후보는 제외','Rule out a step that makes contact'))
        return (tr('둘 다 직진만 시도','Both try to go straight'),
                tr('멈춤  ·  중심 거리 약 ','Stopped  ·  Centres about ') + length(d) if k==20 else
                tr('두 중심 사이  ','Between centres  ')+length(d))
    if v==9:
        return (tr(f'{k}번째 눈금  ·  둘 다 멈춤',f'Tick {k}  ·  Both stopped'),
                tr(f'중심 거리 약 {length(d)}  ·  통과 0명',f'About {length(d)} apart  ·  None through'))
    if v==10:
        room = _trials()['aisle']['oneSideRoom']
        return (tr('길 폭 1.8 m  ·  옆 간격 목표 1 m','1.8 m aisle  ·  Aim for a 1 m gap'),
                tr('혼자 옆으로 갈 수 있는 한계  ','One can only move sideways  ')+length(room)
                if i!=30 else tr('50 cm씩 나눠서 이동','Split the step  ·  50 cm each'))
    if v==11:
        return (tr('자기 오른쪽은 서로 반대','Their right sides point opposite ways'),
                tr('두 중심의 옆 간격  ','Sideways separation  ')+length(lateral))
    if v==12:
        gap = round(100*(d-diameter))
        return (tr(f'중심 거리 {length(d)}  ·  지름 60 cm',
                   f'Centres {length(d)} apart  ·  Diameter 60 cm'),
                tr(f'가장자리 사이 {gap} cm',f'{gap} cm between the edges'))
    if v==13:
        return (tr('네 방향에서 동시에 출발','Four directions  ·  Same start'),
                tr('한 줄에 12명  ·  모두 48명','Four lines of 12  ·  48 walkers'))
    if v==14:
        if i==39:
            return (tr('앞뒤 간격 2 m  ·  같은 걸음','2 m spacing  ·  Same pace'),
                    tr('네 줄 모두 같은 시각에 출발','All four lines start together'))
        through = passed(0,48,model.GATE)
        near = _trials()['crossings']['right']['minCentreDistance']
        return (tr('각자 오른쪽으로 50 cm','50 cm to each walker’s right') if i==40 else
                tr(f'최소 중심 거리 약 {near:.3f} m',f'Closest centres  ·  About {near:.3f} m'),
                tr(f'이번 배치  ·  통과 {through}명  ·  접촉 0쌍',
                   f'This run  ·  {through} through  ·  No contact'))
    if v==15:
        return (tr('같은 길  ·  출발 시각만 변경','Same paths  ·  Change the start time'),
                tr('가로 두 줄만 6눈금 늦게  ·  0.1초','Horizontal lines  ·  6 ticks later, 0.1 s'))
    if v==16:
        if i<=46:
            gap = distance(0,36)
            suffix = tr('  ·  겹침','  ·  Overlap') if gap<diameter else ''
            return (tr(f'{k}번째 눈금  ·  0번과 36번',f'Tick {k}  ·  Walkers 0 and 36'),
                    tr(f'중심 거리 약 {gap:.3f} m',f'Centres about {gap:.3f} m apart')+suffix)
        contacts = sum(t<=k for t,_,_ in score.contacts(6))
        return (tr('접촉해도 예측 경로는 그대로','Keep the paths after contact'),
                tr(f'접촉한 쌍  ·  누적 {contacts}쌍',f'Pairs in contact so far  ·  {contacts}'))
    if v==17:
        return (tr('처음 위치로 돌아가 볼게요','Back to the starting positions'),
                tr('둘은 서로 마주 보는 중','The two face each other'))
    if v==18:
        # Use current positions. After a reversal, velocity and side differ.
        x = row['xs'][0]
        side = tr('오른쪽','right') if x>0 else tr('왼쪽','left') if x<0 else tr('중앙','centre')
        return (tr(f'둘 다 화면 {side}',f'Both on screen {side}'),
                tr('앞으로 간 거리  ','Forward progress each  ')+length(1+row['zs'][0]))
    if v==19:
        top = tr('위  ·  화면 기준','Top  ·  Screen right')
        bottom = tr('아래  ·  각자 오른쪽','Bottom  ·  Own right')
        if k==60:
            top += tr(f'    통과 {passed(0,2,1)}명',f'    {passed(0,2,1)} through')
            bottom += tr(f'    통과 {passed(2,2,1)}명',f'    {passed(2,2,1)} through')
        return top,bottom
    if v==20:
        deficit = round((2*diameter-model.NARROW)*100)
        return (tr('길 폭 100 cm  ·  두 지름 합 120 cm','100 cm aisle  ·  Diameters total 120 cm'),
                tr(f'나란히 서려면 {deficit} cm 부족',f'{deficit} cm too narrow side by side') if i!=59
                else tr(f'옆 간격은 최대 {round(100*lateral)} cm',f'Only {round(100*lateral)} cm between centres sideways'))
    if k<60:
        status = tr('노랑은 입구 옆에서 대기','Yellow waits beside the entrance')
    elif k<84:
        status = tr('파랑이 나온 뒤 바깥에서 자리 이동','Step aside outside the clear aisle')
    elif k<144:
        status = tr('이제 노랑이 지나갈 차례','Now yellow can go through')
    else:
        status = tr(f'접촉 없이 {passed(0,2,1)}명 통과',f'{passed(0,2,1)} through without contact')
    return tr('폭 1 m  ·  한 번에 한 명씩','1 m aisle  ·  One at a time'),status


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
        tone = CORAL if row['view'] in (5,16,20) else MINT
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
