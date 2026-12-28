"""J06: skins share button positions, copy, focus and the same room frame."""
from early import CaptureFrame as Frame,G,Y,WHITE,M,GRID,R
from PIL import ImageFont
from functools import lru_cache
from math import sin,cos,pi
from random import Random

REFERENCE_SECONDS={f'{i:02}':17 if i!=11 else 10 for i in range(1,12)}
CUE_FRAMES={}
TITLES=["어느 게임에서 밤을 보낼까요?","글자만 바꿔 볼게요","밤의 표정을 바꾸는 테두리","같은 방이 우주선 안에 있다면","종이 한 장으로 바꿔 보면","하데스의 카드를 열어 보세요","열리는 자리와 다음에 볼 자리","제목에 어울리는 글씨를 본문에도 쓰면","글꼴을 새로 만들면 끝날까?","장식 하나만 남긴다면","메뉴만 보고 상상해 보세요"]
TEXT=('이어 하기','새로 시작','환경 설정')
FULL=(0,0,1920,1080)
ROSE='#b65858'
DARK='#291a24'
PAPER='#ffedce'
LEAF='#157362'
VIOLET='#34105f'
SKINS={
    'cafe':(PAPER,DARK,LEAF),
    'crack':('#201c27','#f9e8d0','#ff7770'),
    'space':('#0a1f31','#c8eeff','#56f6e4'),
    'arcade':(VIOLET,'#fff9d4','#f3eb53'),
    'seal':('#e2cda5','#3b2920','#b43029'),
    'library':('#502337','#f8e8cc','#f4c879'),
    'quiet':('#211723',PAPER,'#ffd282')}


@lru_cache(32)
def face(kind,px):
    if kind in ('crack','seal','library','book'):return ImageFont.truetype('C:/Windows/Fonts/batang.ttc',px)
    ft=ImageFont.truetype('C:/Windows/Fonts/NotoSansKR-VF.ttf',px)
    ft.set_variation_by_axes([900 if kind=='arcade' else 560 if kind in ('space','quiet') else 710])
    return ft


def audio_windows(scene):
    return ()


def cup(f,x,y,c,t):
    f.d.arc((x+9,y-14,x+39,y+11),271,449,fill=c,width=5)
    f.d.rounded_rectangle((x-26,y-16,x+21,y+15),6,fill=c)
    f.line(x-32,y+23,x+33,y+23,c,4)
    for j in range(2):
        points=[(x-13+18*j+round(3*sin(i/5+.065*t)),y-25-i) for i in range(24)]
        f.d.line(points,c,3)


def skin(f,x,kind,t,focus=0,body=None):
    bg,fg,accent=SKINS[kind];a=x-350;b=x+350
    f.d.rounded_rectangle((a,202,b,816),75 if kind=='cafe' else 5,fill=bg)
    if kind=='cafe':
        f.d.rounded_rectangle((a+21,222,b-21,796),56,outline='#cea16e',width=4)
        cup(f,x,296,accent,t)
        f.d.arc((a+71,283,a+265,359),180,360,fill='#cea16e',width=4)
        f.d.arc((b-265,283,b-71,359),180,360,fill='#cea16e',width=4)
    if kind=='crack':
        for p in (0,1):
            c=a if not p else b;d=1 if not p else -1
            f.d.line([(c+30*d,203),(c+120*d,261),(c+71*d,306),(c+184*d,447)],fill=accent,width=5)
            f.d.line([(c+78*d,302),(c+148*d,317),(c+206*d,372)],fill=fg,width=2)
        for j in range(7):f.line(a+94+j*81,752,a+120+j*84,787,'#6a343b',5)
    if kind=='space':
        f.d.rectangle((a+24,224,b-24,796),outline='#29668b',width=3)
        for j in range(25):
            px=x-288+24*j
            f.line(px,242,px,242+(35 if j%6==0 else 16),fg,3)
        f.text(x,317,'CABIN   07',30,accent)
        f.line(a+70,748,b-70,748,accent,4)
    if kind=='arcade':
        for j in range(12):
            l=a+30+j*48
            f.line(l,303,l+70,236,'#ed548a',20)
            f.line(l,769,l+70,702,'#6b46ea',20)
        f.d.polygon([(a+87,384),(b-59,384),(b-107,475),(a+34,475)],fill='#ce3177')
    if kind=='seal':
        rng=Random(712)
        for j in range(143):
            u=rng.randrange(a+22,b-77);v=rng.randrange(211,800)
            f.line(u,v,u+39,v,'#d9bf98',rng.randrange(1,4))
        for j in range(6):f.line(a+21,260+94*j,a+67,266+94*j,DARK,9)
        f.d.rounded_rectangle((b-159,245,b-51,349),14,outline=accent,width=7)
        f.d.text((b-105,294),'宿',fill=accent,anchor='mm',font=face('seal',70))
    if kind=='library':
        for p in (21,34):f.d.rectangle((a+p,202+p,b-p,816-p),outline=accent,width=3)
        f.d.polygon([(b-193,202),(b-102,202),(b-102,353),(b-148,315),(b-193,353)],fill=accent)
        for p in (-1,1):f.d.arc((x-166+80*p,249,x+166+80*p,319),185,355,fill=accent,width=4)
    for j,word in enumerate(TEXT):
        y=424+j*106
        col=accent if j==focus else fg
        f.d.text((x,y),word,anchor='mm',font=face(body or kind,66 if kind=='arcade' else 58),fill=col)
        if j!=focus:continue
        if kind=='quiet' and not body:cup(f,x-223,y+7,accent,t)
        elif kind=='seal':f.d.rectangle((x-238,y-24,x-190,y+24),fill=accent)
        elif kind=='space':
            f.dot(x-198,y,accent,round(14+4*sin(t*.05)))
        else:f.d.polygon([(x-226,y-20),(x-198,y),(x-226,y+20)],fill=accent)


def compare(f,n,t,k):
    a,b={1:('cafe','crack'),3:('cafe','crack'),4:('space','arcade'),5:('seal','library'),11:('space','library')}[n]
    for i,s in enumerate((a,b)):
        x=510+900*i
        if n in (3,4,5) and not k and i:continue
        skin(f,x,s,t)


def cards(f,n,t,k,starts,grab):
    if n==6:sec=min(8.55,1+t/85)
    else:
        sec=min(10,7.8+t/148) if k<3 else min(14.8,12.1+(t-starts[3])/60)
    src=grab('hub',sec)
    f.pic(365,168,1190,669,src,FULL)
    if n==6 and k>=1:
        f.d.rounded_rectangle((650,310,731,408),radius=9,outline=Y,width=5)
        f.arrow(755,364,931,364,Y,6)
        f.d.rounded_rectangle((956,206,1162,427),radius=12,outline=Y,width=5)
    if n==7 and k<3:
        f.d.rounded_rectangle((652,306,838,419),radius=9,outline=Y,width=5)


def lettering(f,n,k,t):
    if n==8:
        f.d.rounded_rectangle((251,222,1669,795),35,fill=VIOLET)
        f.d.text((958,382),'밤의 오락실',font=face('arcade',134),fill='#e0429d',anchor='mm',stroke_width=7,stroke_fill=DARK)
        f.d.text((944,364),'밤의 오락실',font=face('arcade',134),fill=Y,anchor='mm',stroke_width=6,stroke_fill=DARK)
        if k<3:
            f.d.text((960,619),'동전을 넣으면 시작합니다',font=face('arcade',41),fill=Y,anchor='mm',stroke_width=5,stroke_fill=ROSE)
        else:f.text(960,620,'동전을 넣으면 시작합니다',53,WHITE)
    if n==9:
        for i,l in enumerate(('이','어','하','기')):
            x=591+246*i
            f.d.rectangle((x-91,262,x+91,446),outline=GRID,width=5)
            f.d.text((x,350),l,font=face('book',110),fill=Y,anchor='mm')
        if k:
            for i,s in enumerate(('3','?','A','é','月','☆')):
                x=444+208*i
                f.d.rectangle((x-81,565,x+81,725),outline=GRID,width=4)
                f.d.text((x,641),s,font=face('arcade' if i==2 else 'book',92),fill=WHITE,anchor='mm')
                if i==2 and k>=3:f.d.rectangle((x-80,566,x+80,724),outline=R,width=6)


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==11 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=i for i in starts[1:])
    tag='얌얌코딩  ·  메뉴 디자인'
    if n in (6,7):tag='하데스 II  ·  ScatterGamez'
    if n in (2,10):tag='얌얌코딩  ·  유니티 로파이 방'
    f=Frame(TITLES[n-1],tag)
    if n in (1,3,4,5,11):compare(f,n,t,k)
    elif n in (2,10):
        f.pic(129,176,1156,650,grab('lofi',15),FULL)
        skin(f,1404,'quiet',t,0 if n==2 or k<2 else (t-starts[2])//104%3,
             ('book' if k>=2 else 'quiet') if n==2 else None)
    elif n in (6,7):cards(f,n,t,k,starts,grab)
    else:lettering(f,n,k,t)
    return f.im
