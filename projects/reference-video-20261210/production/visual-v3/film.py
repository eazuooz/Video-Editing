"""Visual continuity pass. Retain UE captures, reviewed narration and frame boundaries."""
from pathlib import Path
import json, math, sys, hashlib, subprocess as sp, functools, os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
P=Path(__file__).resolve().parents[2]
BASE=Path('D:/YamyamProduction/reference-video-20261210')
OLD=BASE/'unreal-cinematic-v2'
OUT=BASE/'visual-v3'
DEST=OUT/'delivery'
def read(path):return json.loads(path.read_text('utf-8-sig'))
def save(path,data):path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
cuts=read(P/'planning/unreal-cinematic-v2-edit-plan.json')['cuts']
BG='#081210'; PAPER='#f3f5eb'; BLUE='#82b8fc'; TEAL='#72dfcc'; GOLD='#ffd479'; CORAL='#ff947d'; MUTED='#b2c3be'; DIM='#334d49'
@lru_cache(None)
def font(size):return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',size)
def txt(im,x,y,s,size=36,c=PAPER,a='lm'):
    d=ImageDraw.Draw(im);f=font(size)
    l,top,r,bot=d.textbbox((x,y),s,font=f,anchor=a)
    assert l>=0 and r<1920 and bot<897 and top>=0,(s,l,top,r,bot)
    d.text((x,y),s,font=f,fill=c,anchor=a)
def mid(im,x,y,s,size=36,c=PAPER):txt(im,x,y,s,size,c,'mm')
def line(im,p,q,c=DIM,w=4):ImageDraw.Draw(im).line((p,q),c,w)
def dot(im,p,r,c,stroke=None,w=3):
    x,y=p;ImageDraw.Draw(im).ellipse((x-r,y-r,x+r,y+r),c,stroke,w)
def arrow(im,p,q,c=TEAL,w=5):
    a=math.atan2(q[1]-p[1],q[0]-p[0]);line(im,p,q,c,w)
    ImageDraw.Draw(im).polygon([q]+[(q[0]-22*math.cos(a+k),q[1]-22*math.sin(a+k)) for k in [-.42,.42]],c)
def rect(im,x,y,w,h,c=None,edge=None,k=3):ImageDraw.Draw(im).rectangle((x,y,x+w-1,y+h-1),c,edge,k)
def ease(t,a,b):
    u=min(1,max(0,(t-a)/(b-a)));return u*u*(3-2*u)
def mix(p,q,u):return tuple(a+(b-a)*u for a,b in zip(p,q))
@lru_cache(15)
def grab(name,frame=240):
    return Image.open(OLD/f'captures/{name}/{frame:06}.png').convert('RGB')
@lru_cache(55)
def crop(name,box,w,h,frame=240):
    s=grab(name,frame).crop(box).resize((w,h),Image.Resampling.LANCZOS)
    return ImageEnhance.Brightness(s).enhance(1.22 if name!='depth' else 1.)
def panel(im,name,box,x,y,w,h,frame=240):im.paste(crop(name,box,w,h,frame),(x,y))
def page(title,part,sub):
    im=Image.new('RGB',(1920,1080),BG)
    txt(im,64,72,title,52,GOLD);txt(im,66,144,sub,30,MUTED)
    txt(im,1855,76,part,30,TEAL,'rm');line(im,(64,194),(1856,194),DIM,2)
    return im
def progress(im,names,idx):
    step=1750/len(names)
    for i,s in enumerate(names):
        x=round(85+(i+.5)*step);c=GOLD if idx==i else (TEAL if i<idx else MUTED)
        mid(im,x,826,s,34,c)
        if i<len(names)-1:arrow(im,(x+step*.5-34,826),(x+step*.5+28,826),TEAL if i<idx else DIM,4)
def overview(t):
    end=t>460
    title='셰이더가 필요한 순간들' if end else '점으로 시작해 한 장면이 되기까지'
    im=page(title,'렌더링 파이프라인' if not end else '한 장면의 계산','캐릭터를 그리는 기본 흐름  ·  실제 언리얼 시연과 설명용 그림' if not end else '이번에는 앞에서 본 중간 결과를 한눈에 비교해 봅니다.')
    names=['vertices','mesh','solid','surface','order_near'] if not end else ['skinning','surface','water_render','postprocess']
    words=['정점 위치','삼각형 연결','덮인 칸 모형','표면 색','가림 결과'] if not end else ['정점 변형','표면 색','물결 계산','화면 후처리']
    captions=['위치 계산','메시','래스터화','픽셀 셰이더','깊이 검사'] if not end else ['뼈와 가중치','텍스처와 조명','컴퓨트 셰이더','화면을 다시 읽기']
    step=1800//len(names);w=step-64
    u=(t-22.18)/1.24 if not end else (t-(571.8 if t>500 else 464.5))/(2.1 if t>500 else 1.04)
    for i,(n,s,label) in enumerate(zip(names,words,captions)):
        x=60+step*i+32;cx=x+w//2;c=GOLD if i==int(u) else TEAL if i<u else MUTED
        box=(960-w//2,185,960+w//2,925) if n in ['solid','surface','skinning'] else (695,185,1225,925)
        if n in ('vertices','mesh'):box=(716,185,1204,925)
        if n in ('order_near','postprocess'):box=(680,180,1260,950)
        if n=='water_render':box=(490,260,1260,1030)
        box=(960-int((box[3]-box[1])*w/780),box[1],960+int((box[3]-box[1])*w/780),box[3])
        panel(im,n,box,x,292,w,390)
        if n=='solid':
            for j in range(0,w,13):line(im,(x+j,292),(x+j,682),BG,1)
            for j in range(0,390,13):line(im,(x,292+j),(x+w,292+j),BG,1)
        rect(im,x,292,w,390,None,c,5 if i==int(u) else 2)
        mid(im,cx,250,s,35,c);mid(im,cx,739,label,33,PAPER)
        if not end and i+1<len(names):arrow(im,(x+w+9,485),(x+step-9,485),c)
    mid(im,960,843,('GPU가 실행하는 작은 프로그램을 셰이더라고 합니다.' if t<29 else '어느 칸에 무엇이 보일지, 하나씩 따라가 볼게요.') if not end else ('각 프로그램을 내 GPU에 맞게 준비하는 과정이 컴파일입니다.' if t>=579 else '하나의 장면에 서로 다른 계산이 필요합니다.'),36,GOLD)
    return im
# Manually traced vertices on the visible chest triangle of mesh frame 240.
A=((943,385),(939,418),(967,410))
B=((847,301),(783,829),(1231,701))
def tri(im,pts,alpha=0,fill=None):
    dr=ImageDraw.Draw(im)
    if fill:dr.polygon(pts,fill)
    for i,p in enumerate(pts):
        v=max(0,min(1,alpha*3-i));q=pts[(i+1)%3]
        if v>0:line(im,p,mix(p,q,v),GOLD,6)
        dot(im,p,9 if alpha>0 else 6,GOLD,BG,2)
def mesh(t):
    im=page('세 점을 이으면 면이 생깁니다','메시  /  Mesh','언리얼 캐릭터의 가슴 부분 확대  ·  연결 구조를 보기 위해 단순화한 메시')
    panel(im,'mesh',(654,186,1266,926),72,215,534,646)
    x,y=72+(950-654)*534/612,215+(400-186)*646/740
    rect(im,x-32,y-32,64,64,None,GOLD,4)
    line(im,(x+32,y-32),(708,244),GOLD,2);line(im,(x+32,y+32),(708,844),GOLD,2)
    panel(im,'mesh',(900,351,1000,451),708,244,600,600)
    rect(im,708,244,600,600,None,GOLD,3)
    pts=[(708+6*(a-900),244+6*(b-351)) for a,b in A]
    u=ease(t,110.6,112.6)
    tri(im,pts,u,'#61482c' if u==1 else None)
    for i,(a,b) in enumerate(pts):
        dot(im,(a,b),11,GOLD);xx=a+(-38 if i!=2 else 38);dot(im,(xx,b),22,BG);mid(im,xx,b,'ABC'[i],29,PAPER)
    for i,(s,desc) in enumerate([('정점','표면을 이루는 점'),('삼각형','세 정점을 연결한 면'),('메시','면이 이어진 전체 모양')]):
        c=GOLD if i==int(t>=110.8)+int(t>=115) else MUTED
        txt(im,1410,349+159*i,s,42,c);txt(im,1410,410+159*i,desc,30,PAPER)
    return im
def inside(x,y):
    return all((x-a)*(d-b)-(y-b)*(c-a)>0 for (a,b),(c,d) in zip(B,B[1:]+B[:1]))
def grid(t):
    im=page('이 삼각형은 어떤 칸을 덮을까?','래스터화  /  Rasterization','가슴에서 고른 삼각형  ·  픽셀마다 가운데 점 하나를 검사하는 예')
    panel(im,'mesh',(900,351,1000,451),72,322,420,420)
    pts=[(72+4.2*(a-900),322+4.2*(b-351)) for a,b in A]
    tri(im,pts,1,'#61482c');arrow(im,(532,535),(643,535),GOLD)
    mid(im,282,796,'선택한 면',34,GOLD)
    u=ease(t,117.48,119.8)
    for i in range(13):
        for j in range(12):
            x,y=699+50*i,259+50*j
            yes=inside(x+25,y+25);on= t>=121.2+(j*13+i)/156*5.1
            rect(im,x,y,50,50,TEAL if on and yes else '#122422',DIM,1)
            dot(im,(x+25,y+25),5 if t>=120 else 3,BG if on and yes else MUTED)
    tri(im,[mix(a,b,u) for a,b in zip(pts,B)],1)
    for i,(x,y) in enumerate(B):
        if u>=1:mid(im,x+(-24 if i!=2 else 24),y-5,'ABC'[i],29,GOLD)
    if t>=120:
        j=4 if t<124 else 6
        for i in (3,9):
            rect(im,699+50*i,259+50*j,50,50,None,BG,7);rect(im,699+50*i,259+50*j,50,50,None,GOLD if i==3 else CORAL,4)
        for i,(s,c) in enumerate([('안쪽 중심점',GOLD),('바깥 중심점',CORAL)]):
            y=333+i*145;dot(im,(1449,y),9,c);txt(im,1483,y,s,35,c)
            txt(im,1483,y+58,'이 면으로 덮임' if not i else '이 면에서 제외',30)
    if t>=129.3:
        txt(im,1430,670,'래스터화',42,TEAL);txt(im,1430,742,'삼각형 → 화면 샘플',31)
        if t>133:txt(im,1430,802,'GPU의 고정 처리 단계',29,GOLD)
    return im


@lru_cache(8)
def graphic(name):return Image.open(OLD/f'graphics/{name}.png').convert('RGB')
def weights(t):
    im=graphic('weight-data').copy()
    rect(im,0,181,1000,675,BG)
    im.paste(crop('weights',(640,190,1280,930),544,629),(32,204))
    px,py=164,487
    dot(im,(px,py),26,None,GOLD,5)
    zoom=graphic('weight-data').crop((381,451,491,561)).resize((320,320))
    im.paste(zoom,(612,319));rect(im,612,319,320,320,None,GOLD)
    line(im,(px+26,py-18),(612,319),GOLD,2);line(im,(px+26,py+18),(612,639),GOLD,2)
    mid(im,772,686,'아래팔의 한 정점',31,GOLD)
    # Rebuild the meter values from the three exported bone influences.
    vals=read(OLD/'selected-weight.json')['influences']
    for i,row in enumerate(vals):
        y=390+i*135;w=round(790*row['weight']*ease(t,84+i*1.65,85.4+i*1.65))
        rect(im,1009,y,793,26,'#1c2a29')
        if w:rect(im,1010,y,w,25,TEAL if i==0 else GOLD if i==1 else CORAL)
    rect(im,980,742,920,141,BG)
    s='같은 점에 세 뼈가 함께 영향을 줍니다.' if t<90 else '스키닝  ·  뼈의 움직임을 섞어 표면 변형'
    if t>=92.2:s='정점 셰이더  /  컴퓨트 셰이더  /  CPU'
    if t>=97.75:s='뼈의 움직임   →   가중치   →   표면의 이동'
    txt(im,1010,795,s,35,GOLD)
    return im
def pixel(t):
    im=page('칠할 칸을 골랐다면 무슨 색을 넣을까?','픽셀 셰이더  /  Pixel Shader','같은 삼각형의 안쪽을 한 가지 색으로 채운 예')
    for j in range(12):
        for i in range(13):
            x,y=699+50*i,259+50*j
            yes=inside(x+25,y+25)
            rect(im,x-490,y,50,50,(PAPER if t>137.3+j*.24 else TEAL) if yes else '#122422',DIM,1)
    tri(im,[(x-490,y) for x,y in B],1)
    arrow(im,(920,524),(1040,524),GOLD)
    panel(im,'solid',(585,173,1335,923),1100,217,655,655)
    mid(im,976,441,'색 계산',31,GOLD)
    return im
def uv(t):
    im=graphic('uv-data').copy()
    rect(im,0,179,995,664,BG)
    im.paste(crop('uv',(540,105,1380,945),630,630),(100,210))
    dot(im,(412,445),23,None,CORAL,6)
    line(im,(435,445),(900,445),CORAL,3)
    txt(im,732,388,'선택한 정점',29,CORAL)
    # The two markers already on the UE image are projections of vertex 72923.
    u,v=read(OLD/'uv-selection.json')['uv']
    x,y=1130+u*509,240+v*509
    if t<161.2:
        rect(im,1020,765,790,94,BG)
        mid(im,1380,810,'펼쳐 놓은 텍스처',36,GOLD)
    if t>=157:
        m=round(960+137*ease(t,157,158.4))
        if m>985:arrow(im,(908,445),(m,445),GOLD)
    if t>=161:
        line(im,(x,243),(x,y),TEAL,5);line(im,(1130,y),(x,y),GOLD,5)
        dot(im,(x,y),13,BG,CORAL,6)
    if t>=166:
        dot(im,(x,y),19+9*math.sin((t-166)*4),None,CORAL,4)
    return im
def interp(t):
    im=page('세 꼭짓점 사이에서는 어떤 색을 읽을까?','UV 보간  /  Interpolation','설명용 삼각형  ·  세 점의 깊이가 같을 때의 예')
    u=ease(t,173.6,176.5);v=ease(t,177.3,181.4)
    co=[.33+.46*v,.34-.21*v,.33-.25*v]
    pts=[(322,305),(258,833),(706,705)]
    tri(im,pts,1,'#173633')
    p=tuple(sum(w*a[i] for a,w in zip(pts,co)) for i in range(2))
    for i,(q,w) in enumerate(zip(pts,co)):
        mid(im,q[0]+(36 if i==2 else -37),q[1]-9,'ABC'[i],35,GOLD)
        line(im,p,q,TEAL if i==0 else MUTED,4)
        txt(im,833,322+i*130,'ABC'[i]+'의 영향',31,PAPER)
        txt(im,1189,322+i*130,f'{w:.0%}',32,GOLD,'rm')
        rect(im,833,359+i*130,360,20,DIM)
        rect(im,833,359+i*130,max(1,int(360*w*u)),20,TEAL)
    dot(im,p,15,CORAL,PAPER)
    im.paste(graphic('uv-data').crop((1130,240,1640,750)).resize((435,435)),(1370,293))
    xy=[(1490,330),(1440,676),(1745,596)]
    tri(im,xy,1)
    uvp=tuple(sum(w*a[i] for a,w in zip(xy,co)) for i in range(2))
    dot(im,uvp,14,CORAL,PAPER)
    arrow(im,(1235,518),(1324,518),GOLD)
    mid(im,1587,789,'텍스처에서 읽는 위치',32)
    if t>=181.5:mid(im,1013,784,'깊이가 다르면 원근 보정',32,TEAL)
    return im
def normal(t):
    im=page('빛이 옆에서 오면 왜 어두워질까?','법선  /  Normal','왼쪽은 언리얼 시연  ·  오른쪽은 방향만 바꾸는 단순 확산광 모형')
    a=ease(t,203.1,208.6)*math.pi*.49
    frame=round(360+a/(math.pi/2)*350)
    # Hold key exposures for the comparison without introducing fabricated light positions.
    panel(im,'normal',(0,60,1560,1020),65,247,910,560,min(719,frame))
    p=(1413,611);q=(1413+266*math.sin(a),611-266*math.cos(a))
    rect(im,1140,611,546,48,(int(math.cos(a)*197+40),)*3)
    arrow(im,p,(1413,296),TEAL,8)
    arrow(im,p,q,GOLD,6);dot(im,q,20,GOLD)
    txt(im,1210,300,'법선',34,TEAL);txt(im,1661,312,'광원',34,GOLD)
    mid(im,1413,742,f'사이각  {math.degrees(a):.0f}°     상대 밝기  {math.cos(a):.0%}',35)
    mid(im,1413,819,'확산광 ∝ max(0, N · L)',33,TEAL)
    return im


def alley(im,n,legend,highlight=True):
    panel(im,n,(510,150,1410,750),65,242,900,600)
    if highlight:
        # Occluded abdomen at the same pixel in both UE views.
        rect(im,450,614,68,52,None,BG,8);rect(im,450,614,68,52,None,GOLD,5)
        line(im,(518,640),(673,391),GOLD,4)
        rect(im,666,295,249,183,BG,GOLD)
        im.paste(crop(n,(898,525,960,570),241,175),(670,299))
    rect(im,65,757,900,85,BG)
    mid(im,515,801,legend,33,GOLD)
def occlusion(t):
    im=page('벽 뒤의 사람이 왜 앞으로 튀어나올까?','가림  /  Occlusion','언리얼 시연  ·  같은 카메라에서 벽과 몸이 겹친 자리를 비교합니다. 청록색은 가림 오류 표시입니다.')
    alley(im,'occlusion','깊이 검사 끔  ·  몸이 벽 위에 그려짐')
    panel(im,'order_near',(510,150,1410,750),997,242,900,600)
    rect(im,1382,614,68,52,None,GOLD,5)
    rect(im,997,757,900,85,BG);mid(im,1447,801,'깊이 검사 켬  ·  벽에 가려짐',33,TEAL)
    return im
def buffer(t):
    im=page('가까운 곳은 어둡게, 먼 곳은 밝게','깊이 버퍼  /  Depth Buffer','색을 기록한 화면과 선형 깊이를 밝기로 표시한 화면  ·  같은 카메라')
    alley(im,'order_near','화면에 보이는 색')
    panel(im,'depth',(510,150,1410,750),997,242,900,600)
    rect(im,1382,614,68,52,None,GOLD,5)
    rect(im,997,757,900,85,BG)
    mid(im,1105,801,'가까움',31)
    for i in range(412):line(im,(1234+i,788),(1234+i,814),(round(i*210/411)+44,)*3,1)
    mid(im,1770,801,'멀리',31)
    if t>=277:line(im,(518,640),(1382,640),GOLD,3)
    return im
def depth(t):
    order=t>=300.6
    if t<274.1:
        im=page('같은 한 칸에 세 물체가 겹친다면?','깊이 비교  /  Depth Test','위에서 내려다본 설명 모형  ·  왼쪽 네모에 해당하는 시선 하나를 따라갑니다.')
        alley(im,'order_near','벽 뒤에 사람과 건물이 있습니다.')
        line(im,(1096,513),(1795,513),MUTED)
        for i,(x,n,c) in enumerate([(1096,'카메라',PAPER),(1310,'벽',GOLD),(1510,'사람',TEAL),(1770,'건물',BLUE)]):
            if i==2:dot(im,(x,513),38,c)
            else:rect(im,x-30,433 if i else 474,60,160 if i else 78,c)
            mid(im,x,360,n,34,c)
        u=ease(t,266.3,270.6)
        if u>0:arrow(im,(1130,513),(1130+149*u,513),CORAL,8)
        mid(im,1453,692,'가장 먼저 만나는 면은 벽',37,GOLD)
        return im
    im=page('화면 한 칸에는 무엇이 남을까?','깊이 비교  /  Depth Test','불투명 표면  ·  설명용 깊이 값  ·  가까울수록 작은 값으로 표시')
    selected=0 if t<285.4 else 1 if t<288.3 else 2
    items=[('사람',.4,TEAL),('건물',.8,BLUE),('벽',.2,GOLD)]
    alley(im,'occlusion' if selected<2 else 'order_near','사람이 먼저 그려진 상태' if selected<2 else '가까운 벽의 색이 남습니다.')
    if order:
        for j,seq in enumerate([[0,1,2],[2,1,0]]):
            y=367+j*254
            for i,k in enumerate(seq):
                x=1104+176*i;n,z,c=items[k]
                rect(im,x-64,y-61,128,122,c);mid(im,x,y-22,n,30,BG);mid(im,x,y+22,str(z),31,BG)
                if i<2:arrow(im,(x+68,y),(x+106,y),MUTED)
            arrow(im,(1560,y),(1632,y),GOLD)
            rect(im,1650,y-60,163,120,BG,GOLD,4);mid(im,1731,y,'벽 0.2',34,GOLD)
        mid(im,1442,801,'순서를 바꿔도 가장 가까운 면이 남아요.',33,TEAL)
    else:
        for i,(n,z,c) in enumerate(items):
            y=301+i*111
            txt(im,1060,y,n,36,c);txt(im,1200,y,str(z),36,c)
            rect(im,1300,y-12,465,24,DIM)
            rect(im,1300,y-12,int(z*465*ease(t,281.3+i*.45,282.2+i*.45))+1,24,c)
            if selected==i:rect(im,1026,y-47,804,95,None,c)
        c=items[0 if selected<2 else 2][2]
        s=['첫 값 저장','0.8 > 0.4    건물 제외','0.2 < 0.4    벽으로 갱신'][selected]
        mid(im,1434,655,s,40,c)
        if t>=294.35:
            mid(im,1434,739,'엔진에 따라 깊이 값의 방향이 바뀝니다.',32)
            mid(im,1434,809,'깊이 값과 실제 거리(m)는 구별합니다.',32,GOLD)
        else:
            mid(im,1434,776,'저장된 깊이     '+('0.4' if selected<2 else '0.2'),38,c)
    return im
def early(t):
    im=page('안 보이는 건물도 색을 계산해야 할까?','조기 깊이 검사  /  Early-Z','가까운 벽의 깊이 0.2가 이미 저장된 상황  ·  조기 검사가 가능한 예')
    alley(im,'order_near','이 칸에서 건물은 벽 뒤에 있습니다.')
    for j,terms in enumerate([['건물 0.8','색 계산','깊이 검사','제외'],['건물 0.8','깊이 검사','제외']]):
        y=392+278*j;active= t>311.6 if j else True
        if not active:continue
        txt(im,1032,y-100,'먼저 색을 계산하면' if not j else '깊이를 먼저 검사하면',35,TEAL if j else MUTED)
        for i,s in enumerate(terms):
            x=1030+211*i;c=GOLD if s=='색 계산' else CORAL if s=='제외' else TEAL
            rect(im,x,y-48,166,96,None,c,3);mid(im,x+83,y,s,29,c)
            if i:arrow(im,(x-40,y),(x-5,y),MUTED)
        if j:mid(im,1740,y,'색 계산 생략',30,TEAL)
        u=ease(t,306.7+5.4*j,310.9+5.4*j)
        if 0<u<1:dot(im,(1113+211*(len(terms)-1)*u,y+64),9,PAPER)
    if t>=321.7:
        rect(im,1237,338,175,107,None,GOLD,6);rect(im,1641,613,204,110,None,TEAL,5)
    if t>=316:mid(im,1444,813,'결과는 같고, 가려진 면의 계산은 줄어듭니다.',31,GOLD)
    return im


import numpy as np
@lru_cache(1)
def heights():return np.load(OLD/'textures/compute-heights.npy',mmap_mode='r')
@lru_cache(12)
def heat(k,side):
    h=heights()[k]
    x=np.tanh(abs(h)*4)[:,:,None]
    color=np.where(h[:,:,None]>0,[255,195,99],[53,188,249])
    rgb=(1-x)*[16,39,42]+x*color
    return Image.fromarray(rgb.astype('uint8')).resize((side,side),Image.Resampling.NEAREST)
def compute(t):
    im=page('수면의 높이를 한 칸씩 계산한다면?','컴퓨트 셰이더  /  Compute Shader','GPU로 계산한 128 × 128 높이표  ·  파랑은 내려간 곳, 노랑은 올라간 곳')
    k=round(12+108*ease(t,345,357))
    im.paste(heat(k,528),(100,238))
    mid(im,364,819,'16,384칸의 높이',34,TEAL)
    for j in range(9):
        y=283+55*j
        for i in range(6):
            x=767+55*i
            rect(im,x,y,40,40,TEAL if j*6+i<=60*ease(t,347.8,352.8) else DIM)
    mid(im,922,819,'여러 칸을 병렬로 처리',33)
    arrow(im,(650,503),(727,503),GOLD);arrow(im,(1118,503),(1193,503),GOLD)
    panel(im,'water_render',(326,218,1526,1058),1228,278,600,420,k)
    mid(im,1528,819,'높이표를 적용한 수면',34,GOLD)
    return im
def wave(t):
    hand=t>=23746/60
    if hand:
        im=page('같은 높이표로 표면과 반사를 만듭니다','계산에서 그리기로','GPU 계산 결과  ·  언리얼에서 같은 높이표를 재생한 수면')
        k=round(22+105*ease(t,395.8,408.4));im.paste(heat(k,430),(70,279))
        line(im,(70,494),(500,494),PAPER,2)
        vals=heights()[k,64,0:128]
        points=[(636+3.75*i,502-float(v)*105) for i,v in enumerate(vals)]
        for i,q in enumerate(points):
            line(im,q,(q[0],684),DIM,3)
            if i:line(im,points[i-1],q,TEAL,5)
        if t>=404:
            i=int(np.argmax(abs(np.diff(vals))));p=points[i];q=points[i+1]
            n=math.atan2(q[1]-p[1],7)
            arrow(im,p,(p[0]+110*math.sin(n),p[1]-110*math.cos(n)),GOLD)
        arrow(im,(530,489),(610,489),GOLD);arrow(im,(1136,489),(1204,489),GOLD)
        panel(im,'water_render',(326,218,1526,1058),1230,286,600,420,k)
        for i,s in enumerate(['높이표','중앙 단면  ·  세로 과장','표면의 빛과 반사']):mid(im,[285,878,1530][i],802,s,32,GOLD if i==int(t>=399.9)+int(t>=404.1) else MUTED)
        return im
    im=page('물결이 옆 칸에 전해지는 과정','파동 계산  /  Compute Shader','실제 GPU 계산값 중 가운데 5 × 5칸  ·  표시 단위는 모형의 상대 높이')
    k=int(1+max(0,t-389.6)*1.3)
    for j,title in enumerate(['한 단계 전','현재  ·  이웃 네 칸 읽기','다음  ·  새 표에 쓰기']):
        x=102+615*j;mid(im,x+236,267,title,33,TEAL if j<2 else GOLD)
        arr=heights()[k-1+j]
        for iy in range(5):
            for ix in range(5):
                v=float(arr[iy+62,ix+62])
                x0=x+95*ix;y=327+83*iy
                c='#153842' if v<0 else '#493726'
                active=abs(ix-2)+abs(iy-2)==1 if j==1 else ix==iy==2
                edge=(GOLD if j==2 else TEAL) if active else None
                rect(im,x0,y,91,79,c,edge,4)
                mid(im,x0+46,y+40,f'{v:.2f}',25,PAPER if active else MUTED)
        if j==1 and 375.75<t<382.6:
            dx,dy=[(0,-1),(0,1),(-1,0),(1,0)][min(3,int((t-375.75)/1.72))]
            rect(im,x+95*(2+dx),327+83*(2+dy),91,79,None,GOLD,6)
        if j==2 and 382.6<=t<389.6:rect(im,x-10,318,492,430,None,GOLD,4)
        if j<2:arrow(im,(x+495,539),(x+590,539),TEAL if not j else GOLD)
    msg='바로 전 높이와 지금의 주변 높이를 함께 읽습니다.'
    if t>=375.8:msg='위 · 아래 · 왼쪽 · 오른쪽에서 중심으로 변화가 전해집니다.'
    if t>=382.6:msg='지금 읽는 값은 그대로 두고, 계산 결과를 오른쪽 표에 기록합니다.'
    if t>=389.6:msg=f'계산 {k+1}회째    ·    다음 표가 다시 현재 표가 됩니다.'
    mid(im,960,828,msg,36,GOLD)
    return im
@lru_cache(1)
def bloom_pics():
    s=grab('postprocess').crop((50,0,410,360))
    a=np.asarray(s,dtype='float32')
    hi=np.clip((a-162)*2.7,0,255)
    lit=Image.fromarray(hi.astype('uint8'));blur=lit.filter(ImageFilter.GaussianBlur(15))
    result=Image.fromarray(np.clip(a+np.asarray(blur)*1.7,0,255).astype('uint8'))
    return [p.resize((404,404)) for p in (s,lit,blur,result)]
def post(t):
    im=page('완성된 화면을 다시 읽으면?','후처리  /  Post-processing','앞서 그린 골목을 한 장의 이미지로 두고 가로등 주변을 확대합니다.')
    panel(im,'postprocess',(0,0,1920,1080),70,245,985,554)
    rect(im,96,245,185,185,None,GOLD,5)
    arrow(im,(1085,485),(1224,485),GOLD)
    im.paste(bloom_pics()[0],(1315,243))
    rect(im,1315,243,404,404,None,GOLD)
    if t>=424:
        for i in range(3):
            for j in range(3):
                rect(im,1485+i*22,410+j*22,22,22,None,TEAL if (i,j)!=(1,1) else GOLD,3)
    mid(im,1520,707,'주변 픽셀도 함께 읽기' if t>=424 else '완성된 화면의 일부',33,GOLD)
    mid(im,1520,797,'픽셀 셰이더 또는 컴퓨트 셰이더' if t>=421.5 else '색상 버퍼',31,TEAL)
    return im
def bloom(t):
    im=page('가로등 주변의 빛은 어디에서 왔을까?','블룸  /  Bloom','언리얼 거리의 같은 부분 확대  ·  번짐을 강조한 설명용 합성')
    idx=int(t>=435.3)+int(t>=437.1)+int(t>=440.2)
    for i,s in enumerate(['원래 화면','밝은 부분 추출','주변으로 퍼뜨리기','원본에 더하기']):
        x=58+467*i
        im.paste(bloom_pics()[i],(x,309))
        rect(im,x,309,404,404,None,GOLD if i==idx else DIM,5)
        mid(im,x+202,250,s,33,GOLD if i==idx else PAPER)
        if i<3:arrow(im,(x+411,508),(x+460,508),TEAL)
    mid(im,960,811,'새 조명을 놓지 않아도 기존 빛이 주변 픽셀까지 번집니다.',37,TEAL)
    return im
def focus(t):
    im=page('캐릭터만 또렷하게 남기는 방법','피사계 심도  /  Depth of Field','가림에 사용한 깊이 정보로 초점에서 벗어난 곳을 흐리게 만든 예')
    picture=graphic('depth-reuse')
    for i,(s,x) in enumerate(zip(['원래 장면','같은 장면의 깊이','인물에 초점'],[50,680,1310])):
        im.paste(picture.crop((x,315,x+560,630)),(x,285))
        mid(im,x+280,242,s,34,TEAL if i==1 else PAPER)
        rect(im,x+205,355,150,77,None,GOLD,3)
        if i<2:arrow(im,(x+569,442),(x+616,442),TEAL)
        im.paste(picture.crop((x+205,385,x+355,462)).resize((370,190)),(x+95,633))
        rect(im,x+95,633,370,190,None,GOLD if i==int(t>452)+int(t>456) else DIM,3)
    return im


def chip(im,x,y,label,c):
    for j in range(7):
        for k in [-1,1]:
            rect(im,x-71+j*22,y+86*k-9,9,18,MUTED)
            rect(im,x+86*k-9,y-71+j*22,18,9,MUTED)
    rect(im,x-80,y-80,160,160,BG,c,4)
    for i in range(4):
        for j in range(4):
            rect(im,x-62+32*i,y-62+32*j,26,26,c if label!='CPU' else DIM)
    mid(im,x,y+133,label,31,c)
def hardware(t):
    im=page('왜 내 PC에서 다시 준비할까?','셰이더 컴파일  /  Compilation','실행할 기계에 따라 필요한 명령이 달라지는 예')
    gpu=t>=487.45
    panel(im,'water_render',(200,60,1720,1020),85,302,618,390,96)
    mid(im,393,751, '물결을 그리는 셰이더',34,GOLD)
    if not gpu:
        rect(im,65,255,644,564,BG)
        rect(im,165,301,462,293,None,DIM,5)
        for i,word in enumerate(['게임 실행','입력 처리','캐릭터 이동']):
            txt(im,211,367+i*79,word,34,PAPER);rect(im,481,353+i*79,87,21,TEAL)
        mid(im,396,700,'게임 프로그램',35,GOLD)
        chip(im,1552,444,'CPU',TEAL)
        arrow(im,(760,445),(985,445),GOLD)
        rect(im,1025,328,272,234,None,DIM)
        for i,w in enumerate([200,136,163,110,190]):rect(im,1055,362+i*36,w,10,TEAL if i%2 else GOLD)
        arrow(im,(1330,445),(1410,445),GOLD)
        mid(im,1170,663,'CPU 실행 파일',34)
        mid(im,1320,803,'같은 명령 체계를 쓰는 PC에 배포',34,TEAL)
    else:
        for j in [0,1]:
            y=332+321*j;c=[TEAL,GOLD][j]
            chip(im,1672,y,'GPU '+'AB'[j],c)
            line(im,(758,505),(842,505),MUTED)
            line(im,(842,505),(842,y),MUTED)
            arrow(im,(842,y),(976,y),c)
            for i,w in enumerate(([190,102,180,60],[75,180,141,210])[j]):rect(im,1054,y-52+i*32,w,14,c)
            arrow(im,(1320,y),(1498,y),c)
            mid(im,1180,y+107,'기기별 실행 명령',30,c)
        if t>=492.4:mid(im,960,853,'GPU의 제조사와 세대, 드라이버 버전까지 고려합니다.',32,GOLD)
    return im
def stutter(t):
    if t<522.84:
        im=page('실행할 기기를 미리 안다면?','콘솔과 PC','같은 물결이라도 실행 대상에 따라 준비 과정이 달라집니다.')
        panel(im,'water_render',(170,80,1750,1040),68,281,774,470,80)
        mid(im,455,816,'물결을 그리는 셰이더',33,GOLD)
        arrow(im,(897,500),(1095,500),GOLD);chip(im,1280,500,'정해진 GPU',TEAL)
        txt(im,1460,470,'콘솔',43,GOLD);txt(im,1460,548,'미리 준비하기 수월',33)
        return im
    ready=t>=542
    im=page('준비하는 시점이 끊김을 바꿉니다','프레임 시간  /  Frame Time','설명 모형  ·  막대 하나는 한 프레임에 걸린 시간입니다.')
    k=min(200,max(0,round((t-(543 if ready else 524))*18)))
    if not ready and k>=75:k=75 if t<532 else 75+int(19*(t-532))
    panel(im,'water_render',(170,80,1750,1040),68,281,774,470,k)
    mid(im,455,816,'미리 준비한 물결' if ready else '처음 물결이 나타나는 순간',33,GOLD)
    for j in [0,1]:
        if not j or ready or t>=533.4:
            y=464+j*304;c=CORAL if not j else TEAL
            txt(im,951,y-202,'플레이 도중 컴파일' if not j else '로딩 중에 미리 준비',34,c)
            line(im,(947,y),(1830,y),MUTED,3)
            for i in range(21):
                h=173 if i==11 and not j else 52+int(5*math.sin(i))
                rect(im,961+i*41,y-h,30,h,c if i==11 else DIM)
            if not j:txt(im,1464,y-147,'한 프레임 지연',31,CORAL)
            else:txt(im,1420,y-126,'준비된 결과 사용',32,TEAL)
            if j==int(ready):
                x=961+int(20*ease(t,542.55 if ready else 525.4,546.8 if ready else 531.6))*41
                if not ready and 528.16<=t<532:x=961+11*41
                rect(im,x,y+13,30,9,GOLD)
    if not ready and 528.16<=t<532:
        rect(im,68,688,774,63,BG);mid(im,455,720,'컴파일 중  ·  다음 프레임 대기',32,CORAL)
    if t>546.6:mid(im,1380,842,'기기에 맞춰 준비한 결과를 함께 배포하기도 합니다.',30,GOLD)
    return im


def projection(t):
    im=page('같은 높이인데 왜 작게 보일까?','정점 셰이더  /  Vertex Shader','카메라를 옆에서 본 투영 모형  ·  두 기둥의 실제 높이는 같습니다.')
    origin=(164,713);screen=501
    line(im,(105,713),(1246,713),DIM,3)
    rect(im,screen-4,255,8,458,PAPER)
    mid(im,screen,222,'화면',32)
    rect(im,100,678,62,67,TEAL);dot(im,origin,13,GOLD)
    mid(im,162,787,'카메라',32,TEAL)
    x2=941+259*ease(t,52.7,56.6)
    # Intersections with the virtual image plane from a single pinhole.
    for j,(x,c,name) in enumerate([(776,TEAL,'가까운 기둥'),(x2,GOLD,'먼 기둥')]):
        h=376*(501-164)/(x-164)
        rect(im,x-12,337,24,376,c)
        mid(im,x,769,name,29,c)
        u=ease(t,46.6+j*.75,48+j*.75)
        if u>0:line(im,origin,mix(origin,(x,337),u),c,4)
        dot(im,(x,337),13,c,BG)
        if t>=48.75+j*.5:
            dot(im,(501,713-h),12,c,BG)
            line(im,(501,713-h),(519+20*j,713-h),c,4)
            rect(im,519+20*j,713-h,12,h,c)
    if t<48.75:
        panel(im,'vertices',(578,174,1342,938),1280,275,554,554)
        mid(im,1557,245,'공간 속 정점',32)
    else:
        rect(im,1290,289,540,425,'#132721',DIM)
        mid(im,1560,243,'투영된 높이 비교',32)
        for j,(x,c) in enumerate([(776,TEAL),(x2,GOLD)]):
            h=376*(501-164)/(x-164)*1.65
            rect(im,1390+j*268,710-h,70,h,c)
            mid(im,1425+j*268,754,['가까움','멀리'][j],29,c)
        if t>=57:
            progress(im,['정점 셰이더의 출력','클립 공간 좌표','원근 나눗셈과 화면 변환'],int(t>=60.4)+int(t>=63))
    return im
def painter(t):
    im=page('한 칸을 몇 번이나 다시 칠했을까?','오버드로  /  Overdraw','멀리 있는 풍경부터 차례로 겹쳐 그리는 설명용 그림')
    d=ImageDraw.Draw(im);x=593;y=545
    n=1+int(t>=249.9)+int(t>=250.9)+int(t>=252)
    pal=['#7dbbd1','#446956','#86584a','#ffcb6c']
    rect(im,76,239,1000,550,pal[0])
    dot(im,(881,337),58,'#ffe4a3')
    if n>=2:
        d.polygon([(76,646),(340,382),(411,455),(556,296),(759,497),(879,414),(1075,605),(1075,788),(76,788)],pal[1])
        d.polygon([(476,392),(556,296),(645,385),(547,359)],'#f7edd2')
    if n>=3:
        rect(im,272,446,643,344,pal[2])
        d.polygon([(188,450),(591,312),(982,450)],'#402c32')
        for a in [340,710]:
            for b in [491,619]:rect(im,a,b,104,81,'#252d36',GOLD,4)
    if n>=4:
        dot(im,(594,453),40,pal[3]);rect(im,549,503,90,138,pal[3])
        for sign in [-1,1]:
            line(im,(594+sign*32,521),(594+sign*95,610),pal[3],28)
            line(im,(594+sign*23,613),(594+sign*47,750),pal[3],34)
    if t>=248.8:
        rect(im,x-19,y-19,39,39,None,BG,7);rect(im,x-19,y-19,39,39,None,PAPER,4)
        line(im,(x+20,y),(1076,y),PAPER,3)
    for i,name in enumerate(['하늘','산','건물','사람']):
        yy=307+105*i
        rect(im,1179,yy-34,72,68,pal[i] if i<n else DIM)
        txt(im,1290,yy,name,34)
        if i<n:txt(im,1497,yy,('최종 색' if n==4 else '현재 색') if i==n-1 else ('덮여서 사라짐' if t>=257 else '덮임'),32,GOLD if i==n-1 else MUTED)
    txt(im,1175,762,f'색 계산  {n}회     남은 색  1개',39,GOLD)
    if 257<=t<262.8:
        ii=min(3,int((t-257)/1.45));rect(im,1167,261+ii*105,666,91,None,GOLD,4)
    if t>=262.8:mid(im,576,845,'겹친 칸에 반복한 계산이 오버드로입니다.',34,TEAL)
    return im
def compiler(t):
    pso=t>=509.73
    im=page('물결을 그릴 준비가 끝나려면','파이프라인 상태 객체  /  PSO' if pso else '셰이더 컴파일  /  Compilation','실행 코드와 그릴 때 필요한 설정을 구분한 설명입니다.')
    panel(im,'water_render',(35,105,1715,1050),1235,315,605,340,84)
    mid(im,1537,735,'준비된 상태로 그리기',35,GOLD)
    if pso:
        for j,n in enumerate(['셰이더 코드','렌더 상태']):
            y=358+302*j
            rect(im,85,y-90,487,179,None,TEAL if not j else GOLD,4)
            mid(im,328,y-26,n,38)
            mid(im,328,y+38,['정점 · 픽셀 셰이더','깊이 검사 · 블렌딩 등'][j],29,MUTED)
            line(im,(575,y),(685,y),MUTED)
            line(im,(685,y),(685,505),MUTED)
        arrow(im,(685,505),(789,505),TEAL)
        rect(im,796,417,253,175,None,GOLD if t>=513 else DIM)
        mid(im,922,505,'PSO',51,GOLD)
        arrow(im,(1068,505),(1212,505),GOLD if t>514 else DIM)
    else:
        for j,(n,desc) in enumerate([('게임에 담긴 중간 표현','DXIL 또는 SPIR-V'),('내 PC의 드라이버','현재 GPU에 맞게 변환'),('GPU 실행 코드','물결을 그릴 때 사용')]):
            y=309+224*j
            c=GOLD if j==int(t>=504.78)+int(t>=507.1) else TEAL if j==0 else MUTED
            rect(im,85,y-69,886,139,None,c)
            txt(im,121,y,n,35,c)
            if t>=500.6+j*3:txt(im,581,y,desc,30)
            if j<2:arrow(im,(529,y+75),(529,y+145),c)
        line(im,(972,756),(1104,756),GOLD);line(im,(1104,756),(1104,499),GOLD);arrow(im,(1104,499),(1214,499),GOLD)
    return im
def cache(t):
    im=page('다시 실행하면 왜 더 빨라질까?','셰이더 캐시  /  Shader Cache','저장한 결과가 현재 환경에 맞을 때만 다시 쓸 수 있습니다.')
    panel(im,'water_render',(90,60,1750,1020),82,301,550,318,92)
    mid(im,357,681,'저장해 둔 물결 셰이더',34)
    arrow(im,(672,477),(785,477))
    for i,n in enumerate(['게임 버전','그래픽 장치','드라이버']):
        y=359+126*i;c=GOLD if i==2 and t>=563.5 else TEAL
        rect(im,811,y-43,434,87,None,c,3)
        txt(im,840,y,n,30,PAPER)
        txt(im,1092,y,'변경' if c==GOLD else '일치',30,c)
    for i,n in enumerate(['저장한 결과 재사용','호환성 확인 후 재준비']):
        y=347+303*i;c=[TEAL,GOLD][i] if i==int(t>=563.5) else DIM
        line(im,(1245,477),(1310,477),MUTED)
        line(im,(1310,477),(1310,y),c)
        arrow(im,(1310,y),(1392,y),c)
        mid(im,1628,y,n,34,c if c!=DIM else MUTED)
    if t>=567:mid(im,960,826,'업데이트 뒤에는 다시 준비할 부분이 생길 수 있습니다.',34,GOLD)
    elif t>560:mid(im,960,826,'예를 들어 드라이버 버전이 바뀌면?',34,TEAL)
    return im
