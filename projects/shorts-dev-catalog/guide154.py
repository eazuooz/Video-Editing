"""The two title rails stay entirely outside the perspective comparison."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score154 as score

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
    ('안 보이는 집은 사라질까?','Does a hidden house disappear?'),
    ('위는 지도  ·  아래는 카메라','Map above  ·  Camera below'),
    ('컬링  ·  그릴 후보만 줄이기','Culling  ·  Shorten the draw list'),
    ('직접 만든 마을의 삼각형 수','Counting our village triangles'),
    ('시야를 둘러싼 여섯 면','Six planes around the view'),
    ('시야 밖 빼기  ·  절두체 컬링','Outside the view  ·  Frustum culling'),
    ('빨간 지붕  ·  경계에 걸치면?','Red roof  ·  Crossing the edge'),
    ('맨 왼쪽 집도 들어올까?','Will the far left house enter?'),
    ('노란 지붕은 어디에?','Where is the yellow roof?'),
    ('가운데 집  ·  담을 지나는 선','Middle house  ·  Rays to the wall'),
    ('완전히 가리면  ·  오클루전 컬링','Fully hidden  ·  Occlusion culling'),
    ('가림 처리  ·  실제 사용 사례','Occlusion in practice'),
    ('꼭짓점을 잇는 순서','Vertex order sets the front'),
    ('등진 면 빼기  ·  백페이스 컬링','Facing away  ·  Backface culling'),
    ('간판은 뒷면도 필요할 때가 있죠','A sign may need both sides'),
    ('담만 낮추면 어떻게 될까?','What if we lower only the wall?'),
    ('노란 조각을 찾아보세요','Watch for the yellow tip'),
    ('그릴 후보와 보이는 면','Candidates and visible faces'),
)


def words(row,lang):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    def tr(ko,en):
        return ko if lang=='ko' else en
    r=score.expected(row)
    v,i,t=row['view'],row['id'],row['clock']
    n=r['submitted']
    head=HEADINGS[v-1][lang=='en']
    sub=tr(f'자체 모형  ·  삼각형 후보 {n}개',f'Our model  ·  {n} triangle candidates')
    if v==1:
        tip=tr('상자 밖의 마을을 볼게요','Look at the village outside the box')
    elif v==2:
        tip=tr('위에 네 채  ·  아래에 영 채','Four houses above  ·  None below')
    elif v==3:
        tip=tr('흰 테두리는 그릴 후보','A white rim means a candidate') if n else tr(
            '집은 지도에 그대로 있어요','The houses stay on the map')
    elif v==4:
        tip=tr('집 16 × 4  +  담 2  =  66','Houses 16 × 4  +  Wall 2  =  66')
    elif v==5:
        tip=tr('좌우  ·  상하  ·  가까운 면과 먼 면','Sides, top, bottom, near and far')
    elif v==6:
        tip=tr('민트색 부채꼴 안쪽이 시야','Mint shows the viewing region')
    elif v==7:
        tip=(tr('빨간 집은 아직 범위 밖','The red house is still outside'),
             tr('일부만 들어와도 16개 유지','Keep all 16 even for a sliver'),
             tr('전부 들어와도 같은 16개','Fully inside, still 16'))[r['field'][4]]
    elif v==8:
        tip=tr('카메라가 북쪽으로 도는 중','Turning to face north') if n<50 else tr(
            '보라색 집 제외  ·  66 - 16 = 50','Omit purple  ·  66 - 16 = 50')
    elif v==9:
        tip=tr('지도엔 노란 집  ·  아래엔 담','Yellow on the map, wall below')
    elif v==10:
        tip=tr('옆에서 본 단면  ·  폭도 검사','Side view  ·  Width is tested too') if i==30 else tr(
            '열 꼭짓점 모두 담에 가려져요','All ten vertices behind the wall')
    elif v==11:
        tip=tr('가운데 집 포함  ·  50개','Include the middle house  ·  50') if n==50 else tr(
            '가운데 집 제외  ·  50 - 16 = 34','Omit the middle house  ·  50 - 16 = 34')
    elif v==12:
        tip=tr('위쳐 3  ·  엄브라 3 도입 사례','The Witcher 3  ·  Umbra 3') if i<38 else tr(
            '유니티에도 가림 처리 기능','Unity also offers occlusion culling')
    elif v==13:
        tip=tr('오른쪽 위 삼각형을 보세요','Watch the upper right triangle') if i==39 else tr(
            '왼쪽 아래에서 꼭대기로','Bottom left to the peak')
    elif v==14:
        tip=tr('간판 앞면  ·  한쪽만 그리기','Front  ·  One side enabled') if r['card'] else tr(
            '면이 옆을 향해요','Edge on') if row['angle']==90 else tr(
            '뒷면은 테두리만 표시','Back  ·  Only the frame remains')
    elif v==15:
        tip=tr('간판만 양면으로  ·  분홍 뒷면','Two sides for the sign  ·  Pink back') if row['two'] else tr(
            '아직 간판 뒷면은 꺼져 있어요','The back of the sign is still off')
    else:
        h=r['height']
        sub=tr(f'담 {h:.2f} m  ·  삼각형 후보 {n}개',f'Wall {h:.2f} m  ·  {n} candidates')
        if v==16:
            tip=tr('담 윗선과 지붕 끝이 일치','The peak meets the top edge') if t==60 else tr(
                '아직 지붕 끝이 담 아래에 있어요','The peak is still hidden')
        elif row['stage']==4:
            head=tr('누락 실험  ·  일부러 집 건너뛰기','Deliberate error  ·  Skip the house')
            tip=tr('담은 같은데 조각이 사라졌어요','Same wall, missing yellow tip')
        elif v==17:
            tip=tr('담 가운데 위쪽을 보세요','Look just above the wall') if i==51 else tr(
                '노란 삼각형의 위쪽만 보여요','Only the yellow tip shows')
        else:
            tip=tr('후보 세 개 추가  ·  16 + 3 = 19','Keep three more  ·  16 + 3 = 19') if i<56 else tr(
                '새로 보인 건 한 면의 일부','Only part of one new face shows')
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
    return labels


def orientation(rgb,row):
    for point,color in (((72,174),(86,216,236)),((1008,342),(246,136,75))):
        if any(abs(a-b)>2 for a,b in zip(rgb.getpixel(point)[:3],color)):
            raise ValueError(('Wrong village orientation or colour',row['id'],point))


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need a square village')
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
