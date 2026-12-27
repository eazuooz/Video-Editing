"""Fixed 1080×1920 episode design. Source screens stay native; diagrams use a 4:1 pixel grid."""
from core import *
from lake import lake,ease
from math import pi,sin,cos

themes=[
 ('물에 비친 불빛도','한 칸씩 찍었을까?','배 아래의 주황빛을 보세요'),
 ('등불을 옮겼더니','물빛도 따라온다','원리 시연   ·   등불의 위치'),
 ('빛이 움직이는','도트 그림의 비밀','코드로 그린 픽셀 아트'),
 ('AI에게 도트를 가르치는','픽셀코어','Pixelcore   ·   무료 오픈 소스'),
 ('말로 주문하면','어떻게 그릴까?','원리 시연   ·   한 문장으로 시작하기'),
 ('풍경을 뒤에서부터','한 겹씩 쌓는다','원리 시연   ·   숲과 물과 배'),
 ('불을 켜는 순간','어디가 밝아질까?','원리 시연   ·   빛 켜기'),
 ('물에 비친 빛은','왜 끊겨 보일까?','원리 시연   ·   등불 바로 아래'),
 ('물결이 일렁이면','빛의 자리도 바뀐다','원리 시연   ·   수면 확대'),
 ('배는 그 자리에','등불만 반대편으로','원리 시연   ·   한 가지 조건만 변경'),
 ('같은 배, 같은 물결','어디가 밝아졌을까?','원리 시연   ·   왼쪽과 오른쪽 비교'),
 ('빛의 위치가 바뀌면','픽셀 밝기도 바뀐다','원리 시연   ·   같은 픽셀 관찰'),
 ('움직이는 그림이','게임이 되는 순간','플레이 예시   ·   발판 위로 점프'),
 ('어둠 속에서도','공격이 보이는 이유','플레이 예시   ·   빛나는 덩굴'),
 ('직접 해 보려면','명령 한 줄로 시작','프로젝트에 픽셀코어 추가하기'),
 ('장면과 움직임을','한 문장에 담자','코딩 에이전트에 넣을 요청문 예시'),
 ('물에 비친 불빛도','코드로 그린다','원리 시연   ·   등불을 따라가는 반사광')]
@lru_cache(None)
def header(i):
    top,second,note=themes[i-1]
    frame=Image.new('RGB',(1080,1920),'black')
    for s,y,n,c in [(top,145,78,white),(second,249,89,gold),(note,363,40,mint)]:
        while font(n).getlength(s)>926:n-=1
        text(frame,540,y,s,n,c)
    return frame
def stroke(d,a,b,col,w=6):
    d.line((a,b),fill='#081621',width=w+5)
    d.line((a,b),fill=col,width=w)
def arrow(d,a,b,col=gold):
    th=math.atan2(b[1]-a[1],b[0]-a[0])
    x,y=b
    stroke(d,a,(x-10*cos(th),y-10*sin(th)),col,7)
    d.polygon([b]+[(x-30*cos(th+k),y-30*sin(th+k)) for k in [-.46,.46]],col)
def bar(im,x,y,s,fg=white):
    n=36;w=math.ceil(font(n).getlength(s)*.5)+23
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((x-w,y-35,x+w,y+35),14,fill='#06101c')
    text(im,x,y,s,n,fg)
def stage(im,pic,box=(0,0,240,240),y=919,k=4):
    x1,y1,x2,y2=box
    size=((x2-x1)*k,(y2-y1)*k)
    put(im,pic.crop(box).resize(size,Image.Resampling.NEAREST),y)
def reaction(im,pose,u,x=817,y=1354):
    if not .06<u<.965:return
    a=min(ease((u-.06)/.12),ease((.965-u)/.11))
    p=cat(pose)
    if a<1:
        p=p.copy();p.putalpha(p.getchannel('A').point(lambda v:round(v*a)))
    put(im,p,y+35*(1-a),x)
def cut(im,name,u,y):
    pic=excerpt(name,u)
    put(im,pic,y)
    if name=='marsh':
        put(im,brand(1),y+pic.height//2-24)
    if name=='title':
        put(im,brand(4),y+pic.height//2+28)

def ring(d,x,y,r,c):
    d.ellipse((x-r,y-r,x+r,y+r),outline='#07101c',width=10)
    d.ellipse((x-r+2,y-r+2,x+r-2,y+r-2),outline=c,width=5)
def comparison(im,t):
    for light,y,msg in [(0,666,'왼쪽 등불'),(1,1164,'오른쪽 등불')]:
        stage(im,lake(t,light),(0,99,240,216),y)
        bar(im,790 if light==0 else 290,y-180,msg)
        x=334+424*light
        arrow(ImageDraw.Draw(im),(x+(103 if light==0 else -103),y+145),(x+(35 if light==0 else -35),y+145))
def prompt(im,s,t):
    text(im,540,1140,'“'+s[0],58,white)
    text(im,540,1234,s[1]+'”',57,gold)
    d=ImageDraw.Draw(im)
    d.line((165,1319,915,1319),fill='#233239',width=5)
    d.line((165,1319,165+750*ease(t*1.65),1319),fill=mint,width=5)
def pane(i,u,t):
    im=header(i).copy();d=ImageDraw.Draw(im)
    if i==1:
        cut(im,'marsh',u,713)
        # The lamp in the first source is mirrored in a separate original demo.
        text(im,540,1068,'아래는 직접 그려 본 반사광',36,white,'Bold')
        stage(im,lake(t,0),(0,107,240,187),1270)
        if u>.24:ring(d,334,1376,43+int(5*sin(u*18)),gold)
        reaction(im,'puzzled',u,868,1286)
    elif i in (2,10,17):
        phase=ease((u-.17)/.58)
        light=1-phase if i==17 else phase
        stage(im,lake(t,light))
        if i==10:
            bar(im,540,502,'배의 위치 고정')
            if .13<u<.91:arrow(d,(340,761),(380+405*ease((u-.13)*2.4),761))
        if i==2 and u>.67:
            arrow(d,(875,1220),(803,1220),gold)
        if i==17:reaction(im,'relief',u,851,1294)
    elif i==3:
        cut(im,'balloon',u,635)
        text(im,540,901,'구름 위의 선착장과 시계탑',40,white)
        cut(im,'clock',u,1167)
    elif i==4:
        # Keep the real greenhouse motion and original title card together.
        cut(im,'house',u,628)
        text(im,540,891,'코딩 에이전트에 추가하는 스킬',42,white)
        cut(im,'title',u,1119)
        text(im,540,1396,'WebGL 2로 브라우저에 그려요',37,mint,'Bold')
    elif i==5:
        stage(im,lake(t,0),(0,27,240,174),726)
        prompt(im,['달 뜬 호수에','작은 배를 띄워 줘.'],u)
    elif i==6:
        water=ease((u-.34)/.21)
        current=lake(t,0,0,water,1 if u>.67 else 0)
        if .55<=u<.67:
            add=lake(t,0,0)
            right=round(240*ease((u-.55)/.12))
            current.paste(add.crop((0,0,right,240)))
        stage(im,current)
        step=0 if u<.34 else 1 if u<.57 else 2
        for j,(x,s) in enumerate(zip((244,540,836),('숲','물','배'))):
            bar(im,x,1326,s,gold if j==step else white if j<step else '#7e8e98')
            if j<2:arrow(d,(x+77,1326),(x+216,1326),mint if j<step else '#68818c')
    elif i==7:
        on=ease((u-.26)/.11)
        stage(im,lake(t,0,on))
        bar(im,540,514,'등불 켜짐' if on>.1 else '등불 꺼짐',gold if on>.1 else white)
        if .32<u<.63:ring(d,334,933,round(55+ease((u-.32)/.31)*68),gold)
    elif i in (8,9):
        pic=lake(t)
        stage(im,pic,(0,80,240,214),696)
        d.rectangle((233,766,433,850),outline=gold,width=5)
        stroke(d,(233,850),(69,1017),gold,4);stroke(d,(433,850),(1011,1017),gold,4)
        stage(im,pic,(43,165,93,185),1208,19)
        d.rectangle((64,1017,1016,1399),outline=gold,width=4)
        if i==9:
            bar(im,540,507,'물결만 움직일 때',mint)
            # Actual brightest warm reflection sample on two different rows.
            for j in (3,14):
                rgb=np.asarray(pic).astype(float)[165+j,43:93]
                k=int(np.argmax(rgb[:,0]-rgb[:,2]*.5))
                x=round(65+19*k+9)
                d.rectangle((x-13,1208+(j-10)*19-3,x+13,1208+(j-9)*19+3),outline=mint,width=4)
    elif i==11:
        comparison(im,t)
    elif i==12:
        f=ease((u-.24)/.48)
        pic=lake(1.2,f)
        stage(im,pic,(0,63,240,224),748)
        x,y=68,182
        p=np.asarray(pic)[y,x];value=int(round(.2126*p[0]+.7152*p[1]+.0722*p[2]))
        ring(d,60+x*4+2,748+round(4*(y-143.5))+2,29,mint)
        stroke(d,(334,931),(334,1161),mint,4)
        d.rectangle((265,1163,403,1301),fill=tuple(map(int,p)),outline=mint,width=5)
        text(im,660,1172,'같은 자리의 밝기',43,white,'Bold')
        d.rectangle((466,1233,866,1268),'#1b3746')
        d.rectangle((466,1233,466+400*value//255,1268),gold)
        text(im,540,1373,'어두움',32,white,'Bold')
        text(im,818,1373,'밝음',32,gold,'Bold')
    elif i==13:
        cut(im,'jumper',u,659)
        text(im,540,929,'발판이 있을 때',43,white)
        # A single jump ending with a real downward crossing and a floor clamp.
        for x0,x1,y in [(148,393,1337),(587,924,1161)]:
            d.rectangle((x0,y,x1,y+28),'#265258')
            d.rectangle((x0,y,x1,y+6),mint)
            for x in range(x0+5,x1-25,44):d.rectangle((x,y+13,x+19,y+27),'#153640')
        seen=min(1,max(0,(u-.12)/.66))
        def arc(a):return 295+412*a,1337-176*a-682*a*(1-a)
        for j in range(22):
            x,y=arc(j/21)
            d.ellipse((x-4,y-4,x+4,y+4),gold if j/21<seen else '#5a726d')
        x,y=arc(seen)
        d.rounded_rectangle((x-20,y-42,x+20,y),5,fill=gold)
        for k in (0,11):d.rectangle((x+k,y-33,x+k+5,y-24),dark)
        if seen>=1:bar(im,765,1300,'착지',mint)
    elif i==14:
        cut(im,'vine',u,641)
        text(im,540,918,'공격이 뻗는 방향',42,white)
        # The analysis view is the same shot, held just before the sweep, then scrubbed slowly.
        v=.11+.337*ease((u-.18)/.58)
        cut(im,'vine',v,1175)
        bar(im,540,1401,'느리게 다시 보기',mint)
        if .13<u<.84:arrow(d,(673,1050),(673,1088+166*ease((u-.24)/.47)),gold)
    elif i==15:
        cut(im,'git',u,653)
        text(im,540,947,'터미널에 입력',43,mint,'Bold')
        text(im,540,1080,'npx skills add xikhar/pixelcore',48,gold,'code')
        text(im,540,1237,'설치할 프로젝트 폴더에서 실행하세요',41,white,'Bold')
    elif i==16:
        cut(im,'samples',u,617)
        text(im,540,890,'“달 뜬 호수에 배를 띄우고',56,white)
        text(im,540,984,'등불을 오른쪽으로 옮겨 줘.”',55,gold)
        stage(im,lake(t,ease((u-.34)/.50)),(0,87,240,178),1245)
    else:raise ValueError(i)
    return im
