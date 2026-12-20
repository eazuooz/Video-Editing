"""Episode 168. Grid sampling and history at phone width."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score168 as score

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
    i,v,k=row['id'],row['view'],row['clock']
    zoom=('왼쪽은 확대  ·  오른쪽은 그린 화면','Zoom on the left  ·  Result on the right')
    dots=('초록 점은 전선 위  ·  빨간 점은 바깥','Green points hit the wire  ·  Red points miss')
    left=('왼쪽은 물체  ·  오른쪽은 그린 화면','Object on the left  ·  Result on the right')
    old=('주황 테두리는 이전 전선 자리','Orange box marks the earlier row')
    pct=('숫자는 표시된 줄의 농도','Values show darkness in the marked row')
    rows={
        1:(('전선이 정말 사라졌을까?','Did the wire disappear?'),left,
           ('자체 실험  ·  전선 굵기는 반 칸','Our model  ·  A half-pixel wire')),
        2:(('한 칸이 한 픽셀','One square is one pixel'),zoom,
           ('주황 테두리 속 네 칸을 확대했어요','Four squares inside the orange box')),
        3:(('가운데 한 곳만 보면?','What if we check just the centre?'),dots,
           ('첫째 줄 농도  ·  전선은 반 칸만 덮어요','Top zoom row  ·  Only half covered')),
        4:(('카메라를 조금 올리면?','Move the camera up a little?'),dots,
           ('확대한 위 칸의 농도를 비교하세요','Compare the top row in the zoom')),
        5:(('조금만 움직여도 깜빡이는 이유','Why a small move causes flicker'),left,
           ('전선이 가운데를 넘을 때마다 바뀌어요','It changes as the wire crosses a centre')),
        6:(('이번엔 비스듬한 막대','Now try a sloping bar'),left,
           ('칸 단위로 꺾이는 가장자리를 보세요','Watch the edge step from pixel to pixel')),
        7:(('가는 선은 중간이 끊기기도 해요','Thin lines can break apart'),
           ('안티앨리어싱  ·  AA','Anti-aliasing  ·  AA'),
           ('계단과 깜빡임을 줄이는 여러 방법','Ways to reduce jagged edges and flicker')),
        8:(('다 그린 뒤 경계를 다듬으면?','Smooth edges after drawing?'),
           ('FXAA는 그린 뒤 처리  ·  여기는 자체 예시','FXAA works after drawing  ·  Toy example'),
           ('아래는 이웃 네 칸과 섞었어요','Below, mix with four neighbours')),
        9:(('놓친 선도 돌아올까?','Can a missing line come back?'),
           ('숫자는 가장 짙은 칸의 농도','Values show the darkest pixel'),
           ('모두 빈칸이면 섞어도 빈칸이에요','Mixing empty pixels still gives a blank') if k>=5 else
           ('섞으면 가는 선도 흐려져요','The fine line gets softer too')),
        10:(('그릴 때 네 곳을 살피면?','Check four points while drawing?'),
            ('MSAA도 여러 위치 검사  ·  자체 표본 예시','MSAA also checks several sites  ·  Our grid'),
            dots),
        11:(('확대한 위 칸의 농도','Darkness in the upper zoom row'),dots,
            ('네 곳도 오차가 있어요  ·  실제 면적 37.5%','Four taps can miss  ·  True area 37.5%') if k==6 else
            ('아래는 두 줄에 각각 25%씩','Both rows below keep 25% each') if k==8 else
            ('칠한 비율과 실제 면적은 다를 수 있어요','The estimate can differ from actual area')),
        12:(('몇 장에서 선이 사라졌을까?','How many views lose the wire?'),
            (f'33장 중 {k+1}장 확인  ·  놓친 장수',f'Checked {k+1} of 33  ·  Count the misses'),
            ('빨간 칸은 선을 통째로 놓친 장면','Red ticks mark a completely missing line')),
        13:(('지난 화면을 섞으면?','Mix in earlier views?'),
            ('TAA는 시간 정보 활용  ·  단순 혼합 실험','TAA uses past frames  ·  Our simple blend'),
            ('아래는 이전 값 75%와 지금 값 25%','Below, keep 75% and add 25% from now')),
        14:(('갑자기 두 칸 옮기면?','Jump two pixels down?'),old,
            ('지난 위치를 맞추지 않아 생긴 잔상','A trail from using unaligned history') if k>=41 else pct),
        15:(('바뀐 순간만 지난 값을 버리면?','Reset history right at the jump?'),old,
            ('위치가 바뀐 순간을 아는 실험이에요','Our test knows exactly when the view jumps')),
        16:(('빈 세로줄을 앞 화면에서 채우기','Fill columns from an earlier view'),
            ('시간 기반 업스케일링  ·  원리만 비교','Temporal upscaling  ·  A toy illustration'),
            ('초록은 지금 읽은 열  ·  노랑은 건너뛴 열','Green for current columns  ·  Gold for gaps')),
        17:(('위치가 안 맞으면?','What if the views no longer align?'),
            ('현재 한 점 화면과 다른 칸의 수','Mismatches against the current point grid'),
            ('빨간 모서리는 값이 틀린 칸','Red corners mark incorrect pixels')),
        18:(('지금과 과거의 정보를 어떻게 쓸까?','Which information can we trust?'),left,
            ('위는 네 곳  ·  아래는 이전 값과 혼합','Four samples above  ·  History below'))
    }
    return tuple(pair[lang=='en'] for pair in rows[v])


def titles(row,lang='ko'):
    a,_,b=words(row,lang)
    return a,b


def clockline(row,lang):
    return words(row,lang)[1]


def plaques(row):
    for y in score.BASE:
        yield 32,y-77,271,y+77


def local(row,lang):
    v=row['view']
    def tr(ko,en):
        return ko if lang=='ko' else en
    for j,y in enumerate(score.BASE):
        p=score.state(row,j)
        method=p['name']
        name={'one':tr('한 점','Centre'),'four':tr('네 점','4 points'),'exact':tr('면적','Area'),
              'post':tr('섞은 뒤','Mixed'),'history':tr('이력 혼합','History'),
              'reset':tr('초기화','Reset'),'sparse':tr('절반만','Half'),
              'joined':tr('이전 열','Past cols'),'repeat':tr('옆 칸 복사','Copy next')}[method]
        if v in (2,3,4,10,11):
            value=f"{100*p['values'][29]:g}%"
        elif v==9:
            value=f"{100*max(p['values']):.0f}%"
        elif v==12:
            value=tr(f"{p['missed']}장",str(p['missed']))
        elif v in (14,15):
            value=f"{100*p['values'][48]:.1f}%"
        elif v==16:
            value=tr('12열','12 cols') if j else tr('6열','6 cols')
        elif v==17:
            value=tr(f"{p['mistakes']}칸",str(p['mistakes']))
        elif v in (6,7,8):
            value=tr('가는 선','Thin line') if v==7 else tr('막대','Bar')
        else:
            value=tr('선 있음','Visible') if max(p['values'])>0 else tr('선 없음','Missing')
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
        raise ValueError('Need the square wire display')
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
