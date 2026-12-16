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



from score092 import VIEWS,SCENES,TICKS,pose,project

sequences=[['모닥불에 공이 닿으면?'], ['그림을 다시 재생', '그림은 그대로'], ['흐르는 열에 공을 넣으면', '공 뒤에 생긴 틈'], ['멈춘 채로 옆에서'], ['왜 달라졌을까?'], ['주변 공기를 보자', '움직이는 공기'], ['계산하는 범위'], ['먼저 가로로', '이번엔 위아래로'], ['뒤에도 한 층 더', '공간을 작은 칸으로'], ['한 칸을 열어 보면', '① 열'], ['② 남은 연료'], ['③ 속도', '방향과 길이'], ['④ 연기의 양'], ['아래 칸에 열과 연료'], ['연료가 타며 열과 연기'], ['아직 상승은 꺼져 있다'], ['뜨거울수록 위로'], ['흐름에 실린 열'], ['초당 60번 계산'], ['빨간 덩어리', '불처럼 보이려면?'], ['작은 소용돌이 추가', '휘어지는 끝'], ['뜨거운 부분만'], ['색을 칠하는 코드', '셰이더'], ['뜨거울수록 밝게'], ['뒤쪽 빛도 더하면', '밝아지는 중심'], ['천천히 본 공의 경로'], ['공이 차지한 칸'], ['돌아가는 흐름'], ['위쪽에 남은 열'], ['아래에서 다시'], ['채워지는 틈'], ['넓은 냄비'], ['가운데를 막으면', '바닥을 따라 옆으로'], ['양옆을 따라 위로'], ['비스듬한 고기'], ['두 끝의 높이는?', '달라지는 두 길'], ['경계만 바꾼 결과'], ['불 주변은 그대로?'], ['불과 따로 노는 빛'], ['어디에 빛이 모였지?'], ['밝을수록 큰 점'], ['균형이 잡히는 곳', '조명은 여기에'], ['총량으로 세기 조절'], ['바람을 오른쪽으로'], ['따라가는 빛'], ['한 장에 주어진 시간'], ['1초에 60장', '한 장에 약 17밀리초'], ['참고작의 실험', '불꽃에 약 2.4밀리초'], ['기기와 해상도에 따라'], ['돌과 불을 함께'], ['불을 가르는 공'], ['돌 위에 비친 빛까지']]
labels=['한 장씩 반복하는 불', '공은 그림만 가린다', '공이 지나간 칸을 보자', '같은 순간   다른 시점', '가려진 곳과 빈 곳', '불을 둘러싼 공기', '상자 안에서만 계산', '보기 쉽게 몇 칸씩 묶은 격자', '실제 모형은 36 × 40 × 18칸', '열', '연료', '공기 속도', '연기', '가장 아래부터', '탈수록 연기가 생긴다', '열이 위로 가지 않는다', '위쪽 속도를 더한다', '위로 옮겨 가는 열', '60번 계산하면 1초', '먼저 칸 그대로', '옆으로도 움직인다', '덜 뜨거운 곳은 지운다', '색이 바뀌는 한 층', '열이 많을수록 밝게', '앞뒤로 여러 층', '파란 원 안은 공', '공 안에는 열이 없다', '초록 화살표는 흐름', '틈 아래서 올라오는 열', '아래에서 올라온 열', '한 줄기로 이어진다', '가운데 길을 막는다', '바닥을 따라 퍼진다', '가장자리로 다시 솟는다', '기울어진 경계', '양쪽 높이가 다르다', '물체의 모양만 바꾼다', '불과 돌을 같이 보자', '조명 고정', '밝은 칸에 점 찍기', '점 크기는 밝기', '하늘색이 균형점', '밝은 칸을 모두 더한다', '바람은 오른쪽으로', '빛이 옮겨 간다', '게임 한 장에 쓸 수 있는 시간', '1,000 ÷ 60 ≈ 16.7밀리초', '참고작 보고치   1080p', '이 모형의 실측은 아니다', '빛을 받은 돌', '공이 지나가는 중', '다시 하나로']
titles={k:sequences[v-1][k-SCENES[v-1][0]] for k,v in VIEWS.items()}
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


def frame(d,label,value,col):
    tag(d,451,863,value,col,34,812)
    if label:tag(d,151,491,label,white,30,268)


@lru_cache(None)
def cell_values():
    from score092 import fields,oven092
    values={}
    # The same cell in the undisturbed and crossed plume. Read the actual R8 field used by Unity.
    with oven092.RAW.open('rb') as raw:
        for name in ('upright','cross'):
            seq=[]
            for row in fields()[name]:
                raw.seek(row['frame']*oven092.COUNT+4*((8*40+14)*36+17))
                seq.append(raw.read(1)[0])
            values[name]=seq
    return values


def compare_cell(d,loc,step):
    label='한 칸의 열'
    tag(d,151,568,label,white,30,228)
    for y,name,key,col in ((627,'공 없음','upright',gold),(724,'공 통과','cross',mint)):
        val=cell_values()[key][step]
        tag(d,151,y,name,col,30,213)
        d.rounded_rectangle((49,y+28,253,y+48),6,fill='#40536a')
        if val:
            d.rectangle((49,y+28,49+round(.8*val),y+48),fill=col)
    x,y=loc((-.5,14.5,-.5))
    arrow(d,(295,680),(x-33,y),white)
    ring(d,(x,y),white,22)


def annotate(d,s,j,pt,loc):
    v=s['view']
    step=s['step']
    t=s['t']
    if j==0:
        if v<=5 or 26<=v<=31 or v>=50:
            tag(d,176,102,'그림 반복' if v<=2 else '흐름 계산',gold if v<=2 else mint,31,205)
            if v in (4,5):tag(d,720,102,'시간 정지',white,31,202)
            if v in (27,28,29,30,31):tag(d,720,102,'느리게 보기',white,30,202)
        elif 7<=v<=9:tag(d,176,105,'계산 영역',mint,30,196)
        elif 14<=v<=21:
            tag(d,186,112,'상승 켬' if step>=18 else '상승 끔',mint if step>=18 else gold,33,182)
            if v>=20:tag(d,707,112,'회전 켬' if step>=66 else '회전 끔',mint if step>=66 else gold,33,182)
        elif 38<=v<=45:
            tag(d,211,102,'고정 조명' if v<40 else '따라가는 조명',mint,31,252)
        return
    desc=labels[v-1]
    label='열 단면'
    if v in (4,):label='옆에서'
    elif 10<=v<=13:
        label='한 칸 확대'
        heat,fuel,u,r,smoke=s['sample']
        value=[heat,fuel,math.hypot(u,r),smoke][v-10]
        val=f'{value:.2f}'
        desc+='   '+val+(' 칸 / 단계' if v==12 else '   모형 값')
        for a,text in enumerate(['열','연료','속도','연기']):
            y=575+66*a
            tag(d,735,y,text,white if a!=v-10 else gold,30,190)
            if a==v-10:arrow(d,(665,y),(570,y),gold)
    elif 32<=v<=37:
        label='앞뒤 최고값'
    elif v in (38,39,43,44,45,50,51,52):
        label='조명만 보기'
        if v==44:arrow(d,(298,509),(584,509),mint)
        if v==43:
            tag(d,711,496,f"총량  {s['light']:.0f}",gold,29,274)
        for code,col in [('q',gold),('r',cyan)]:
            ring(d,pt(code),col,32)
    elif 40<=v<=42:
        label='빛의 분포'
        if v==42:ring(d,loc((s['lamp'][0],s['lamp'][1],0)),cyan,31)
    elif 46<=v<=49:
        label='시간 비교'
        d.rounded_rectangle((100,534,800,800),16,fill=ink)
        say(d,450,578,'초당 60장 기준',white,33,650)
        d.rounded_rectangle((170,632,730,683),9,fill=cyan)
        if v>=48:
            d.rounded_rectangle((170,632,251,683),8,fill=gold)
            say(d,450,743,'참고작   RTX 5070 Ti   ·   1080p',gold,33,618)
        elif v==47:say(d,450,743,'한 장에 약 16.7밀리초',white,36,626)
        else:say(d,450,743,'한 장에 쓸 수 있는 전체 시간',white,34,650)
    if v in (3,5,29,30,31):
        compare_cell(d,loc,step)
    if 14<=v<=17:
        tag(d,449,531,'맨 아래쪽 한 칸',white,31,420)
        for row,(key,col,value) in enumerate([('열',orange,s['sample'][0]),('연료',gold,s['sample'][1]),('연기',cyan,s['sample'][4])]):
            y=607+59*row
            say(d,218,y,key,col,30,159)
            d.rounded_rectangle((303,y-11,665,y+11),5,fill='#40536a')
            d.rectangle((303,y-11,303+round(362*min(1.,value)),y+11),fill=col)
            say(d,740,y,f'{value:.2f}',white,29,116)
    frame(d,label,desc,mint)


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
