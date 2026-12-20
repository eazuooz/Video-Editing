"""Episode 156. Synchronous release and winch trials at phone width."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score156 as score

FONT=Path('C:/Windows/Fonts/malgunbd.ttf')
INK='#081828'
WHITE='#fff9ed'
BLUE='#65dcff'
MINT='#80f5c8'
GOLD='#ffce67'
BAND=150


@lru_cache(None)
def font(n):
    return ImageFont.truetype(str(FONT),n)


@lru_cache(1)
def _glyphs():
    with TTFont(str(FONT),lazy=True) as face:
        return frozenset(face.getBestCmap())


def words(row,lang='ko'):
    if lang not in ('ko','en'):
        raise ValueError('Unknown language')
    def tr(ko,en):
        return ko if lang=='ko' else en
    i,v,k=row['id'],row['view'],row['clock']
    clock=tr(f'실험 시계  {k}칸  ·  60칸이 1초',f'Tick {k}  ·  60 ticks per second')
    if v==1:
        return tr('산나비 초기 개발 이야기','Early development of SANABI'),tr(
            '직접 만든 화물 실험','Our own cargo experiment'),tr(
            '흔들리는 중에 길이까지 맞춘다면?','Adjust the length during the swing?')
    if v==2:
        return tr('걸이가 어느 쪽에 있을까?','Which side is the hook on?'),tr(
            '같은 출발점  ·  두 줄 모두 3m','Same start  ·  Both lines are 3 m'),(
            tr('상자 가운데 점을 보세요','Watch the dot on each crate') if not k else
            tr('위는 오른쪽  ·  아래는 왼쪽으로','Top goes right  ·  Bottom goes left'))
    if v==3:
        return tr('걸이는 둘 다 오른쪽에','Both hooks on the right'),clock,tr(
            '흰 화살표는 진행 방향','White arrows show direction only')
    if v==4:
        return tr('내려올 때 먼저 놓으면?','Release on the downswing?'),clock,(
            tr('위는 오른쪽 아래로  ·  아래는 계속 회전','Top goes down and right  ·  Bottom swings') if k>=36 else
            tr('위쪽 상자부터 놓을 준비','Release the top one first'))
    if v==5:
        return tr('올라갈 때 놓으면?','Release on the upswing?'),clock,(
            tr('아래는 오른쪽 위로 출발','Bottom starts up and right') if k<=76 else
            tr('중심이 기준선을 통과할 때 정지','Freeze as the centre crosses the line'))
    if v==6:
        return tr('언제까지 기다릴까?','How long should we wait?'),clock,(
            tr('아래는 왼쪽으로 돌아왔어요','The bottom crate has turned back') if k>=116 else
            tr('아래쪽은 아직 줄을 잡고 있어요','The lower crate is still attached'))
    if v==7:
        return tr('처음에 줄 길이를 정하기','Choose the length at the start'),tr(
            '초기 방식  ·  잡는 순간에 따라 길이 결정','Early design  ·  Grab timing set the length'),tr(
            '같은 각도라도 출발 위치는 달라요','Same angle, different starting positions')
    if v==8:
        return tr('어느 쪽이 가장 낮은 곳을 먼저 지날까?','Which passes the low point first?'),clock,(
            tr('아래쪽이 먼저 걸이 밑을 지나가요','The lower crate passes under its hook first') if k>=45 else
            tr('걸이 바로 아래의 점선을 보세요','Watch the dashed line below the hook'))
    if v==9:
        return tr('흔들리면서 길이 바꾸기','Change the length during a swing'),tr(
            '다음 방식  ·  위아래 키로 조절','Next design  ·  Adjust with up and down'),tr(
            '실험에서는 아래쪽 줄만 감아요','Our test reels in only the lower line')
    if v==10:
        return tr('동시에 챙겨야 하는 선택','Choices to keep track of'),clock,(
            tr('어디에 걸지  ·  언제 놓을지','Where to hook  ·  When to let go') if i==30 else
            tr('여기에 얼마나 감을지도 결정','Plus how much to reel in'))
    if v==11:
        return tr('길이를 자동으로 맞춰 준다면?','What if the length adjusts for you?'),tr(
            '초록 구간  ·  5m에서 양쪽으로 15cm','Green zone  ·  Within 15 cm of 5 m'),tr(
            '자체 실험  ·  출발 조건은 같아요','Our model  ·  Same starting conditions')
    if v==12:
        return tr('놓을 시점은 두 쪽 모두 66칸','Release both at tick 66'),tr(
            '위는 그대로  ·  아래만 길이 보조','Top stays at 3 m  ·  Assistance below'),(
            tr('마름모는 예상 위치  ·  0, 25, 50, 75cm 감기','Predictions  ·  Reel in 0, 25, 50 or 75 cm') if i==38 else
            tr('위쪽 마름모는 예상 통과 위치','The diamond above predicts the crossing') if i==37 else
            tr('상자 중심이 초록 구간을 지나야 해요','The centre must cross in the green'))
    if v==13:
        return tr('네 가지 중 목표에 가장 가깝게','Closest of four predictions'),(
            clock if i==41 else tr('아래만 50cm 감기  ·  66칸에 놓기','Reel in 50 cm below  ·  Release at tick 66')),(
            tr('위는 3.81m  ·  아래는 5.07m 통과','Top crosses at 3.81 m  ·  Bottom at 5.07 m') if k>=122 else
            tr('놓은 뒤에는 조정하지 않아요','No steering after release') if k>=66 else
            tr('초록 마름모가 고른 결과','Green diamond marks the chosen prediction') if i==39 else
            tr('아래는 3m에서 2.5m로','Lower line shortens from 3 m to 2.5 m'))
    if v in (14,15):
        return tr('줄 감기와 걸이 이동','Reeling in and moving the hook'),clock,(
            tr('위는 걸이를 고정하고 줄 감기','Top  ·  Fixed hook, shorter line') if v==14 else
            tr('아래는 길이 3m를 유지하고 옆으로','Bottom  ·  Move the hook, keep all 3 m'))
    if v==16:
        return tr('감는 도중에 놓는다면?','Release while reeling in?'),tr(
            '둘 다 36칸에 놓기  ·  아래만 감기','Both release at tick 36  ·  Reel in below'),(
            tr('아래는 걸이 쪽 속도까지 더해져요','Bottom adds motion towards the hook') if k>=36 else
            tr('두 화살표를 비교하세요','Compare the two arrows'))
    if v==17:
        return tr('산나비 개발팀의 조작감 조정','Tuning the controls in SANABI'),tr(
            '개발 발표  ·  조작감 전반에 걸친 수치','Developer talk  ·  Across the controls'),tr(
            '다시 조정한 수치 500개 이상','At least 500 values readjusted')
    return tr('놓는 순간은 직접 고른다면?','When would you release?'),clock,(
        tr('위는 내려갈 때  ·  아래는 올라갈 때','Top on the way down  ·  Bottom on the way up') if k>=66 else
        tr('지금 놓을까, 기다릴까?','Let go now or wait?'))


def titles(row,lang='ko'):
    a,_,b=words(row,lang)
    return a,b


def clockline(row,lang):
    return words(row,lang)[1]


def plaques(row):
    for y in score.BASE:
        yield 32,y-77,271,y+77


def local(row,lang):
    i,v=row['id'],row['view']
    def tr(ko,en):
        return ko if lang=='ko' else en
    for j,y in enumerate(score.BASE):
        p=score.state(row,j)
        length=f"{p['length']:.2f} m"
        if v<=2:
            name=tr('걸이','Hook')
            value=tr('왼쪽','Left') if j else tr('오른쪽','Right')
        elif v in (7,8,9,10):
            name=tr('짧은 줄','Short') if j and v<=8 else tr('감기','Reel in') if j else tr('기본','Fixed')
            value=length
        elif v in (11,12,13):
            name=tr('길이 보조','Assisted') if j else tr('수동','Manual')
            inside=abs(p['x']-score.MODEL['target'])<=score.MODEL['tolerance']
            value=(tr('구간 안','Inside') if inside else tr('구간 밖','Outside')) if p['crossed'] else (
                length if p['attached'] else tr('비행 중','In flight'))
        elif v in (14,15):
            name=tr('걸이 이동','Rail') if j else tr('줄 감기','Reel in')
            distance=p['pinX'] if j else 3-p['length']
            value=f"{distance*100:.0f} cm"
        elif v==16:
            name=tr('감기','Reeling') if j else tr('고정 길이','Fixed')
            value=length if p['attached'] else tr('분리','Released')
        else:
            name=tr(f"{p['drop']}칸",f"Tick {p['drop']}")
            value=(tr('통과','Crossed') if p['crossed'] else
                   tr('매달림','Attached') if p['attached'] else tr('분리','Released'))
        yield name,151,y-28,41,(GOLD,BLUE)[j]
        yield value,151,y+30,43,WHITE


@lru_cache(maxsize=2048)
def _fit(text,maximum,limit,height):
    if set(map(ord,text))-_glyphs():
        raise ValueError(('Unsupported glyph',text))
    for size in range(maximum,36,-1):
        face=font(size)
        a,t,b,u=face.getbbox(text)
        if b-a<=limit and u-t<=height:
            return (a+b)//2,(t+u)//2,face
    raise ValueError(('Caption too wide',text))


def layout(row,lang='ko'):
    a,m,b=words(row,lang)
    result=[]
    for text,y,maxsize,color in ((a,45,49,WHITE),(m,110,43,GOLD),(b,1005,51,MINT)):
        dx,dy,face=_fit(text,maxsize,976,60)
        result.append((text,540-dx,y-dy,face,color))
    for text,x,y,size,color in local(row,lang):
        dx,dy,face=_fit(text,size,218,54)
        result.append((text,x-dx,y-dy,face,color))
    return result


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need the square lifting rig')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    draw=ImageDraw.Draw(out)
    for y in (0,1080-BAND):
        draw.rectangle((0,y,1079,y+BAND-1),fill=INK)
    for box in plaques(row):
        draw.rounded_rectangle(box,radius=14,fill=INK,outline='#345671',width=3)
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
