"""Lesson graphics. The editable diagrams use drawing units, the game panels use captured frames."""
from functools import lru_cache
import math
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw
import numpy as np

from design import V, G, D, W, Y, M, L, O, font
from lesson_voice import work

shade='#172a28'
soft='#3c5750'
red='#be3a31'
deep='#006658'
dark='#11201d'
ochre='#c97c1e'
yellow='#f6b432'
ink='#2e1505'
paper='#f3f0e8'

def ease(p,a=0,b=1):
    t=min(1,max(0,(p-a)/(b-a)))
    return t*t*(3-2*t)

def mix(a,b,t):
    return round(a+t*(b-a))

@lru_cache(48)
def pic(source, size, crop=None):
    f=V/f'pic{source}' if type(source)==int else source
    im=Image.open(f).convert('RGBA')
    if crop: im=im.crop(crop)
    return ImageOps.contain(im,size,Image.Resampling.LANCZOS)

@lru_cache(300)
def text_img(value,size,weight,color):
    face=font(size,weight)
    box=face.getbbox(value,anchor='lm')
    t=Image.new('RGBA',(box[2]-box[0]+4,box[3]-box[1]+4))
    ImageDraw.Draw(t).text((2-box[0],2-box[1]),value,font=face,anchor='lm',fill=color)
    return t,box[0]-2,box[1]-2

class Frame:
    def __init__(self,image=None):
        self.im=image if image is not None else Image.new('RGB',(1920,1080),D)
        self.d=ImageDraw.Draw(self.im)
    def txt(self,x,y,msg,size=43,c=W,wt=700,anchor='l',limit=1750):
        msg=str(msg)
        while font(size,wt).getlength(msg)>limit:size-=1
        img,left,top=text_img(msg,size,wt,c)
        x=round(x+left-{'l':0,'c':.5,'r':1}[anchor]*(img.width-4))
        y=round(y+top)
        assert x>=-5 and x+img.width<1926 and 0<=y and y+img.height<908,(x,y,msg)
        self.im.paste(img,(x,y),img)
    def line(self,x,y,u,v,c=M,width=5):
        self.d.line((int(x),int(y),int(u),int(v)),fill=c,width=width)
    def dot(self,x,y,r=8,c=M,border=None,w=3):
        x=round(x);y=round(y)
        self.d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=border,width=w)
    def arrow(self,x,y,u,v,c=M,w=5,r=16):
        a=math.atan2(v-y,u-x)
        self.line(x,y,u-.6*r*math.cos(a),v-.6*r*math.sin(a),c,w)
        self.d.polygon([(u,v)]+[(u-1.25*r*math.cos(a+h),v-1.25*r*math.sin(a+h)) for h in [-.5,.5]],fill=c)
    def rect(self,x,y,w,h,c=shade,outline=None,border=2,r=0):
        self.d.rounded_rectangle((x,y,x+w-1,y+h-1),r,c,outline,border)
    def img(self,src,x,y,w,h,crop=None,bg=None):
        if bg:self.rect(x,y,w,h,bg)
        a=pic(src,(w,h),crop)
        self.im.paste(a,(x+(w-a.width)//2,y+(h-a.height)//2),a)
    def title(self,part,name,ref=''):
        self.txt(83,72,part,34,Y,800)
        self.txt(82,157,name,65,W,800,limit=1744)
        self.txt(1836,70,ref,31,L,600,'r',968)
        self.line(82,227,1836,227,soft,2)
    def focus(self,x,y,r,c=red):
        self.dot(x,y,r,None,'#fffbe7',12)
        self.dot(x,y,r-3,None,c,7)
    def dash(self,x,y,u,v,c=L,w=3):
        l=math.hypot(u-x,v-y)
        for a in range(0,int(l),26):
            s=a/l;t=min(1,(a+14)/l)
            self.line(mix(x,u,s),mix(y,v,s),mix(x,u,t),mix(y,v,t),c,w)

def crop_game(name,i):
    return V/name/f'{i:03}.jpg'

def opening(f,k,p):
    if k=='goal':
        f.title('오늘의 실습   /   Honey Greenhouse','캐릭터 그림 한 장이 게임에 들어가기까지','3D 캐릭터 제작')
        f.img(3,84,272,269,566,(0,0,335,810),paper)
        f.img(1,405,272,269,566,bg=paper)
        f.arrow(362,541,396,541,Y,5,13)
        f.txt(220,866,'원화',33,L,700,'c')
        f.txt(540,866,'3D 모델',33,Y,700,'c')
        f.txt(1292,866,'완성된 게임 화면',33,M,700,'c')
    elif k=='target':
        f.title('오늘의 실습   /   3번 기술','꿀은 언제 터져야 묵직하게 보일까?','src/skills.js')
        f.txt(93,354,'Burst',63,Y,'code')
        f.txt(92,456,'폭발 이펙트의 시작 시점',40,L)
        f.rect(87,545,614,119,shade)
        f.txt(122,604,'delay: .32',62,W,'code')
        f.txt(93,774,'이 값 하나를 바꿔 봅니다',38,M)
    elif k=='tools':
        f.title('제작 순서   /   두 도구의 역할','그림을 보고, 코드로 입체를 만든다','Honey Greenhouse')
        f.img(4,85,272,822,435,(299,52,1477,752))
        f.txt(488,748,'이미지 생성 도구',47,Y,750,'c')
        f.txt(488,826,'같은 캐릭터를 여러 방향에서 그리기',35,L,600,'c')
        f.arrow(923,472,995,472,M,6,20)
        f.txt(1426,748,'Claude Code   +   Three.js',46,M,750,'c')
        f.txt(1426,826,'치수를 바꾸면 모양도 바뀌는 3D 모델',35,L,600,'c')
    elif k=='method':
        f.title('검수 기준   /   장갑','다음 요청은 눈으로 확인할 수 있게','docs   /   04')
        f.txt(113,360,'기준을 정하고',48,L)
        f.txt(111,477,'“엄지와 손가락 사이로',53,W)
        f.txt(111,559,'배경이 보이게 해 줘.”',53,M)
        f.line(112,680,795,680,soft,3)
        f.txt(115,763,'카메라와 조명은 고정',37,Y)
        f.rect(920,264,858,527,'#d4dfdb')
        for i in [2,1]:
            a=pic(i,(640,519),(0,354,128,500))
            off=(858-a.width)//2
            if i==1:
                edge=round(a.width*ease(p,.21,.80))
                if edge==0:continue
                a=a.crop((0,0,edge,a.height))
            f.im.paste(a,(920+off,268),a)
        x=920+off+int(ease(p,.21,.80)*pic(1,(640,519),(0,354,128,500)).width)
        f.line(x,259,x,797,deep,5)
        f.txt(1350,848,'처음 모습' if p<.49 else '요청 후',37,Y if p<.49 else M,750,'c')
    elif k=='route':
        f.title('제작 순서   /   관찰할 곳','어디를 보고 고치면 될까?','Model   →   Motion   →   Game')
        for j,(s,crop,a,b) in enumerate([(1,(0,354,128,500),'01    장갑 사이의 틈','형태를 확인한다'),(14,(0,0,493,268),'02    발이 닿는 자리','관절을 맞춘다'),(crop_game('original',46),(420,122,1500,950),'03    꿀이 터지는 순간','효과를 맞춘다')]):
            x=86+j*595
            f.img(s,x,283,551,385,crop,'#e8e8e6' if j else '#d4dfdb')
            f.txt(x,738,a,42,Y)
            f.txt(x,822,b,38,W)
    elif k=='doc':
        f.title('시작하기   /   가이드에서 볼 곳','Model   (모델링)   ·   첫 네 가지 요청','docs/Honey.html')
        for j,(name,num,crop) in enumerate([('기준 그림',3,(0,0,335,810)),('치수 표',13,(373,51,738,415)),('카메라 고정',4,(886,52,1182,755)),('장갑 수정',1,(0,354,128,500))]):
            x=85+j*449
            f.img(num,x,294,400,395,crop,'#d4dfdb')
            f.txt(x,758,'0'+str(j+1),41,Y,'code')
            f.txt(x+82,757,name,42,W)
        f.txt(958,851,'한 번에 한 단계씩 요청하고, 결과 그림을 다음 요청에 첨부하세요.',35,M,650,'c')
    elif k=='whyfront':
        f.title('01   /   모델링','정면만으로 깊이를 알 수 있을까?','모양 비교용 단면')
        f.img(13,94,286,544,490,(372,52,740,416))
        f.txt(366,838,'같은 정면',41,Y,750,'c')
        for j,r in enumerate([90,214]):
            x=981+j*545
            f.d.polygon([(x+round(154*math.cos(a*math.pi/180)),527+round((159 if a<180 else r)*math.sin(a*math.pi/180))) for a in range(360)],fill=shade,outline=(M,Y)[j],width=6)
            f.dash(x-155,527,x+155,527,W)
            f.dot(x,527,8,W)
            f.arrow(x,527,x,527-r,(M,Y)[j],5)
            f.txt(x,840,('얕은 뒤통수','깊은 뒤통수')[j],41,(M,Y)[j],700,'c')
        f.txt(1245,759,'위에서 내려다본 헬멧',34,L,600,'c')
    elif k=='align':
        f.title('01   /   모델링','먼저 발을 맞추고, 같은 높이를 잰다','캐릭터 시트   /   정면과 측면')
        for j,(a,b,lab) in enumerate([(298,592,'정면'),(888,1182,'측면')]):
            x=150+j*441
            f.img(4,x,265,367,539,(a,50,b,752))
            f.txt(x+183,853,lab,36,W,700,'c')
        f.line(113,798,1013,798,M,6)
        f.txt(1123,794,'발바닥 기준선',40,M)
        f.line(113,337,1013,337,red,6)
        f.txt(1123,335,'헬멧을 가로지르는 선',40,Y)
        f.arrow(1054,791,1054,341,L,4,18)
        f.txt(1123,526,'같은 높이에서',44,W)
        f.txt(1123,606,'너비와 깊이를 읽습니다',44,W)
    elif k=='ask':
        f.title('01   /   모델링','무엇이 달라지면 성공일까?','수정 요청   /   04')
        f.img(2,87,271,745,570,(0,354,128,500),'#d4dfdb')
        f.focus(452,630,87)
        f.txt(960,370,'“장갑을 예쁘게 해 줘.”',55,L)
        f.txt(960,542,'어느 손가락을?',49,Y)
        f.txt(960,635,'어느 쪽으로?',49,Y)
        f.txt(960,728,'어디까지 옮길까?',49,Y)
    elif k=='lock':
        f.title('01   /   모델링','카메라를 고정하고 다시 비교한다','정면   /   조명과 배율 유지')
        for j,(num,txt) in enumerate([(2,'수정 전'),(1,'수정 후')]):
            x=90+j*890
            f.img(num,x,275,845,491,(0,347,142,507),'#d4dfdb')
            f.dash(x,582,x+840,582,deep,3)
            f.focus(x+395,582,64,red if not j else deep)
            f.txt(x+422,831,txt,44,O if not j else M,700,'c')
    else: raise KeyError(k)

def helmet(f,k,p):
    if k=='table':
        f.title('01   /   모델링','한 줄에 한 단면씩 기록한다','도면에서 읽는 값')
        f.img(13,80,307,404,440,(374,51,738,415))
        f.img(13,496,307,404,440,(1110,51,1479,415))
        f.line(90,502,883,502,red,5)
        f.arrow(907,528,994,528,M,7)
        for j,(a,b) in enumerate([('높이','발바닥에서 위로'),('반너비','중심선에서 한쪽 끝까지'),('앞쪽 깊이','중심에서 이마 쪽으로'),('뒤쪽 깊이','중심에서 뒤통수 쪽으로')]):
            y=333+j*136
            f.txt(1046,y,a,43,Y)
            f.txt(1344,y,b,39,W,640,limit=490)
            f.line(1045,y+62,1818,y+62,soft,2)
        f.txt(475,823,'“높이마다 잰 값을 표로 정리해 줘.”',38,M,650,'c')
    elif k in ('numbers','build'):
        f.title('01   /   모델링','위에서 본 헬멧 단면','docs   /   02   ·   도면 단위')
        cx,cy=504,515
        f.d.polygon([(cx+round(242*math.cos(u/180*math.pi)),cy+round((273 if u<180 else 209)*math.sin(u/180*math.pi))) for u in range(360)],fill=shade,outline=Y,width=6)
        f.dash(262,515,744,515,L,2)
        f.dot(cx,cy,9,W)
        for j,(l,x,y,ax,ay,col) in enumerate([('반너비',747,cy,625,465,Y),('앞',cx,789,402,654,M),('뒤',cx,306,398,397,O)]):
            if k=='numbers' and p<[.15,.42,.65][j]:continue
            f.arrow(cx,cy,x,y,col,6,15)
            f.txt(ax,ay,[131,148,113][j],43,col,'code','c')
        f.txt(cx,274,'뒤',33,O,700,'c')
        f.txt(cx,842,'앞',33,M,700,'c')
        for j,word in enumerate(['높이','반너비','앞','뒤']):
            x=1020+218*j
            f.txt(x,346,word,37,L,700,'c')
            f.txt(x,464,[1337,131,148,113][j],55,[W,Y,M,O][j],'code','c')
            if k=='numbers' and [.0,.15,.42,.65][j]<=p<[.15,.42,.65,1.1][j]:f.rect(x-96,406,190,116,None,[W,Y,M,O][j],4,6)
        f.line(914,393,1781,393,soft,2)
        if k=='numbers':
            f.txt(923,624,'너비    131 × 2 = 262',45,W)
            f.txt(923,734,'깊이    148 + 113 = 261',45,W)
        else:
            f.txt(924,607,'Claude Code 요청 예시',36,M)
            f.txt(924,700,'“표의 단면들을 Three.js로 이어서',43,W)
            f.txt(924,777,'마우스로 돌려 볼 수 있게 해 줘.”',43,W)
    elif k in ('mesh','result'):
        rebuilding=k=='result'
        f.title('01   /   모델링','앞쪽 깊이만 줄이면?' if rebuilding else 'Mesh   (메시)   ·   삼각형으로 표면 만들기','헬멧 윗부분을 단순화한 실습 모형')
        turn=math.pi/2 if rebuilding else .3+.4*ease(p)
        front=148-round(47*ease(p,.16,.78)) if rebuilding else 148
        def pt(i,j,front=front):
            h=i*math.pi/14
            a=j*math.pi/8
            x=131*math.cos(a)*math.cos(h)
            z=(front if math.sin(a)>0 else 113)*math.sin(a)*math.cos(h)
            return (round(561+3.06*(x*math.cos(turn)+z*math.sin(turn))),round(705-395*math.sin(h)+.85*(z*math.cos(turn)-x*math.sin(turn))))
        if rebuilding:
            # Keep the opposite side and the silhouette at full depth as landmarks.
            for i in range(7):
                for j in range(8):
                    f.dash(*pt(i,j,148),*pt(i,j+1,148),O,3)
                f.dash(*pt(i,4,148),*pt(i+1,4,148),O,4)
        count=7 if rebuilding else min(7,int(ease(p,.26,.79)*8))
        for i in reversed(range(7)):
            for j in range(16):
                if math.sin((j+.5)*math.pi/8-turn)<0:continue
                a,b,c,d=pt(i,j),pt(i,j+1),pt(i+1,j+1),pt(i+1,j)
                col='#986432' if (j-i)%3==0 else '#754c2b'
                for pts in ((a,b,d),(d,b,c)):
                    if i<count:f.d.polygon(pts,fill=col,outline=Y,width=2)
                if i>=count:
                    f.line(*a,*b,soft,4);f.line(*a,*d,soft,4)
                f.dot(*a,5,Y if i<count else M)
        if rebuilding:
            f.txt(1146,340,'바꾼 값',37,M)
            f.txt(1145,428,'앞쪽 깊이',48,W)
            f.txt(1787,428,front,64,Y,'code','r')
            f.line(1146,514,1787,514,soft,9)
            end=mix(1146,1787,(front-70)/125)
            f.line(1146,514,end,514,Y,9);f.dot(end,514,17,Y)
            f.arrow(534,825,753,825,M,5)
            f.txt(787,822,'앞쪽',33,M)
            f.txt(1145,632,'그대로 둔 값',37,L)
            f.txt(1145,710,'반너비 131   ·   뒤쪽 깊이 113',40,W)
            f.dash(1150,816,1220,816,O,4)
            f.txt(1242,814,'수정 전 윤곽',34,O)
        else:
            a,b,c=(1254,611),(1404,330),(1668,611)
            if p>.22:f.d.polygon((a,b,c),'#6b4c23')
            for j,(u,v) in enumerate([(a,b),(b,c),(c,a)]):
                f.dot(*u,13,M)
                if p>.07*j:f.line(*u,*v,Y,6)
            f.txt(1455,724,'점 3개를 잇는 삼각형',41,M,700,'c')
            f.txt(1455,817,'그물처럼 이어서 곡면 표현',37,L,600,'c')
    else: raise ValueError(k)

@lru_cache(1)
def sphere():
    yy,xx=np.mgrid[-212:213,-212:213].astype(np.float32)/210
    rr=xx*xx+yy*yy
    return xx,yy,np.sqrt(np.maximum(0,1-rr)),rr<=1

def pose(f,k,p):
    if k=='normal':
        f.title('02   /   셀 셰이딩','빛이 움직이면 색의 경계도 따라간다','Cel Shading   ·   두 색으로 단순화')
        f.img(1,94,275,695,551,(0,0,336,260),'#c2cac7')
        a=1.02-2.04*ease(p,.12,.90)
        x,y,z,inside=sphere()
        light=x*math.sin(a)-y*.34+z*math.cos(a)
        rgb=np.where((light>.18)[...,None],np.array([246,180,50],np.uint8),np.array([201,124,30],np.uint8))
        rgb[~inside]=[11,20,20]
        f.im.paste(Image.fromarray(rgb),(1120,345))
        f.dot(1332,557,212,None,ink,8)
        u=1332+round(350*math.sin(a)); v=540-round(262*math.cos(a))
        f.dot(u,v,22,W)
        for j in range(8):
            b=j*math.pi/4
            f.line(u+30*math.cos(b),v+30*math.sin(b),u+43*math.cos(b),v+43*math.sin(b),Y,4)
        f.arrow(u+(1332-u)*.17,v+(557-v)*.17,u+(1332-u)*.53,v+(557-v)*.53,W,6)
        f.rect(978,822,44,31,yellow)
        f.txt(1042,836,'빛을 받는 면',34,W)
        f.rect(1450,822,44,31,ochre)
        f.txt(1514,836,'그늘진 면',34,W)
    elif k=='skin':
        f.title('03   /   애니메이션','팔꿈치를 굽히면 장갑은 어디로 갈까?','Skinning   (스키닝)')
        f.img(work/'arm-1220.jpg',82,270,625,560)
        f.img(work/'arm-1330.jpg',732,270,625,560)
        if p>.08:
            f.focus(463,510,36,deep)
            f.focus(1105,533,38,deep)
        if p>.33:
            f.focus(504,650,66,red)
            f.focus(1199,522,68,red)
        f.txt(394,856,'관절의 위치',34,M,740,'c')
        f.txt(1045,856,'움직임을 적용한 모습',34,Y,740,'c')
        f.txt(1410,353,'장갑',43,Y)
        f.txt(1410,422,'손과 함께 회전',39,W)
        f.line(1410,535,1830,535,soft,3)
        f.txt(1410,636,'팔꿈치',43,M)
        f.txt(1410,710,'관절 주변이 접힘',39,W)
    elif k=='transfer':
        f.title('03   /   애니메이션','사람의 동작을 캐릭터에 옮기는 순서','Motion Retargeting   (모션 리타기팅)')
        for j,(word,tip) in enumerate([('영상에서 자세 추정','어깨와 팔꿈치의 움직임'),('관절끼리 대응','사람의 팔꿈치 → 캐릭터의 팔꿈치'),('재생하며 접지 확인','버틸 때 발이 밀리는지 관찰')]):
            y=314+j*202
            f.txt(106,y,'0'+str(j+1),44,Y,'code')
            f.txt(206,y,word,45,W)
            f.txt(206,y+80,tip,36,L)
    elif k in ('slide','ik'):
        # Equal angles, different segment lengths. Ground the ankle vertically.
        # The corrected leg uses the planar law of cosines with a fixed bend direction.
        ik=k=='ik'
        f.title('03   /   애니메이션','발을 먼저 고정하면 무릎은 어떻게 될까?' if ik else '같은 각도라도 발의 위치가 달라진다','Inverse Kinematics   (역운동학)' if ik else '체형에 따른 차이   /   옆모습 도식')
        for j,x in enumerate([465,1350]):
            lab=(['각도를 그대로 복사','발 고정 후 무릎 계산'] if ik else ['사람의 다리','허벅지가 더 긴 캐릭터'])[j]
            f.txt(x,305,lab,40,(M if (ik==bool(j)) else O),740,'c')
            t=ease(p,.07,.55)-.45*ease(p,.76,.98)
            # The comparison pivots at a steady foot for the source proportions.
            a=.08+.72*t
            tx=x-88
            hipx=tx+42*math.sin(a)
            up=133 if not j and not ik else 211
            lo=141
            beta=math.asin((42+133)*math.sin(a)/lo)
            hipy=730-(up*math.cos(a)+lo*math.cos(beta))
            kx=hipx+up*math.sin(a)
            ky=hipy+up*math.cos(a)
            footx=kx-lo*math.sin(beta)
            if ik and j:
                footx=tx
                dx=footx-hipx;dy=730-hipy
                dist=math.hypot(dx,dy)
                along=(up*up-lo*lo+dist*dist)/(2*dist)
                bend=math.sqrt(max(0,up*up-along*along))
                kx=hipx+dx*along/dist+dy*bend/dist
                ky=hipy+dy*along/dist-dx*bend/dist
            col=M if abs(footx-tx)<1 else O
            f.line(x-352,764,x+354,764,soft,6)
            f.dash(tx,553,tx,798,M,3)
            f.rect(tx-24,735,115,26,None,M,3,5)
            for u,v,m,n in [(hipx,hipy,kx,ky),(kx,ky,footx,730)]:
                f.line(u,v,m,n,shade,39)
                f.line(u,v,m,n,Y,16)
            for u,v in [(hipx,hipy),(kx,ky)]:f.dot(u,v,19,D,Y,7)
            f.line(footx,733,footx+67,748,col,22)
            f.line(footx-11,750,footx+73,750,col,14)
            f.dot(footx,730,12,col)
            if not j:
                f.txt(x-321,hipy,'골반',30,L)
                f.txt(kx+52,ky,'무릎',32,Y)
            if abs(footx-tx)>10:
                f.arrow(tx,789,footx,789,O,5,12)
            f.txt(x,841,'접지점 유지' if col==M else '기준선에서 밀린 발',38,col,710,'c')
    else:raise ValueError(k)

def lab(f,k,p):
    if k=='server':
        f.title('05   /   직접 실행','Local 옆 주소를 브라우저로 복사','개발 서버 출력 예시')
        f.rect(90,268,1740,534,shade,r=10)
        f.txt(149,358,'> npm run dev',49,Y,'code')
        f.txt(149,468,'> vite',44,L,'code')
        f.txt(189,634,'Local',52,M,'code')
        f.txt(475,634,'http://localhost:5173/',56,W,'code')
        f.line(478,686,1156,686,M,6)
        f.txt(115,850,'포트 번호는 터미널에 표시된 값을 사용하세요.',36,L,600)
    elif k in ('base','retry','restore'):
        default=k!='retry'
        title={'base':'수정 전   /   무릎을 먼저 보세요','retry':'수정 후   /   같은 자리에서 다시 3번','restore':'원래 값으로 되돌려 확인'}[k]
        f.title('06   /   타이밍 실험',title,'3   /   Burst')
        f.txt(119,345,'src/skills.js',42,L,'code')
        f.txt(111,485,'delay: .32' if default else 'delay: 0',66,M if default else O,'code')
        f.line(111,562,653,562,soft,3)
        f.txt(111,651,'효과를 0.32초 뒤에' if default else '효과를 즉시',44,W)
        f.txt(111,732,'재사용 대기 시간은 3.8초',34,L)
        f.txt(1276,854,'관찰용 느린 재생' if k!='restore' else '기본 속도',35,Y,700,'c')
    elif k in ('locate','cool','34'):
        f.title('06   /   타이밍 실험',{'locate':'Burst가 적힌 줄을 찾는다','cool':'다음 공격을 기다리는 시간은 그대로','34':'delay만 0으로 바꾸고 저장한다'}[k],'src/skills.js')
        f.rect(84,260,1750,549,shade,r=9)
        f.txt(132,325,'src   /   skills.js',37,L,'code')
        f.rect(1260,287,484,77,D,soft,2,5)
        f.txt(1294,324,'Ctrl + F',34,L,'code')
        f.txt(1541,324,'Burst',37,Y,'code')
        f.line(129,391,1780,391,soft,2)
        code=(G/'src/skills.js').read_text(encoding='utf8').splitlines()
        row=next(i for i,line in enumerate(code) if "name:'Burst'" in line)
        for j in range(4):
            idx=row+j-2; yy=465+j*90
            line=code[idx].strip()
            if idx==row:
                start,stop={'locate':("name:",",asset"),'cool':("cooldown:",",delay"),'34':("delay:",",scale")}[k]
                if k=='34' and p>=.58:line=line.replace('delay:.32','delay:0')
                size=33
                x=225+font(size,'code').getlength(line[:line.index(start)])
                end=225+font(size,'code').getlength(line[:line.index(stop)])
                f.rect(round(x-4),yy-30,round(end-x+9),65,deep,Y,2,3)
            f.txt(141,yy,idx+1,30,L,'code')
            f.txt(225,yy,line,33,W if idx==row else L,'code',limit=1570)
        if k=='locate':f.txt(92,853,'3번 기술    /    이름으로 검색하면 파일이 바뀌어도 찾기 쉽습니다.',37,M)
        if k=='cool':f.txt(92,853,'cooldown    3.8초    /    같은 기술을 다시 쓸 때까지 기다리는 시간',39,Y)
        if k=='34':
            f.txt(92,853,'delay    /    꿀이 솟기 전까지의 시간',39,Y)
            f.txt(1820,852,'delay: .32     →     delay: 0     ·     Ctrl + S',39,M,'code','r')
    elif k=='count':
        f.title('06   /   타이밍 실험','처음 꿀이 보인 두 프레임을 세어 보니','실제 캡처   /   60 fps')
        for j,(name,i,crop,word) in enumerate([('instant',18,(510,232,1410,797),'즉시 발동   ·   18번'),('original',37,(669,286,1270,663),'지연 적용   ·   37번')]):
            x=82+898*j
            f.img(crop_game(name,i),x,258,850,432,crop)
            f.txt(x+425,741,word,37,[O,M][j],700,'c')
        f.line(420,835,1500,835,soft,4)
        for i in range(20):
            x=420+round(1080*i/19)
            f.line(x,818,x,852,(O if i==0 else M if i==19 else W) if i<=ease(p,.07,.59)*19 else soft,6)
        f.txt(390,834,'18',37,O,'code','r')
        f.txt(1526,834,'37',37,M,'code')
        if p>=.55:
            f.rect(727,787,456,100,D)
            f.txt(955,832,'37 − 18 = 19프레임',40,Y,800,'c')
    elif k=='logic':
        f.title('06   /   타이밍 실험','효과가 시작되는 조건','src/skills.js   /   Burst')
        f.txt(111,337,'기술 사용 후 흐른 시간',47,W)
        f.txt(664,337,'−',60,L)
        f.txt(785,337,'지연 시간',47,Y)
        f.txt(1113,337,'=',53,L)
        f.txt(1289,337,'이펙트의 시간',47,M)
        f.txt(111,437,'age',37,L,'code')
        f.txt(785,437,'delay',37,L,'code')
        f.txt(1289,437,'t',37,L,'code')
        f.line(97,504,1817,504,soft,2)
        f.txt(120,585,'0.20초  −  0.32초  =  −0.12초',46,W)
        f.txt(1275,585,'아직 기다림',46,O)
        if p>.44:
            f.txt(120,713,'0.32초  −  0.32초  =      0초',46,W)
            f.txt(1275,713,'첫 표시 가능',46,M)
        f.txt(115,842,'실제 표시 시점은 이 값이 0 이상이 되는 첫 화면 갱신에 맞춰집니다.',35,L,600)
    elif k=='apply':
        f.title('응용   /   다른 공격에 적용한다면','검 끝이 목표에 닿는 순간을 찾는다','타이밍 원리 시연')
        for j,(angle,title) in enumerate([(-.87,'준비'),(0,'접촉'),(.69,'후속 동작')]):
            x=86+595*j; y=515
            f.rect(x,291,552,427,shade)
            f.rect(x+420,355,34,297,soft)
            f.line(x+420,355,x+420,652,W,4)
            ax=x+138; by=y
            def pt(s,h):return (ax+s*math.cos(angle)-h*math.sin(angle),by+s*math.sin(angle)+h*math.cos(angle))
            path=[(ax+282*math.cos(-.87+.015*t),by+282*math.sin(-.87+.015*t)) for t in range(105)]
            f.d.line(path,fill=soft,width=4,joint='curve')
            f.line(*pt(-67,0),*pt(12,0),ochre,22)
            f.d.polygon([pt(0,16),pt(235,16),pt(282,0),pt(235,-16),pt(0,-16)],fill=W)
            f.d.polygon([pt(0,0),pt(282,0),pt(235,16),pt(0,16)],fill=L)
            f.line(*pt(0,-42),*pt(0,42),Y,13)
            if j==1 and p>.30:
                for i in range(9):
                    a=2*math.pi*i/9+.2
                    u,v=math.cos(a),math.sin(a)
                    dist=76+22*math.sin(p*15+i)
                    f.line(x+420+24*u,by+24*v,x+420+dist*u,by+dist*v,Y,7)
                f.dot(x+420,by,17,Y)
            f.txt(x+276,804,title,46,M if j==1 else W,750,'c')
    else:raise ValueError(k)

def frame(k,p):
    f=Frame()
    if k in 'goal target tools method route doc whyfront align ask lock'.split(): opening(f,k,p)
    elif k in 'table numbers build mesh result'.split(): helmet(f,k,p)
    elif k in 'normal skin transfer slide ik'.split(): pose(f,k,p)
    elif k in ('readvat','bridge'): effect(f,k,p)
    else: lab(f,k,p)
    return f.im

def effect(f,k,p):
    if k=='readvat':
        f.title('04   /   이펙트','같은 점을 다음 순간에 어디로 옮길까?','VAT   /   읽는 순서를 단순화한 표')
        f.txt(86,292,'시간',33,L)
        for j in range(3):
            f.txt(342+254*j,292,'점 '+str(j+1),35,M if j==1 else L,700,'c')
        step=min(4,int(5*ease(p,.16,.91)))
        xy=[(0,0),(19,28),(40,35),(57,25),(76,0)]
        for i,(a,b) in enumerate(xy):
            y=389+84*i
            f.txt(112,y,i+1,33,Y if i==step else L,'code')
            for j in range(3):
                x=221+254*j
                active=j==1 and i==step
                f.rect(x,y-39,244,78,deep if active else shade,M if active else None,4)
                f.txt(x+122,y,f'{a-10+10*j}, {b+(0 if j==1 else 5)}, 0',33,W if (j==1) else L,'code','c')
        f.txt(586,841,'한 칸에 점 하나의 위치   (X, Y, Z)',36,M,680,'c')
        f.arrow(1031,540,1114,540,M)
        for i,(a,b) in enumerate(xy):
            x,y=1165+a*8,707-b*9
            if i:f.line(*prev,x,y,Y if i<=step else soft,6)
            if i==step:
                f.dot(x,y,25,D,M,6)
                f.txt(x,y-71,f'{i+1}',34,M,'code','c')
            f.dot(x,y,11,Y)
            prev=x,y
        f.txt(1470,838,'점 2의 경로',37,Y,700,'c')
    elif k=='bridge':
        f.title('04   /   이펙트','꿀이 터질 기준 자세를 찾는다','3   /   Burst')
        for j,(n,label) in enumerate([(17,'입력 직전'),(36,'몸을 낮추는 순간'),(46,'분출')]):
            x=82+596*j
            f.img(crop_game('original',n),x,280,557,466,[(568,199,1337,841),(695,271,1252,737),(337,60,1578,1098)][j])
            f.txt(x+278,819,label,42,M if j==1 else W,750,'c')
            if j==1:f.rect(x-5,275,567,476,None,M,7)
    else:raise ValueError(k)
