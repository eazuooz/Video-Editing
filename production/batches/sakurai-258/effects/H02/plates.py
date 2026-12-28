"""FX02. The same woodcutting clip seen through 22 camera-relative shards."""
from math import cos, pi, sin
from PIL import Image, ImageChops, ImageFilter
from early import Frame, G, M, Y, R, WHITE, clamp

REFERENCE_SECONDS={f"{i:02}":v for i,v in enumerate([16,16,17,16,16,16,15,18,16,16,15,17,10],1)}
CUE_FRAMES={}
HEAD=["도끼가 어디로 갔을까?","한 장씩 포개는 게임이라면","앞쪽에 있던 결정은?","원을 그리며 돌면","손이 가는 자리에 틈을 내면","같은 순간에 멈춰 보면","반대쪽에 서면","카메라를 따라가는 빈자리","다시 한 바퀴","빛이 사람 위까지 번지면","흰 소매와 파란빛 사이","한 동작으로 시험하기","시선이 가는 자리를 비우세요"]
COUNTS=[5,5,5,5,5,5,5,5,5,5,5,5,3]
CENTERS=(515,1405)
VIEW=(240,0,1680,960)
ACTOR=(747,215,1250,907)


def audio_windows(scene):
    return ()


def where(s,t):
    marks=CUE_FRAMES.get(s) or [round(60*REFERENCE_SECONDS[s]*i/COUNTS[int(s)-1]) for i in range(COUNTS[int(s)-1])]
    k=sum(t>=x for x in marks[1:])
    return k,t-marks[k]


def speed(t):
    # Each half of a 4 s take contains 120 samples of a 65-frame move.
    if t<195:
        return (t%65)*120//65,'기본 속도  ·  '+str(t//65+1)+' / 3'
    return ((t-195)%260)*120//260,'느리게  ·  ¼배속'


def pair(f,a,b,labels,tip,rect=VIEW):
    for x,im,line,c in zip(CENTERS,(a,b),labels,(Y,G)):
        f.text(x,203,line,38,c)
        f.pic(x-402,244,804,536,im,rect)
    f.note(tip)


def solo(f,img,tip):
    f.pic(450,161,1020,624,img,(174,0,1746,962))
    f.note(tip)


def cutout(plain):
    # Only the central strip contains the character. The floor is blue, the boots are brown.
    small=plain.crop(ACTOR)
    red,_,blue=small.split()
    hue=ImageChops.subtract(blue,red)
    mask=hue.point(lambda b: max(0,min(255,(30-b)*21)))
    return small,mask


def behind(plain,ring):
    # The short crown is a separate teaching layer. Put the woodcutter behind it.
    body,mask=cutout(plain)
    top=ring.crop(ACTOR)
    sky=top.convert('L').point(lambda n:max(0,min(255,(60-n)*14)))
    result=ring.copy()
    result.paste(body,ACTOR,ImageChops.multiply(mask,sky))
    return result


def on_top(plain,back):
    body,mask=cutout(plain)
    im=back.copy()
    im.paste(body,ACTOR,mask)
    return im


def light(plain,im,mode):
    # A composited teaching overlay, not an extra pass in the engine capture.
    _,mask=cutout(plain)
    m=mask.crop((0,0,mask.width,523))
    m.paste(0,(0,475,m.width,523))
    if mode=='outline':
        shape=m.resize((m.width//2,m.height//2)).filter(ImageFilter.MaxFilter(9)).resize(m.size)
        alpha=ImageChops.subtract(shape,m)
        color='#2d193b'
    elif mode=='cover':
        alpha=m.filter(ImageFilter.GaussianBlur(16)).point(lambda n:min(250,n*2))
        color='#fdffcf'
    else:
        glow=m.filter(ImageFilter.GaussianBlur(20)).point(lambda n:min(245,n*3))
        alpha=ImageChops.subtract(glow,m)
        color='#ffcb5d'
    fade=Image.linear_gradient('L').resize(alpha.size).point(lambda n:max(0,min(255,(231-n)*6)))
    alpha=ImageChops.multiply(alpha,fade)
    x,y=ACTOR[:2]
    result=im.copy()
    result.paste(color,(x,y,x+alpha.width,y+alpha.height),alpha)
    return result


def diagram(f,k,t):
    x,y=638,486
    turn=min(1,max(0,(t-380)/475))
    a=pi*(.5+turn)
    dx,dy=cos(a),sin(a)
    f.d.ellipse((x-210,y-210,x+210,y+210),outline='#446470',width=4)
    f.dot(x,y,WHITE,23)
    if k>=1:
        f.line(x-226*dy,y+226*dx,x+226*dy,y-226*dx,G,5)
        f.dot(x+284*dx,y+284*dy,Y,21)
    for j in range(22):
        b=2*pi*j/22
        back=-cos(a-b)
        factor=clamp((back+.43)/.99)
        height=factor*factor*(3-2*factor) if k>=4 else (float(back>=0) if k>=2 else 1.)
        f.dot(x+210*cos(b),y+210*sin(b),'#3594d8' if height>.48 else '#b4f9fc',10+int(19*height))
    f.text(1380,233,'위에서 본 배치',46,WHITE)
    for j,(line,col) in enumerate([('나무꾼',WHITE),('카메라',Y),('가까운 결정  ·  낮게','#b4f9fc'),('먼 결정  ·  높게','#3594d8')]):
        if (0,1,2,2)[j]<=k:
            f.dot(1118,351+j*108,col,(24,22,11,28)[j])
            f.text(1190,351+j*108,line,40,col,'l')
    f.note(('흰 점을 중심으로 결정이 둘러서 있습니다.','노란 점이 카메라입니다.','카메라와 가까운 쪽을 낮춥니다.','갑자기 높아지는 곳을 눈여겨보세요.','옆의 결정은 중간 높이로 이어 줍니다.')[k])

def render(scene,progress,grab):
    n=int(scene)
    t=round(progress*REFERENCE_SECONDS[scene]*60)
    k,dt=where(scene,t)
    moment,rate=speed(t)

    def shot(idx,at=moment):
        return grab('crown',4*idx+min(239,max(0,at))/60)

    tag='얌얌코딩  ·  유니티 시연'
    if n in (2,3,10,11):tag+=' 위에 합성'
    if n==1 or (n==12 and k<2):tag+='  ·  '+rate
    if n==8:tag='얌얌코딩  ·  원리 도식'
    if n==12 and k>=2:tag+='  ·  같은 동작의 네 순간'
    f=Frame(HEAD[n-1],tag)
    if n==1:
        solo(f,shot(1),'도끼를 내리는 순간을 찾아보세요.' if k<3 else '결정 끝에 가린 두 손을 다시 보세요.')
    elif n==2:
        figure=shot(0)
        ring=shot(10)
        if k<2:
            pair(f,figure,ring,('첫 번째 필름  ·  인물','두 번째 필름  ·  결정'),'두 장을 겹치면 어느 쪽이 보일까요?')
        else:
            pair(f,behind(figure,ring),on_top(figure,ring),('결정을 맨 위에','인물을 맨 위에'),'그리는 순서  ·  마지막에 그린 그림이 앞에 옵니다.')
    elif n==3:
        at=91 if k>=3 else moment
        direct=shot(1,at)
        pair(f,direct,on_top(shot(0,at),direct),('공간에 놓인 순서','사람을 맨 위에 합성'),
             '결정 안에 서 있나요? 밖에 서 있나요?' if k>2 else '둘 다 같은 위치에 있습니다.')
        if k>=3:f.dot(1409,706,Y,55,True)
    elif n==4:
        solo(f,shot(5,(t//2)%240),'시점이 변하면 사람 앞에 오는 결정도 달라집니다.')
    elif n==5:
        right=1 if k==0 else 11 if k<4 else 2
        pair(f,shot(1),shot(right),('처음 화면',('같은 시점' if k==0 else '앞줄을 비우면' if k<4 else '앞줄을 낮추면')),
             ('카메라는 움직이지 않습니다.','발보다 먼저 확인할 곳은 어디일까요?','도끼를 내리는 자리를 봅니다.','앞줄까지 남겨 볼까요?','발 앞에 작은 봉우리가 남습니다.')[k])
    elif n==6:
        at=(moment,80,91,80+min(27,dt//5),91)[k]
        pair(f,shot(1,at),shot(2,at),('처음 높이','가까운 쪽을 낮춤'),
             ('동작은 양쪽이 같습니다.','도끼를 든 두 손','도끼를 내린 순간','손을 끝까지 따라가 보세요.','어깨 뒤로 높은 봉우리가 남습니다.')[k])
        if k in (1,2):
            for x in CENTERS:
                u,v=(953,387) if k==1 else (1063,556)
                f.dot(x+round((u-960)*804/1440),244+round(v*536/960),R,48,True)
    elif n==7:
        pair(f,shot(1 if k<3 else 3),shot(3 if k<3 else 4),('처음 시점','반대쪽 시점') if k<3 else ('반대쪽 시점','카메라 쪽만 낮춤'),
             '방향만 바꿔 봅니다.' if k<3 else '반대편에서도 손이 보여야 합니다.')
    elif n==8:
        diagram(f,k,t)
    elif n==9:
        at=(t//2)%240
        pair(f,shot(5,at),shot(6,at),('높이를 유지','시점에 따라 조절'),'두 카메라를 같은 속도로 돌렸습니다.')
    elif n in (10,11):
        original=shot(2)
        plain=shot(0)
        if n==10:
            pair(f,light(plain,original,'cover'),light(plain,original,'outside'),
                 ('사람 위에 빛','바깥에 남긴 빛'),'눈과 어깨가 어디로 향하는지 보세요.',(500,78,1460,718))
        else:
            pair(f,original,light(plain,original,'outline'),('기본 화면','어두운 외곽선'),
                 '하얀 소매와 하늘색 결정 사이를 보세요.',(608,184,1328,664))
    elif n==12:
        if k<2:
            pair(f,shot(1),shot(2),('처음 화면','수정한 화면'),'언제 피하시겠어요?')
        else:
            for j,(at,label) in enumerate([(0,'처음'),(80,'들기'),(88,'내리기'),(100,'끝 자세')]):
                x=288+456*j
                focus=(k==2 and j==1) or (k>=3 and j==2)
                for row,idx in enumerate((1,2)):
                    f.pic(x-208,172+row*286,416,276,shot(idx,at),(661,226,1306,654))
                if focus:f.d.rectangle((x-212,168,x+212,738),outline=Y,width=6)
                f.text(x,763,label,34,Y if focus else WHITE)
            f.note('위는 처음 화면, 아래는 앞쪽 결정을 낮춘 화면입니다.')
    else:
        for j,(idx,label) in enumerate([(1,'손의 위치'),(2,'낮춘 봉우리'),(6,'시점의 변화')]):
            x=376+584*j
            f.text(x,258,label,42,Y if j==k else WHITE)
            f.pic(x-268,320,536,402,shot(idx,91 if idx!=6 else (t//2)%240),(320,0,1600,960))
            if j==k:f.d.rectangle((x-272,316,x+272,726),outline=Y,width=6)
        f.note('한 번 보고 동작을 맞힐 수 있나요?')
    return f.im
