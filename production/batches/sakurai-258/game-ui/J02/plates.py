"""J02. Real controls over a fixed scene, scaled display diagrams and 8x8 glyph test."""
from early import CaptureFrame as Frame, G, M, WHITE, GRID, Y, R, ink
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
from kit import ramp

REFERENCE_SECONDS={f"{i:02}":s for i,s in enumerate(
    (16,19,18,18,20,17,17,20,18,18,20,16,18,10),1)}
CUE_FRAMES={}
TITLES=["약속 장소가 어디였죠?","잠깐 나오는 말과 멈춰서 읽는 말","버튼 하나를 네 언어로 옮기면","글자 수가 적어도 작게 못 쓰는 이유","가로로 얼마나 길어질까?","문장이라면 어디서 끊을까요?","번역을 바꾸면 다시 확인할 부분","같은 그림을 작게 보면","작은 화면에서 어디까지 읽힐까?","글자 크기를 고른 다음","여덟 칸에 글자 하나","남겨야 알아보는 획은?","쪽지를 다시 읽어 보세요","번역하고 키우고 직접 읽어 보기"]
PAPER='#fff1c8'
INK='#382622'
BLUE='#84c8f6'
SHADE='#142621'
FULL=(0,0,1920,1080)
LINES=('오늘 밤 10시,','북쪽 정류장에서 만나요.')
LABELS=('저장','保存','Save','Sauvegarder')


def audio_windows(scene):
    return ()


def note(f,x,y,layout,fontsize,box=780,broken=False):
    rows=LINES if layout=='wrap' else ('북쪽 정류장',) if layout=='fold' else (' '.join(LINES),)
    height=(fontsize+20)*len(rows)+68
    cutoff=height if not broken else height-fontsize-28
    f.d.rounded_rectangle((x,y,x+box,y+cutoff),18,fill=PAPER)
    for i,text in enumerate(rows):
        glyph=ink(text,fontsize,INK)
        assert glyph.width<box-32
        at=y+31+i*(fontsize+20)
        if y+cutoff-at<=0:continue
        if at+glyph.height>y+cutoff:glyph=glyph.crop((0,0,glyph.width,y+cutoff-at))
        f.im.paste(glyph,(x+35,at),glyph)
    if layout=='fold':return
    a=x+box-130
    b=y+cutoff+23
    f.d.rounded_rectangle((a-20,b,a+130,b+70),10,fill=INK,outline=Y,width=3)
    f.text(a+54,b+32,'닫기',33,Y)
    return b


def room(f,n,t,k,starts,grab):
    src=grab('room',39+min(t//3,359)/60)
    if n==8:
        w=1096 if k==0 else 516
        h=round(w*9/16)
        x=960-w//2
        y=502-h//2
        f.d.rounded_rectangle((x-25,y-21,x+w+25,y+h+21),31,fill=GRID)
        f.pic(x,y,w,h,src,FULL)
        if k>0:
            for a in (x-102,x+w+12):
                f.d.rounded_rectangle((a,y+6,a+90,y+h-6),33,fill=BLUE)
                f.dot(a+45,y+94,INK,22)
        # Sample one overlay on the big panel, then scale that same layer.
        tile=Image.new('RGB',(604,150),PAPER)
        for j,line in enumerate(LINES):
            glyph=ink(line,37,INK)
            tile.paste(glyph,(26,21+58*j),glyph)
        f.im.paste(tile.resize((round(604*w/1096),round(150*w/1096)),Image.Resampling.LANCZOS),
                   (x+round(.421*w),y+round(.14*h)))
        f.text(960,854,'원본은 같아요   ·   화면의 상대 크기 예시',34,M)
        return
    f.pic(190,164,1220,686,src,FULL)
    if n==10 and k==0:
        slot=min(2,max(0,(3*t)//max(1,starts[1])))
    else:slot=2
    layout,fs='wrap',52
    if n==1 and k<2:layout,fs='one',21
    if n==6 and k<3:layout,fs='one',29
    if n==10:fs=(30,42,56)[slot]
    if n in (10,13) and k==3:layout,fs='fold',41
    if n==13 and k<2:fs=39
    if n==13 and k==2:fs=39+round(17*ramp(t,starts[2],39))
    width=405 if layout=='fold' else 739 if fs<=52 else 782
    note(f,1717-width,308,layout,fs,width)
    if n==10 and k<=2:
        for j,title in enumerate(('작게','보통','크게')):
            x=1000+202*j
            f.d.rounded_rectangle((x-85,716,x+85,797),12,fill=INK,outline=Y if j==slot else M,width=4)
            f.text(x,754,title,36,Y if j==slot else WHITE)
    else:
        f.text(1578,790,'쪽지 합성 예시',32,M)


def help_page(f,n,t,k,starts,grab):
    if n==2:
        sec=67+min(t,144)/60 if k<2 else 70+min(96,t-starts[2])/60
        f.pic(360,168,1200,675,grab('rescue',sec),FULL)
        if k==1:f.d.rounded_rectangle((952,664,1550,816),17,outline=Y,width=6)
        if k==3:f.d.rounded_rectangle((553,196,1370,759),18,outline=G,width=6)
    else:
        src=grab('rescue',71.6)
        w=1200 if k==0 else 660
        x,y=960-w//2,round((1010-w*9/16)/2) if k==0 else 214
        f.pic(x,y,w,round(w*9/16),src,FULL)
        if k==1:f.text(960,715,'가운데 제목과 테두리를 보세요',44,Y)
        if k==2:f.text(960,715,'둘째 줄의 마지막 단어는?',45)
        if k==3:
            f.line(960,343,960,612,Y,4)
            f.pic(610,621,700,217,src,(838,295,1122,383))
            f.d.rounded_rectangle((652,634,1198,813),12,outline=Y,width=6)


def translation(f,n,t,k,starts):
    if n in (3,14):
        for i,label in enumerate(LABELS):
            y=278+i*160
            if n==3 and k<1 and i>0:continue
            if n==3 and k==1 and i>1:continue
            wide=ink(label,57,WHITE).width+96
            c=Y if i==3 else G
            f.text(478,y,('한국어','일본어','영어','프랑스어')[i],39,M,'l')
            f.d.rounded_rectangle((782,y-58,782+wide,y+58),16,fill=SHADE,outline=c,width=4)
            f.text(830,y,label,57,c,'l')
            f.text(1430,y,f'{len(label)}자',44,WHITE)
        if n==14:
            f.text(960,853,'마지막 글자    ·    줄바꿈    ·    버튼까지 확인',33,Y)
    if n==4:
        # Render at the actual small type size before enlargement.
        for i,size in enumerate((142,28,10)):
            x=420+540*i
            if k<2 and i>0:continue
            bg=Image.new('RGB',(size+10,size+10),SHADE)
            text=ink('保',size,Y)
            bg.paste(text,((bg.width-text.width)//2,(bg.height-text.height)//2),text)
            f.im.paste(bg.resize((432,432),Image.Resampling.NEAREST),(x-216,270))
            f.text(x,779,('크게 쓰기','작게 쓰기','한 번 더 줄이기')[i],39)
        if k<2:
            f.text(1290,335,'保存',79,G)
            f.text(1290,537,'글자 안의 빈 곳',47)
            if k==1:
                f.dot(486,383,G,23,True)
                f.arrow(1050,539,514,392,G,8)
    if n==5:
        for i,label in enumerate(LABELS[2:]):
            y=349+i*308;size=26 if k==2 else 64
            width=ink('Save',64,WHITE).width+90
            if k==3 and i==1:width+=round(ramp(t,starts[3],38)*(ink(label,64,WHITE).width+90-width))
            f.text(441,y,('영어','프랑스어')[i],41,M)
            c=R if i==1 and k==1 else G
            f.d.rounded_rectangle((677,y-82,677+width,y+82),12,fill=SHADE,outline=c,width=5)
            f.text(722,y,label,size,WHITE,'l')
        f.text(960,837,('같은 글자 크기','문구가 밖으로 나감','두 버튼 모두 축소','글자 크기를 되돌리고 버튼 확장')[k],39,Y)


def broken(f,k):
    for i in range(2):
        x=143+846*i
        f.text(x+378,289,('높이를 고정하면','줄 수에 맞추면')[i],43,(R,G)[i])
        if i==1 and k<2:continue
        b=note(f,x,363,'wrap',57,785,broken=i==0)
        f.line(x+806,365,x+806,b-21,(R,G)[i],5)
        f.text(x+369,807,('둘째 줄이 잘립니다','닫기 버튼도 따라 내려갑니다')[i],35,(R,G)[i])


def rain(f,n,t,k,starts):
    cell=74
    x=284;y=213
    shape=('11111111','00001000','11111111','10001001','10101011','10001001','10101011','10001011')
    dots={(2,4),(6,4),(2,6),(6,6)}
    move=(n==12 and k==1)
    for j,row in enumerate(shape):
        for i,bit in enumerate(row):
            a=x+cell*i;b=y+cell*j
            show=bit=='1'
            if n==11:
                if k<2:show=False
                if k==2:show=show and (i,j) not in dots and t-starts[2]>=j*6
            if move and j==4 and i in (2,3):show=i==3
            c=Y if (i,j) in dots or (move and (i,j)==(3,4)) else G
            f.d.rectangle((a,b,a+70,b+70),fill=c if show else GRID)
    if n==11:
        f.text(1334,408,'8 × 8',85)
        f.text(1334,571,'무슨 글자일까요?' if k==3 else '가로 여덟 칸, 세로 여덟 칸',42,Y)
    else:
        f.text(1334,414,'雨',225,Y)
        f.text(1334,657,'점과 기둥이 닿음' if move else '비 우',49)
        if k in (1,2):f.d.rounded_rectangle((x+140,y+289,x+379,y+376),9,outline=R if move else WHITE,width=6)


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==14 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=j for j in starts[1:])
    tag='얌얌코딩  ·  글자 크기 실험'
    if n in (1,6,8,10,13):tag='얌얌코딩  ·  유니티 로파이 방'
    if n in (2,9):tag='포켓몬 불가사의 던전 구조대 DX  ·  LongplayArchive'
    f=Frame(TITLES[n-1],tag)
    if n in (1,6,8,10,13):room(f,n,t,k,starts,grab)
    elif n in (2,9):help_page(f,n,t,k,starts,grab)
    elif n in (3,4,5,14):translation(f,n,t,k,starts)
    elif n==7:broken(f,k)
    elif n in (11,12):rain(f,n,t,k,starts)
    return f.im
