"""Honey modeling lesson. Compose the supplied film and author's measurements at delivery size."""
import math,json
from functools import lru_cache
from PIL import Image, ImageDraw, ImageOps
from design import V, G, S, P, font, D, W, M, Y, O, L, ink
import model_voice as voice
from math import sin,cos,pi

folder=voice.W
line='#415251'
gray='#223334'
pale='#d6e8e3'
blue='#8acaf5'
clay='#ffb67d'
cloud='#e9e5e1'
def ease(t,a=.0,b=1.):
    u=max(0,min(1,(t-a)/(b-a)))
    return u*u*(3-2*u)

@lru_cache(40)
def source(i):
    with Image.open(V/f'pic{i}' if isinstance(i,int) else i) as pic:
        if pic.mode=='RGBA':
            neutral=Image.new('RGB',pic.size,cloud)
            neutral.paste(pic,mask=pic.getchannel('A'))
            return neutral
        return pic.convert('RGB')

def txt(x,y,s,size=44,c=W,weight=730,a='lm',limit=1720):
    while font(size,weight).getlength(s)>limit:size-=1
    assert size>=22,s
    pen.text((x,y),s,font=font(size,weight),anchor=a,fill=c)
def mid(x,y,s,size=44,c=W,limit=1700):
    txt(x,y,s,size,c,750,'mm',limit)
def stroke(points,c=M,w=5):
    pen.line(points,c,width=w,joint='curve')
def dot(x,y,r,c=Y,bg=None,w=5):
    pen.ellipse((x-r,y-r,x+r,y+r),fill=bg,outline=c,width=w)
def vec(a,b,c=Y,w=5,both=False,tip=17):
    stroke([a,b],c,w)
    for i,j in [(a,b),(b,a)][:1+int(both)]:
        angle=math.atan2(j[1]-i[1],j[0]-i[0])
        pen.polygon([j]+[(j[0]-tip*cos(angle+s),j[1]-tip*sin(angle+s)) for s in (-.48,.48)],fill=c)
def gap(a,b,c=L,w=3):
    x,y=a;dx,dy=b[0]-x,b[1]-y
    n=max(1,int(math.hypot(dx,dy)/17))
    for i in range(n):
        stroke([(x+i*dx/n,y+i*dy/n),(x+(i+.48)*dx/n,y+(i+.48)*dy/n)],c,w)
def pic(i,x,y,w,h,crop=None,fit=False):
    p=source(i)
    if crop:p=p.crop(crop)
    f=ImageOps.fit if fit else ImageOps.contain
    p=f(p,(w,h),Image.Resampling.LANCZOS)
    page.paste(p,(int(x+(w-p.width)/2),int(y+(h-p.height)/2)))
def begin(k,title,ref):
    global page,pen
    page=Image.new('RGB',(1920,1080),D)
    pen=ImageDraw.Draw(page)
    txt(84,60,'모델링   /   '+k,33,Y)
    txt(1834,60,ref,30,L,'code','rm',1190)
    txt(80,139,title,62,W,825)
    stroke([(82,202),(1838,202)],line,2)
def label(x,y,name,t,d=0.0,w=490):
    mid(x,y,name,40,M if t>=d else L,w)
def mark(x,y,r=30,col=Y):
    dot(x,y,r+2,ink,None,10)
    dot(x,y,r,col,None,6)
def section(i,x,y,w,h):
    pic(4,x,y,w,h,(296*i+1,47,296*(i+1)-2,752),True)

# Source frame numbers refer to the 60 Hz local MP4 supplied with the brief.
# All source shots use video only. Whole frames are repeated to slow them down.
film={
 'studio':('game',0,143,(438,212,1470,870),(989,292,850,542),.09,.92),
 'jaw':('x',329,365,(702,0,1782,1080),(82,230,630,630),.06,.78),
 'locks':('x',376,466,(665,0,1745,1080),(82,230,630,630),.04,.87),
 'visor':('x',694,745,(487,0,1567,1080),(82,230,630,630),.03,.79),
 'shell':('x',481,580,(678,0,1758,1080),(82,230,630,630),.03,.74),
 'palm':('x',638,688,(361,0,1521,1080),(82,230,676,630),.04,.80)
}
def sheet(n):
    return V/'original'/f'{n:03}.jpg'
def shotfile(n):
    return folder/'stills'/f'{n}.png'
def prepare():
    import edit as e
    selected=[329,352,365,390,428,459,697,719,742,647,663,684,522,554,576]
    (folder/'stills').mkdir(parents=True,exist_ok=True)
    if not all(shotfile(i).is_file() for i in selected):
        expr='+'.join('eq(n\\,%d)'%(i-300) for i in selected)
        e.ff(['-threads',2,'-ss',5,'-i',S,'-vf','select='+expr,'-frames:v',len(selected),'-fps_mode','passthrough','-threads',1,folder/'stills/f%d.png'])
        for i,n in enumerate(sorted(selected),1):
            (folder/f'stills/f{i}.png').replace(shotfile(n))
    # Only the layout header is read. The mesh stays inside the installed game.
    with (G/'motion/honey.bin').open('rb') as f:
        meta=json.loads(f.read(int.from_bytes(f.read(4),'little')))
        assert list(meta)==['armor','ink','visor','skin','hair','shadow']
def watch(k,t,preview):
    src,start,end,crop,(x,y,w,h),a,b=film[k]
    if preview:
        n={'studio':39,'jaw':352,'locks':428,'visor':719,'shell':554,'palm':663}[k]
        pic(sheet(n) if src=='game' else shotfile(n),x,y,w,h,crop,True)

def open_files(k,t):
    begin('작업 준비','캐릭터를 만드는 법과 게임에서 불러오는 법','docs/Honey.html    /    src/hero.js')
    if k=='studio':
        mid(500,255,'제작 기록',40,M)
        mid(1414,255,'게임 실행 화면',40,Y)
        pic(V/'guide_lr.png',82,292,851,542,(110,0,607,317),True)
        return
    pic(V/'guide_lr.png',82,237,803,468,(100,16,608,312),True)
    txt(90,790,'docs/Honey.html',46,M,'code')
    txt(553,790,'제작 단계와 요청문',33,W)
    stroke([(940,247),(940,839)],line,2)
    txt(1011,281,'motion/honey.bin',47,Y,'code')
    txt(1010,349,'게임에 들어 있는 여섯 묶음',35,L)
    for j,(key,desc) in enumerate([('armor','갑옷'),('ink','윤곽선'),('visor','얼굴 가리개'),('skin','피부'),('hair','머리카락'),('shadow','그림자')]):
        x=1010+406*(j%2);y=453+91*(j//2)
        txt(x,y,key,41,M if t>.22 else W,'code')
        txt(x+179,y,desc,34)
    vec((1020,699),(1020,762))
    txt(1067,772,'src/hero.js',42,Y,'code')
    txt(1370,772,'읽어서 화면에 그리기',36,W)

def planes(k,t):
    rear=k=='rear'
    begin('기준 그림','등 뒤에 붙은 부품은 어디에 달릴까?' if rear else '한 캐릭터를 세 방향에서 읽는 법','Honey  /  Model 01')
    for j,(i,word) in enumerate([(1,'정면'),(3,'측면'),(4,'후면')]):
        x=87+j*568
        section(i,x,235,257,616)
        txt(x+285,296,word,42,Y if (rear and i==4) or (not rear and i!=4) else L)
        txt(x+285,359,['어깨너비','몸통 깊이','꼬리 위치'][j],37,W)
        if not rear and i<=3 and t>(.16 if i==1 else .55):
            left,right=(60,195) if i==1 else (79,150)
            for a in (left,right):stroke([(x+a,363),(x+a,411)],ink,5)
            vec((x+left,375),(x+right,375),D,10,True,21)
            vec((x+left,375),(x+right,375),M,5,True,14)
            stroke([(x+right+10,375),(x+271,416),(x+438,416)],ink,8)
            stroke([(x+right+10,375),(x+271,416),(x+438,416)],M,4)
        if rear and i==1:
            txt(x+285,506,'앞에서',33,L)
            txt(x+285,560,'가려지는 곳',33,L)
        if rear and i==4:
            cx=x+128;cy=492
            mark(cx,cy,29,Y)
            if t>.35:
                stroke([(cx+32,cy),(x+280,cy),(x+330,531)],Y,5)
                pic(7,x+282,539,295,254)
def measure(k,t):
    floor=k=='floor'
    begin('좌표 읽기','그림에서 자를 높이는 어디일까?' if floor else '그림을 잴 때 먼저 원점을 정한다','Honey  /  Model 02   /   reference px')
    section(0,347,226,263,637)
    # The displayed portrait is a guide, not the full-size source sheet.
    x=479;y=856;z=298
    gap((90,234),(796,234),L);stroke([(x,219),(x,865)],D,8);stroke([(x,219),(x,865)],M,4)
    txt(96,276,'그림의 왼쪽',31,L)
    vec((99,315),(x-6,315),M,5,True)
    mid(222,368,'x = 939',39,M)
    gap((112,y),(827,y),Y)
    txt(632,816,'발바닥',36,Y)
    if floor:
        vec((725,y-12),(725,z),Y,6,False,23)
        gap((129,z),(799,z),O,5);mark(x,z,11,O)
        txt(753,595,'1,337',36,Y)
        txt(924,286,'발바닥의 그림 좌표',38,L)
        txt(926,367,'1,634',61,Y,'code')
        if t>.22:
            txt(925,482,'발에서 위로 올라간 거리',37,L)
            txt(922,552,'− 1,337',53,W)
            stroke([(925,621),(1776,621)],line)
        if t>.58:txt(925,702,'그림 위에서 297 px',56,M)
    else:
        txt(924,282,'몸의 가운데를 0으로 잡기',44,M)
        txt(924,410,'가로 위치 = 그림의 x − 939',51)
        if t>.30:
            txt(924,558,'중심선 위의 점',35,L)
            txt(924,633,'939 − 939 = 0',56,Y)
    txt(924,816,'수치는 제작 도면 기준  ·  인물 그림은 위치 예시',30,L)

def half(cx,cy,r,front,back,t):
    return cx+r*cos(t),cy+(front if sin(t)>=0 else back)*sin(t)

def loops(k,t):
    name={'sum':'너비와 깊이가 1밖에 차이 나지 않는다','round':'같은 중심에 원을 그리면 놓치는 부분','rings':'앞뒤가 다른 반쪽 타원 두 개 잇기'}
    begin('헬멧 단면',name[k],'Honey  /  Model 02   /   top view')
    cx,cy=470,506
    r,front,back=262,296,226
    pts=[half(cx,cy,r,front,back,pi*i/120) for i in range(241)]
    if k=='round':
        dot(cx,cy,r,L,None,3)
        for x in [cx-1,cx+1]:
            stroke([(x,cy+263),(x,cy+295)],O,6);stroke([(x,cy-261),(x,cy-226)],O,6)
        txt(925,295,'원을 쓰면 앞뒤 모두 131',44,L)
        txt(925,426,'앞   148 − 131',51,Y)
        txt(1480,426,'17 부족',49,O)
        if t>.34:
            txt(925,555,'뒤   131 − 113',51,M)
            txt(1480,555,'18 초과',49,O)
        txt(925,732,'앞과 뒤를 따로 입력한다',51,W)
    elif k=='sum':
        txt(920,325,'너비',39,L)
        txt(920,414,'131 × 2  =  262',62,W)
        if t>.32:
            txt(920,566,'깊이',39,L)
            txt(920,655,'148 + 113  =  261',62,Y)
    else:
        for j,(name,val,c) in enumerate([('왼쪽과 오른쪽','131',W),('앞쪽 깊이','148',Y),('뒤쪽 깊이','113',M)]):
            if t>[0,.20,.50][j]:
                y=300+j*142
                txt(950,y,name,48,c);txt(1580,y,val,63,c,'code')
        if t>.71:txt(950,785,'양쪽 끝점에서 연결',44,W)
    gap((150,cy),(792,cy),L,3);gap((cx,267),(cx,818),L,3)
    for j,c in [(0,Y),(1,M)]:
        part=ease(t,.15+j*.32,.47+j*.32) if k=='rings' else 1
        start=j*120;piece=pts[start:start+round(120*part)+1]
        if len(piece)>1:stroke(piece,c,8)
    dot(cx,cy,9,W,W)
    mid(cx-63 if k=='round' else cx,237,'뒤',31,M);mid(cx,852,'앞',31,Y)
    if k!='rings':
        vec((cx+6,cy),(cx+r-6,cy),W,4)
        vec((cx,cy+7),(cx,cy+front-6),Y,4)
        vec((cx,cy-7),(cx,cy-back+7),M,4)
        mid(cx+132,cy-42,'131',37,W)
        mid(cx-72,cy-99,'113',39,M)
        mid(cx-72,cy+135,'148',39,Y)
    for xx in (cx-r,cx+r):dot(xx,cy,10,W,D,4)
    if k=='rings':
        for n in range(20):
            if n/20<ease(t,.15,.8):
                dot(*pts[n*12],7,W,W)

def dome(t):
    begin('헬멧 단면','높이가 달라지면 단면도 달라진다','Model 02   /   cross sections')
    # Project elliptical sections under an orbit camera in model coordinates.
    turn=.24+.7*ease(t); tilt=1.12-.81*ease(t,0,.47)
    def project(angle,phi):
        x,z=half(0,0,131,148,113,angle)
        x*=cos(phi); z*=cos(phi)
        x,z=x*cos(turn)-z*sin(turn),x*sin(turn)+z*cos(turn)
        return (571+x*2.63,496+98*ease(t,0,.47)+(z*sin(tilt)-132*sin(phi)*cos(tilt))*2.56)
    rows=[0,.16,.32,.48,.64,.80,.96,1.12,1.28,1.44,pi/2]
    top=ease(t,.18,.84)*10
    for j in range(24):
        a=j*pi/12
        if top>.04:stroke([project(a,rows[min(i,10)]) for i in range(int(top)+1)]+[project(a,top*pi/20)],'#617574',2)
    for i,phi in enumerate(rows):
        if i>top:break
        path=[project(j*pi/90,phi) for j in range(181)]
        stroke(path,Y if i==0 else M,7 if i==0 else 4)
        if i==0 or i==int(top):
            for a in path[::15]:dot(*a,5,W,W)
    txt(1070,290,'공개된 헬멧 단면',39,Y)
    txt(1070,379,'[1337, 131, 148, 113]',49,W,'code')
    stroke([(1070,459),(1790,459)],line,3)
    txt(1070,540,'높이마다 반복할 일',37,M)
    txt(1070,626,'폭 재기  →  앞뒤 깊이 재기',46,W)
    if t>.34:txt(1070,707,'점을 같은 순서로 연결하기',45,W)
    txt(1070,821,'노란 줄은 공개 치수  ·  나머지는 설명용 예시',30,L)
def mesh(k,t):
    twin=k=='order'
    begin('메시 연결','점 하나가 밀리면 어느 쪽이 틀어질까?' if twin else '고리 두 줄 사이를 어떻게 채울까?','Model 02   /   mesh example')
    def grid(x,y,shift,w):
        # Equal sample counts. Columns are in the same spatial locations in A and B.
        def vertex(j,row):
            return (x+w*(j-2)*(.87 if row else 1),y+245*row-18*(j-2)**2)
        for j in range(4):
            if j+1+shift<=4:stroke([vertex(j,0),vertex(j+shift,1)],'#617574',4)
        if not shift:stroke([vertex(4,0),vertex(4,1)],'#617574',4)
        p=[vertex(1,0),vertex(2,0),vertex(2+shift,1),vertex(1+shift,1)]
        if twin or t>.31:
            pen.polygon(p,fill='#3b2821' if shift else '#1c433d')
            if twin or t>.58:pen.polygon([p[0],p[2],p[3]],fill='#6c4934' if shift else '#51452c')
            stroke(p+[p[0]],O if shift else M,6)
        if twin or t>.60:stroke([p[0],p[2]],Y,6)
        for row in range(2):
            stroke([vertex(j,row) for j in range(5)],L,4)
            for j in range(5):
                u,v=vertex(j,row)
                active=(u,v) in p and (row or twin or t>.14)
                col=Y if active else L
                dot(u,v,11 if active else 7,col,col)
                mid(u,v+(52 if row else -52),str(j),36,col)
    if twin:
        grid(482,445,0,168);grid(1439,445,1,168)
        mid(480,275,'같은 번호 연결',43,M)
        mid(1440,275,'아래쪽만 한 칸 밀림',43,O)
        mid(480,826,'위 1·2  →  아래 1·2',36,M)
        mid(1440,826,'위 1·2  →  아래 2·3',36,O)
    else:
        grid(644,463,0,241)
        for j,word in enumerate(['고리마다 두 점','네 점을 연결','삼각형 두 장']):
            if t>[0,.31,.58][j]:
                txt(1295,370+140*j,word,48,[W,M,Y][j])
        mid(644,836,'고리의 일부를 펼친 모습',33,L)

def fixed(k,t):
    if k=='four':
        begin('형태 확인','모델은 돌리고 카메라와 조명은 고정한다','Honey  /  Model 03')
        for i,lab in enumerate(['정면','45°','측면','후면']):
            x=169+i*429
            section(i+1,x,226,240,567)
            if t>.12*i:
                stroke([(x,796),(x+240,796)],M,5)
            label(x+120,837,lab,t,.12*i)
    if k=='overlay':
        begin('형태 확인','그림과 모델 사이의 틈을 찾는다','Honey  /  front overlay')
        for j,name in enumerate(('기준 그림','렌더링','겹쳐 보기')):
            x=95+j*391;pic(3,x,224,236,560,(j*342+7,0,(j+1)*342-6,810),True)
            mid(x+118,831,name,37,Y if j==2 else W)
        if t>.07:
            mark(957,366,34,Y)
            pic(3,1241,230,498,238,(699,132,1017,284),True)
            txt(1774,350,'어깨',30,Y,700,'mm')
        if t>.34:
            mark(918,496,35,M)
            pic(3,1241,505,498,265,(695,287,1012,456),True)
            txt(1774,642,'손',30,M,700,'mm')
        mid(1498,829,'빨강과 청록이 갈라진 경계',32,L)
    if k=='module':
        begin('수정 요청','부품을 나눠야 수정할 범위를 정할 수 있다','Model 03   /   example brief')
        for j,(crop,word) in enumerate([((1010,165,1447,732),'몸통'),((919,214,1460,942),'옷'),((375,0,1550,1020),'장갑')]):
            x=88+j*590
            pic(shotfile([522,554,684][j]),x,237,557,370,crop)
            mid(x+278,657,word,39,Y if j==2 else W)
        txt(90,782,'“몸통과 옷, 장갑을 따로 만들어 줘. 카메라와 조명은 뷰어에만 둬.”',46,M)
        txt(94,849,'Three.js   /   build()  →  캐릭터 묶음 반환',30,L)

def orig_and_sheet(k,t):
    layout={
        'jaw':('얼굴','둥근 덩어리에서 턱선이 생길 때까지',[329,352,365],['기본 덩어리','뺨과 턱','얼굴 윤곽']),
        'locks':('헤어','덩어리를 잡은 뒤 끝에서 갈라 준다',[390,428,459],['정수리','갈라지는 끝','앞머리']),
        'visor':('헬멧','같은 앞머리가 테두리를 따라 휘어진다',[697,719,742],['착용 전','얼굴 열림','닫힘']),
        'shell':('의상','팔의 크기를 소매로 전달하는 방법',[522,554,576],['몸의 형태','몸에 맞춘 옷','겉면 장식']),
        'palm':('장갑','손바닥에서 손가락 끝까지',[647,663,684],['손바닥','손가락 마디','쥔 손'])
    }
    unit,title,frames,names=layout[k]
    begin(unit,title,'@azakhary   /   60 fps   /   slow motion')
    _,a,b,crop,_,start,end=film[k]
    left=810 if k=='palm' else 765
    width=325 if k=='palm' else 342
    mid((left+1828)//2,288,'한 동작에서 뽑은 세 장면',36,L)
    for i,n in enumerate(frames):
        x=left+i*(width+17)
        pic(shotfile(n),x,354,width,337,crop,True)
        done=t>=start+(n-a)/(b-a)*(end-start)
        stroke([(x,697),(x+width,697)],Y if done else line,6)
        mid(x+width//2,766,names[i],38,Y if done else W,width-4)
def face(k,t):
    if k=='lip':
        begin('표정','옆모습에서 먼저 보이는 입술의 차이','Honey  /  Fit 05')
        for x,n,crop,tag in [(247,9,(966,55,1344,426),'첫 모델'),(1055,8,(1060,90,1520,542),'기준 그림')]:
            pic(n,x,236,556,539,crop,True)
            mid(x+278,828,tag,42,W)
        if t>.16:mark(672,568,55,O)
        if t>.60:mark(1486,678,54,M)
        return
    if k=='profile':
        begin('표정','머리는 고정하고 입술만 다시 확인한다','Honey  /  Fit 05   /   comparison')
        for row,(n,tag) in enumerate([(9,'수정 전'),(8,'수정 후')]):
            y=226+row*301
            txt(91,y+133,tag,40,O if not row else M)
            for i in range(3):
                # Crop to the same eye line and chin height in both of the published sheets.
                left=([73,533,1008] if not row else [30,531,1055])[i]
                rect=(left,146,left+314,352) if not row else (left,821,left+500,1149)
                pic(n,351+i*474,y,430,282,rect,True)
        for j,tag in enumerate(['정면','35°','측면']):mid(565+474*j,851,tag,34,L)
        return
    titles={'ratio':'눈높이에서 턱 끝까지를 자로 삼는다','smile':'미소는 입의 너비와 양 끝의 높이로 읽는다','resize':'크기가 바뀌어도 같은 표정을 유지하려면?'}
    begin('표정',titles[k],'Honey  /  Fit 05   /   relative scale')
    # The numerical values belong to the author's sheet, not to this resized example.
    pic(8,99,233,587,624,(24,66,504,576),True)
    if k=='ratio':
        gap((120,592),(780,592),ink,6);gap((120,593),(780,593),M,4)
        gap((248,794),(780,794),ink,7);gap((248,794),(780,794),M,4)
        vec((726,593),(726,794),M,6,True)
        txt(769,589,'눈높이',35,M);txt(769,793,'턱 끝',35,M)
        txt(1038,334,'기준 그림에서 잰 길이',40,L)
        txt(1037,465,'눈높이  →  턱 끝',53,W)
        if t>.32:txt(1038,630,'155 px',86,M,'code')
        return
    # The two mouth corners sit 5 drawing pixels above the center.
    mark(407,715,67,Y)
    if k=='smile':
        cx=1252;cy=518
        txt(812,264,'입의 가로 폭',38,L)
        txt(1125,264,'59 ÷ 155  ≈  38%',51,Y)
        vec((cx-301,381),(cx+301,381),Y,5,True)
        for i in [-1,1]:gap((cx+i*301,400),(cx+i*301,cy),Y,3)
        gap((873,cy),(1717,cy),L)
        stroke([(cx+301*u/60,cy+51*(1-(u/60)**2)) for u in range(-60,61)],W,9)
        if t>.21:
            vec((1621,cy+51),(1621,cy),M,4,True,13)
            gap((cx,cy+51),(1717,cy+51),M)
            txt(812,699,'입꼬리 높이',38,L)
            txt(1125,699,'5 ÷ 155  ≈  3%',51,M)
        txt(812,816,'입의 가운데부터 양 끝까지의 높이 차이',34,L)
    else:
        for j,header in enumerate(['기준','그림','연습 예시']):
            txt([831,1304,1570][j],288,header,37,M if j==2 else L)
        for i,(a,b,c) in enumerate([('눈에서 턱까지','155','100'),('입 너비','59','약 38'),('입꼬리 높이','5','약 3')]):
            y=420+128*i
            stroke([(825,y-68),(1820,y-68)],line,2)
            txt(831,y,a,43);txt(1305,y,b,47,Y)
            if t>i*.24:txt(1570,y,c,46,M)
        txt(828,821,'모델에서 잰 길이 × 그림 속 비율',38,L)
def switch(t):
    begin('헤어','헬멧을 썼을 때 앞머리가 이어지는가?','Honey  /  Fit 06')
    pic(10,96,220,1728,584)
    for i,s in enumerate(['헬멧을 쓰기 전','이마가 보일 때','가리개를 내린 뒤']):
        mid(455+i*515,839,s,35,W)
    if t>.18:
        for x,y in [(385,592),(882,598),(1392,597)]: mark(x,y,49,Y)
def offset(t):
    begin('의상','팔이 굵어지면 소매와 장식도 함께 움직인다','Fit 07   /   section example')
    for j,(cx,word) in enumerate([(358,'팔의 단면'),(951,'여유를 더한 소매'),(1547,'겉면에 붙는 장식')]):
        mid(cx,282,word,41,W)
        r=125+49*ease(t,.47,.87)
        def cuff(a,d):
            u=a*pi/90
            return cx+(r+d)*cos(u),567+(r*1.06+d)*sin(u)
        for d,col in [(0,clay),(33,blue)][:1+min(j,1)]:
            loop=[cuff(a,d) for a in range(181)]
            if not d:pen.polygon(loop,'#4a3029')
            stroke(loop,col,7)
        if j==2:
            stroke([cuff(a,48) for a in range(-19,20)],Y,24)
            dot(*cuff(0,51),12,Y,ink,4)
        if j<2:vec((cx+247,561),(cx+343,561),L,4)
        mid(cx,843,['팔 크기','팔 크기 + 간격','소매 바깥쪽'][j],35,[clay,blue,Y][j])
def fit(k,t):
    n={'fit':0,'pierce':1,'refit':2}[k]
    begin('소매 실험',['팔만 굵어지면 어떤 일이 생길까?','피부가 소매 위로 나오는 이유','커진 팔에 맞춰 소매를 다시 계산하면?'][n],'Fit 07   /   pilot study   /   straight arm')
    txt(119,260,'별도 실험  ·  팔을 편 자세',33,L)
    txt(829,260,'위팔 네 곳  +10 mm',34,W)
    for x,c,word in [(1452,clay,'팔'),(1636,blue,'소매')]:
        stroke([(x,262),(x+59,262)],c,6);txt(x+80,258,word,32,c)
    for j,(name,start,inside,dist) in enumerate([('원래 팔',43,'0','+5.87'),('기존 소매 유지',411,'761','−4.81'),('소매 다시 맞춤',779,'0','+4.69')]):
        x=141+j*556; cx=x+246
        if j==2 and n!=2:continue
        mid(cx,334,name,38,[W,O,M][j])
        # Exact slice from the published pilot plot, excluding the English labels.
        pic(11,x,374,491,347,(start,110,start+324,411))
        if j==1 and (k!='fit' or t>.61):
            mark(cx-115,582,38,O)
        if n>0 and (j<2 or t>.2):
            mid(cx,759,'파묻힌 점  '+inside+'개',41,[W,O,M][j])
            mid(cx,825,'최소 간격  '+dist+' mm',33,L)
    if n<2:
        txt(1368,437,'팔 반지름',40,L)
        txt(1368,518,'+ 1 cm',63,clay,'code')
        if n==1:
            txt(1368,645,'소매 정점 수',35,L)
            txt(1368,724,'10,961개',52,W)
def bend(t):
    begin('다음 확인','팔을 굽혔을 때는 면도 살핀다','Fit 07   /   proposed test')
    # Cross-section of an arm and a segment of the sleeve mesh.
    mid(534,272,'정점만 검사',40,Y)
    mid(1396,272,'면을 따라 검사',40,M)
    for cx in [534,1396]:
        cy=615
        dot(cx,cy,185,clay,'#4c3026',6)
        mid(cx,696,'팔 단면',34,clay)
        left=(cx-254,cy-82);right=(cx+254,cy-82);tip=(cx,334)
        stroke([left,tip,right],blue,5)
        if cx>1000 and t>.24:
            stroke([left,right],blue,6)
            stroke([(cx-164,cy-82),(cx+164,cy-82)],O,12)
            vec((cx+269,424),(cx+133,517),O,5)
            mid(cx+285,377,'관통',31,O)
        for p in [left,tip,right]:dot(*p,11,Y,Y)
    mid(960,850,'다음에 해 볼 검사  ·  원리를 보여 주는 단면 예시',34,L)

def tail(k,t):
    if k=='front':
        begin('수정 확인','정면 윤곽이 더 닮아졌다. 뒷모습은?','Honey  /  Model 04')
        pic(3,86,224,804,637)
        txt(1020,303,'정면에서 그림과 겹치는 비율',39,L)
        txt(1014,455,'91.4%',70,W)
        if t>.32:
            vec((1278,459),(1391,459),L,5)
            txt(1445,455,'92.4%',76,Y)
        txt(1018,635,'손  ·  머리카락  ·  그림자 수정',44,M)
        txt(1018,764,'정면에서 보이는 윤곽 기준',34,L)
        return
    if k=='stalk':
        begin('꼬리','앞에서는 보이지 않던 작은 막대','Honey  /  Model 04')
        section(4,149,222,268,639)
        mark(284,493,37)
        vec((457,497),(682,497),Y,6)
        pic(7,702,225,801,636)
        if t>.28:
            mark(1005,562,67,O)
            stroke([(988,625),(974,786),(1081,786)],D,11)
            stroke([(988,625),(974,786),(1081,786)],Y,5)
            txt(1100,785,'지지대',38,ink)
        return
    if k=='inset':
        begin('꼬리','막대 없이 꼬리를 고정하려면?','Honey  /  Model 04   /   cross section')
        x=433;y=537
        d=35-9.5*ease(t,.21,.66)
        cx=x+7*d
        pen.rectangle((132,243,x,837),'#29413d')
        stroke([(x,243),(x,839)],M,7)
        mid(262,540,'옷',52,M)
        dot(cx,y,245,Y,'#674e23',6)
        dot(cx,y,8,W,W)
        vec((cx+5,y),(cx+240,y),Y,5,True)
        mid(cx+116,y-52,'35',44,Y)
        gap((cx,541),(cx,751),L)
        vec((x,681),(cx,681),M,5,True)
        if t>.63:
            mid((x+cx)/2,735,'25.5',36,M)
            pen.rectangle((cx-245,486,x,592),O)
        txt(993,310,'꼬리의 반지름',39,L);txt(1591,310,'35',58,Y)
        txt(993,450,'옷에서 중심까지',39,L)
        if t>.36:txt(1591,450,'25.5',58,M)
        stroke([(991,545),(1781,545)],line,3)
        if t>.62:
            txt(991,648,'35 − 25.5 = 9.5',64,W)
            txt(988,777,'옷과 겹치게 할 깊이',40,O)
        return
    begin('꼬리','막대를 지우고 옷에 9.5만큼 묻었다','Honey  /  Model 04')
    pic(7,94,234,719,568);pic(6,831,234,719,568)
    mark(360,524,52,O);mark(1086,524,52,M)
    mid(450,844,'수정 전',39,O);mid(1192,844,'수정 후',39,M)
    section(1,1587,234,232,568)
    if t>.55:
        mark(1622,518,31,M);mark(1784,518,31,M)
        mid(1704,844,'장갑 확인',33,M)

def frame(k,t=.8,preview=False):
    if k in ('studio','split'):open_files(k,t)
    elif k in ('planes','rear'):planes(k,t)
    elif k in ('anchor','floor'):measure(k,t)
    elif k in ('sum','round','rings'):loops(k,t)
    elif k=='stack':dome(t)
    elif k in ('stitch','order'):mesh(k,t)
    elif k in ('four','overlay','module'):fixed(k,t)
    elif k in film:orig_and_sheet(k,t)
    elif k in ('lip','ratio','smile','resize','profile'):face(k,t)
    elif k=='switch':switch(t)
    elif k=='offset':offset(t)
    elif k in ('fit','pierce','refit'):fit(k,t)
    elif k=='bend':bend(t)
    elif k in ('front','stalk','inset','tail'):tail(k,t)
    else:raise KeyError(k)
    if k in film:watch(k,t,preview)
    return page

def boards():
    prepare()
    keys=[k for _,k,*_ in voice.inserts()]
    for i in range(0,len(keys),9):
        strip=Image.new('RGB',(1350,3*272),'#364541')
        for j,k in enumerate(keys[i:i+9]):
            x=j%3*450;y=j//3*272
            img=frame(k,.95,True)
            strip.paste(img.resize((450,253),Image.Resampling.LANCZOS),(x,y+19))
            ImageDraw.Draw(strip).text((x+15,y),k,font=font(17,'code'),fill=W)
        strip.save(folder/f'new-{i//9}.jpg',quality=93)
if __name__=='__main__':boards()
