"""Art direction for the lesson. Plates use uncropped faces unless the shot calls for a detail."""
from record import *
from functools import lru_cache
import math
import numpy as np
from PIL import Image,ImageDraw,ImageChops
sys.path.insert(1,str(hh))
from lesson_art import Frame,ease,mix,shade,soft,red,deep,ink,ochre,ImageOps
from design import Y,M,W,D,L,O
lofi=root/'projects/ai-3d-lofi-gaming-room'
input_pic=lofi/'assets/hero-reference-v1.png'
studio=lofi/'production/local/full-video-v4/assets/tripo-model.png'
cream='#f9f3e9'
turq='#cce4dd'
snow='#e2e8f1'
blue='#c0d4e3'
carbon='#162724'
rust='#ab392f'
aqua='#006963'
violet='#422e61'
russet='#fa714f'
white='#fffdf7'
gold='#ffce64'
base=work/'actors'
def seq(name,index):return name+str(round(index))
def r(a,b,p):return mix(a,b,ease(p))
def ping(p):return (1-math.cos(p*math.tau))*.5
def wave(p,a,b,c,d):return ease(p,a,b)-ease(p,c,d)
def cycle(p,n=1):return wave(p*n%1,.077,.334,.45,.805)
@lru_cache(90)
def original(name):
    path=base/(name+'.png')
    return Image.open(path).convert('RGBA')
def px(v):return round(v)
@lru_cache(100)
def sprite(name,w,h,crop):
    src=original(name)
    if crop:src=src.crop(crop)
    return ImageOps.contain(src,(w,h),Image.Resampling.LANCZOS)
class Board(Frame):
    def title(self,title,tag='',number=None):
        if number:
            self.txt(74,76,number,41,Y,850)
            self.line(146,47,146,110,soft,3)
        self.txt(182 if number else 75,70,title,56,W,800,limit=1280)
        self.txt(1848,80,tag,32,L,600,'r',470)
        self.line(74,138,1846,138,soft,2)
    def asset(self,name,cx,cy,w,h=None,crop=None,opacity=1):
        if not h:h=w
        q=sprite(name,int(w),int(h),crop)
        left,top=round(cx-q.width*.5),round(cy-q.height*.5)
        self.im.paste(q,(left,top),q if opacity==1 else q.getchannel('A').point(lambda a:a*opacity))
        return left,top,q.width,q.height
    def surround(self,cx=960,w=1768,color=cream,y=168,h=694,grid=False):
        self.rect(cx-w/2,y,w,h,color)
        if grid:
            for i in range(-7,8):
                x=cx+80*i
                if cx-w/2<x<cx+w/2:self.line(x,y,x,y+h-1,'#d5dfd9',2)
            for j in range(y+70,y+h,80):self.line(cx-w/2,j,cx+w/2-1,j,'#d5dfd9',2)
    def pair(self,left,right,colors=(cream,turq)):
        for i,(name,bg,c) in enumerate(zip([left,right],colors,[O,M])):
            x=506+908*i
            self.txt(x,199,name,41,c,800,'c',840)
            self.surround(x,862,bg,252,612)
    def textpanel(self,x,y,small,big,width=768,c=M):
        self.txt(x,y,small,37,c,740,limit=width)
        for i,s in enumerate(big.split('\n')):
            self.txt(x,y+85+79*i,s,56,W,770,limit=width)
    def node(self,x,y,num,title,lit,w=416):
        self.txt(x,y,num,32,Y if lit else L,680)
        self.txt(x+68,y-3,title,39,W if lit else L,750,limit=w-72)
        self.line(x,y+49,x+w,y+49,M if lit else soft,4)
    def point(self,x,y,n,c=aqua):
        self.dot(x,y,24,c)
        self.txt(x,y-2,str(n),29,white,770,'c')
    def emphasis(self,x,y,x2,y2):
        self.rect(x-3,y-3,x2-x+7,y2-y+7,None,white,12,14)
        self.rect(x,y,x2-x+1,y2-y+1,None,red,6,12)
def side(f,a,b,p,caption=True):
    for i,k in enumerate([a,b]):
        f.asset(k,506+i*908,558,612)
def cue(f,x,y,msg,color=deep,width=600):
    f.txt(x,y,msg,35,color,760,'c',width)
def blinkstep(p):
    return round(40*wave(p,.085,.24,.298,.49))+round(40*wave(p,.56,.725,.78,.965))
def opening(f,k,p):
    if k=='hook':
        f.title('눈을 감는 순간, 선이 왜 두 개가 될까?','3D 캐릭터 만들기')
        f.pair('왼쪽 눈을 보세요','같은 속도로 깜박이는 눈')
        a=blinkstep(p)
        for i,key in enumerate(['seam','blink']):
            cx=506+908*i
            f.asset(seq(key,a),cx,558,862,612,(112,266,1168,1016))
            if .19<p<.95 and i==0:
                f.emphasis(cx-238,438,cx-25,606)
    elif k=='hookslow':
        f.title('움직이던 눈을 반쯤 감은 채로 멈춰 보면','느리게 보기')
        f.pair('윗부분이 멈춘다','피부가 함께 내려온다')
        a=round(20*ease(p,.043,.442))
        for i,key in enumerate(['seam','blink']):
            cx=506+908*i
            f.asset(seq(key,a),cx,558,862,612,(218,373,770,765))
            if p>.434:
                # The opening is shown in the exact same camera crop.
                x=cx-54
                f.arrow(x-24,396,cx-9, i*58+482,rust if i==0 else aqua,8,22)
                cue(f,cx,804,['위에 남은 선','이어진 피부'][i],[rust,aqua][i])
    elif k=='promise':
        f.title('그림 한 장에서 움직이는 표정까지','오늘의 실습')
        for j,(word,name) in enumerate([('입력 그림','image'),('모델 돌려 보기',seq('girl',60*ping(p))),('표정 고치기',seq('blink',blinkstep(p)))]):
            x=334+626*j
            f.surround(x,520,[cream,snow,turq][j],181,550)
            if j==0:f.img(input_pic,90,191,488,530)
            else:f.asset(name,x,456,520 if j==2 else 547)
            f.txt(x,800,word,43,[Y,M,Y][j] if p>.28*j else L,800,'c')
            if j<2:f.arrow(x+278,454,x+343,454,Y,6,18)
    elif k=='input':
        f.title('로파이 방의 주인공을 만들 때 쓴 그림','얌얌코딩   /   Tripo')
        f.pair('전신 일러스트','실제로 생성한 3D 모델',(cream,turq))
        f.img(input_pic,75,252,862,612,bg='#fbf7ee')
        f.asset(seq('girl',60*wave(p,.23,.76,.77,1)),1414,558,607)
    elif k=='paint':
        f.title('얼굴에 빛이 필요한 이유','입력 그림 준비')
        f.pair('색만 보기','왼쪽 위 조명 추가',(cream,cream))
        for i,n in enumerate(['heroFlat','hero']):
            x=506+908*i
            f.asset(n,x,558,862,612,(472,20,861,296))
            if p>.40:f.focus(x-125,539,37,red if not i else deep)
    elif k=='prompt':
        f.title('이미지 생성 AI에 이렇게 부탁해 보세요','요청문 예시')
        f.surround(467,786,cream)
        f.asset('heroClose',467,516,786,692,(0,42,1280,1170))
        f.arrow(168,249,319,386,deep,9,26)
        f.textpanel(949,282,'유지할 것','얼굴 비율을 그대로 두고,',853)
        f.textpanel(949,548,'바꿀 것','왼쪽 위에서 부드러운 빛을\n비춰 줘.',880,Y)
    elif k=='base':
        f.title('전신 그림을 넣고, 완성된 모델을 회전해 보기','Tripo Studio   /   실제 작업 화면')
        f.img(studio,74,170,1120,692)
        f.surround(1545,604,turq)
        f.asset(seq('girl',60*ease(p,.375,.937)),1545,510,666)
        if p<.56:f.emphasis(127,264,282,424)
        else:f.arrow(1197,511,1276,511,Y,5,23)
    elif k in ['kit','start']:
        f.title('표정이 필요하다면, 아바타 제작 키트 활용하기','선택 경로   /   Charakuru')
        f.surround(422,694,snow)
        f.asset(seq('girl',46*ping(p)),422,516,676)
        f.txt(841,247,'github.com/nanocle/Charakuru',55,Y,780,limit=997)
        if k=='kit':
            f.txt(847,398,'전신 이미지 한 장',54,W,780)
            f.arrow(857,469,857,615,M,6,18)
            f.txt(905,534,'머리와 몸을 조립하고 표정 설정',42,M,710,limit=916)
            f.txt(847,708,'움직이는 아바타 파일',51,W,780)
            f.txt(1761,709,'VRM 1.0',42,Y,740,'r')
        else:
            f.textpanel(850,389,'Codex에 보낼 메시지','이 주소의 키트를 설치하고\n앱을 실행해 줘.',937)
            f.txt(850,752,'Tripo 로그인    →    New    →    전신 그림',39,Y,740,limit=954)
    elif k in ['views','cost']:
        f.title('다시 생성하기 전에 확인할 곳','네 방향 비교   /   기존 모델로 시연')
        if k=='views':
            for j in range(4):
                x=287+449*j
                f.surround(x,424,[cream,turq,cream,turq][j],164,594)
                f.asset('sheet'+str(j),x,461,424,594,(275,0,1005,1070))
                f.txt(x,814,['정면','오른쪽을 볼 때','뒷면','왼쪽을 볼 때'][j],36,W,770,'c')
            if p>.36:f.dash(86,229,1838,229,red,5)
        else:
            f.surround(501,850,turq)
            f.asset('sheet1',501,516,810,692,(302,0,770,398))
            f.focus(391,359,68,deep)
            f.textpanel(994,269,'그림 단계에서 확인','머리끈 위치 · 머리 길이')
            f.textpanel(994,540,'Tripo 생성 전','수정할 그림만 다시 요청',869,Y)
            f.txt(994,787,'모델을 다시 만들면 크레딧을 더 씁니다.',32,L,620,limit=858)
    elif k=='kitfile':
        f.title('그림을 확인한 다음에는','Charakuru   /   작업 순서')
        f.surround(490,830,turq)
        if p<.36:f.asset('hero',490,515,690)
        else:f.asset('heroClose',490,515,691)
        f.txt(109,219,'단계별 예시',31,deep,680)
        for j,(name,desc) in enumerate([('비율','머리와 몸의 크기 맞추기'),('리깅','몸이 따라 움직일 뼈 연결하기'),('표정','눈과 입 움직임 확인하기'),('테스트','동작을 확인하고 VRM 저장')]):
            c=M if p>j*.207 else L
            y=255+j*166
            f.txt(981,y,name,39,c,790)
            f.txt(1173,y,desc,38,W,700,limit=663)
            if j<3:f.line(985,y+82,1841,y+82,soft,2)
    elif k=='switch':
        f.title('어디가 어색한지, 한 곳씩 고쳐 볼게요','얌얌코딩 실습 모델')
        f.surround(549,948,turq)
        f.asset(seq('turn',47*ping(p)),549,515,693)
        f.textpanel(1110,265,'먼저 볼 곳','볼에서 턱까지의 윤곽',711)
        f.textpanel(1110,548,'움직이며 볼 곳','눈꺼풀과 앞머리',732,Y)
    else:raise KeyError(k)

def iris_outline(which,idx):
    rgba=np.array(original(which))
    white=(rgba[:,:,:3].min(2)>253)&(rgba[:,:,3]>230)
    half=white[:,idx*640:(idx+1)*640]
    y,x=np.nonzero(half)
    return int(x.min()+640*idx),int(x.max()+640*idx),int(y.min()),int(y.max())
@lru_cache(None)
def measurements():
    data={k:[iris_outline(k,j) for j in (0,1)] for k in ['id','id0','idMove']}
    for i,expected in enumerate([-8,8]):
        assert abs((data['id'][i][0]-data['id0'][i][0])*.4-expected)<.01
        assert abs((data['idMove'][i][0]-data['id0'][i][0])*.4-expected*.5)<.01
    return data
def guides(f,box,params,highlight=False):
    # Anchor to the actual rasterized iris boundaries for this frame.
    x,y,w,h=box
    a,b=params
    for left,right,top,bottom in [a,b]:
        mid=x+(left+right)*.5*w/1280
        f.dash(mid,y+top*h/1280-54,mid,y+bottom*h/1280+49,red if highlight else deep,4)
def face(f,k,p):
    if k in ['clay','clayturn']:
        f.title('색을 지우면 얼굴의 굴곡이 보인다','얼굴 밑모델 고르기','01')
        f.pair('입 주변이 튀어나온 얼굴','볼과 턱이 이어지는 얼굴',(blue,blue))
        a=round(22*ease(p,.066,.735) if k=='clay' else 22+13*ease(p,.117,.611))
        for j,key in enumerate(['bump','plain']):
            x=506+j*908
            f.asset(seq(key,a),x,558,862,612,(70,116,1210,924))
            if k=='clayturn' and p>.62:
                f.focus(x+[285,228][j],740,79,[red,deep][j])
    elif k in ['overlay','align','mid','parts']:
        f.title({'overlay':'정수리와 턱 끝을 먼저 맞추기','align':'두 눈에 맞춰 확대하면 놓치는 차이','mid':'크기는 그대로, 두 눈의 중점만 맞추기','parts':'눈 사이를 좁히려면 어디까지 움직여야 할까?'}[k],
                '연습용 기준 그림과 비교','02')
        if k=='overlay':
            f.surround(566,982,turq)
            b=f.asset('wide24',566,516,690)
            f.asset('ink',566,516,690,opacity=.5*ease(p,.17,.48))
            for i,(dy,msg) in enumerate([(46,'정수리'),(964,'턱 끝')]):
                if p>.42+.165*i:
                    y=b[1]+dy*b[3]/1280
                    f.dash(106,y,1025,y,red,4)
                    f.txt(1141,y,msg,43,Y,780)
            f.textpanel(1141,398,'기준 그림의 불투명도','50%')
        elif k=='align':
            f.pair('눈 간격부터 맞추면','머리 길이를 먼저 맞추면')
            for j in [0,1]:
                x=506+j*908
                f.asset('wide24',x,558,530)
                z=round(530+72*ease(p,.112,.433)) if not j else 530
                b=f.asset('ink',x,558+(z-530)*.04,z,opacity=.54)
                f.dash(x-331,692,x+331,692,red if j==0 else deep,4)
                if p>.498:
                    f.focus(x,701 if not j else 705,47,red if not j else deep)
                    f.rect(x-400,764,199,73,cream if not j else turq)
                    cue(f,x-302,802,['턱이 어긋남','턱이 일치'][j],[red,deep][j])
        else:
            f.surround()
            cr=(244,388,1036,771)
            if k=='mid':
                f.asset('wide24',960,519,1340,622,cr)
                f.asset('ink',960,519,1340,622,cr,opacity=.46*ease(p,.02,.39))
                f.dash(960,185,960,821,deep,4)
                for s in [-1,1]:
                    if p>.45:f.arrow(960+s*201,612,960+s*310,612,red,8,22)
                cue(f,960,814,'기준점',deep)
            else:
                a=round(24*(1-.65*ping(p)))
                f.asset(seq('wide',a),960,516,1380,654,cr)
                for s in [-1,1]:f.arrow(960+s*396,661,960+s*211,661,red,9,26)
    elif k in ['inspect','explode']:
        f.title('흰자 · 홍채 · 속눈썹을 나눠 보면','눈의 구조   /   분해도','03')
        f.surround(color='#c8deda')
        if k=='inspect' or p>.49:
            a=round(35*ease(p,.04,.462)) if k=='inspect' else round(35*(1-ease(p,.49,.75)))
            if k=='explode' and p>.75:
                b=round(24*(1-ease(p,.75,.963)))
                f.asset(seq('wide',b),960,506,1570,613,(165,380,1115,750))
                for s in [-1,1]:f.arrow(960+s*398,682,960+s*180,682,deep,8,20)
                cue(f,960,804,'간격을 바꿀 때는 세 부분을 함께',deep,1200)
                return
            f.asset(seq('spread',a),960,506,1658,624,(0,392,1280,874))
            if a>31:
                for j,msg in enumerate(['흰자','홍채','윗속눈썹']):
                    x=423+j*514
                    cue(f,x,263,msg,deep)
                    f.arrow(x,317,x,364,deep,5,16)
        else:
            num=round(12+12*math.sin(p*4*math.pi))
            f.asset(seq('look',num),960,441,1360,583,(349,452,930,697))
            cue(f,960,802,'시선을 옮길 때는 홍채만',deep,1200)
    elif k in ['blink','retopo','pull','half']:
        f.title({'blink':'눈꺼풀이 따로 내려오면 생기는 경계','retopo':'눈을 둘러싼 면을 다시 배치하기','pull':'눈꺼풀에서 멀어질수록 조금만 이동','half':'눈을 반쯤 감은 자세로 비교하기'}[k],
                '리토폴로지   /   Retopology','04')
        f.pair('피부가 그대로인 경우','피부가 따라오는 경우',(cream,cream))
        a=round(32*wave(p,.11,.64,.77,.982)) if k=='blink' else round(25*ease(p,.324,.84)) if k=='retopo' else round(33*wave(p,.04,.48,.60,.96)) if k=='pull' else round(20*ease(p,.027,.25))
        for i,key in enumerate(['apart','mesh']):
            x=506+908*i
            if k in ['retopo','pull'] or k=='half' and p<.47:
                f.asset(seq(key,a),x,558,862,612,(0,170,1280,1079))
            else:
                f.asset(seq(['seam','blink'][i],a),x,558,862,612,(239,359,749,721))
            if k=='pull' and i==1 and .3<p<.69:
                for j,length in enumerate([21,75,125]):
                    y=327+57*j
                    xx=x+86-j*81
                    f.arrow(xx,y,xx,y+length,red,8,15)
            if k=='half' and p>.52:
                if i==0:f.focus(x-8,592,107,red)
                cue(f,x,811,['두 줄로 보이는 경계','한 줄로 이어진 눈매'][i],[rust,deep][i])
    else:raise KeyError(k)

@lru_cache(maxsize=4)
def white_iris(name):
    im=original(name)
    n=np.asarray(im)
    return Image.fromarray(np.where((n[:,:,:3].min(2)>253)&(n[:,:,3]>240),255,0).astype('uint8'))
def mask_detail(f,x,y,w,h,crop):
    maskimg=white_iris('id')
    t=ImageOps.contain(maskimg.crop(crop),(w,h),Image.Resampling.NEAREST)
    pos=(x+(w-t.width)//2,y+(h-t.height)//2)
    f.im.paste(aqua,(pos[0],pos[1],pos[0]+t.width,pos[1]+t.height),t)

def measure(f,k,p):
    d=measurements()
    f.title({'measure':'무엇을 기준으로 옮길까?','mask':'빛이 반사된 점은 빼고, 홍채만 구분하기','number':'얼마나 움직여야 할까?','compare':'기준선이 겹쳐도 달라 보이는 이유'}[k],
            '홍채 경계 측정   /   512 × 512','05')
    if k in ['measure','mask']:
        f.pair('빛과 무늬까지 보이는 눈','홍채의 바깥 경계만 남긴 눈',(cream,cream))
        crop=(280,451,670,728)
        f.asset('wide24',506,558,862,612,crop)
        mask_detail(f,983,252,862,612,crop)
        if k=='mask' and p<.65:
            f.focus(458,480,54,red)
            cue(f,685,780,'반사광',rust)
        if k=='measure':
            if p>.34:f.arrow(1609,340,1513,431,deep,8,23)
        else:cue(f,1413,803,'부위 마스크',deep)
        return
    f.surround(color=cream)
    if k=='compare' and p>.41:
        a=round(ease(p,.41,.96)*24)
        f.asset(seq('persp',a),960,525,672)
        cue(f,412,500,'카메라를 가까이',deep,496)
        f.arrow(519,573,737,573,aqua,8,21)
        return
    idx=24-round(24*ease(p,.438,.913)) if k=='number' else 0
    crop=(302,477,978,690)
    x,y,w,h=f.asset(seq('wide',idx),960,501,1660,524,crop)
    for j in (0,1):
        edge=0 if j==0 else 1
        xt=round(x+w*(d['id0'][j][edge]-crop[0])/676)
        xb=round(x+w*(d['id'][j][edge]-crop[0])/676)
        xx=round(xt+(xb-xt)*idx/24)
        f.dash(xt,230,xt,722,deep,6)
        if idx:
            f.line(xx,299,xx,695,red,4)
            f.arrow(xx+[-201,201][j],680,xt,680,red,8,24)
        cue(f,xt,808,f'{8*idx/24:g} px' if idx%3==0 else f'{8*idx/24:.1f} px',rust if idx else deep)
    f.txt(957,812,'경계 차이',34,carbon,650,'c')
    f.txt(960,213,'왼쪽과 오른쪽을 각각 안쪽으로' if idx else '기준선 일치',33,deep,770,'c',1000)

def camera(f,k,p):
    if k=='edit':
        f.title('어디서 어떻게 봤는지도 함께 알려 주세요','수정 요청의 조건','07')
        f.surround(499,848,turq)
        f.asset(seq('turn',23*ease(p,.065,.55)),499,516,692)
        for i,(label,value) in enumerate([('같은 거리','카메라 위치 고정'),('같은 조명','왼쪽 위 한 방향'),('같은 각도','정면과 35° 두 장씩')]):
            x=1036;y=270+221*i
            c=Y if p>.24*i else L
            f.txt(x,y,label,39,c,720)
            f.txt(x,y+81,value,52,W,790,limit=786)
            if i<2:f.line(x,y+146,1819,y+146,soft,2)
    elif k=='ortho':
        f.title('그림에 맞출 때와 실제로 쓸 때','위에서 본 카메라','06')
        f.pair('정투영   ·   평행하게 투영','원근 투영   ·   한 점으로 모임')
        for j in [0,1]:
            x=506+j*908
            f.asset('persp24' if j else 'oph24',x+171,495,468,478,(149,103,1178,1132))
            origin=x-344
            f.dot(x-160,369,75,carbon)
            f.d.polygon([(x-180,439),(x-140,439),(x-160,468)],fill=carbon)
            for d in [-1,0,1]:
                start=x-160+d*96
                end=x-160+(0 if j else d*96)
                f.dot(start,355,10,deep)
                q=ease(p,.09+.22*j,.392+.22*j)
                f.line(start,355,mix(start,end,q),mix(355,683,q),deep,5)
            f.line(origin+59,543,origin+308,543,red,5)
            f.rect(x-194,683,69,34,carbon)
            f.txt(x,789,'비율 맞추기' if not j else '게임에서 보일 모습 확인하기',38,deep,720,'c')
    elif k=='lens':
        f.title({'lens':'카메라를 가까이 대면 코와 귀가 달라 보인다','ortho':'그림에 맞출 때와 실제로 쓸 때','edit':'같은 캐릭터, 같은 표정, 다른 카메라'}[k],
                '카메라 비교','06')
        f.pair('정투영   ·   거리와 무관','원근 투영   ·   가까울수록 크게')
        a=round(24*(1-ease(p,.68,.99))) if k=='lens' else round(24*ping(p))
        for j,key in enumerate(['oph','persp']):
            x=506+j*908
            f.asset(seq(key,a),x,558,862,612,(0,221,1280,1129))
            if k=='lens' and p<.665:
                f.focus(x+[98,143][j],583,62,[deep,red][j])
                f.focus(x+[-207,-188][j],559,52,[deep,red][j])
            if k!='lens':
                f.rect(x-412,763,300,77,cream if j==0 else turq)
                cue(f,x-267,803,['비율 맞추기','플레이 화면 확인'][j],deep,281)
    elif k=='request':
        f.title('AI에게 한 곳만 바꿔 달라고 요청하기','눈썹 위치   /   조명 고정','07')
        for j,(txt,c) in enumerate([('바꾸기 전',O),('눈썹만 낮춘 뒤',M)]):
            x=745+735*j
            f.txt(x,198,txt,38,c,770,'c')
            for i,angle in enumerate([0,35]):
                y=392+325*i
                if j==0:f.txt(207,y-3,['정면','35°'][i],44,W,770,'c')
                f.surround(x,696,cream if not j else turq,y-150,300)
                f.asset(('high' if not j else 'low')+str(angle),x,y,696,300,(155+i*100,286,1095+i*100,691))
                f.dash(x-318,y-46,x+318,y-46,red if not j else deep,3)
                if j and p>.28+i*.23:
                    f.arrow(x-144+i*125,y-108,x-144+i*125,y-30,red,6,15)
    elif k=='save':
        f.title('수정할 때마다 새 버전 저장하기','변경 기록 예시','07')
        for j,(pic,title,desc) in enumerate([('high0','01   원래 모델','기준으로 보관'),('low0','02   눈썹만 낮춤','이 표정은 유지'),('fringe24','03   앞머리 실험','머리카락만 다시 선택')]):
            x=347+613*j
            f.txt(x,207,title,41,[L,M,Y][j],800,'c')
            f.surround(x,548,[cream,turq,snow][j],272,476)
            f.asset(pic,x,510,476)
            f.txt(x,812,desc,36,W,680,'c')
            if j and p>.22*j:f.arrow(x-325,512,x-286,512,Y,5,16)
    else:raise KeyError(k)

def hair(f,k,p):
    if k in ['hair','slice']:
        f.title('앞머리를 옆으로 돌려 보면' if k=='hair' else '가로로 자르면 두께가 보인다','한 가닥의 단면','08')
        f.pair('너비만 남은 머리카락','두께가 살아 있는 머리카락',(cream,turq))
        for j,key in enumerate(['flat','full']):
            x=506+908*j
            a=round(35*ease(p,.54,.96)) if k=='hair' else round(35*(1-ease(p,0,.29)))
            if k=='hair':
                f.asset(seq(key,a),x,558,606)
                if p>.38 and p<.57:
                    f.dash(x-175,502,x+175,502,red if j==0 else deep,5)
            else:
                f.asset(seq(key,a),x-232,549,522)
                if p>.262:
                    f.dash(x-386,506,x-135,506,rust,4)
                    f.arrow(x-129,506,x-43,506,deep,5,18)
                    rx=167
                    ry=[15,83][j]
                    f.d.ellipse((x+182-rx,506-ry,x+182+rx,506+ry),outline=violet,fill='#8d739b',width=6)
                    f.line(x+15,668,x+349,668,deep,4)
                    for xx in [x+15,x+349]:f.line(xx,651,xx,685,deep,4)
                    cue(f,x+182,736,'같은 너비',deep)
    elif k=='swing':
        f.title('고개가 멈춘 뒤에도 머리끝은 움직인다','앞머리와 옆머리   /   느리게 보기','08')
        f.surround(586,1022,turq)
        u=p*2%1
        j=round(12+12*math.sin((u-.19)*12)*math.exp(-max(0,u-.21)*3.22))
        key=seq('turn',round(12*ease(u,.014,.194))) if u<.19 else seq('fringe',j)
        f.asset(key,586,515,693)
        f.textpanel(1192,255,'머리','회전한 뒤 멈춤',602)
        f.textpanel(1192,531,'머리끝','늦게 따라와 잦아듦',625,Y)
        x0=1194
        f.line(x0,753,1795,753,soft,3)
        curve=lambda t:753-41*math.sin((t-.19)*12)*math.exp(-max(0,t-.21)*3.22)
        f.d.line([(x0+i*6,curve(i/100)) for i in range(19,101)],fill=Y,width=5)
        f.dot(x0+600*u,curve(u) if u>.19 else 753,11,Y)
    else:raise KeyError(k)

def lighting(f,k,p):
    f.title({'light':'색만 볼 때는 안 보이던 얼룩','normal':'표면이 향한 방향을 나타내는 법선','fix':'한 부분만 뒤집힌 방향을 고치면'}[k],
            '빛과 표면의 방향','09')
    if k=='light':
        f.pair('조명을 끄고 색만 보기','조명을 켠 모습',(cream,cream))
        for j,key in enumerate(['dark0',seq('dark',24*(1-wave(p,.20,.43,.57,.785)))]):
            x=506+908*j
            f.asset(key,x,558,862,612,(230,0,1050,582))
            if j and (p<.265 or p>.762):
                f.emphasis(x-46,413,x+126,603)
        return
    if k=='normal':
        f.surround(502,855,turq)
        f.asset('dark24',502,515,850,676,(338,0,972,504))
        f.emphasis(450,360,636,597)
    else:
        fixed=p>=.565
        f.surround(502,855,turq)
        f.asset('lit24' if fixed else 'dark24',502,515,850,676,(338,0,972,504))
        if not fixed:f.emphasis(450,360,636,597)
    f.txt(1395,240,'앞머리 표면을 옆에서 본 모식도',40,W,770,'c',830)
    path=[]
    for n in range(9):
        x=1053+85*n
        h=(n-4)/4
        y=568+h*h*61
        path.append((x,y))
    f.d.line(path,fill='#9f8bbc',width=19,joint='curve')
    for i,(x,y) in enumerate(path):
        if i%2:continue
        c=Y
        angle=math.atan((i-4)*.089)
        if i==4 and (k=='fix' or p>.46):
            angle+=2.53*(1-ease(p,.35,.55)) if k=='fix' else 2.53
            c=O if angle>.08 else M
        f.arrow(x,y,x+149*math.sin(angle),y-149*math.cos(angle),c,8,22)
        f.dot(x,y,11,W)
    special=k=='fix' and p>=.565
    f.txt(1393,803,'방향을 맞춘 뒤' if special else '화살표 한 개가 반대쪽을 향해요' if k=='fix' or p>.46 else '화살표가 표면의 법선',36,M if special else Y,710,'c',842)
def closing(f,k,p):
    if k=='final':
        f.title('다시 보면, 눈과 머리카락이 달라졌다','실습 결과')
        if p<.545:
            f.pair('주변 피부 고정','눈꺼풀과 함께 이동')
            a=round(26*wave(p,.015,.195,.349,.536))
            for i,n in enumerate(['seam','blink']):
                f.asset(seq(n,a),506+908*i,558,862,612,(250,339,741,688))
        else:
            f.surround()
            f.asset(seq('turn',round(50*wave(p,.56,.779,.806,1))),960,516,690)
            cue(f,405,496,'옆모습 확인',deep)
            f.arrow(446,556,654,556,deep,6,19)
    elif k=='recap':
        f.title('다 만든 얼굴을 확인하는 세 가지 방법','마지막 점검')
        for i,(name,label,tip) in enumerate([('portrait','정면','그림과 비율 맞추기'),('side','옆면','코와 앞머리의 두께'),('good','표정','반쯤 감았을 때 멈추기')]):
            x=349+611*i
            active=p>.206*i
            f.txt(x,211,label,45,Y if active else L,810,'c')
            f.surround(x,550,turq if active else snow,269,484)
            f.asset(name,x,510,481)
            f.txt(x,812,tip,37,W,710,'c',546)
    else:raise KeyError(k)

sections=[(14,opening),(26,face),(30,measure),(35,camera),(38,hair),(41,lighting),(43,closing)]
routes={k:next(section for stop,section in sections if n<=stop) for n,(k,ko,en) in enumerate(script(),1)}
def frame(f,key,p):routes[key](f,key,p)
def film(key,p):
    f=Board()
    frame(f,key,p)
    return f.im
