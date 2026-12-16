"""Pair every visible marker with the corresponding Unity projection."""
import csv, math
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

ink='#0b2033';mint='#7ff8d8';white='#f4f9ff';gold='#ffdf59';orange='#ff9977';cyan='#6ceaff'
@lru_cache(None)
def face(n):return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
@lru_cache(maxsize=1)
def trace(folder):
 out=[]
 with open(Path(folder)/'trace.csv',encoding='utf-8-sig') as fp:
  for row in csv.DictReader(fp):
   n=int(row['frame'])
   if len(out)==n:out.append([])
   out[n].append(row)
 return out

@lru_cache(maxsize=12)
def plate(folder,idx):
 with Image.open(Path(folder)/f'{idx:05}.png')as f:return f.convert('RGB').resize((902,902),Image.Resampling.LANCZOS)
def say(d,x,y,s,color=white,n=36,w=853):
 f=face(n)
 a,b,z,t=d.textbbox((0,0),s,font=f)
 assert z-a<=w and 0<=x-(z-a)/2 and x+(z-a)/2<=902,(s,z-a,w)
 d.text((round(x-(a+z)/2),round(y-(b+t)/2)),s,font=f,fill=color)


def tag(d,x,y,s,color=white,n=33,w=370):
 f=face(n)
 a,b,r,t=d.textbbox((0,0),s,font=f)
 k=(r-a)//2+14
 d.rounded_rectangle((x-k,y-n//2-9,x+k,y+n//2+9),12,fill=ink)
 say(d,x,y,s,color,n,w)



from score094 import VIEWS,SCENES,TICKS,pose,project

titles=dict(zip(sorted(VIEWS),['같은 주민', '처음 보는 냉장고', '우리 부엌 실험', '가운데로 걸으면', '문 앞에서 멈춘다', '물건에 쪽지 한 장', '자리와 동작', '마지막은 결과', '첫 줄은 발 위치', '문 앞 한 칸', '문을 보는 방향', '바닥에 남은 표시', '냉장고만 돌린다', '표시와 문이 따로', '가구에 붙여서', '자리도 함께 회전', '첫 줄을 읽는다', '정해진 자리까지', '몸을 돌린다', '둘째 줄은 꺼내기', '문을 열고 손을 뻗는다', '빈손에 빵 한 개?', '너무 이른 계산', '손에 넣고 문을 닫는다', '이제 한 개', '셋째 줄은 상태 변화', '물건이 달라지면', '설 자리도 달라진다', '같은 주민', '다른 칸에 도착', '둘째 줄은 준비하기', '도마에 내린다', '접시에 옮긴다', '이제 빈손', '의자에도 쪽지 한 장', '의자 앞으로', '돌아서 앉는다', '기운 두 칸', '같은 주민', '자리와 동작', '결과 반영', '공통 순서는 그대로', '필요한 동작', '무릎을 구부린다', '다른 주민이 먼저', '이미 찬 자리', '아직 서 있다', '다시 빈자리', '걸어가서 앉는다', '이번엔 회복', '세 가지 물건', '물건마다 쪽지 한 장', '다른 방법', '주민이 목록을 외운다면', '새 종류를 넣으면', '목록도 길어진다', '주민은 세 단계만', '물건마다 자신의 사용법'],strict=True))
notes=dict(zip(sorted(VIEWS),['가운데와 실제 위치', '발은 바깥에 선다', '빨간 점은 물건의 중심', '목표가 안에 있다', '문에서 막힌다', '세 줄로 나눈 사용법', '어디서 무엇을 할까', '끝나면 어떻게 변할까', '첫 줄에 적을 위치', '노란 표시가 발 위치', '화살표는 시선', '회전 전', '문은 돌고 표시는 그대로', '빨강은 원래 자리', '다시 처음부터', '함께 도는 노란 표시', '자리까지 한 번에', '노란 표시 따라가기', '문 쪽을 본다', '빵과 손을 비교', '선반에서 꺼내기', '손은 아직 비어 있다', '빈손인데 숫자만 올랐다', '선반에서 손으로', '빵 한 개를 손에', '행동이 끝난 뒤에 반영', '다음은 왼쪽', '조리대 한 칸 앞', '몸을 돌린다', '다른 위치까지 이동', '발은 고정하고 손만 쓴다', '빵을 내려놓고', '접시 위에 올린다', '손에 든 수는 이제 영', '세 번째 자리를 더한다', '의자 옆 한 칸', '자리에서 앉기까지', '앉은 뒤에만 회복', '바뀐 건 물건의 안내', '어디서 무엇을', '끝나면 어떻게', '읽는 순서는 같다', '동작은 미리 준비', '서기에서 앉기로', '조건을 다르게 다시 시작', '파란 주민이 먼저 왔다', '쓸 수 없으면 변화도 없다', '파란 주민이 비켰다', '이번에는 비어 있다', '앉았으니 두 칸', '물건마다 다른 자리', '쓰는 법도 다르다', '주민이 다 외우게 하면', '물건 이름을 하나씩', '새 의자 한 종류', '이름도 하나 더', '장소와 동작과 결과', '새 가구에 새 쪽지'],strict=True))
scale=902/1080
small=780/1080


def line(d,points,col,w=7):
    d.line(points,fill=ink,width=w+5,joint='curve')
    d.line(points,fill=col,width=w,joint='curve')


def ring(d,xy,col,r=17):
    x,y=xy
    assert r+3<x<899-r and r+3<y<899-r,(xy,r)
    d.ellipse((x-r-2,y-r-2,x+r+2,y+r+2),outline=ink,width=11)
    d.ellipse((x-r,y-r,x+r,y+r),outline=col,width=6)


def arrow(d,a,b,col):
    line(d,[a,b],col)
    alpha=math.atan2(b[1]-a[1],b[0]-a[0])
    line(d,[(b[0]-23*math.cos(alpha+.5),b[1]-23*math.sin(alpha+.5)),b,
            (b[0]-23*math.cos(alpha-.5),b[1]-23*math.sin(alpha-.5))],col)


def card(d,s):
    v=s['view']; t=s['t']
    if v in (40,41):
        n=1+min(2,int(3*t)) if v==40 else 3+int(t>=.32)
        tag(d,155,534,'주민의 목록',gold,33,242)
        for k,phrase in enumerate(('냉장고','조리대','낮은 의자','새 의자')[:n]):
            tag(d,155,598+59*k,phrase,white if k<n-1 else orange,32,240)
        return
    if v in (15,16,17):
        tag(d,152,552,'손에 든 빵',white,33,240)
        tag(d,152,633,str(s['food'])+' 개',mint,50,240)
        if v==15:
            tag(d,152,733,'너무 일찍 세면',white,32,244)
            tag(d,152,799,'벌써 1개',orange,38,240)
        return
    if v in (28,33,34,35,36,37):
        tag(d,151,569,'기운',white,34,235)
        for k in range(2):
            x=83+74*k
            d.rounded_rectangle((x,611,x+60,660),radius=6,fill=mint if s['energy'] else '#495979',outline=ink,width=4)
        tag(d,151,714,str(s['energy'])+' 칸',mint if s['energy'] else white,40,237)
        return
    head=['냉장고','조리대','의자'][s['step']]
    notes=(('문 앞','꺼내기','빵 한 개'),('조리대 앞','준비하기','빈손'),('의자 앞','앉기','기운 +2'))[s['step']]
    k=0
    if v==5:
        k=min(2,int(t*3))
    if v==18:k=2
    if v in (13,14,22,23,24,27,32):k=1
    if v==25:k=2
    if v==30:k=0 if s['id']==44 and t<.25 else 1 if s['id']==44 else 2
    if v in (29,31,42):head='같은 순서';notes=('자리','동작','결과');k=min(2,int(t*3))
    tag(d,119 if s['step']==2 else 140,553,head,gold,33,240)
    for j,note in enumerate(notes):
        tag(d,119 if s['step']==2 else 140,631+j*65,str(j+1)+'  '+note, mint if j==k else white,33,201 if s['step']==2 else 239)

def annotate(d,s,j,pt,loc):
    v=s['view'];t=s['t'];a,b,c=(pt(x)for x in 'pqr')
    highlight=orange if v==9 or s['blocked'] or v==8 and s['turn']>45 else gold
    if not j:
        if v==13 or v==14 and s['door']<.78:
            ring(d,b,mint,22)
        elif 14<=v<=18 or 22<=v<=25:
            ring(d,c,gold,27)
            if math.dist(b,c)>58:ring(d,b,mint,21)
        elif v in (1,11,12,21,27,32,33,34,36,43):
            ring(d,a,mint,26)
        elif v in (2,3,4,8,9,10,38):
            ring(d,c,orange if v in (2,3) else gold,29)
        return
    if v>=4 and v not in (38,39,43):
        card(d,s)
    if v in (2,3):
        arrow(d,loc((3,0,-1)),c,orange)
        ring(d,c,orange,27)
    elif v in (38,39,43):
        for x,z,title in [(-2,-1,'앉기'),(-1,1,'준비하기'),(1,1,'꺼내기')]:
            u,y=loc((x,0,z))
            ring(d,(u,y),gold,34)
            tag(d,u,y-74,title,gold,31,194)
    else:
        ring(d,b,highlight,34)
        if 7<=v<=12:
            end=c if v==10 else loc((1,0,1))
            arrow(d,b,end,highlight)
            if v in (8,9,10):
                h=math.radians(s['turn'])
                right=loc((1+math.sin(h),0,1-math.cos(h)))
                if math.dist(right,b)>31:ring(d,right,mint,25)
        if v in (11,12,19,20,21,26,27,33,34,35,36) and math.dist(a,b)>55:
            arrow(d,a,b,highlight)
    ring(d,a,mint,18)
    if 33<=v<=35:
        ring(d,loc((-1+2.44*s['other'],0,-1)),cyan,23)
    tag(d,451,861,notes[s['id']],highlight if highlight==orange else white,34,816)

def panel(folder,index,s):
    rows=trace(folder)[index]
    assert len(rows)==2
    im=Image.new('RGB',(902,902),ink)
    pic=plate(folder,index)
    im.paste(pic.crop((0,0,902,451)).resize((780,390),Image.Resampling.LANCZOS),(61,58))
    im.paste(pic.crop((0,451,902,902)),(0,451))
    d=ImageDraw.Draw(im)
    say(d,451,29,titles[s['id']],white,38,837)
    for j,(row,cam) in enumerate(zip(rows,(s['above'],s['below']),strict=True)):
        assert all(int(row[key])==s[key] for key in ('id','tick','view','step'))
        assert int(row['panel'])==j
        def pos(x,y):
            return (x*scale,y*scale) if j else (x*small+61,y*small+58)
        def pt(k):return pos(float(row[k+'X']),float(row[k+'Y']))
        def loc(v):return pos(*project(cam,v,j))
        annotate(d,s,j,pt,loc)
    return im


def grid(c,v,engine):
    folder=engine['folder'];index=c['views'][v][2]
    row=trace(folder)[index][0]
    return panel(folder,index,pose(c['id'],int(row['tick'])))
