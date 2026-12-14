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
 with open(Path(folder)/'trace.csv',encoding='utf-8-sig') as fp:return list(csv.DictReader(fp))
@lru_cache(maxsize=12)
def plate(folder,idx):
 with Image.open(Path(folder)/f'{idx:05}.png')as f:return f.convert('RGB').resize((902,902),Image.Resampling.LANCZOS)
def say(d,x,y,s,color=white,n=36,w=853):
 f=face(n)
 a,b,z,t=d.textbbox((0,0),s,font=f)
 assert z-a<=w and 0<=x-(z-a)/2 and x+(z-a)/2<=902,(s,z-a,w)
 d.text((round(x-(a+z)/2),round(y-(b+t)/2)),s,font=f,fill=color)


from score056 import pose, VIEWS
titles={
 3:'발밑의 파란 점에서 시작해요',4:'궤적의 점은 0.05초 간격',5:'같은 중력으로 올라갔다가',6:'같은 높이로 내려와요',7:'꼭대기까지와 그 뒤를 비교해요',
 10:'두 바닥을 같은 높이에 고정',11:'꼭대기부터 주황 쪽만 바꿔요',12:'올라갈 때는 똑같아요',13:'누가 먼저 내려올까요?',
 14:'중력은 네 배  ·  낙하 시간은 절반',15:'먼저 닿으면 먼저 다시 뛸 수 있어요',
 18:'버튼을 언제 뗄까요?',19:'왼쪽은 바로 떼요',20:'오른쪽은 조금 더 눌러요',21:'처음 0.11초 동안 속도를 비교해요',
 22:'주황 캐릭터가 더 높이 올라가요',23:'처음 속도는 0.11초까지만 유지',
 25:'어디서 중력을 줄일까요?',26:'점프 버튼을 계속 누른 상태',27:'위로 가는 속력이 작아져요',28:'노란 구간만 중력이 절반',29:'꼭대기 앞뒤가 모두 노란색',
 30:'각자 꼭대기부터 시간을 재요',31:'오른쪽으로 1초에 1m씩',32:'발밑 점을 초록 칸에 맞춰요',33:'왼쪽이 먼저 바닥에 닿아요',
 34:'목표까지 10cm 부족해요',35:'오른쪽만 0.25초 더 움직여요',36:'같은 입력으로 착지가 바뀌어요',
 39:'같은 점프를 잘게 나눠 봐요',40:'화살표가 위로 가는 속도예요',41:'1초 동안 속도가 얼마나 줄까요?',42:'0.25초 동안은요?',
 43:'먼저 속도에서 빼요',44:'다음 위치에 쓸 새 속도',
 45:'이번에는 발을 옮길 차례',46:'새 속도로 한 칸을 계산해요',47:'첫 번째 점을 찍어요',48:'다시 초속 2미터를 빼면?',49:'두 점의 높이가 같아요',50:'음수면 아래로 내려가요',
 51:'같은 0.5초에 왜 낮아졌을까?',52:'끝의 속도로 한 구간을 계산했어요',53:'계산 간격을 절반으로 줄이면?',54:'0.5초 뒤 75cm에 도착',55:'더 잘게 계산하면 1m에 가까워져요',
 56:'속도부터 바꾸고 위치를 구해요',57:'반암시적 오일러 방법',58:'두 번 계산하고 한 번 그린다면?'}
assert set(titles)==set(VIEWS)

def tag(d,x,y,title,color,w=400,n=36):
    left=x-w//2
    d.rounded_rectangle((left,y-26,left+w,y+26),12,fill=ink)
    say(d,x,y,title,color,n,w-16)

def height(m):
    return f'{m*100:.0f}cm'

def seconds(t):
    return f'{t:.2f}초'

def guide(d,s):
    i=s['id'];v=s['view'];actors=s['actors'];a=actors[0]
    tag(d,451,48,titles[i],white,874,41)
    if v in (2,3,5):
        b=actors[1]
        if v==2:
            names=('항상 일정','내려갈 때 4배')
            values=['높이  '+height(r['y']) for r in actors]
            if i>=13:
                values=['낙하  '+seconds(max(0,r['t']-.5)) for r in actors]
        elif v==3:
            names=('바로 떼기','처음 속도 유지')
            values=[f"위로  {r['v']:.2f}m/s" for r in actors]
            if i==22:
                values=['높이  '+height(r['y']) for r in actors]
            if i==23:
                values=['최고  '+height(r['top']) for r in actors]
        else:
            names=('중력 그대로','정점 근처만 절반')
            values=['이동 거리  '+height(r['dx']) for r in actors]
            for j,r in enumerate(actors):
                label='도착' if r['landedInside'] else '미달' if r['atEnd'] else '이동'
                if i==30:label='꼭대기 도착' if s['u']==1 else '상승 중'
                msg=label+('' if i==30 else '  '+seconds(r['dx']))
                tag(d,225+451*j,195,msg,mint if r['landedInside'] else white,390,35)
                # The foot's centre is the measuring point, not the edge of a shoe.
                x=round((1.3+2*j)*902/4)
                d.line((x-22,754,x-22,769,x+22,769,x+22,754),fill=mint,width=6)
            say(d,450,797,'초록 칸은 출발점에서 60~80cm',mint,34)
        for j,name in enumerate(names):
            tag(d,225+451*j,125,name,cyan if j==0 else orange)
        if v==2:
            say(d,451,789,'같은 높이 1m에서 낙하',mint,36)
        if v==3:
            say(d,451,788,'뛴 뒤  '+seconds(max(a['t'],b['t']))+'    ·    속도 유지와 정점 보정은 별개',mint,31)
        return tuple(values)
    if v==1:
        tag(d,451,132,'수평 바닥  ·  일정한 중력  ·  공기 저항 제외',mint,850,35)
        say(d,451,786,'출발                  꼭대기                  착지',white,35)
        if i==7:
            return ('상승  '+seconds(min(.5,a['t'])),'하강  '+seconds(max(0,a['t']-.5)))
        return ('시간  '+seconds(a['t']),'높이  '+height(a['y']))
    if v==4:
        tag(d,451,130,'실험 조건  ·  버튼을 누르고 수직 속력 2m/s 미만',mint,862,33)
        say(d,451,786,'하늘색  원래 중력      노란색  중력 절반',white,35)
        return (f"수직 속력  {abs(a['v']):.2f}m/s",'중력  절반' if a['light'] else '중력  그대로')
    if v==6:
        tag(d,451,133,'위로 가는 속도부터 계산해요',mint,780,36)
        d.rounded_rectangle((427,247,866,614),16,fill=ink)
        say(d,647,303,'처음 속도',white,37,406)
        say(d,647,364,'+4m/s',cyan,53,406)
        if i>=41:
            say(d,647,441,'1초마다 8m/s 감소',white,36,406)
        if i>=42:
            say(d,647,507,'0.25초라면?',gold,38,406)
        if i>=43:
            say(d,647,568,'8 × 0.25 = 2',orange,43,406)
        say(d,451,788,'발을 옮기기 전  ·  아직 높이는 0',white,36)
        return (f"속도  +{a['v']:.1f}m/s",'4 - 2 = 2m/s' if i>=43 else '위쪽이 +')
    if v in (7,9):
        if v==7:
            msg='새 속도 × 지난 시간' if i==45 else '2m/s × 0.25초 = 0.5m' if i<=47 else '2 - 2 = 0m/s' if i==48 else '0 × 0.25 = 0m' if i==49 else '-2m/s × 0.25초 = -0.5m'
        else:
            msg='① 속도 갱신   →   ② 위치 갱신' if i<=57 else '계산 중' if a['step']<2 else '두 번째 점에서 화면 표시'
        tag(d,451,136,msg,mint,864,40)
        say(d,451,787,'계산한 점은 0.25초 간격  ·  중간 움직임은 설명용',white,32)
        end=a['dots'][-1]
        return (f"속도  {a['v']:+.0f}m/s",'점의 높이  '+height(end['y']))
    assert v==8
    tag(d,451,132,'흰 점은 처음 그린 포물선',white,830)
    say(d,451,785,'같은 시간 0.5초를 나눠요   ·   기준 높이 100cm',white,33)
    return (f"{a['hz']//2}번으로 나누기",f"높이  {a['dots'][-1]['y']*100:.1f}cm")

def grid(c,v,engine):
    folder=engine['folder'];index=c['views'][v][2]
    row=trace(folder)[index]
    i=c['id'];s=pose(i,int(row['tick']))
    assert i==int(row['id']) and index==int(row['frame']) and s['view']==int(row['view'])
    im=plate(folder,index).copy()
    d=ImageDraw.Draw(im)
    pair=guide(d,s)
    for j,(word,col) in enumerate(zip(pair,(white,gold),strict=True)):
        x=232+438*j
        d.rounded_rectangle((x-209,828,x+209,897),radius=21,fill='#192f49',outline='#335775',width=3)
        say(d,x,861,word,col,36,402)
    return im
