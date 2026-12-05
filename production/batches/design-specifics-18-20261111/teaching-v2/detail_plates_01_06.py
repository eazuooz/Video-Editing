"""Sentence-aligned original diagrams for newly restored teaching detail.

These are explicit explanatory states, not measured telemetry from a retail game.
Each picture leaves the lower 160 pixels clear for the final subtitle track.
"""
import math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
from config import paths, save, sha

BG, PANEL, LINE = '#0a110d', '#142019', '#496056'
WHITE, GOLD, TEAL, CORAL, MUTED = '#f5f4ec', '#f2d786', '#79d2ca', '#f08a75', '#b7c9bf'

@lru_cache(maxsize=30)
def font(size):
    return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', size)

def txt(d, text, x, y, size=42, color=WHITE, anchor='lt'):
    bounds=d.textbbox((x,y),text,font=font(size),anchor=anchor)
    assert bounds[0]>=0 and bounds[1]>=0 and bounds[2]<=1920 and bounds[3]<=920,(text,bounds)
    d.text((x,y), text, fill=color, font=font(size), anchor=anchor)

def arrow(d, a, b, color=GOLD, width=7):
    d.line((*a,*b), fill=color, width=width)
    ang=math.atan2(b[1]-a[1],b[0]-a[0])
    d.polygon([b,(b[0]-24*math.cos(ang-.5),b[1]-24*math.sin(ang-.5)),
                 (b[0]-24*math.cos(ang+.5),b[1]-24*math.sin(ang+.5))],fill=color)

def board(title, note='원리 도식'):
    im=Image.new('RGB',(1920,1080),BG);d=ImageDraw.Draw(im)
    txt(d,title,75,52,60,GOLD)
    txt(d,note,1840,134,32,MUTED,'rt')
    d.line((75,184,1845,184),fill=LINE,width=2)
    return im,d

def circle(d,x,y,r=30,color=TEAL):
    d.ellipse((x-r,y-r,x+r,y+r),fill=color)

def box(d,rect,label,color=TEAL,size=42):
    d.rounded_rectangle(rect,radius=12,fill=PANEL,outline=color,width=4)
    txt(d,label,(rect[0]+rect[2])/2,(rect[1]+rect[3])/2,size,color,'mm')

def actor(d,x,y,color=TEAL):
    circle(d,x,y-95,22,color)
    d.line((x,y-69,x,y-15),fill=color,width=16)
    d.line((x-40,y-40,x,y-65,x+40,y-40),fill=color,width=12)
    d.line((x-32,y+35,x,y-15,x+32,y+35),fill=color,width=13)

def input_response(stage):
    im,d=board('같은 입력도 반응 설계에 따라 다르게 느껴진다')
    if stage==0:
        txt(d,'컨트롤러가 주는 저항',490,260,48,GOLD,'mm')
        txt(d,'화면이 주는 반응',1430,260,48,TEAL,'mm')
        d.rounded_rectangle((140,340,850,730),35,fill=PANEL,outline=LINE,width=4)
        d.rounded_rectangle((1120,340,1810,730),18,fill=PANEL,outline=TEAL,width=4)
        d.rounded_rectangle((340,430,650,650),40,fill=LINE,outline=GOLD,width=5)
        d.rounded_rectangle((420,365,570,445),20,fill=GOLD)
        arrow(d,(495,300),(495,366),CORAL)
        spring=[(495+(-28 if i%2 else 28),468+i*20) for i in range(7)]
        d.line(spring,fill=GOLD,width=6)
        actor(d,1300,585,TEAL);arrow(d,(1390,550),(1680,550),TEAL)
        txt(d,'버튼 자체의 물리적 힘',490,800,42,GOLD,'mm')
        txt(d,'누른 뒤 움직이는 방식',1430,800,42,TEAL,'mm')
        return im
    # One fixed input feeds three separately adjustable response properties.
    d.rounded_rectangle((105,305,420,650),28,fill=PANEL,outline=LINE,width=4)
    circle(d,265,460,78,GOLD);txt(d,'버튼',265,460,44,BG,'mm')
    txt(d,'같은 입력',265,700,46,GOLD,'mt')
    arrow(d,(455,465),(655,465))
    items=[('언제', '반응 시작 시점'),('얼마나','이동한 거리'),('어떻게','움직임과 자세')]
    for i,(short,long) in enumerate(items):
        y=280+i*180;color=TEAL if stage==2 else MUTED
        txt(d,short,730,y,46,color)
        if i==0:
            d.line((950,y+40,1670,y+40),fill=LINE,width=8)
            circle(d,1010,y+40,12,GOLD);circle(d,1430,y+40,12,color)
            d.line((1010,y,1010,y+85),fill=GOLD,width=3)
            txt(d,'입력',1010,y+94,32,GOLD,'mt');txt(d,'응답',1430,y+94,32,color,'mt')
        elif i==1:
            actor(d,990,y+85,MUTED);actor(d,1450,y+85,color)
            arrow(d,(1050,y+45),(1380,y+45),color)
        else:
            actor(d,1010,y+90,MUTED)
            d.line((1320,y+95,1360,y+20,1450,y+50),fill=color,width=16)
            circle(d,1380,y-3,22,color)
            arrow(d,(1100,y+40),(1260,y+40),color)
        txt(d,long,1770,y-4,32,color,'rt')
    return im

def displayed_frames(stage):
    im,d=board('움직임의 규칙과 화면의 갱신 간격')
    rows=[('고른 간격', [0,.2,.4,.6,.8,1],TEAL),
          ('거친 간격', [0,.5,1],CORAL),
          ('불규칙한 간격', [0,.1,.15,.7,1],GOLD)]
    for j,(label,steps,color) in enumerate(rows):
        y=300+j*190
        txt(d,label,90,y,43,color)
        d.line((550,y+60,1730,y+60),fill=LINE,width=5)
        for i,t in enumerate(steps):
            x=550+1180*t
            d.rectangle((x-18,y+20,x+18,y+70),outline=color,width=4)
            d.line((x,y+74,x,y+100),fill=color,width=3)
        if j==stage:
            arrow(d,(560,y-5),(1720,y-5),color,5)
    txt(d,'같은 출발과 도착 사이에서 보여 주는 위치가 달라집니다',960,860,42,WHITE,'mm')
    return im

def time_units(stage):
    im,d=board('속도와 가속도에 경과 시간을 함께 계산하기')
    if stage==0:
        txt(d,'단위부터 맞추기',85,225,46,TEAL)
        items=[('위치 y','m',TEAL),('속도 v','m/s',GOLD),('가속도 a','m/s²',CORAL)]
        for i,(label,unit,color) in enumerate(items):
            x=100+i*610;box(d,(x,350,x+500,620),unit,color,68)
            txt(d,label,x+250,300,47,color,'mm')
        txt(d,'Δt = 앞 계산부터 지금까지 흐른 시간 (초)',960,740,52,WHITE,'mm')
        txt(d,'같은 규칙도 시간 단위가 맞아야 같은 움직임을 만듭니다',960,855,40,MUTED,'mm')
    elif stage==1:
        txt(d,'경과 시간을 곱해 두 번 갱신',85,225,46,TEAL)
        box(d,(100,335,1820,510),'v_new = v_old + a × Δt',TEAL,62)
        box(d,(100,620,1820,795),'y_new = y_old + v_new × Δt',GOLD,62)
        arrow(d,(960,525),(960,600),GOLD)
        txt(d,'가속도 × 시간 → 속도 변화',1510,550,36,TEAL,'mm')
        txt(d,'갱신한 속도 × 시간 → 위치 변화',960,850,40,GOLD,'mm')
    else:
        txt(d,'계산 시계와 표시 시계 구분',85,225,46,TEAL)
        for y,label,positions,color in [(395,'계산',range(11),TEAL),(650,'화면 표시',range(0,11,2),GOLD)]:
            txt(d,label,100,y-30,48,color)
            d.line((450,y,1740,y),fill=LINE,width=7)
            for tick in positions:
                x=450+129*tick;d.line((x,y-25,x,y+25),fill=color,width=7)
            txt(d,'같은 1초',1740,y+50,40,color,'rt')
        txt(d,'표시 횟수와 관계없이 계산에 쓴 시간 단위를 맞춥니다',960,855,42,WHITE,'mm')
    return im

def jump_aim(stage):
    im,d=board('점프의 이동 방향과 공격 방향은 따로 설계할 수 있다')
    d.line((130,730,1790,730),fill=LINE,width=8)
    points=[]
    for i in range(60):
        t=i/59;points.append((1280-850*t,700-350*math.sin(math.pi*t)))
    d.line(points,fill=MUTED,width=5)
    for x,y in [points[0],points[29],points[-1]]:
        actor(d,x,y-30,TEAL if (x,y)==points[29] else LINE)
    arrow(d,(1050,800),(510,800),TEAL)
    txt(d,'몸은 뒤로 이동',770,850,44,TEAL,'mm')
    arrow(d,(900,420),(1610,420),CORAL)
    txt(d,'공격은 앞쪽으로',1250,335,46,CORAL,'mm')
    actor(d,1680,695,CORAL)
    if stage>0:
        for x in (1080,1270,1470):circle(d,x,420,12,GOLD)
        txt(d,'거리를 벌리면서 공격',1430,850,42,GOLD,'mm')
    return im

def camera_target(stage):
    im,d=board('카메라가 바라보는 기준점')
    d.rounded_rectangle((85,280,890,800),16,fill=PANEL,outline=LINE,width=4)
    d.rounded_rectangle((1030,280,1840,800),16,fill=PANEL,outline=LINE,width=4)
    txt(d,'위에서 본 게임 공간',480,225,44,TEAL,'mm')
    txt(d,'카메라에 보이는 화면',1435,225,44,GOLD,'mm')
    # A view cone and orbit make the camera/target relation explicit.
    d.ellipse((230,360,770,720),outline=LINE,width=4)
    d.polygon([(455,690),(515,690),(510,745),(460,745)],fill=GOLD)
    d.line((485,690,365,430),fill=GOLD,width=4);d.line((485,690,605,430),fill=GOLD,width=4)
    circle(d,485,490,28,TEAL)
    d.line((452,490,518,490),fill=CORAL,width=4);d.line((485,457,485,523),fill=CORAL,width=4)
    txt(d,'기준점',590,490,40,CORAL)
    actor(d,1435,590,TEAL)
    d.line((1370,520,1500,520),fill=CORAL,width=4);d.line((1435,455,1435,585),fill=CORAL,width=4)
    txt(d,'기준점을 화면 가운데에',1435,735,40,WHITE,'mm')
    if stage:
        arrow(d,(230,590),(260,445),GOLD)
        txt(d,'주변을 돌아도',195,820,40,GOLD)
        txt(d,'바라보는 대상 유지',1435,855,42,GOLD,'mm')
    return im

def waiting(stage,variant):
    title={'05':'보여 줄 정보가 끝난 뒤, 언제 조작할 수 있나?',
           '07':'내부 준비와 화면 표시, 입력 허용을 따로 기록',
           '08':'조작이 없어도 의미 있는 시간이 있다',
           '10':'발견과 이해는 남기고, 같은 상태의 여백을 조절',
           '11':'한 판의 시간을 역할별로 펼치기',
           '12':'같은 길이에서도 선택과 결과의 배치가 달라진다'}[variant]
    im,d=board(title)
    if variant in ('05','07'):
        events=[('내부 준비 완료',620,TEAL),('정보 전달 완료',1080,GOLD),('조작 허용',1640,CORAL)]
        txt(d,'설명용 기록 예시',90,245,40,MUTED)
        d.line((180,620,1780,620),fill=LINE,width=10)
        for i,(label,x,color) in enumerate(events):
            d.line((x,390,x,700),fill=color,width=5)
            txt(d,label,x,330,40,color,'mm');circle(d,x,620,15,color)
        d.rectangle((1080,560,1640,680),outline=CORAL,width=5)
        txt(d,'추가되는 정보가 있는가?',1360,780,42,CORAL,'mm')
        if variant=='07':txt(d,'녹화만으로 내부 준비 완료 시점을 알 수는 없습니다',960,865,40,MUTED,'mm')
    elif variant=='08':
        for i,(label,color) in enumerate([('직접 조작',TEAL),('연출·새 정보',GOLD),('새 내용 없는 공백',CORAL)]):
            x=90+i*600
            txt(d,label,x+270,280,44,color,'mm')
            d.rectangle((x,355,x+540,710),fill=PANEL,outline=color,width=4)
            if i==0:
                actor(d,x+150,590,TEAL);arrow(d,(x+250,560),(x+450,560),TEAL)
                d.rectangle((x+420,450,x+490,660),outline=GOLD,width=5)
                txt(d,'목표를 향한 선택',x+270,795,40,color,'mm')
            elif i==1:
                for k in range(3):
                    d.polygon([(x+50+k*145,625),(x+150+k*130,420+k*45),(x+290+k*100,625)],outline=TEAL)
                circle(d,x+410,420,40,GOLD)
                txt(d,'풍경과 다음 목적지',x+270,795,40,color,'mm')
            else:
                d.arc((x+175,420,x+365,610),0,300,fill=CORAL,width=10)
                txt(d,'같은 상태가 지속',x+270,795,40,color,'mm')
    elif variant=='11':
        txt(d,'직접 조작',225,265,42,TEAL);txt(d,'연출·새 정보',740,265,42,GOLD);txt(d,'새 내용 없는 공백',1380,265,42,CORAL)
        row=[(TEAL,280),(CORAL,85),(GOLD,240),(CORAL,85),(TEAL,345),(CORAL,85),(GOLD,370)]
        x=220
        for color,w in row:
            d.rectangle((x,430,x+w-6,570),fill=color)
            if color==CORAL:
                d.line((x+w/2,590,x+w/2,710),fill=color,width=5)
                circle(d,x+w/2,730,13,color)
            x+=w
        txt(d,'작은 공백도 한 판에서 몇 번 반복되는지 확인',960,820,45,WHITE,'mm')
    elif variant=='12':
        txt(d,'직접 조작',225,265,42,TEAL);txt(d,'연출·새 정보',740,265,42,GOLD);txt(d,'새 내용 없는 공백',1380,265,42,CORAL)
        rows=[[(TEAL,260),(GOLD,280),(CORAL,410),(TEAL,270),(GOLD,270)],
              [(TEAL,260),(GOLD,280),(TEAL,270),(GOLD,270),(CORAL,410)]]
        if variant=='12':
            rows=[[(TEAL,230),(CORAL,520),(GOLD,200),(CORAL,310),(TEAL,230)],
                  [(TEAL,230),(GOLD,200),(TEAL,230),(GOLD,320),(TEAL,250),(CORAL,260)]]
        for j,row in enumerate(rows):
            y=420+j*240;x=235
            txt(d,'A' if j==0 else 'B',110,y+55,57,WHITE,'mm')
            for color,w in row:
                d.rectangle((x,y,x+w-7,y+110),fill=color)
                if color==TEAL:
                    d.line((x+40,y+55,x+w-40,y+55),fill=BG,width=6)
                    circle(d,x+w/2,y+55,13,BG)
                elif color==GOLD:
                    d.ellipse((x+35,y+22,x+w-35,y+87),outline=BG,width=5)
                    circle(d,x+w/2,y+55,13,BG)
                else:
                    for dash in range(int(x+25),int(x+w-20),40):d.line((dash,y+55,dash+18,y+55),fill=BG,width=5)
                x+=w
        txt(d,'색은 시간의 역할 · 길이는 설명용 배치',960,850,39,MUTED,'mm')
    else:
        stages=[('발견',TEAL),('이해',GOLD),('같은 상태 반복',CORAL),('다음 조작',TEAL)]
        for i,(label,color) in enumerate(stages):
            x=90+i*465
            txt(d,label,x+210,300,43,color,'mm')
            d.rectangle((x,370,x+420,660),fill=PANEL,outline=color,width=4)
            if i<3:
                d.polygon([(x+100,540),(x+120,455),(x+280,455),(x+300,540)],fill=GOLD)
                d.rectangle((x+100,540,x+300,605),fill=LINE,outline=GOLD,width=4)
                if i>0:arrow(d,(x+200,520),(x+200,400),TEAL)
            else:actor(d,x+210,560,TEAL)
            if i<3:arrow(d,(x+425,525),(x+460,525),WHITE,5)
        d.line((120,735,850,735),fill=TEAL,width=12)
        d.line((1050,735,1370,735),fill=CORAL,width=12)
        txt(d,'남기는 전달 과정',485,805,44,TEAL,'mm')
        txt(d,'조절할 여백',1210,805,44,CORAL,'mm')
    return im

TASKS={
 'DS02':{'02':(input_response,3),'08':(displayed_frames,3)},
 'DS03':{'05':(time_units,3),'12':(jump_aim,2)},
 'DS05':{'02':(camera_target,2)},
 'DS06':{k:(lambda stage,key=k:waiting(stage,key),1) for k in ('05','07','08','10','11','12')},
}

def main():
    for episode,scenes in TASKS.items():
        _,work,_=paths(episode);out=work/'details';out.mkdir(exist_ok=True)
        record={'episode':episode,'scenes':{}}
        for key,(render,count) in scenes.items():
            assets=[]
            for stage in range(count):
                path=out/f'{key}-{stage}.png';render(stage).save(path)
                assets.append({'path':str(path),'sha256':sha(path),'sentenceIndex':stage,
                    'purpose':'Show the corresponding causal relationship as an explicit illustrated state.',
                    'visualReviewed':False})
            record['scenes'][key]={'assets':assets,'limitations':['Original explanatory model; no measured retail telemetry.']}
        save(out/'manifest.json',record)
        print(episode,len(scenes),'illustrated detail scenes prepared',flush=True)

if __name__=='__main__':main()
