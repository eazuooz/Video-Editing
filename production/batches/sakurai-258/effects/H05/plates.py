"""H05. Measure the projected scene in native pixels before scaling it into the comparison."""
import csv
from pathlib import Path
from functools import lru_cache
from early import Frame, G, Y, WHITE, M, R, GRID, BG, clamp

REFERENCE_SECONDS={f'{n:02}':s for n,s in enumerate(
    (18,18,18,22,17,18,17,17,16,17,17,17,17,17,18,18,10),1)}
CUE_FRAMES={}
COUNTS=[5,5,5,6,5,5,5,5,5,5,5,5,5,5,5,5,3]
WIDTH=1920
STRIKE=84
NAMES=["무거운 쪽을 골라 보세요","힘을 보여 줄 때 볼 곳","가까운 등과 먼 등대","그림 한 장을 밀면","카메라가 겨누는 점","손가락으로 짚어 보기","먼 곳을 겨눌 때","네 가지 흔들림","위아래로 짧게","옆으로 밀리는 힘","발밑이 계속 울리면","멀리서 같은 힘으로","확대하면 생기는 일","눈금 하나로 맞추기","충격이 가라앉는 모양","줄여도 보이는 단서","다음 동작이 보이나요?"]
WIDE=(0,0,1920,1080)
LOG=Path("D:/YamyamProduction/sakurai-258/quality-20261220/captures/H05-full02/shots.csv")


@lru_cache(1)
def records():
    with LOG.open(encoding='utf-8-sig') as src:
        data=list(csv.DictReader(src))
    assert len(data)==16*240
    return [{k:float(v) for k,v in r.items() if k!='pattern'} for r in data]


def audio_windows(scene):
    return ()


def row(k,f):
    r=records()[k*240+f]
    assert (r['k'],r['f'])==(k,f)
    return r


def motion(k,f,field='y'):
    return row(k,f)[field]-row(k,0)[field]


def replay(t):
    # The 162-frame window starts before release. The late tremor gets its own untrimmed view.
    if t<486:
        return 18+t%162,'기본 속도  ·  '+str(t//162+1)+' / 3'
    return 68+(t-486)//4%94,'천천히  ·  ¼배속'


def label(f,x,y,caption,color=WHITE):
    f.text(x,y,caption,36,color)


def duo(f,shot,a,b,fr,labels):
    for j,idx in enumerate((a,b)):
        x=522+j*876
        label(f,x,210,labels[j],(Y,G)[j])
        f.pic(x-416,267,832,468,shot(idx,fr),WIDE)


def circle(f,x,y,r,c=Y):
    f.dot(x,y,BG,r+4,True)
    f.dot(x,y,c,r,True)


def locate(f,idx,fr,x,y,w,field,color):
    r=row(idx,fr)
    cx=x+r[field+'x']*w/WIDTH
    cy=y+r[field+'y']*w/WIDTH
    circle(f,cx,cy,44,color)


def move_picture(f,shot,k,dt):
    # Reveal the border of the final image while keeping explanations and subtitles fixed.
    fr=68+int(16*clamp(dt/36))
    shift=round(motion(1,fr)*1024/1920)
    x,y=111,210
    w,h=1024,576
    f.d.rectangle((x,y,x+w,y+h),fill='#000000')
    img=shot(0,fr)
    if k>=4:
        f.pic(x,y,w,h,img,(42,24-round(shift*1.78),1878,1056-round(shift*1.78)))
    else:
        f.pic(x,y+shift,w,h-shift,img,(0,0,1920,1080-round(shift*1.875)))
    top=y+36+(shift if k<5 else 0)
    f.d.rectangle((x+29,top,x+285,top+34),fill=BG,outline=WHITE,width=3)
    f.d.rectangle((x+35,top+6,x+234,top+28),fill=G)
    if k==3:
        f.arrow(1152,251,1062,y+5,R)
        f.line(111,y-6,1134,y-6,R,4)
    for j,(node,stat) in enumerate([('등불과 등대','같은 거리'),('화면 끝','여백 확보' if k>=4 else '검은 틈'),('체력 막대','나중에 배치' if k>=5 else '함께 이동')]):
        if k<(0,3,2)[j]:continue
        py=312+145*j
        f.text(1218,py,node,34,M,'l')
        f.text(1820,py,stat,41,(Y,R if k<4 else G,G)[j],'r')
        f.line(1218,py+66,1820,py+66,GRID,3)
    f.note('완성 화면을 아래로 밀어 봅니다.' if k<4 else '여분의 그림을 가장자리까지 채웁니다.' if k==4 else '배경을 먼저 옮기고 체력 막대를 얹습니다.')


def depth(f,shot,idx,k,dt):
    fr=68+round(16*clamp(dt/38)) if k<3 else STRIKE
    f.pic(104,224,1064,598,shot(idx,fr),WIDE)
    data=[('등불','l',Y),('모루','',WHITE),('등대','b',G)]
    for j,(word,field,c) in enumerate(data):
        delta=motion(idx,fr,field+'y')
        y=311+j*157
        f.text(1248,y,word,37,c,'l')
        f.line(1360,y,1615,y,GRID,14)
        f.line(1360,y,1360+delta*13,y,c,15)
        f.text(1825,y,f'{delta:.1f} px',35,c,'r')
        if k>=3 or j==1 and k==0 or j==0 and k==1 or j==2 and k==2:
            locate(f,idx,fr,104,224,1064,field,c)
    f.text(1536,766,'1080p 원본 기준',32,M)


def view_line(f,n,k,dt,shot):
    if n==5:
        f.pic(134,186,1032,580,shot(2,83),WIDE)
        if k<2:
            circle(f,650,580,87,G)
            label(f,1460,473,'모루  ·  쇠를 받치는 곳',G)
            f.arrow(1274,488,744,579,G)
        else:
            f.dot(650,476,Y,12)
            label(f,1487,473,'주시점  ·  바라보는 곳',Y)
            f.arrow(1252,473,684,476,Y)
        f.note('망치 밑의 받침을 찾아보세요.' if k<2 else '카메라가 이 점을 향하고 있습니다.')
        return
    idx=(1,1,2,2,3)[k] if n==6 else (4 if k<2 else 5)
    fr=68+round(16*clamp(dt/40))
    f.pic(93,204,992,558,shot(idx,fr),WIDE)
    x,y=1197,554
    dx=510 if n==6 or idx==5 else 170
    rise=round(77*motion(1,fr)/motion(1,84))
    cy=y-(0 if n==7 else rise)
    ay=y-rise*{1:1,2:0,3:2,4:1,5:1}[idx]
    f.line(x,y,x+510,y,GRID,5)
    f.line(x,cy,x+dx,ay,WHITE,5)
    if abs(y-cy)>24:f.arrow(x,y,x,cy,G,6)
    if abs(y-ay)>24:f.arrow(x+dx,y,x+dx,ay,Y,6)
    f.dot(x,cy,G,15)
    f.dot(x+dx,ay,Y,15)
    f.text(x,cy-68,'카메라',35,G)
    f.text(x+dx,ay-68,'주시점',35,Y)
    f.text(1465,245,'옆에서 본 방향  ·  이동량 강조',32,M)
    dist=abs(motion(idx,fr))
    label(f,1475,683,f'모루 이동  {dist:.1f} px',Y)
    if n==6:
        f.note({1:'같이 올리면 시선은 그대로입니다.',2:'한 점을 계속 보면 모루는 거의 멈춰 보입니다.',3:'더 높이 올리면 모루가 더 많이 내려갑니다.'}[idx])
    else:
        f.note('가까운 주시점' if idx==4 else '멀리 있는 주시점  ·  같은 높이만큼 움직여도 각도가 작아집니다.')


def trail(f,shot,idx,fr):
    f.pic(97,204,988,556,shot(idx,fr),WIDE)
    x,y=1465,485
    f.line(x-290,y,x+290,y,GRID,3)
    f.line(x,y-238,x,y+238,GRID,3)
    old=(x,y)
    for i in range(84,fr+1):
        q=(x+motion(idx,i,'x')*7,y+motion(idx,i)*7)
        f.line(*old,*q,G if i+10>fr else M,5)
        old=q
    f.dot(x,y,WHITE,6)
    f.dot(*old,Y,12)
    f.text(x,204,'모루의 이동 경로  ·  7배',33,M)
    f.text(x,770,'타격 전' if fr<84 else f'타격 뒤  {(fr-84)/60:.2f}초',34,Y)


def rulers(f,shot,before):
    choices=(1,10,12) if before else (1,11,13)
    for j,(idx,word) in enumerate(zip(choices,['기본 거리','멀리 이동','시야각 축소'])):
        x=375+j*584
        col=Y if j==0 else R if before else G
        label(f,x,215,word,col)
        f.pic(x-270,275,540,304,shot(idx,84),WIDE)
        dy=motion(idx,84)
        f.line(x-215,626,x+215,626,M,4)
        f.line(x-215,626+dy*4,x+215,626+dy*4,col,7)
        f.text(x,779,f'{dy:.2f} px',36,col)
    f.text(960,855,'세로 간격 4배 확대  ·  '+('같은 거리만큼 카메라 이동' if before else '모루의 화면 이동량 맞춤'),34,M)


def render(scene,progress,grab):
    n=int(scene)
    t=round(progress*REFERENCE_SECONDS[scene]*60)
    count=COUNTS[n-1]
    marks=CUE_FRAMES.get(scene) or [round(60*REFERENCE_SECONDS[scene]*j/count) for j in range(count)]
    k=sum(t>=m for m in marks[1:])
    dt=t-marks[k]
    fr,speed=replay(t)
    tag='유니티  ·  해안 대장간'
    if n in (1,2,9,10,12,13,16):tag+='  ·  '+speed
    f=Frame(NAMES[n-1],tag)
    def shot(i,frame):
        return grab('quake',4*i+frame/60)
    if n==1:
        duo(f,shot,0,1,fr,('왼쪽','오른쪽') if k<3 else ('카메라 고정','작은 수직 충격'))
        f.note('두 타격의 불똥과 망치 끝을 비교해 보세요.' if k<3 else '오른쪽의 등불이 내려가는 순간을 보세요.')
    elif n==2:
        f.pic(139,198,1060,596,shot(7,fr),WIDE)
        if k>0:
            locate(f,7,fr,139,198,1060,'',Y)
            locate(f,7,fr,139,198,1060,'b',G)
        for j,word in enumerate(['모루와 등대','충격의 방향','화면에서의 거리']):
            f.text(1511,334+134*j,word,41,Y if j==max(0,k-2) else WHITE)
        f.note('높이와 타격 시각을 고정하고 카메라만 바꿉니다.')
    elif n==3:
        depth(f,shot,1,k,dt)
    elif n==4:
        move_picture(f,shot,k,dt)
    elif n in (5,6,7):
        view_line(f,n,k,dt,shot)
    elif n==8:
        for j,(i,word) in enumerate([(6,'극소'),(1,'소'),(7,'중'),(8,'대')]):
            x=309+434*j
            label(f,x,250,word,Y if j==t//120%4 else WHITE)
            f.pic(x-198,312,396,310,shot(i,84),(456,196,1464,985))
            distance=(motion(i,84)**2+motion(i,84,'x')**2)**.5
            f.line(x,659,x,729,GRID,4)
            if distance>9:
                f.arrow(x,660,x+motion(i,84,'x')*3,660+motion(i,84)*3,G,6)
            else:
                f.line(x,660,x,660+distance*3,G,6)
        f.note('화살표는 이 시연에서 처음 밀려난 방향입니다.')
    elif n in (9,10):
        a,b=(6,1) if n==9 else (7,8)
        if k<2 or n==10 and k>=3:
            duo(f,shot,a,b,fr,('극소','소') if n==9 else ('중','대'))
            f.note('같은 방향으로 진폭을 바꿉니다.' if n==9 else '어느 쪽이 먼저 멎나요?' if k>=3 else '옆으로 튀었다가 돌아옵니다.')
        else:
            idx=1 if n==9 else 8
            trail(f,shot,idx,fr)
            f.note('기준점은 모루 가운데입니다.')
    elif n==11:
        trail(f,shot,9,t%240)
        f.note('기본 속도  ·  한 번 치고 난 뒤에도 이어지는 작은 진동')
    elif n in (12,13):
        idx=(10 if n==12 else 12)+int(k==4)
        names=('기본 거리','먼 거리') if n==12 else ('수직 시야각 40°','수직 시야각 30°')
        duo(f,shot,1,idx,fr,names)
        f.note('모루의 세로 이동  ·  {:.1f} px   /   {:.1f} px'.format(motion(1,84),motion(idx,84))+
               ('   ·   보정 후' if k==4 else '   ·   보정 전'))
    elif n==14:
        if k<2:
            left,top=126,211
            f.pic(left,top,1008,504,shot(1,84),(456,461,1464,965))
            y=top+row(1,83)['y']-461
            z=top+row(1,84)['y']-461
            f.line(209,y,1041,y,Y,4)
            f.line(209,z,1041,z,G,4)
            f.text(1494,346,'닿기 직전',38,Y)
            f.text(1494,461,'닿은 순간',38,G)
            f.text(1494,603,'차이  15.66 px',43)
            f.note('모루에 올린 쇠의 윗면을 기준으로 두 위치를 겹쳤습니다.')
        else:
            rulers(f,shot,k==2)
    elif n==15:
        trail(f,shot,8,84+min(94,(t%437)//4))
        f.note('천천히  ·  ¼배속' if k<2 else '감쇠  ·  시간이 지날수록 작아지는 흔들림')
    elif n==16:
        duo(f,shot,8,15 if k<3 else 0,fr,('강하게','줄이기' if k<3 else '끄기'))
        f.note('망치와 불똥은 그대로입니다.')
    else:
        for j,(idx,word,tip) in enumerate([(7,'방향','어디서 온 힘인가'),(11,'거리','몇 픽셀 움직였나'),(15,'세기','다음 동작이 보이나')]):
            x=372+588*j
            col=Y if j==k else WHITE
            f.text(x,239,word,44,col)
            f.pic(x-268,304,536,302,shot(idx,88),WIDE)
            label(f,x,700,tip,col)
        f.note('다음 동작도 읽히는 세기를 찾으세요.')
    return f.im
