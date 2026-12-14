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


BLUE='#83c9ff'

def guidance(i,row):
    gap=float(row['gap'])
    other=float(row['back'])
    if i in (2,3,8,48):
        return {2:('평지 동작을 계단에 쓰면?', '뒷발은 아래에','앞발은 위로'),
                3:('한 걸음만 볼게요','시작은 평지','도착은 계단'),
                8:('계단마다 따로 찍어야 할까요?', '같은 걸음','다른 높이'),
                48:('절차적 애니메이션','원래 걷기 동작','딛는 순간에 보정')}[i]
    if i in (4,5,6,7,46,47):
        state='밑창이 닿아요' if abs(gap)<.003 else f'{abs(gap)*100:.1f} cm '+('떠요' if gap>0 else '묻혀요')
        title={4:'앞발이 닿는 순간',5:'계단만 낮추면',6:'같은 자세인데도',7:'반대로 단을 높이면',
               46:'처음과 같은 자세',47:'딛는 순간에만 다리를 조절'}[i]
        return title,'앞발의 밑창',state
    if i<=13:
        if i<=10:return '몸의 이동부터','통 하나로 몸을 표시','노란 선을 따라 이동'
        if i==11:return '발 위치도 알 수 있을까요?', '몸은 하나','딛는 곳은 두 곳'
        return '발마다 바닥을 찾는 선','청록은 뒷발','노랑은 앞발'
    if i<=20:
        if i==14:return '발목을 어디까지 옮길까요?', '파랑은 허벅지','청록은 종아리'
        if i<=16:return '위에서 아래로  ·  순운동학','발목과 노란 점',f'거리 {gap*100:.1f} cm'
        if i<=18:return '이번엔 목표부터 정해요','노란 선은 밑창','노란 점은 발목 목표'
        return '끝에서 거꾸로  ·  역운동학','발목과 목표 사이',f'{gap*100:.1f} cm' if gap>.0005 else '도착'
    if i<=26:
        return {21:('무릎은 어느 쪽으로?', '골반과 발목 고정','무릎 후보는 둘?'),
                22:('골반에서 닿는 범위', '파란 원의 반지름','허벅지 길이'),
                23:('두 원이 만나는 곳','청록은 종아리 길이','빨강과 노랑 두 점'),
                24:('옆에서 보던 다리를 돌려 보면','평면에서는 두 점','공간에서는 원'),
                25:('길이를 그대로 둔 채','노란 원을 따라','무릎 위치가 바뀌어요'),
                26:('무릎이 접힐 쪽을 지정','발목 목표','무릎 방향까지')}[i]
    if i<=33:
        if i<=29:return '높이가 다른 계단','파랑은 아래쪽','청록은 위쪽'
        if i==31:return '더 뻗을 수 없는 다리','허벅지  45 cm','종아리  45 cm'
        if i==33:return '두 발이 닿은 다음','아래쪽은 쭉 펴고','위쪽은 더 굽혀요'
        return '아래쪽 발목과 목표 사이', '다리를 쭉 펴도' if i==30 else '골반을 내리면',f'{gap*100:.1f} cm 부족' if gap>.0005 else '양발이 닿아요'
    if i<=38:
        if i<=36:return ('경사 18도  ·  밑창의 기울기',
          '뒤꿈치 닿음' if abs(other)<.003 else f'뒤꿈치 {other*100:.1f} cm 뜸',
          '발끝 닿음' if abs(gap)<.003 else f'발끝 {abs(gap)*100:.1f} cm 묻힘')
        return '걸음을 옮길 땐', '파랑은 딛는 발', '청록은 내딛는 발'
    assert 39<=i<=44
    if i<=40:return '다리에서 팔로', '길이가 같은 세 마디', '목표는 난간'
    half=int(row['passes'])
    title='손에서 어깨로' if i<=42 else '어깨에서 손으로' if i==43 else f'왕복 {half//2}회 완료'
    return title,f'어깨 오차 {other*1000:.1f} mm',f'손 오차 {gap*1000:.1f} mm'

def grid(c,v,engine):
    i=c['id'];folder=engine['folder'];index=c['views'][v][2]
    row=trace(folder)[index]
    assert i==int(row['id']) and int(row['frame'])==index
    im=plate(folder,index).copy();d=ImageDraw.Draw(im)
    title,a,b=guidance(i,row)
    d.rounded_rectangle((26,9,876,91),radius=22,fill=ink)
    say(d,451,49,title,white,43,821)
    for j,(word,col) in enumerate(((a,BLUE if i in (28,29,37,38) else white),
                                   (b,mint if i in (28,29,37,38) else gold))):
        x=232+438*j
        d.rounded_rectangle((x-209,753,x+209,858),radius=21,fill='#192f49',outline='#335775',width=3)
        say(d,x,804,word,col,38,402)
    return im
