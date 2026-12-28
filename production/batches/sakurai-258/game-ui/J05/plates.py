"""J05: one robot pose and cue-anchored type animation."""
from early import CaptureFrame as Frame, G, M, WHITE, GRID, Y, R, ink, BG
from PIL import Image,ImageFont,ImageDraw
from functools import lru_cache
from math import sin,cos,pi
from kit import ramp

REFERENCE_SECONDS={f"{i:02}":s for i,s in enumerate(
    (16,18,19,18,17,17,16,18,17,19,18,16,10),1)}
TITLES=["정말 괜찮은 걸까요?","바뀐 건 글자뿐입니다","무슨 옷인지 먼저 보였나요?","모든 단어가 소리친다면","조용한 장면에서도 통할까?","번역하면 자리가 바뀝니다","강조할 말을 옮길 수 있게","소리가 그림 안으로 들어가면","글자 하나 없어도 달라지는 표정","같은 대사, 다른 말풍선","다른 언어로도 그 느낌이 날까?","다시 묻겠습니다","강조할 단어와 감정을 정하세요"]
CUE_FRAMES={}
INK='#0f2236'
PAPER='#fff5d7'
BLUE='#71c8ff'
FULL=(0,0,1920,1080)


def audio_windows(scene):
    return ()


@lru_cache(12)
def style(face,size):
    if face=='book':return ImageFont.truetype('C:/Windows/Fonts/batang.ttc',size)
    ft=ImageFont.truetype('C:/Windows/Fonts/NotoSansKR-VF.ttf',size)
    ft.set_variation_by_axes([890])
    return ft


def balloon(f,x,y,w,h,loud=False):
    if loud:
        pts=[(x+round(w*(.48 if j%2 else .61)*cos(pi*j/14)),y+round(h*(.45 if j%2 else .7)*sin(pi*j/14))) for j in range(28)]
        f.d.polygon(pts,fill=Y)
    else:
        f.d.rounded_rectangle((x-w//2,y-h//2,x+w//2,y+h//2),h//3,fill=PAPER)
        f.d.polygon([(x-93,y+h//2-4),(x-53,y+h//2+44),(x-2,y+h//2-4)],fill=PAPER)


def sweat(f,x,y,u):
    y+=round(106*ramp(u%174,0,150))-38
    f.d.polygon([(x,y-52),(x-24,y+4),(x+24,y+4)],fill=BLUE)
    f.dot(x,y+11,BLUE,25)
    f.dot(x+8,y+14,WHITE,7)


def vein(f,x,y):
    for i in (-1,1):
        for j in (-1,1):
            p=[(x+i*(8+round(35*(1-a/16)**2)),y+j*(8+round(35*(a/16)**2))) for a in range(17)]
            f.d.line(p,fill=R,width=8)


def hesitating(f,x,y,t,quiet):
    for j,letter in enumerate('괜찮아'):
        a=x+(j-1)*106
        if quiet:
            if t<j*21:continue
            size=(99,77,58)[j]
            if j==2:
                a+=round(4*sin(t*.39))
                y+=round(4*cos(t*.41))
        else:size=99
        f.text(a,y,letter,size,INK)


def robots(f,n,k,t,starts,grab):
    src=grab('beacon',1.5)
    if n in (2,10):
        for i in (0,1):
            x=519+882*i
            # The same crop, with room above the face, is shared by both poses.
            f.d.rectangle((x-383,197,x+382,838),fill=INK)
            f.pic(x-228,401,456,435,src,(399,0,1521,1070))
            balloon(f,x,303,491,151,loud=n==10 and i==1)
            if n==2:hesitating(f,x,302,t,i==1)
            else:
                if i:vein(f,x+141,512)
                else:sweat(f,x+147,514,t)
                if i and k>=2:f.text(x,300,'괜찮아',92,INK)
                else:f.d.text((x,300),'괜찮아',font=style('book',73),anchor='mm',fill=INK)
        return
    f.d.rounded_rectangle((293,198,1627,834),25,fill=INK)
    f.pic(374,290,533,514,src,(413,0,1507,1054))
    if n==4:
        letters='바닥을 조심해!'
        for j,c in enumerate(letters):
            if c==' ':continue
            x=880+j*89
            y=506
            if k<2:y+=round(44*sin(.1*t+j*1.7))
            f.text(x,y,c,80 if j<2 or k<2 else 66,Y if j<2 or k<2 else WHITE)
        return
    if n==9:
        if k<2:sweat(f,843,392,t)
        else:vein(f,821,398)
        f.text(1240,493,'당황' if k<2 else '화남',60,Y)
        if k==3:f.text(1240,620,'만푸  ·  漫符',42,M)
        return
    quiet=k>=1 if n==1 else k>=2
    balloon(f,1235,466,593,246)
    hesitating(f,1235,463,t-(starts[1] if n==1 else starts[2]),quiet)
    if n==12 and k>=1:sweat(f,845,392,t)


def zelda(f,t,k,grab):
    j=min(t,326)
    src=grab('coat',5.5+j/60)
    f.pic(351,170,1218,685,src,FULL)
    if j>=176 and k>=1:
        box=(849,409,1056,456) if k==1 else (979,452,1167,493)
        f.d.rounded_rectangle(box,radius=8,outline=Y if k==1 else G,width=5)
        f.pic(547,650,820,185,src,(746,377,1288,499))
        f.d.rounded_rectangle((547,650,1367,835),radius=11,outline=Y if k==1 else G,width=4)


def onomatopoeia(f,t,k,starts,grab):
    tick=min(119,t) if k==0 else min(119,round((t-starts[1])/2))
    f.pic(360,175,1200,675,grab('wall',tick/60),FULL)
    if tick>=56 and k:
        u=ramp(tick,56,10)
        text='와장창'
        for j,c in enumerate(text):
            x=656+j*272
            y=572-j*99
            size=round(109+u*45)
            f.d.text((x,y),c,fill=(PAPER if j==0 else Y),stroke_width=11,
                     stroke_fill=INK,anchor='mm',font=style('heavy',size))
        if k>=2:
            f.d.rectangle((696,739,1224,812),fill=INK)
            f.text(960,773,'카키모지  ·  효과 글씨',34)


def multi(f,x,y,pieces,which,z=62):
    spans=[ink(a,z,WHITE).width for a in pieces]
    start=x-sum(spans)//2
    for i,a in enumerate(pieces):
        c=Y if which==i else WHITE
        f.text(start,y,a,z,c,'l')
        if c==Y:f.line(start,y+58,start+spans[i]-6,y+58,Y,5)
        start+=spans[i]


def language(f,n,k):
    if n in (6,7):
        multi(f,937,331,['바닥','을 조심해!'],0)
        f.arrow(937,444,937,516,G,7)
        if n==6:
            if k>=2:multi(f,937,629,['Wa','tch the floor!'],0)
            else:multi(f,937,629,['Watch the ','floor','!'],1)
            f.text(960,804,'위치만 기억해서 생긴 오류' if k>=2 else '단어의 순서가 달라져요',38,R if k>=2 else G)
        elif k<2:
            multi(f,937,629,['[강조]','바닥','[/강조]을 조심해!'],1,55)
            f.text(960,807,'강조 구간을 감싸는 예시',37,M)
        else:
            multi(f,937,629,['Watch the ','floor','!'],1)
            f.text(960,807,'Watch the [강조]floor[/강조]!',37,M)
        return
    for i in (0,1):
        x=540+844*i
        if i==0:
            balloon(f,x,507,477,296)
            # This clipped label is deliberate. Preserve both boundary strokes.
            glyph=ink('Watch the floor!',74,INK)
            glyph=glyph.crop((0,0,421,glyph.height))
            f.im.paste(glyph,(x-209,465),glyph)
            f.text(x,769,'끝이 잘렸어요',38,R)
        elif k>=2:
            balloon(f,x,507,477,296)
            f.text(x,449,'Watch the',66,INK)
            f.text(x,554,'floor!',72,'#ab452a')
            f.text(x,769,'말투와 줄바꿈 확인',38,G)


def night(f,t,k):
    f.d.rounded_rectangle((219,200,1701,832),24,fill=INK)
    for i in range(41):
        f.dot(274+((i*137)%1349),245+((i*101)%520),M,3)
    f.dot(438,351,PAPER,70)
    f.dot(473,326,INK,61)
    if k==1:
        balloon(f,1038,506,617,316,True)
        f.text(1038,503+round(41*sin(t*.1)),'괜찮아?',107,INK)
    else:
        balloon(f,1038,506,468,196)
        f.d.text((1038,502),'괜찮아?',font=style('book',77),anchor='mm',fill=INK)


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==13 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=j for j in starts[1:])
    tag='얌얌코딩  ·  유니티 시연'
    if n in (5,6,7,11,13):tag='얌얌코딩  ·  글자 연출'
    if n==3:tag='젤다의 전설 브레스 오브 더 와일드  ·  Archive 64'
    f=Frame(TITLES[n-1],tag)
    if n in (1,2,4,9,10,12):robots(f,n,k,t,starts,grab)
    elif n==3:zelda(f,t,k,grab)
    elif n==8:onomatopoeia(f,t,k,starts,grab)
    elif n==5:night(f,t,k)
    elif n==13:
        multi(f,960,330,['바닥','을 조심해!'],0)
        multi(f,960,626,['Watch the ','floor','!'],1)
    else:language(f,n,k)
    return f.im
