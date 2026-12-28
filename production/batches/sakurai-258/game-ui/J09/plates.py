from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=13 else 10 for i in range(1,14)}
TITLES=["한 곡 고르는 데 얼마나 걸릴까?","딱 한 가지를 가져온다면","한 번에 어디까지 갈까?","지나쳤을 때 드는 수고","손끝에서 한 칸을 세는 방법","싸우는 중에도 고르는 게 있어요","바로 고르기와 훑어보기","손가락 하나로 훑어보는 기술","패드 안에 그만큼 자리가 있을까?","기존 패드로도 비교해 봅시다","처음 온 사람의 손도 봅니다","빨리 가고 정확히 멈추기","선택은 멈춰야 끝납니다"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

from math import sin,cos,pi
PANEL='#1b3436'
SONGS=['햇살','창가','여행','벽난로','해질녘','커피','눈송이','기차','빗소리 골목','편지']

def playlist(f,x,index):
    for i,title in enumerate(SONGS):
        y=206+68*i
        c=G if i==index else PANEL
        f.d.rounded_rectangle((x-269,y-30,x+269,y+30),10,fill=c)
        f.text(x-235,y,str(i+1).zfill(2),32,BG if i==index else M,'l')
        f.text(x-125,y,title,37,BG if i==index else WHITE,'l')
        if i==8:f.d.rounded_rectangle((x-279,y-33,x+279,y+33),9,outline=Y,width=4)

def dial(f,x,y,step,scale=1.0):
    r=int(158*scale)
    f.dot(x,y,PANEL,r)
    for i in range(16):
        a=(i+step)*pi/8
        c=Y if i==0 else G
        f.line(x+(r-36)*sin(a),y-(r-36)*cos(a),x+r*sin(a),y-r*cos(a),c,12)
    f.dot(x,y,G,22)
    f.d.polygon([(x,y-r-5),(x-16,y-r-37),(x+16,y-r-37)],fill=Y)

def turn(f,n,k,u):
    if n==3:
        a=min(8,int((k+u)*4+.3)) if k<2 else min(8,int((k+u-2)*6))
        b='방향키  ·  한 번에 한 칸' if k<2 else '휠  ·  이어서 여러 칸'
    elif n==4:
        a=[8 if u<.5 else 9,9-min(2,int(4*u)),9,9-int(u>.4)][k]
        b=('한 칸 지나침','두 칸 되돌아옴','다시 마지막 칸에서','한 칸만 되돌리기')[k]
    elif n==11:
        a=int(k+u>.67)*5 if k<2 else min(8,int((k+u-2)*5))
        b='한 번에 다섯 칸' if k<2 else '방향키로 한 칸씩'
    else:
        a=0 if not k else (0,5,6,7,8)[min(4,int(u*5.1))] if k==1 else 8
        b=('목표  ·  빗소리 골목','다섯 칸 뒤 한 칸씩','끝에서는 천천히','아홉 번째에서 멈춤')[k]
    playlist(f,1327,a)
    f.text(565,225,b,45,Y)
    if n==3 and k<2 or n==11 and k>1:
        box=(426,369,704,629)
        f.d.rounded_rectangle(box,50,fill=PANEL)
        off=16 if u*4%1<.42 else 0
        f.arrow(565,408+off,565,568+off,G,15)
    else:dial(f,565,516,a)
    f.text(565,787,SONGS[a],49,G)

def wheel(f,k,u):
    x,y=626,533
    p=min(1,u*1.4) if k in (1,3) else 0
    a=0 if k==0 else p if k==1 else 1 if k==2 else 1-p
    phi=pi/6
    pts=[]
    for i in range(12):
        for d,r in [(0,184),(.25,217),(.75,217)]:
            t=(i+d+a)*phi
            pts.append((x+r*sin(t),y-r*cos(t)))
    f.d.polygon(pts,fill=PANEL,outline=G,width=5)
    f.dot(x,y,G,38)
    f.line(x,y,x+148*sin(a*phi),y-148*cos(a*phi),WHITE,12)
    edge=y-184-round(33*min(1,4*min(a,1-a)))
    f.line(x,204,x,edge-12,Y,26)
    f.dot(x,edge-12,Y,12)
    for i,txt in enumerate(('기차','빗소리 골목','편지')):
        active=i==(2 if a>.98 else 1)
        f.d.rounded_rectangle((1074,307+139*i,1656,425+139*i),15,fill=G if active else PANEL)
        f.text(1365,365+139*i,txt,49,BG if active else WHITE)
    f.text(x,826,'홈 한 개가 지나갈 때',39,M)

def battle(f,n,k,u,grab):
    if n==6 and k>=2 or n==7 and k>0:
        f.pic(566,171,788,692,grab('goblu',15),(825,451,1637,1164))
        if n==6 or k==2:
            f.d.rounded_rectangle((675,610,1281,861),12,outline=Y,width=6)
            f.text(1495,641,'회복 기술',47,Y,'l')
            f.text(1495,714,'Healing Light',36,WHITE,'l')
            f.arrow(1459,679,1304,679,Y)
    else:
        sec=10+min(5,(k+u)*3.6) if n==6 else min(16.72,15+u*3.9)
        f.pic(313,171,1294,682,grab('goblu',sec),(0,0,2560,1350))
        if n==6 and k==1:f.d.rectangle((1443,693,1589,837),outline=Y,width=7)

def pad(f,n,k,u):
    if n==2:
        if k<3:
            f.d.rounded_rectangle((747,194,1173,837),201,fill=PANEL)
            f.line(747,480,1173,480,BG,10)
            f.line(960,194,960,480,BG,10)
            f.d.rounded_rectangle((915,274,1005,442),36,fill=G if k==2 else M)
            for i in range(7):
                y=290+19*i+round(u*95)%19
                f.line(930,y,990,y,BG,6)
        else:
            f.d.rounded_rectangle((364,323,1556,739),181,fill=PANEL)
            f.dot(617,531,M,95)
            dial(f,1281,533,0,.66)
    elif n==9:
        f.line(330,462,859,462,M,16)
        f.line(1061,462,1590,462,M,16)
        dial(f,960,563,u)
        if k==0:f.d.rectangle((763,464,1174,813),fill=BG)
        if k>=2:
            f.d.rectangle((480,496,749,739),fill=PANEL)
            f.text(615,616,'버튼',46)
            if k==3:f.arrow(763,612,788,612,Y)
    else:
        for i,label in enumerate(('스틱','십자 방향키')):
            x=550+820*i
            f.text(x,222,label,44,M)
            f.dot(x,495,PANEL,172)
            b=0 if k==3 else (int(k in (0,1) and .22<u<.72) if not i else int(k==2 and .28<u*2%1<.78))
            if not i:
                f.line(x,495,x,495+b*92,WHITE,26)
                f.dot(x,495+b*95,G,80)
            else:
                f.line(x,374,x,613,M,75)
                f.line(x-122,495,x+121,495,M,75)
                if b:f.line(x,533,x,613,G,75)
            steps=(min(2,k+int(u>.22)) if i==0 else (0 if k<2 else (2 if k>2 else min(2,int(2*u+.72)))))
            f.text(x,786,('불꽃','얼음','회복')[steps],51,Y)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==13 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    tag='얌얌코딩  ·  입력 원리 도식'
    if n==1:tag='유니티  ·  로파이 방과 가상 목록'
    if n in (6,7):tag='33 원정대  ·  Zutch Korr'
    f=Frame(TITLES[n-1],tag)
    if n==1:
        f.pic(94,246,952,536,grab('lofi',min(80,75+t/96)),FULL)
        if k:playlist(f,1436,0)
    elif n in (2,9,10):pad(f,n,k,u)
    elif n in (3,4,11,12):turn(f,n,k,u)
    elif n==5:wheel(f,k,u)
    elif n in (6,7):battle(f,n,k,u,grab)
    elif n==8:
        idx=0 if k==0 else min(2,int(3*u)) if k==1 else 2
        dial(f,480,528,idx)
        for i,txt in enumerate(('불꽃','얼음','회복')):
            f.d.rounded_rectangle((874,223+i*146,1557,337+i*146),20,fill=G if idx==i else PANEL)
            f.text(1215,279+146*i,txt,53,BG if idx==i else WHITE)
        note=('불을 붙입니다','발을 얼립니다','체력을 채웁니다')[idx]
        f.text(1214,728,'회복 사용' if k==3 else note,46,Y)
        f.text(480,784,'결정' if k==3 else '선택 중',44,G)
    else:
        playlist(f,1267,8)
        f.text(506,335,'먼 곳은 빠르게',51,G)
        f.arrow(336,446,660,446,Y,11)
        f.text(506,622,'마지막은 한 칸씩',51,WHITE)
        for i in range(3):f.arrow(336+i*113,719,416+i*113,719,G)
    return f.im
