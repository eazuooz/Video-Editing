"""External measured captions and projected centre names on a native Unity relief."""
from math import cos,radians,sin,sqrt
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score138 as score
import atlas138 as model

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


def words(row,lang='ko'):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    def tr(ko,en):
        return ko if lang=='ko' else en
    i,v,k=row['id'],row['view'],row['clock']
    r=score.snapshot(v,k)
    if v==1:
        return (tr('작은 언덕 지도','A miniature hill map'),
                tr('흰 선은 경계  ·  금빛 선은 길','White borders  ·  Gold roads') if i!=4 else
                tr('가운데 우회로를 민트색으로 표시','Mint marks the detour'),
                tr('시작 숫자 332','Starting number 332'))
    if v==2:
        a=r['attempt']
        distance=a['distance2']
        if distance is None:
            measure=tr('첫 후보','First candidate')
        else:
            d=f'{sqrt(distance):.2f}'
            name='ABCDE'[a['nearest']]
            measure=tr(f'가장 가까운 {name}까지  {d}m',f'Nearest point {name}  ·  {d} m')
        verdict=tr('확인 중','Checking')
        if r['resolved']:
            verdict=tr('채택','Keep') if a['accepted'] else tr('너무 가까워 제외','Too close')
        return (tr('점 사이는 최소 5m','At least 5 m between points'),measure,
                verdict+tr(f'   ·   남은 점 {len(r["sites"])}개',f'   ·   {len(r["sites"])} kept'))
    if v==3:
        count=sum(j>=0 for j in r['owner'])
        return (tr('가장 가까운 점은?','Which point is closest?'),
                tr('한 칸은 가로세로 1m','Each square is 1 m by 1 m'),
                tr(f'색이 닿은 칸  {count} / 315',f'Squares reached  {count} / 315'))
    if v in (4,5):
        q=model.query(score.ORIGIN,score.WORLD['phase'],r['bend'])[0]/model.SCALE
        left,right=q-3,12-q
        mark='C' if left<right else 'A'
        tie=left==right
        return (tr('흰 칸 고정  ·  노란 점에서 측정','Tile fixed  ·  Measure from yellow dot'),
                f'C   {left:.2f} m      /      A   {right:.2f} m',
                tr('동점이라 먼저 놓인 A','Tie goes to A, placed first') if tie else
                tr(f'흰 칸은 {mark} 구역',f'White square belongs to {mark}'))
    if v==6:
        count=sum(a!=b for a,b in zip(r['owner'],score.WORLD['straight']['owner']))
        return (tr('다섯 중심은 그대로','Five fixed centres'),
                tr('달라진 칸에 흰 마름모','White diamonds mark changed squares'),
                tr(f'주인이 바뀐 칸  {count} / 315',f'Squares reassigned  {count} / 315'))
    if v in (7,8):
        if row['blocked']>=0:
            text=tr('B도 습지여야 해서 막힘','B needs a marsh  ·  No choice left')
        elif row['zones'][0]<0:
            text=tr('A의 선택 취소','Undo A')
        elif row['zones'][0]==0:
            text=tr('A에 먼저 습지를 놓음','Try a marsh in A')
        elif row['zones'][1]<0:
            text=tr('A를 초원으로 변경','Change A to meadow')
        else:
            text=tr('A 초원  ·  B 습지','A meadow  ·  B marsh')
        return (tr('변을 맞댄 이웃은 다른 환경','Neighbours must differ'),
                tr('샘이 있는 B는 습지만 가능','Spring in B  ·  Marsh required'),text)
    if v==9:
        return (tr('캠프에서 10m 이상','At least 10 m from camp'),
                tr('왼쪽 아래 E에 캠프','Camp at E in the lower left'),
                tr('보스 후보  A, B, D','Boss candidates  A, B, D') if row['candidates'] else
                tr('남은 점 4개','Four points left'))
    if v==10:
        detail={30:tr('세 후보 중 A 선택','Choose A from three candidates'),
                31:tr('보스와 8m 이상','At least 8 m from boss'),
                32:tr('남은 B와 D 중 B','Choose B from B and D')}[i]
        return (tr('한 점에 시설 하나','One landmark per centre'),detail,
                {30:tr('붉은 요새  ·  보스','Red fortress  ·  Boss'),31:tr('금빛 상자  ·  보물','Gold chest  ·  Treasure'),
                 32:tr('푸른 문  ·  빠른 이동','Blue gate  ·  Fast travel')}[i])
    if v in (11,12):
        return (tr('먼저 연결할 곳만 고르기','Choose the connections first'),
                tr('변을 공유한 구역끼리만 연결','Only cross a shared side') if v==11 else
                tr('점선은 연결 계획','Dashed lines show the plan'),
                tr(f'경계 건널 곳  {len(r["gates"])} / 4',f'Crossings  {len(r["gates"])} / 4') if v==11 else
                tr(f'구역 안 연결  {len(r["trees"])} / 8',f'Local links  {len(r["trees"])} / 8'))
    if v in (13,14,15):
        p=r['preview']
        a,b=p['steps'],p['cost']
        value=tr(f'{a}걸음   ·   합계 {b}점',f'Steps  {a}   ·   Total cost  {b}')
        if v==13:
            return (tr('흰 칸에서 붉은 요새까지','White square to red fortress'),
                    tr('한 걸음 1점 + 두 칸 중 높은 단계','1 per step + higher of the two levels'),
                    tr('2단에서 3단  ·  1 + 3 = 4점','Level 2 to 3  ·  1 + 3 = 4') if a else
                    tr('출발점은 2단','Start on level 2'))
        if v==14:
            return (tr('걸음 수가 가장 적은 길','Fewest steps'),
                    tr('정상을 지나는 길','Across the summit'),value)
        return (tr('비용이 가장 작은 길','Lowest cost'),
                tr('직선 5걸음  ·  26점','Straight  ·  5 steps cost 26'),value)
    if v==16:
        count=len(r['roads'])
        reach=score.reached(r,row['spread']).bit_count()
        return (tr('실제 길을 이어 보기','Build the roads'),
                tr('민트색 고리는 캠프에서 도착한 곳','Mint rings spread from camp') if row['spread']>=0 else
                tr('구간마다 비용이 낮은 길','Find the cheapest walk for each link'),
                tr(f'연결 완료  {count} / 8',f'Links built  {count} / 8') if row['spread']<0 else
                tr(f'캠프에서 닿은 중심  {reach} / 5',f'Centres reached  {reach} / 5'))
    return (tr('시작 숫자 332로 다시 생성','Regenerate from 332'),
            tr('같은 규칙과 데이터, 버전, 순서','Same rules, data, version and order'),
            tr('시작 숫자 하나가 8바이트','8 bytes store the seed') if i==52 else
            tr('다섯 중심과 길이 모두 같음','Same five centres and roads'))


def titles(row,lang='ko'):
    a,_,b=words(row,lang)
    return a,b


def clockline(row,lang):
    return words(row,lang)[1]


def badges(row):
    v=row['view']
    if v in (13,14,15):
        return
    cx,cz,width,angle=score.camera(v)
    s,c=sin(radians(angle)),cos(radians(angle))
    for j,cell in enumerate(score.snapshot(v,row['clock'])['sites']):
        if j in row['places'] or (v in (4,5) and j not in (0,2)):
            continue
        x,z=model.coord(cell)
        h=score.WORLD['levels'][cell]*.3+.435
        yield j,round(540+(x-cx)*1080/width),round(540-((z-cz)*s+h*c)*1080/width)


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
    a,m,b=words(row,lang)
    result=[]
    for text,y,maxsize,color in ((a,47,50,WHITE),(m,111,42,GOLD),(b,1005,52,MINT)):
        x,dy,face=_fit(text,maxsize)
        result.append((text,x,y+dy,face,color))
    face=font(43 if row['view'] in (4,5) else 34)
    for j,cx,cy in badges(row):
        letter='ABCDE'[j]
        l,t,r,b=face.getbbox(letter)
        result.append((letter,cx-(l+r)//2,cy-(t+b)//2,face,WHITE))
    return result


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need native hill map')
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
