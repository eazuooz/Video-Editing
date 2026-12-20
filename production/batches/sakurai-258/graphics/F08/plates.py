"""GR08. One original post office design sheet, two matched Unreal takes and a paper stage."""
from functools import lru_cache
from PIL import Image, ImageDraw
from early import Frame, G, Y, R, M, GRID, WHITE

REFERENCE_SECONDS = dict(zip((f'{n:02d}' for n in range(1,13)),
                             (22,23,23,24,22,23,22,23,23,20,22,10)))
CUE_FRAMES = {}
WHOLE = (0,0,1920,1080)
INK = '#172e40'
RED = '#c74c3c'
SUN = '#ffc752'
CREAM = '#fff0ce'
TURQ = '#489fa1'


def cue(s, n, ratio):
    times=CUE_FRAMES.get(s,())
    return times[n-1] if len(times)>=n else round(60*REFERENCE_SECONDS[s]*ratio)


def audio_windows(scene):
    return ()


def oval(d,x,y,a,b,c,outline=None,w=4):
    d.ellipse((x-a,y-b,x+a,y+b),c,outline=outline,width=w)


def shape(d,box,rad,c,edge=INK,w=5):
    d.rounded_rectangle(box,rad,fill=c,outline=edge,width=w)


def droplet(d,x,y,r):
    oval(d,x,y,r,r,'#7fc4cd','#306787',2)
    oval(d,x-r*.27,y-r*.32,max(1,r//3),max(1,r//3),CREAM)


def letter(d,x,y,w,rain):
    h=round(w*.63)
    shape(d,(x,y,x+w,y+h),4,CREAM,INK,max(3,w//54))
    d.line([(x,y+6),(x+w//2,y+h*.57),(x+w,y+6)],fill='#8d6753',width=max(3,w//53))
    oval(d,x+w//2,y+h*.56,w//12,w//12,RED)
    if rain:
        for u,v,r in ((.18,.7,.06),(.31,.75,.03),(.73,.2,.04)):
            droplet(d,x+w*u,y+h*v,int(w*r))


def iron(d, x,y,w,h):
    shape(d,(x,y,x+w,y+h),1,'#6f7885',INK,8)
    d.polygon([(x+9,y+8),(x+w-9,y+8),(x+w-9,y+18),(x+20,y+h-22)],'#a5b1b8')
    for k in range(7):
        for a in (x+19,x+w-19):
            b=y+21+(h-42)*k//6
            oval(d,a,b,7,7,'#cddddf',INK,3)
            d.line((a-3,b,a+3,b),fill=INK,width=2)
    shape(d,(x+39,y+39,x+w-39,y+h-39),0,'#484c54',INK)
    shape(d,(x+44,y+53,x+w-44,y+81),1,'#111b2b',INK)
    d.line((x+44,y+49,x+w-44,y+49),fill='#d5e6e8',width=8)
    for j in range(3):
        d.line((x+57,y+108+13*j,x+w-57,y+108+13*j),fill='#151f29',width=5)


def mailbox(d,first):
    oval(d,1046,624,153,21,'#2a535e')
    shape(d,(1019,434,1072,618),5,'#51555b')
    shape(d,(961,599,1135,626),8,'#354556')
    if first:
        iron(d,934,268,221,243)
        return
    shape(d,(934,252,1155,524),93,'#982d37')
    shape(d,(935,252,1137,517),89,RED)
    shape(d,(935,421,1154,519),16,RED)
    d.line((943,420,1136,420),fill=RED,width=10)
    shape(d,(919,470,1168,513),15,'#9a383d')
    shape(d,(962,345,1129,390),13,INK)
    shape(d,(953,325,1136,357),16,SUN)
    oval(d,998,298,25,13,'#ffac7b')
    letter(d,1006,402,74,False)
    for a,b,r in ((1103,299,8),(1087,282,5),(964,405,11)):
        droplet(d,a,b,r)


def courier(d):
    oval(d,658,644,135,20,'#305768')
    for x in (615,700):
        shape(d,(x-20,527,x+23,640),15,'#28394b')
        shape(d,(x-27,606,x+50,648),20,'#923340')
    shape(d,(567,398,746,583),64,'#d89035')
    shape(d,(568,404,729,574),56,SUN)
    d.line((659,441,659,576),fill='#966534',width=6)
    for y in (470,510,550):
        oval(d,643,y,7,7,'#996535')
    d.line((590,443,712,533),fill='#7b583b',width=17)
    shape(d,(674,478,768,556),15,'#b45937')
    shape(d,(673,478,767,510),11,'#e77b45')
    oval(d,719,509,9,9,CREAM)
    for x in (552,763):
        oval(d,x,483,27,45,SUN,INK,6)
        oval(d,x,508,25,22,TURQ,INK,5)
    letter(d,752,437,115,True)
    # A hood shaped like a rain bead and two short sloping highlights.
    oval(d,656,345,129,112,'#ea912d',INK,7)
    oval(d,646,339,117,103,SUN)
    oval(d,678,361,94,80,'#276779',INK,7)
    oval(d,684,357,80,69,'#397889')
    for x in (660,721):
        oval(d,x,350,11,18,INK)
        oval(d,x+2,345,4,6,CREAM)
    oval(d,633,379,14,8,'#df9273')
    oval(d,743,379,14,8,'#df9273')
    d.arc((681,368,702,386),0,180,fill=INK,width=4)
    d.arc((546,252,747,427),195,246,fill='#fff0af',width=12)
    for x,y,r in ((582,325,10),(610,273,7),(608,303,5),(603,534,13),(622,547,6)):
        droplet(d,x,y,r)


@lru_cache(3)
def street(version='final'):
    """The same 1280 by 720 stage supports the initial and final variants."""
    image=Image.new('RGB',(1280,720),'#a3c6c9')
    d=ImageDraw.Draw(image)
    for x,y,a in ((13,228,250),(443,288,170),(776,207,245),(1030,146,140),(1214,213,168)):
        oval(d,x,y,a,a*.55,'#bddadc')
    for j in range(12):
        x=j*110-20
        y=213+(j*103)%190
        shape(d,(x,y,x+138,611),57,'#719ba6',None)
        shape(d,(x+30,y+44,x+46,y+93),8,'#acc0af',None)
    for x,y,a in ((40,420,170),(520,470,104),(1180,490,150),(1260,400,125)):
        oval(d,x,y,a,a,'#418387')
        oval(d,x,y-78,a*.86,a*.72,'#4e9595')
    d.rectangle((0,581,1280,720),fill='#487989')
    for j in range(50):
        x=(j*191)%1280
        y=588+(j*29)%136
        d.line((x,y,x+23+j%52,y),fill='#75acb6',width=3)
    # Warm post office under a broad rounded canopy.
    shape(d,(87,235,535,602),37,'#c1714d')
    shape(d,(86,214,504,602),37,'#e69a5b')
    for x in (130,351):
        shape(d,(x,317,x+126,531),49,INK)
        shape(d,(x+8,327,x+116,510),45,'#fff0ac','#9d4c45',6)
        d.line((x+59,327,x+59,520),fill='#985345',width=9)
        d.line((x+9,420,x+117,420),fill='#985345',width=9)
    shape(d,(55,90,552,284),94,'#18576c')
    shape(d,(58,90,524,266),87,TURQ)
    d.line((142,118,381,118),fill='#9bdecf',width=10)
    shape(d,(49,227,569,282),26,'#295c64')
    oval(d,303,181,104,104,SUN,INK,7)
    letter(d,242,140,123,False)
    for x in (102,392,447):
        d.line((x,306,x,558),fill='#864e3a',width=4)
    d.line((95,565,525,565),fill='#884739',width=14)
    for j in range(85):
        x=(j*233+14)%1280
        y=12+(j*97)%555
        if not (85<x<535 and y>90):
            d.line((x,y,x-7,y+24),fill='#d6efed',width=3)
    courier(d)
    mailbox(d,version=='first')
    return image


@lru_cache(1)
def armor():
    im=Image.new('RGB',(512,432),'#365261')
    d=ImageDraw.Draw(im)
    for x,y in ((112,163),(399,163)):
        oval(d,x,y,94,94,'#738b9d',INK,7)
        d.arc((x-78,y-78,x+78,y+78),200,327,fill='#dae6ec',width=12)
        for j in range(3):
            shape(d,(x-63,y+42+j*37,x+63,y+96+j*37),14,'#5d6d83',INK,4)
    d.polygon([(134,99),(203,64),(254,105),(309,64),(382,104),(348,332),(254,393),(156,332)],
              fill='#a4b8c6',outline=INK,width=8)
    d.polygon([(255,110),(311,75),(371,109),(341,328),(255,380)],fill='#526477')
    for x in (176,336):
        for y in (178,221,264,307):
            oval(d,x,y,8,8,'#ccdce4',INK,3)
    d.line([(182,206),(255,233),(327,206)],fill=INK,width=10)
    d.line((177,119,241,149),fill='#f8fff9',width=12)
    return im


def mount(f,art,x,y,w):
    h=round(art.height*w/art.width)
    f.im.paste(art.resize((w,h),Image.Resampling.LANCZOS),(x,y))


def hook(i):
    f=Frame('이 마을에서 어딘가 낯선 물건은?','가상 게임  ·  비 오는 우체국')
    mount(f,street('first'),336,164,1248)
    for j in range(54):
        y=(i*5+j*339)%657
        x=(j*257-y//5)%1228
        if x<100 or y<145 or 492<x<539 or 828<x<892 or x>1162:
            f.line(346+x,170+y,339+x,196+y,'#deeff2',3)
    if i>=cue('01',5,.38):
        f.dot(1356,544,Y,157,True)
    if i>=cue('01',6,.55):
        f.dot(631,340,G,108,True)
        f.dot(975,501,G,133,True)
    return f.im


def skills(i):
    f=Frame('갑옷을 잘 그리는 동료에게 맡겼더니','나사의 수와 뚜껑의 모양')
    images=[armor(),street('first').crop((873,201,1217,559)),street().crop((873,201,1217,559))]
    for j,(img,word,n) in enumerate(zip(images,['단단한 갑옷','각진 우체통','둥글린 뚜껑'],[1,3,6])):
        if not j or i>=cue('02',n,[0,.25,.60][j]):
            w=512 if not j else 416
            cx=365+j*595
            mount(f,img,cx-w//2,238,w)
            f.text(cx,747,word,42,Y if j==2 else M)
            if j:
                f.arrow(cx-319,453,cx-243,453,G)
    return f.im


def paper(scene,i,grab):
    start=cue('03',2,.12) if scene=='03' else 0
    first=scene=='03'
    playing=start<=i<start+237
    title='종이 한 장이 무대로 이어질 때' if first else '배우 앞과 뒤, 한 극장을 이루는 것들'
    f=Frame(title,'페이퍼 마리오 1000년의 문  ·  LongplayArchive  ·  '+('1배속' if playing else '정지'))
    if playing:
        t=(.1 if first else 20.65)+(i-start)/60
    elif first:
        t=2. if start<=i<cue('03',5,.48) else 3.8
    else:
        t=24.
    f.pic(336,161,1248,702,grab('paper',t),WHOLE)
    if not playing and first:
        if t==2.:
            f.dot(961,470,Y,79,True)
        if i>=cue('03',5,.48):
            f.arrow(672,265,753,346,G)
        if i>=cue('03',6,.65):
            f.arrow(1370,414,1190,515,Y)
    if not playing and not first:
        if i>=cue('11',3,.25):
            f.arrow(966,769,966,646,Y,9)
        if i>=cue('11',4,.38):
            f.arrow(387,440,500,440,R)
            f.arrow(1533,440,1420,440,R)
        if i>=cue('11',5,.53):
            f.arrow(1256,358,1159,505,G)
    return f.im


def board(i):
    f=Frame('다 같이 펴 보는 한 장','이미지 보드  ·  비 오는 우체국')
    mount(f,street(),90,200,1040)
    for j,word in enumerate(('마을의 풍경','배달부와 우체통','손에 들린 편지')):
        if i>=cue('04',2 if j<2 else 3,.11 if j<2 else .21):
            f.text(1254,315+130*j,word,44,(G,Y,WHITE)[j],'l')
    if i>=cue('04',4,.36):
        f.note('이미지 보드   ·   만들고 싶은 세계를 한눈에 보여 주는 기준 그림')
    return f.im


def pieces(i):
    f=Frame('한 장에서 가져온 세 가지 약속','지붕  ·  덮개  ·  빛')
    for j,box in enumerate(((449,172,864,587),(20,4,576,560),(841,174,1256,589))):
        cx=368+592*j
        mount(f,street().crop(box),cx-242,219,484)
        word=('모자의 곡선','지붕과 노란 간판','노란 덮개와 반짝임')[j]
        f.text(cx,769,word,41,WHITE)
    if i>=cue('05',2,.12):
        f.arrow(611,377,704,377,G)
    if i>=cue('05',3,.28):
        f.arrow(1200,377,1292,377,Y)
    if i>=cue('05',6,.65):
        f.dot(283,361,Y,57,True)
        f.dot(1490,362,Y,43,True)
    return f.im


def lawns(i,grab,room=False):
    if room:
        again=max(264,min(round(REFERENCE_SECONDS['07']*60)-340,cue('07',4,.42)))
        moving=i<264 or again<=i<again+264
        t=(i if i<264 else i-again)/60 if moving else 1.95
        mode='interior'
    else:
        moving=i<240
        t=i/60 if moving else 1.5
        mode='order_near'
    f=Frame('방 하나를 두 마당에 놓으면?' if room else '문과 등에서 같은 모양을 찾아보세요',
            '언리얼 엔진  ·  '+('1배속' if moving else '정지 비교'))
    for j,(name,caption) in enumerate((('g','가을 정원'),('m','네온 정원'))):
        x=86+916*j
        f.pic(x,196,832,468,grab(name+mode,t),WHOLE)
        f.text(x+416,728,caption,42,WHITE)
    if room:
        if not moving:
            if i<again:
                for x in (534,1450):
                    f.dot(x,373,Y,79,True)
            else:
                f.arrow(1723,282,1621,351,R)
                f.dot(1450,373,Y,79,True)
        if i>=cue('07',7,.75):
            f.note('다음 실험 제안   ·   오른쪽 액자에 둥근 고리를 더해 보기')
    elif not moving:
        if i>=cue('06',4,.38):
            for box in ((398,286,451,391),(252,334,327,409)):
                x,y,a,b=box
                f.d.rectangle((x-4,y-4,a+4,b+4),outline=INK,width=14)
                f.d.rectangle(box,outline=Y,width=6)
        if i>=cue('06',6,.61):
            for x,y,r in ((1416,398,151),(1209,398,52)):
                f.dot(x,y,INK,r+5,True)
                f.dot(x,y,INK,r-5,True)
                f.dot(x,y,G,r,True)
        if i>=cue('06',8,.85):
            f.note('큰 문에서 본 모양이 작은 조명에도 이어집니다.')
    return f.im


@lru_cache(1)
def fabric():
    im=Image.new('RGB',(512,410),'#275786')
    d=ImageDraw.Draw(im)
    for i in range(-545,560,12):
        d.line((i,410,i+412,0),fill='#5689ac',width=6)
        d.line((i+4,410,i+416,0),fill='#163954',width=3)
    d.line((0,232,258,310,512,232),fill='#14314b',width=54,joint='curve')
    for j in range(18):
        x=j*29
        y=302-abs(x-258)*.30
        d.line((x,y,x+17,y+(5 if x<258 else -5)),fill='#fbc269',width=5)
    oval(d,252,123,43,43,'#ba743c','#402f30',7)
    oval(d,252,123,31,31,'#dca256','#844a36',5)
    return im


def materials(i):
    mail=i>=cue('08',7,.73)
    f=Frame('모양을 지키면서 질감으로 연결하기','직접 그린 예시')
    if not mail:
        mount(f,fabric(),161,248,570)
        f.text(849,362,'굵은 실밥과 비스듬한 옷감의 결',46,Y,'l')
        f.text(849,492,'멜빵바지의 모양은 그대로',42,WHITE,'l')
        f.note('데님 질감의 예')
    else:
        art=Image.new('RGB',(572,408),'#59939c')
        letter(ImageDraw.Draw(art),64,63,446,i>=cue('08',8,.85))
        mount(f,street().crop((470,216,862,496)),212,228,623)
        mount(f,art,1080,228,623)
        f.arrow(876,460,1037,460,Y)
        f.note('우비의 물방울을 옮겨도 편지는 그대로 네모입니다.')
    return f.im


@lru_cache(2)
def neighbour(parcel):
    art=Image.new('RGB',(1280,720),'#c0dce1')
    d=ImageDraw.Draw(art)
    for x in range(0,1300,157):
        y=190+(x*13)%131
        shape(d,(x-29,y,x+190,641),77,'#85adb6',None)
    d.rectangle((0,596,1280,720),fill='#497988')
    for x in (87,1159):
        oval(d,x,453,167,183,'#377d78')
        oval(d,x+14,377,140,142,'#6da988')
    tile=('#ba5745' if parcel else '#247d88')
    shape(d,(258,214,1030,618),37,'#bc6840' if not parcel else '#337582')
    shape(d,(531,272,749,616),52,'#28495c')
    for x in (320,804):
        shape(d,(x,339,x+154,536),32,'#ffe3a2')
        d.line((x+75,343,x+75,531),fill=INK,width=9)
        d.line((x,430,x+150,430),fill=INK,width=9)
    shape(d,(203,89,1075,275),92,tile)
    shape(d,(177,229,1102,303),31,'#243f4b')
    d.arc((237,115,426,281),197,265,fill=CREAM,width=13)
    oval(d,642,205,143,143,SUN,INK,10)
    if parcel:
        oval(d,642,207,68,70,'#327887',INK,9)
        d.arc((595,154,706,282),197,278,fill=CREAM,width=10)
    else:
        d.pieslice((551,122,732,285),180,360,RED,outline=INK,width=9)
        d.line((642,203,642,270),fill=INK,width=10)
        d.arc((597,250,642,290),0,180,fill=INK,width=9)
    for x,y in ((453,156),(481,137),(373,195),(906,124),(998,173)):
        droplet(d,x,y,14)
    for j in range(38):
        x,y=(j*181)%1280,(j*311)%603
        if x<200 or x>1071 or y<90:
            d.line((x,y,x-9,y+39),fill='#e0f0f1',width=4)
    return art


def corner(i):
    f=Frame('거리 전체를 만들기 전에','가상의 제작 순서')
    if i<cue('09',5,.47):
        for j,box in enumerate(((521,243,656,378),(1010,229,1145,364),(745,411,880,546))):
            x=130+574*j
            mount(f,street().crop(box),x,232,492)
            f.text(x+246,790,('우비','금속','편지')[j],42,Y)
    else:
        for j in range(3):
            x=87+j*590
            mount(f,street() if j==0 else neighbour(j==2),x,281,558)
            if i>=cue('09',7,.75) and j==0:
                f.d.rectangle((x-6,275,x+564,601),outline=Y,width=9)
                f.text(x+279,682,'먼저 맞출 한 장면',42,Y)
            elif i>=cue('09',8,.87):
                f.text(x+279,682,'옆집에 적용',40,M)
        f.note('물방울의 크기와 반짝임을 정할 곳은?')
    return f.im


@lru_cache(1)
def sketch():
    # An early design-book spread drawn in ink rather than an actual art-book scan.
    art=Image.new('RGB',(832,468),'#f8edcf')
    d=ImageDraw.Draw(art)
    for row in range(23):
        d.line((0,16+20*row,832,16+20*row),fill='#dfd9c4',width=1)
    for x,y,a,b in ((183,135,97,84),(190,141,70,61),(185,220,55,9)):
        oval(d,x,y,a,b,None,INK,4)
    for x in (160,220):
        oval(d,x,138,8,13,INK)
    shape(d,(97,225,263,363),41,None,INK,4)
    d.line((110,255,237,331),fill=INK,width=6)
    for x in (145,211):
        shape(d,(x-16,365,x+20,407),9,None,INK,4)
    shape(d,(486,190,747,384),18,None,INK,5)
    shape(d,(450,114,786,221),57,None,INK,5)
    d.arc((90,54,285,222),180,280,fill=RED,width=8)
    d.arc((453,117,565,221),180,270,fill=RED,width=8)
    d.line((282,110,398,143,373,152),fill=RED,width=6)
    return art


def book(i):
    f=Frame('아트북에서 한 가지 흔적을 따라가 보기','우리 우체국의 가상 설정화')
    for x,art,word in ((86,sketch(),'시작은 모자에 그은 곡선'),(1002,street(),'그 선이 지붕에도')):
        mount(f,art,x,197,832)
        f.text(x+416,730,word,41,Y)
    f.line(960,180,960,689,M,3)
    if i>=cue('10',6,.70):
        f.arrow(1042,246,1090,299,G,9)
    return f.im


def recap(i):
    f=Frame('여럿이 한 세계를 그리는 법','정리')
    mount(f,street(),90,191,1056)
    for j,word in enumerate(('같은 기준 그림','함께 쓸 모양과 빛','한 장면에서 확인')):
        if j==0 or i>=cue('12',j+1,j/3):
            f.text(1246,327+123*j,word,48,(G,Y,WHITE)[j],'l')
    return f.im


def render(scene,progress,grab):
    i=round(progress*REFERENCE_SECONDS[scene]*60)
    if scene in ('03','11'):
        return paper(scene,i,grab)
    if scene in ('06','07'):
        return lawns(i,grab,scene=='07')
    return {'01':hook,'02':skills,'04':board,'05':pieces,'08':materials,
            '09':corner,'10':book,'12':recap}[scene](i)
