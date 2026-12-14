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


from score054 import TICKS, pose, expected

def guidance(i,row):
    s=pose(i,int(row['tick']))
    view=s['view']
    colors=expected(s)
    def percent(k):
        return round(100*colors[k][0])
    if view==1:
        title={3:'등불을 하나씩 켜 볼게요',4:'두 빛이 만나는 곳',5:'세 빛이 만나는 곳'}[i]
        return title,('빨강' if i==3 else '빨강 + 초록' if i==4 else '노랑 + 파랑'),('검은 바탕' if i==3 else '노랑' if i==4 else '가운데 흰색')
    if view==2:
        title={6:'한 점을 확대하면?',7:'세 가지 색의 양으로 표시해요',8:'한 칸은 10  ·  최대 100'}[i]
        return title,('확대한 점' if i==6 else '빨강 · 초록 · 파랑'),('오른쪽에 표시' if i==6 else '20 · 40 · 60')
    if view==3:
        title={9:'이번엔 어두운 벽을 볼게요',10:'빨강에 40을 더하면?',11:'세 색을 따로 더해요',12:'가산 블렌딩'}[i]
        return title, ('벽의 빨강 20' if i==9 else f'20 + {percent(0)-20} = {percent(0)}' if i==10 else '초록  30 + 30'),('벽의 파랑 40' if i==9 else '빨강만 볼게요' if i==10 else '파랑  40 + 20')
    if view==4:
        title={16:'빛은 그대로  ·  오른쪽 벽만 밝게',17:'90에 40을 더할 수 있을까?',18:'이 실험의 상한은 100',19:'벽과 불빛의 차이를 보세요'}[i]
        back=round(100*s['panels'][1]['back'])
        if i==19:return title,'차이  60 - 20 = 40','차이  100 - 90 = 10'
        if i==18:return title,'20 + 40 = 60','130 → 100'
        return title,'벽 20  ·  빛 40',f'벽 {back}  ·  빛 40'
    if view==5:
        title={20:'더할 때와 반투명하게 덮을 때',21:'벽도 절반  ·  불빛도 절반',22:'두 값의 절반씩을 더해요',23:'오른쪽은 벽보다 어두워요'}[i]
        if i==21:return title,'더하면 100','90과 40을 반씩'
        if i==22:return title,'더하면 100','45 + 20 = 65'
        return title,'더하면 100',f'덮은 곳  {percent(1)}'
    if view==6:
        title={26:'그대로 두면 흐린 경계',27:'오른쪽에만 테두리 추가',28:'테두리만 어둡게 했어요'}[i]
        return title,'가운데 100','가운데 100'
    if view==7:
        title={29:'흰 판에 색 필터를 겹치면?',30:'청록 필터 한 장',31:'초록과 파랑만 통과해요',32:'필터마다 막는 색이 달라요',33:'세 필터가 만나는 곳'}[i]
        if i==29:return title,'왼쪽부터','필터 세 장'
        if i<32:return title,'청록 필터','빨강 차단'
        if i==32:return title,'자홍  ·  초록 차단','노랑  ·  파랑 차단'
        return title,'세 색 모두 차단','가운데 검정'
    if view==8:
        title={34:'세 색을 각각 절반만 통과',35:'밝은 벽 위의 그림자',36:'곱하기 블렌딩'}[i]
        return title,'벽 90',f'원 안쪽 {percent(0)}' if i==34 else '90 × 0.5 = 45'
    if view==9:
        title={41:'같은 그림자를 두 벽에',42:'밝은 쪽은 45만큼 감소',43:'어두운 쪽은 10만큼 감소',44:'비율은 같아도 차이는 달라요'}[i]
        if i==44:return title,'차이 45','차이 10'
        return title,f'90 → {percent(0)}',f'20 → {percent(1)}'
    if view==10:
        title={45:'남은 만큼만 채우면?',46:'90에서 100까지  ·  빈자리 10',47:'10의 40%는 4',48:'스크린  ·  빈자리 일부만 채워요'}[i]
        return title,'더하면 100','벽 90' if i<47 else f'90 + {percent(1)-90} = {percent(1)}'
    if view==11:
        title={49:'반투명 합성  ·  비율 바꾸기',50:'벽에서 불빛으로',51:'절반씩 섞어서 가운데로'}[i]
        return title,f"불빛 비율  {s['panels'][0]['alpha']:.0%}",f'원 안쪽  {percent(0)}'
    raise ValueError(i)

def guide(d,i,row):
    view=int(row['view'])
    if view in (1,7):
        for j,name in enumerate(('빨강','초록','파랑') if view==1 else ('청록','자홍','노랑')):
            x=253+198*j
            d.rounded_rectangle((x-61,100,x+61,151),14,fill=ink)
            say(d,x,125,name,white,34,120)
    if view in (2,3):
        rgb=expected(pose(i,int(row['tick'])))[0]
        for j,(title,col) in enumerate(zip(('빨강','초록','파랑'),('#ff968a',mint,'#94c4ff'))):
            x=486+j*125
            say(d,x,666,title,col,35,113)
            if i>=8:say(d,x,723,str(round(rgb[j]*100)),white,39,105)
        if i in (8,9,10,11,12):say(d,485,215,'100',white,35,110)
    if view in (4,5,6,9,10):
        labels={4:('어두운 벽','밝히는 벽' if i==16 else '밝은 벽'),5:('더하기','반투명'),6:('비교 기준','테두리 실험'),9:('밝은 벽','어두운 벽'),10:('더하기','스크린')}
        for j,label in enumerate(labels[view]):
            x=246+410*j
            d.rounded_rectangle((x-136,102,x+136,158),13,fill=ink)
            say(d,x,130,label,white,35,265)
    if view==10:
        say(d,451,759,'아래 눈금은 90부터 100까지',mint,36,784)
    if view==11:
        say(d,155,753,'벽',white,36,158)
        say(d,745,753,'불빛',gold,36,158)

def grid(c,v,engine):
    i=c['id'];folder=engine['folder'];index=c['views'][v][2]
    row=trace(folder)[index]
    assert i==int(row['id']) and int(row['frame'])==index
    im=plate(folder,index).copy();d=ImageDraw.Draw(im)
    guide(d,i,row)
    title,a,b=guidance(i,row)
    d.rounded_rectangle((26,5,876,88),radius=22,fill=ink)
    say(d,451,46,title,white,41,821)
    for j,(word,col) in enumerate(((a,white),
                                   (b,gold))):
        x=232+438*j
        d.rounded_rectangle((x-209,828,x+209,897),radius=21,fill='#192f49',outline='#335775',width=3)
        say(d,x,861,word,col,36,402)
    return im
