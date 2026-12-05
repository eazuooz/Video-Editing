"""Explicit topic-matched recap diagrams; CPU only, not game measurements.

Keep the approved three learning labels and narration. Do not select arbitrary
first/middle/last slide frames: each panel depicts its particular relationship.
"""
import argparse
import math
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from config import EPISODES, load, paths, save, sha

LABELS = {
'DS01':['접촉을 읽는 정지','충격을 전하는 흔들림','결과를 보여 주는 슬로모션'],
'DS02':['움직임과 멈춤','입력에 대한 응답','기기에 맞는 기준'],
'DS03':['기본 운동','게임의 목적','입력과 상태 전환'],
'DS04':['흔들림과 판정 분리','자세와 시간 연결','화면에서 읽히는 결과'],
'DS05':['보여 줄 정보','중심점과 추종','행동과 결과'],
'DS06':['시간의 역할 찾기','필요한 연출 보존','빈 기다림 줄이기'],
'DS07':['거리와 시간','화면과 몸집','이동과 다리 동작'],
'DS08':['어떤 행동인가','어느 단계인가','속력이 남아 있는가'],
'DS09':['높이 구분','경로 읽기','행동에 필요한 정보'],
'DS10':['같은 시간 기준','최종 실행 환경','수정이 닿는 범위'],
'DS11':['방향과 기울기','기울이는 시간','의도한 행동'],
'DS12':['행동을 알려 주기','직접 해 보기','결과를 확인하기'],
'DS13':['상황 변화','대응하는 선택','결과 저장과 재현'],
'DS14':['다음 행동의 기회','보정이 작동하는 층','함께 합의한 조건'],
'DS15':['캐릭터의 개성','서로 대응할 기회','수치와 실제 경기'],
'DS16':['상태의 조합','수정 뒤 다시 검사','처음 만나는 경험'],
'DS17':['짧은 대기','읽히는 공간 연결','게임의 맥락'],
'DS18':['표시 위치의 변화','회전의 기준점','읽히는 움직임'],
}
BG='#0a110d'; PANEL='#122019'; WHITE='#f5f4ec'; GOLD='#f2d786'
TEAL='#79d2ca'; RED='#f08a75'; MUTED='#789185'; LINE='#3d5849'; DIM='#263d31'
COLORS=[TEAL,RED,GOLD]

@lru_cache(maxsize=50)
def font(size): return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',size)

class Canvas:
    def __init__(self):
        self.im=Image.new('RGB',(544,330),PANEL);self.d=ImageDraw.Draw(self.im)
    def text(self,x,y,s,size=28,color=WHITE,anchor='mm'):
        bounds=self.d.textbbox((x,y),s,font=font(size),anchor=anchor)
        assert bounds[0]>=0 and bounds[1]>=0 and bounds[2]<=544 and bounds[3]<=330,(s,bounds)
        self.d.text((x,y),s,font=font(size),fill=color,anchor=anchor)
    def line(self,points,color=MUTED,width=4):self.d.line(points,fill=color,width=width,joint='curve')
    def rect(self,box,fill=None,outline=LINE,width=3):self.d.rectangle(box,fill=fill,outline=outline,width=width)
    def circle(self,x,y,r=9,color=TEAL,outline=None,width=3):
        self.d.ellipse((x-r,y-r,x+r,y+r),fill=color,outline=outline,width=width)
    def arrow(self,a,b,color=TEAL,width=5,head=12):
        self.line([a,b],color,width);t=math.atan2(b[1]-a[1],b[0]-a[0])
        self.d.polygon([b,(b[0]-head*math.cos(t-.5),b[1]-head*math.sin(t-.5)),(b[0]-head*math.cos(t+.5),b[1]-head*math.sin(t+.5))],fill=color)
    def dashed(self,a,b,color=MUTED,width=3,step=14):
        length=math.dist(a,b)
        for st in range(0,int(length),step*2):
            en=min(length,st+step)
            self.line([(a[0]+(b[0]-a[0])*st/length,a[1]+(b[1]-a[1])*st/length),(a[0]+(b[0]-a[0])*en/length,a[1]+(b[1]-a[1])*en/length)],color,width)
    def person(self,x,ground=220,scale=1,color=TEAL,pose='stand'):
        def p(dx,dy):return(x+dx*scale,ground+dy*scale)
        lean={'stand':0,'hit':18,'run':12,'crouch':10,'jump':-5}.get(pose,0)
        self.circle(*p(lean,-95 if pose!='crouch' else -70),12*scale,color)
        shoulder=p(lean,-72 if pose!='crouch' else -49);hip=p(0,-40 if pose!='crouch' else -28)
        self.line([shoulder,hip],color,max(3,int(9*scale)))
        if pose in ('run','jump'):legs=[p(-25,0),hip,p(27,-12)];arms=[p(-26,-47),shoulder,p(28,-86)]
        elif pose=='crouch':legs=[p(-22,0),p(-30,-17),hip,p(30,-17),p(20,0)];arms=[p(-22,-37),shoulder,p(30,-27)]
        elif pose=='hit':legs=[p(-24,0),hip,p(15,0)];arms=[p(-12,-56),shoulder,p(36,-35)]
        else:legs=[p(-17,0),hip,p(17,0)];arms=[p(-23,-40),shoulder,p(24,-42)]
        self.line(legs,color,max(3,int(7*scale)));self.line(arms,color,max(3,int(6*scale)))
    def check(self,x,y,color=TEAL):self.line([(x-12,y),(x-3,y+9),(x+16,y-15)],color,5)
    def clock(self,x,y,r=24,color=GOLD):
        self.circle(x,y,r,None,color,3);self.line([(x,y-r*.65),(x,y),(x+r*.5,y+r*.25)],color,3)
    def star(self,x,y,r=22,color=GOLD):
        pts=[]
        for i in range(10):
            a=-math.pi/2+i*math.pi/5;q=r if i%2==0 else r*.43;pts.append((x+q*math.cos(a),y+q*math.sin(a)))
        self.d.polygon(pts,fill=color)
    def trajectory(self,x0,y0,x1,y1,height=95,color=TEAL):
        pts=[]
        for i in range(41):
            t=i/40;pts.append((x0+(x1-x0)*t,y0+(y1-y0)*t-4*height*t*(1-t)))
        self.line(pts,color,4);return pts
    def target(self,x,y,r=21):
        self.circle(x,y,r,None,GOLD,4);self.circle(x,y,r*.5,None,RED,3);self.circle(x,y,4,GOLD)
    def door(self,x,y,w=54,h=88,opened=False):
        self.rect((x,y,x+w,y+h),DIM,GOLD,4)
        if opened:self.d.polygon([(x,y),(x+w*.3,y+12),(x+w*.3,y+h-12),(x,y+h)],fill=LINE)
        else:self.circle(x+w*.75,y+h*.55,4,GOLD)
    def mini(self,x,y,label,color=TEAL):
        self.rect((x-58,y-27,x+58,y+27),DIM,color,2);self.text(x,y,label,23,color)

def panel(ep,k):
    c=Canvas()
    if ep=='DS01':
        if k==0:
            c.arrow((45,130),(220,130));c.circle(265,130,23,RED);c.d.polygon([(278,130),(318,105),(318,155)],fill=TEAL)
            c.circle(277,130,45,None,GOLD,4);c.text(272,45,'접촉 순간',30,GOLD)
            c.line([(65,250),(480,250)],MUTED,6);c.line([(210,250),(335,250)],GOLD,12)
            c.line([(260,229),(260,272)],WHITE,4);c.line([(278,229),(278,272)],WHITE,4);c.text(272,300,'잠깐 멈춰 읽기',27)
        elif k==1:
            c.rect((227,69,307,239),None,GOLD,3)
            for x,col in [(240,DIM),(300,LINE),(270,TEAL)]:c.person(x,230,.95,col,'hit')
            c.arrow((205,120),(145,120),RED);c.arrow((335,120),(395,120),RED)
            c.text(272,34,'고정된 접촉점',28,GOLD);c.text(272,291,'표현만 좌우로 흔들기',27)
        else:
            c.text(272,30,'같은 시간 간격',27,GOLD);c.text(65,100,'기본',25);c.text(65,218,'느림',25)
            for y,xs,col in [(100,[155,285,415],MUTED),(218,[155,205,255],TEAL)]:
                c.line([(140,y),(470,y)],LINE,3)
                for x in xs:c.circle(x,y,13,col)
            c.arrow((155,137),(415,137),MUTED,3);c.arrow((155,255),(255,255),TEAL,3);c.text(272,302,'결과가 펼쳐지는 시간을 늘림',25)
    elif ep=='DS02':
        if k==0:
            c.text(272,30,'버튼을 놓은 뒤',29,GOLD)
            for y,end,col in [(112,285,TEAL),(226,440,RED)]:
                c.line([(80,y),(485,y)],LINE,4);c.circle(110,y,17,col);c.arrow((132,y),(end,y),col);c.rect((end-4,y-23,end+4,y+23),col,col)
            c.text(364,153,'짧게 멈춤',25,TEAL);c.text(364,277,'더 미끄러짐',25,RED)
        elif k==1:
            c.mini(90,140,'입력');c.mini(445,140,'반응',RED);c.arrow((155,140),(377,140),GOLD);c.clock(270,95)
            c.text(272,225,'누른 시점 → 반응 시점',27);c.text(272,278,'사이의 시간을 조절',26,GOLD)
        else:
            for x,r,col in [(150,25,TEAL),(395,55,RED)]:
                c.circle(x,155,92,None,MUTED,3);c.circle(x,155,r,DIM,col,3);c.arrow((x,155),(x+69,111),col)
            c.text(272,35,'반응하지 않는 중심 영역',27,GOLD);c.text(150,284,'작은 기준',26,TEAL);c.text(395,284,'큰 기준',26,RED)
    elif ep=='DS03':
        if k==0:
            c.line([(45,255),(510,255)],LINE,4);pts=c.trajectory(80,236,460,236,151)
            for n,col in [(5,TEAL),(20,GOLD),(35,RED)]:c.circle(*pts[n],10,col)
            c.arrow((116,166),(135,114),TEAL);c.arrow((420,143),(439,195),RED);c.arrow((272,112),(272,185),GOLD);c.text(272,32,'속도와 아래쪽 가속도',28,GOLD)
        elif k==1:
            c.line([(40,255),(505,255)],LINE,4);c.rect((218,179,277,255),LINE,GOLD);c.person(80,255,.7)
            c.trajectory(80,210,425,210,120);c.target(420,140,25);c.arrow((310,140),(389,140),RED);c.text(272,30,'장애물 · 공격할 높이',28,GOLD)
        else:
            c.text(272,30,'준비와 이륙을 구별',29,GOLD);c.mini(97,158,'입력');c.mini(270,158,'상태',GOLD);c.arrow((157,158),(208,158),GOLD)
            c.arrow((330,150),(407,100),TEAL);c.arrow((330,168),(407,238),RED)
            c.text(435,68,'위 공격',25,TEAL);c.person(443,159,.55,TEAL);c.text(433,282,'공중 공격',25,RED);c.person(440,243,.55,RED,'jump')
    elif ep=='DS04':
        if k==0:
            c.text(272,30,'모델 ≠ 판정 위치',30,GOLD);c.rect((217,79,317,244),None,GOLD,4)
            c.person(248,235,1,LINE,'hit');c.person(290,235,1,TEAL,'hit');c.arrow((160,153),(212,153),RED);c.text(272,291,'판정은 제자리',28,GOLD)
        elif k==1:
            for x,pose,col in [(90,'stand',TEAL),(268,'hit',RED),(448,'crouch',GOLD)]:c.person(x,220,.9,col,pose)
            c.arrow((130,157),(202,157),MUTED);c.arrow((316,157),(386,157),MUTED)
            c.text(90,270,'접촉',25,TEAL);c.text(272,270,'중간 자세',25,RED);c.text(450,270,'피격',25,GOLD);c.text(272,30,'짧은 시간 안에서 이어 주기',27,GOLD)
        else:
            c.text(272,30,'같은 이동 · 다른 화면 크기',27,GOLD)
            for x,s in [(145,1.05),(401,.48)]:
                c.rect((x-112,74,x+112,245),DIM,LINE,3);c.person(x,224,s,TEAL,'hit');c.arrow((x-30*s,240),(x+30*s,240),RED,4)
            c.text(145,286,'가까운 화면',25);c.text(400,286,'먼 화면',25)
    elif ep=='DS05':
        if k==0:
            c.text(272,28,'발판과 높이를 함께 보기',28,GOLD);c.rect((55,67,491,264),None,MUTED,3)
            c.line([(75,240),(470,240)],GOLD,5);c.person(230,197,.75,TEAL,'jump');c.arrow((291,225),(291,121),TEAL)
            c.dashed((78,104),(464,104),LINE);c.text(382,222,'지면',25,GOLD)
        elif k==1:
            c.rect((45,56,498,261),None,MUTED,3);c.person(135,235,.8);c.arrow((182,165),(438,165),GOLD)
            c.rect((400,200,437,239),LINE,RED);c.text(272,29,'움직일 앞쪽에 공간 남기기',27,GOLD);c.text(327,280,'앞길이 보임',26)
        else:
            c.text(272,30,'피한 뒤 탄이 지나는 자리',27,GOLD);c.dashed((60,160),(495,160),GOLD)
            c.circle(108,160,13,GOLD);c.arrow((125,160),(440,160),GOLD);c.person(305,286,.8,TEAL)
            c.arrow((305,112),(305,187),RED);c.circle(305,160,30,None,RED,3);c.text(150,280,'회피 결과',27)
    elif ep=='DS06':
        if k==0:
            c.clock(94,145,35);c.arrow((138,145),(234,145),MUTED);c.door(270,98,63,103);c.star(420,145,32)
            c.text(272,33,'기다리는 동안 무엇이 생길까?',25,GOLD);c.text(295,257,'로딩 · 정보 · 긴장',28)
        elif k==1:
            c.door(85,88,77,128);c.arrow((185,150),(323,150),GOLD);c.door(350,88,77,128,True);c.star(388,133,18)
            c.text(272,30,'필요한 기대와 정보',29,GOLD);c.text(272,283,'결과를 읽을 시간은 남기기',26)
        else:
            c.text(272,30,'다음 행동을 늦추는 공백',28,GOLD)
            for y,xs in [(112,[75,470]),(234,[75,255])]:
                c.line([(xs[0],y),(xs[1],y)],MUTED,5);c.circle(xs[0],y,15,TEAL);c.circle(xs[1],y,15,RED)
            c.rect((155,86,395,138),None,RED,2);c.line([(170,90),(381,134)],RED,3);c.arrow((270,155),(215,205),GOLD);c.text(393,259,'공백 줄이기',25,GOLD)
    elif ep=='DS07':
        if k==0:
            c.circle(70,135,18,TEAL);c.circle(460,135,18,TEAL);c.arrow((96,135),(431,135),TEAL)
            c.text(272,78,'이동 거리',30,TEAL);c.clock(225,246,30);c.text(335,246,'걸린 시간',29,GOLD)
        elif k==1:
            c.text(272,30,'같은 거리도 몸집에 따라',27,GOLD)
            for y,r in [(110,16),(232,37)]:
                c.circle(92,y,r,TEAL);c.arrow((145,y),(452,y),GOLD)
                for x in range(180,430,r*2):c.circle(x,y,r,None,LINE,2)
            c.text(272,298,'화면과 캐릭터를 함께 보기',25)
        else:
            c.text(272,30,'한 걸음과 실제 이동 맞추기',27,GOLD);c.line([(38,234),(510,234)],MUTED,4)
            for x,pose,col in [(95,'run',LINE),(260,'stand',MUTED),(425,'run',TEAL)]:c.person(x,230,.82,col,pose)
            c.arrow((95,274),(425,274),GOLD);c.text(272,305,'이동 거리 ↔ 보행 주기',26,GOLD)
            for x in [74,246,405]:c.rect((x-13,234,x+13,241),GOLD,GOLD)
    elif ep=='DS08':
        if k==0:
            for x,pose,label in [(89,'run','걷기'),(270,'stand','공격'),(451,'run','돌진')]:
                c.line([(x-67,227),(x+34,227)],MUTED,5);c.dashed((x+34,96),(x+34,264),GOLD,2);c.person(x,222,.67,TEAL,pose);c.text(x,280,label,27)
                if label=='돌진':c.arrow((x-55,105),(x+44,105),RED)
            c.text(272,30,'행동마다 경계 규칙 선택',28,GOLD)
        elif k==1:
            c.text(272,30,'같은 행동도 단계가 다름',28,GOLD)
            for x,col,pose,label in [(90,TEAL,'crouch','준비'),(270,RED,'run','진행'),(450,GOLD,'stand','종료')]:c.person(x,210,.8,col,pose);c.text(x,265,label,27,col)
            c.arrow((130,118),(205,118));c.arrow((310,118),(385,118),RED);c.line([(60,298),(478,298)],LINE,7);c.line([(205,298),(332,298)],RED,10)
        else:
            c.text(272,30,'위치는 같고 속력만 다를 때',26,GOLD)
            for x,col in [(135,TEAL),(405,RED)]:
                c.line([(x-95,235),(x+27,235)],MUTED,5);c.dashed((x+27,86),(x+27,270),GOLD,2);c.person(x,232,.78,col,'run')
            c.text(135,84,'속력 0',27,TEAL);c.arrow((385,90),(489,90),RED);c.text(405,286,'속력 남음',26,RED)
    elif ep=='DS09':
        if k==0:
            c.text(272,30,'같은 위치 · 서로 다른 층',27,GOLD)
            for y,col,label in [(126,TEAL,'위층'),(232,RED,'아래층')]:c.line([(83,y),(460,y)],col,5);c.circle(275,y,12,col);c.text(88,y-29,label,25,col)
            c.dashed((275,137),(275,218),GOLD,3);c.text(380,291,'현재 층 표시',26,GOLD)
        elif k==1:
            route=[(65,254),(150,254),(150,160),(285,160),(285,83),(460,83)]
            c.line(route,LINE,27);c.line([(150,160),(150,83),(80,83)],LINE,27);c.line([(285,160),(435,160),(435,246)],LINE,27)
            c.line(route,TEAL,7);c.circle(65,254,14,GOLD);c.star(460,83,21);c.text(340,272,'어디로 갈까?',29)
        else:
            c.rect((35,55,510,283),None,MUTED,3);c.line([(48,242),(492,242)],LINE,7);c.person(132,238,.85);c.rect((299,169,344,242),LINE,RED)
            c.arrow((202,130),(297,130),GOLD);c.target(325,122,19);c.text(272,29,'당장 넘을 곳을 강조',28,GOLD)
    elif ep=='DS10':
        if k==0:
            c.clock(272,73,27);c.text(272,29,'같은 실제 시간',28,GOLD)
            for y,step,col in [(157,58,TEAL),(254,29,RED)]:
                c.line([(65,y),(480,y)],col,4)
                for x in range(65,481,step):c.line([(x,y-13),(x,y+13)],col,3)
            c.text(272,305,'처리 횟수와 시간 구분',26)
        elif k==1:
            c.rect((52,81,211,195),DIM,TEAL,4);c.line([(132,195),(132,222)],TEAL,5);c.line([(94,223),(170,223)],TEAL,5)
            c.rect((337,105,477,193),DIM,RED,4);c.circle(366,149,13,None,RED);c.circle(447,149,5,RED)
            c.arrow((230,145),(318,145),GOLD);c.clock(272,230,23);c.text(132,272,'개발 환경',26,TEAL);c.text(407,272,'최종 기기',26,RED);c.text(272,28,'같은 조건으로 다시 실행',27,GOLD)
        else:
            for x,y,label in [(100,61,'설정'),(445,61,'저장'),(100,255,'진행'),(445,255,'밸런스')]:c.line([(272,150),(x,y)],MUTED,3);c.mini(x,y,label,TEAL);c.check(x+58,y-27,GOLD)
            c.mini(272,150,'수정',RED)
    elif ep=='DS11':
        if k==0:
            c.circle(150,167,86,None,MUTED,3);c.circle(392,167,86,None,MUTED,3)
            c.arrow((150,167),(106,104),TEAL);c.arrow((150,167),(216,153),GOLD);c.arrow((392,167),(450,109),RED);c.arrow((392,167),(416,143),TEAL,7)
            c.text(150,293,'방향',28,TEAL);c.text(392,293,'기울기',28,RED)
        elif k==1:
            c.arrow((70,261),(485,261),MUTED,3);c.arrow((70,261),(70,59),MUTED,3)
            c.line([(71,260),(145,106),(476,106)],RED,5);c.line([(71,260),(375,106),(476,106)],TEAL,5);c.dashed((75,106),(480,106),GOLD,2)
            c.text(272,30,'끝 위치는 같아도',28,GOLD);c.text(190,72,'빠르게',25,RED);c.text(355,199,'천천히',25,TEAL);c.text(430,299,'시간',24)
        else:
            c.target(285,133,22);c.arrow((70,133),(247,133),RED);c.person(285,253,.85,LINE);c.person(421,253,.85,TEAL)
            c.arrow((308,213),(389,213),TEAL);c.text(272,30,'공격을 보고 피하기',28,GOLD);c.text(272,299,'원하는 행동과 오입력 확인',25)
    elif ep=='DS12':
        c.line([(38,261),(510,261)],MUTED,5);c.rect((451,192,500,261),DIM,GOLD,3)
        if k==0:
            c.person(120,257,.85);c.target(315,121,27);c.mini(151,72,'점프',GOLD);c.arrow((205,72),(292,102),GOLD);c.text(272,309,'안내를 가까이',26)
        elif k==1:
            c.trajectory(90,234,380,234,105,MUTED);c.person(285,178,.8,TEAL,'jump');c.target(333,115,27);c.arrow((306,116),(328,116),GOLD)
            c.text(272,31,'바로 시도하기',29,GOLD);c.text(272,309,'점프 → 공중 공격',26)
        else:
            c.person(355,257,.85,TEAL,'run');c.door(451,174,48,87,True)
            for x,y in [(307,97),(347,126),(291,143)]:c.line([(x-7,y-7),(x+7,y+7)],GOLD,5)
            c.check(326,115);c.arrow((370,160),(450,160),GOLD);c.text(272,32,'맞혔고 길이 열림',29,GOLD);c.text(272,309,'결과가 다음 놀이로',26)
    elif ep=='DS13':
        if k==0:
            c.circle(91,166,23,TEAL)
            for y,shape,col in [(77,'star',GOLD),(166,'circle',RED),(255,'box',TEAL)]:
                c.arrow((125,166),(382,y),col)
                if shape=='star':c.star(430,y,27,col)
                elif shape=='circle':c.circle(430,y,25,col)
                else:c.rect((405,y-24,455,y+24),DIM,col,4)
            c.text(197,30,'다른 상황이 생김',28,GOLD)
        elif k==1:
            c.rect((55,89,150,243),DIM,GOLD,4);c.star(102,143,23,GOLD)
            for y,col,label in [(88,TEAL,'접근'),(235,RED,'회피')]:c.arrow((167,165),(311,y),col);c.mini(400,y,label,col)
            c.text(272,31,'결과를 보고 선택',29,GOLD)
        else:
            c.rect((42,94,163,230),DIM,GOLD,4);c.rect((66,111,141,154),None,GOLD,3);c.text(103,197,'저장',26,GOLD)
            for y in [121,222]:
                c.arrow((179,161),(250,y),TEAL)
                for x,col in [(287,TEAL),(367,RED),(447,GOLD)]:c.circle(x,y,17,col)
            c.text(331,54,'같은 상태로 재현',27);c.text(324,290,'결과 확정도 저장',25,GOLD)
    elif ep=='DS14':
        if k==0:
            c.line([(55,133),(480,133)],LINE,5);c.circle(414,133,17,RED);c.circle(128,133,17,TEAL);c.arrow((152,133),(310,133),TEAL)
            c.star(239,220,26,GOLD);c.arrow((128,167),(217,208),GOLD);c.text(272,33,'뒤처져도 선택할 기회',28,GOLD);c.text(272,292,'다음 행동이 남아 있게',26)
        elif k==1:
            c.rect((43,61,502,285),None,GOLD,4);c.circle(198,177,78,None,TEAL,4);c.person(196,226,.75,TEAL)
            c.text(198,88,'능력',25,TEAL);c.text(399,120,'공통',28,GOLD);c.text(399,162,'규칙',28,GOLD);c.text(272,29,'서로 다른 층',29)
        else:
            c.person(90,254,.85);c.person(455,254,.85,RED);c.rect((197,78,348,230),DIM,GOLD,3)
            c.line([(224,118),(319,118)],MUTED,4);c.line([(224,156),(319,156)],MUTED,4);c.check(270,198,GOLD)
            c.arrow((128,175),(184,154));c.arrow((417,175),(360,154),RED);c.text(272,287,'알고 선택한 규칙',28,GOLD)
    elif ep=='DS15':
        if k==0:
            c.person(111,221,.85);c.person(405,221,.85,RED);c.arrow((137,139),(285,139),TEAL);c.arrow((431,139),(488,139),RED)
            c.text(126,275,'긴 사거리',26,TEAL);c.text(412,275,'다른 강점',26,RED);c.text(272,30,'모두 평균으로 만들지 않기',27,GOLD)
        elif k==1:
            c.person(120,231,.85,RED);c.person(432,231,.85,TEAL,'run');c.rect((146,115,327,174),DIM,RED,3)
            c.arrow((407,265),(196,265),TEAL);c.clock(274,76,23);c.text(272,30,'강점 뒤의 대응 기회',28,GOLD);c.text(272,306,'피한 뒤 접근할 틈',26)
        else:
            c.text(272,31,'전체와 개별 대결을 함께',27,GOLD);c.line([(63,135),(228,135)],TEAL,6);c.circle(145,135,10,GOLD);c.text(145,195,'전체 집계',25,TEAL)
            for row in range(3):
                for col in range(3):
                    x=313+col*58;y=87+row*58;c.rect((x,y,x+43,y+43),[TEAL,DIM,RED][(row+col)%3],LINE,2)
            c.text(393,294,'상대별 대결',25,RED)
    elif ep=='DS16':
        if k==0:
            for x,y,label,col in [(91,84,'이전 상태',TEAL),(91,245,'행동 순서',RED)]:c.mini(x,y,label,col);c.arrow((157,y),(335,166),col)
            c.door(372,112,65,106);c.text(350,285,'만나는 조건',27,GOLD)
        elif k==1:
            c.mini(91,157,'수정',RED);c.arrow((157,157),(234,157),GOLD)
            for y,label in [(81,'진행'),(163,'저장'),(245,'연결 기능')]:c.line([(235,157),(279,y)],MUTED,3);c.mini(374,y,label);c.check(477,y,GOLD)
            c.text(272,28,'바뀐 빌드로 다시',28,GOLD)
        else:
            c.person(84,239,.86);c.door(205,123,65,110,True);c.star(425,174,35,GOLD);c.arrow((131,170),(190,170),TEAL);c.arrow((287,170),(379,170),TEAL)
            c.check(235,88);c.check(425,88);c.text(272,29,'처음부터 이어지는 플레이',27,GOLD);c.text(272,295,'시작 → 조작 → 진행',28)
    elif ep=='DS17':
        if k==0:
            c.text(272,30,'정보 없는 대기는 짧게',28,GOLD)
            for y,gap in [(119,160),(244,35)]:
                c.rect((58,y-28,190,y+28),TEAL,TEAL);c.rect((190,y-28,190+gap,y+28),BG,MUTED,2);c.rect((190+gap,y-28,486,y+28),RED,RED)
            c.arrow((272,163),(246,202),GOLD)
        elif k==1:
            c.rect((41,83,261,253),DIM,TEAL,4);c.rect((281,83,501,253),DIM,RED,4)
            c.line([(68,218),(239,218),(307,218),(478,218)],GOLD,6);c.person(172,214,.67);c.arrow((229,152),(339,152),GOLD);c.text(272,30,'앞 공간과 다음 공간 연결',27,GOLD)
        else:
            c.rect((47,69,247,255),DIM,MUTED,3);c.circle(147,162,68,None,GOLD,6);c.arrow((267,162),(327,162),GOLD)
            c.line([(389,110),(389,242)],TEAL,5);c.d.polygon([(390,111),(470,134),(390,162)],fill=GOLD)
            c.text(272,30,'전환 모양에도 의미',28,GOLD);c.text(272,294,'장면의 목적과 이어 주기',26)
    elif ep=='DS18':
        if k==0:
            c.line([(48,177),(498,177)],LINE,4);c.arrow((55,177),(190,177),MUTED);c.circle(302,177,8,GOLD)
            for i in range(6):
                a=-math.pi/2+i*math.pi/3;c.circle(302+45*math.cos(a),177+45*math.sin(a),10,TEAL)
            c.arrow((374,177),(493,177),TEAL);c.text(272,30,'진행 경로 + 표시 변화',28,GOLD);c.text(272,291,'기준 위치는 따로 유지',26)
        elif k==1:
            for x,off,col in [(151,0,TEAL),(398,36,RED)]:
                c.circle(x,170,53,col);c.line([(x+22,124),(x+36,91),(x+53,91)],GOLD,5);c.circle(x+off,170,8,GOLD);c.circle(x+off,170,88,None,MUTED,3)
            c.text(151,294,'가운데 축',26,TEAL);c.text(398,294,'옮긴 축',26,RED);c.text(272,31,'회전의 기준점 바꾸기',28,GOLD)
        else:
            for x,pivot,col in [(145,145,TEAL),(401,368,RED)]:
                py=169-(pivot-x)*50/142
                radius=math.dist((pivot,py),(x+71,144))
                angle=math.degrees(math.atan2(144-py,x+71-pivot))
                c.circle(pivot,py,radius,None,LINE,3);c.line([(x-71,194),(x+71,144)],col,9);c.circle(pivot,py,8,GOLD)
                c.d.arc((pivot-radius,py-radius,pivot+radius,py+radius),angle-55,angle,fill=GOLD,width=5)
            c.text(272,29,'같은 회전 · 다른 궤적',28,GOLD);c.text(272,296,'어느 부분이 크게 움직일까?',25)
    else:raise ValueError(ep)
    return c.im

def make(episode):
    source,work,_=paths(episode);narration=load(source/'narration.json')
    folder=work/'summary';folder.mkdir(parents=True,exist_ok=True)
    image=Image.new('RGB',(1920,1080),BG);draw=ImageDraw.Draw(image)
    draw.text((72,56),narration['title'].split('|')[0].strip(),fill=GOLD,font=font(58))
    draw.text((1848,78),'핵심 정리',fill=WHITE,font=font(36),anchor='ra');draw.line((72,150,1848,150),fill=LINE,width=2)
    evidence=[]
    for i,label in enumerate(LABELS[episode]):
        x=72+i*600;draw.rectangle((x,224,x+576,774),fill=PANEL,outline=LINE,width=2)
        draw.text((x+24,252),f'0{i+1}',fill=COLORS[i],font=font(42))
        picture=panel(episode,i);card=folder/f'{i:02}-diagram.png';picture.save(card);image.paste(picture,(x+16,318))
        lines=['']
        for word in label.split():
            candidate=(lines[-1]+' '+word).strip()
            if draw.textbbox((0,0),candidate,font=font(50))[2]>526 and lines[-1]:lines.append(word)
            else:lines[-1]=candidate
        assert len(lines)<=2,(episode,label)
        for j,line in enumerate(lines):draw.text((x+288,705+(j-(len(lines)-1)/2)*59),line,fill=WHITE,font=font(50),anchor='mm')
        evidence.append({'card':i+1,'kind':'independently-authored-principle-diagram','label':label,'image':str(card),
            'imageSha256':sha(card),'renderer':str(Path(__file__).resolve()),'rendererSha256':sha(Path(__file__)),
            'explicitSelection':f'{episode}:{i}','gameMeasurement':False,'visualReviewed':False})
    draw.text((960,848),'이 세 가지를 실제 장면에서 함께 확인해 보세요.',fill='#b7c9bf',font=font(39),anchor='mm')
    target=folder/'recap.png';image.save(target)
    save(folder/'recap-evidence.json',{'episode':episode,'kind':'explanation','version':'topic-matched-vector-v2','cards':evidence,
        'sourceFrames':[],'narrationSha256':sha(source/'narration.json'),'visualReviewed':False,'image':str(target),'imageSha256':sha(target),
        'limitations':'Static principle recap only; no measured retail-game values or native animation timing claim.'})
    print(target,flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('episodes',nargs='+',choices=EPISODES)
    for ep in parser.parse_args().episodes:make(ep)
