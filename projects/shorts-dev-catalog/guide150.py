"""Episode 150. Two rows of pontoons. Keep labels outside the apparatus."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score150 as score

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
    time=tr(f'실험 시계  {k/60:.2f}초',f'Experiment  {k/60:.2f} s')
    if v==1:
        return tr('붙어 보이면 한 덩어리일까?','Does touching make one body?'),tr(
            '자체 실험  ·  위에서 본 받침대','Our dry test bench from above'),tr(
            '왼쪽부터 노랑, 주황, 파랑','From left to right, yellow, orange and blue')
    if v==2:
        return tr('닿는 것과 용접하는 것','Contact and welding'),tr(
            '두 면이 닿아도 고정은 별개','Touching faces are still separate here'),(
            tr('아래만 초록 막대로 고정','Green bars weld the lower set') if i==8 else
            tr('회색 판의 끝을 보세요','Look where the grey tips meet'))
    if v==3:
        return tr('노란 조각만 앞으로 밀면?','Push just the yellow piece'),(
            tr('출발 전에 판부터 빼요','Retract the tips before moving') if i==9 else time),(
            tr('아래는 파랑도 함께 전진','Blue moves too in the lower test') if k else
            tr('세 선로는 서로 나란해요','Three parallel tracks'))
    if v==4:
        return tr('이번엔 회전판 위에서','Now on the turntable'),tr(
            '다시 출발  ·  위에서 본 모습','Fresh start  ·  View from above'),tr(
            '흰 세모가 가리키는 쪽을 보세요','Watch which way the white triangles point')
    if v==5:
        return tr('노랑이 속한 덩어리를 회전','Turn the body that includes yellow'),time,tr(
            '오른쪽 눈금  ·  양 끝의 방향 차이','Right dial  ·  Difference in headings')
    if v==6:
        return tr('거리와 방향을 함께 확인','Compare distance and direction'),tr(
            '두 실험 모두 양 끝 중심 사이 2m','Both sets  ·  End centres 2 m apart'),tr(
            '아래는 세모 셋이 같은 방향','All three point the same way below')
    if v==7:
        return tr('똑같이 밀어 보려면?','What if we give both the same push?'),tr(
            '다시 선로 위  ·  마찰은 무시','Back on the tracks  ·  No friction'),tr(
            '상자를 포함해 한 조각에 1kg','Each piece with its cargo weighs 1 kg')
    if v==8:
        return tr('같은 충격량으로 한 번씩','One equal push in each test'),time,(
            tr('선로를 따라 곧장 전진  ·  회전 없음','Tracks keep the pieces from turning') if k==0 else
            tr('노랑이 간 거리를 왼쪽 자로 재요','Left ruler  ·  Distance travelled by yellow'))
    if v==9:
        return tr('반 초 뒤 화면 정지','Pause after half a second'),tr(
            '위는 초속 3m  ·  아래는 초속 1m','Top 3 m/s  ·  Bottom 1 m/s'),tr(
            '질량이 세 배면 속도는 삼 분의 일','Triple the mass, one third the speed')
    if v==10:
        return tr('한 조각만 고정하면?','Clamp just one piece?'),tr(
            '앞에서 본 실험대  ·  중심 높이 2m','Front view  ·  Centres 2 m high'),(
            tr('아래에만 왼쪽 기둥을 달아요','Add a post on the lower left only') if i>=31 else
            tr('두 줄 모두 세 조각을 용접','Both sets have welded joints'))
    if v==11:
        return tr('받침을 동시에 내리면?','Lower all the supports together'),time,(
            tr('오른쪽 자  ·  파랑이 떨어진 거리','Right ruler  ·  How far blue fell') if not k else
            tr('왼쪽을 잡은 아래쪽은 그대로','The clamped set stays up'))
    if v==12:
        return tr('파랑이 왜 안 떨어질까?','What holds blue up?'),tr(
            '아래쪽 연결을 따라가세요','Trace the lower set of links'),(
            tr('파랑부터 시작','Start at blue') if i==36 else
            tr('주황을 거쳐서','Through orange') if i==37 else
            tr('고정된 노랑까지','To the clamped yellow piece'))
    if v==13:
        return tr('이제 왼쪽은 둘 다 고정','Both left ends clamped'),tr(
            '다시 받침 위  ·  중심 높이 2m','On the supports again  ·  Centres 2 m high'),(
            tr('위쪽의 주황과 파랑 사이를 끊어요','Cut between orange and blue up top') if i==41 else
            tr('파랑 옆의 연결에 주목','Watch the joint next to blue'))
    if v==14:
        return tr('위쪽만 한 군데 끊고 낙하 시험','Drop test  ·  One cut up top'),time,(
            tr('빨간 표시가 끊은 자리','Red cross marks the cut') if not k else
            tr('위쪽 파랑만 떨어져요','Only the top blue piece drops'))
    if v==15:
        return tr('같은 곳을 끊고도 버티려면?','Could blue stay up with the same cut?'),tr(
            '반 초 뒤  ·  바닥에 닿기 전','Half a second later  ·  Still above the base'),tr(
            '파랑에서 기둥까지 다른 길은?','Is there another path from blue to the post?')
    if v==16:
        return tr('양 끝을 직접 이으면?','What if we join the ends directly?'),tr(
            '다시 받침 위  ·  두 줄 모두 복구','On the supports  ·  Both sets restored'),(
            tr('아래만 뒤쪽에 막대를 더해요','Extra bar at the back below') if i>=49 else
            tr('끊은 자리를 다시 이어요','Restore the missing joint'))
    if v==17:
        return tr('이번엔 두 줄 모두 같은 곳 절단','The same cut in both sets'),time,(
            tr('빨간 표시 두 곳을 보세요','Check both red crosses') if not k else
            tr('아래쪽 파랑은 그대로','The bottom blue piece stays up'))
    return tr('고정된 조각까지 이어진 길','A path to the clamped piece'),tr(
        '반 초 뒤  ·  아래쪽을 따라가세요','After half a second  ·  Follow the lower set'),(
        tr('파랑에서 출발','Start at blue') if i==54 else
        tr('뒤쪽 막대를 따라서','Along the rear bar') if i==55 else
        tr('주황을 거치지 않고 노랑까지','Straight to yellow, bypassing orange'))


def titles(row,lang='ko'):
    a,_,b=words(row,lang)
    return a,b


def clockline(row,lang):
    return words(row,lang)[1]


def plaques(row):
    for y in score.BASE:
        yield 32,y-77,271,y+77


def local(row,lang):
    ko=lang=='ko'
    i,v=row['id'],row['view']
    for j,y in enumerate(score.BASE):
        p=score.state(row,j)
        if v<=2:
            name=('용접','Welded') if p['links'] else ('맞닿음','Touching') if p['tips']==1 else ('따로','Loose')
            value=('한 덩어리','One body') if p['links'] else ('세 조각','3 bodies')
        elif v<=6 or v in (8,9):
            name=('용접','Welded') if p['links'] else ('따로','Loose')
            if 4<=v<=6:
                name=('방향 차이','Angle gap')
                deg=score.reading(row,j)
                value=(f'{deg:g}도',f'{deg:g}°')
            else:
                val=f"{p['z'][0]:.2f} m"
                value=(val,val)
        elif v==7:
            name=('함께','Joined') if j else ('혼자','Alone')
            value=(f"{p['mass']} kg",)*2
        else:
            if v<=12:
                name=('고정','Clamped') if p['held'] else ('고정 없음','Free')
            elif v<=15:
                name=('절단','Cut') if not p['links']&2 else ('연결','Intact')
            else:
                name=('뒷막대','Rear bar') if p['links']&4 else ('기본','Standard')
            if v in (10,13,16):
                value=(f"{p['links'].bit_count()}개 연결",f"{p['links'].bit_count()} links") if p['links']!=1 else ('1개 연결','1 link')
            else:
                value=(f"{score.reading(row,j):.2f} m",)*2
        yield name[not ko],151,y-28,41,(BLUE,MINT)[j]
        yield value[not ko],151,y+30,43,WHITE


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
        raise ValueError('Need the square dry bench')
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
