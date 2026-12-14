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


from score058 import pose,VIEWS
def tag(d,x,y,title,color,w=400,n=36):
    left=x-w//2
    d.rounded_rectangle((left,y-26,left+w,y+26),12,fill=ink)
    say(d,x,y,title,color,n,w-16)

titles={
 4:'출발은 초록 칸이에요',5:'한 박자마다 위로 한 줄',6:'왼쪽을 누르면 왼쪽 위로',
 7:'오른쪽을 누르면 오른쪽 위로',8:'다섯 번을 순서대로 적어요',
 11:'도착한 곳만 보면 순서도 알까요?',12:'다섯 칸을 처음부터 읽어요',13:'왼쪽 두 번을 읽어요',
 14:'셋째 칸에서 오른쪽으로',15:'다시 왼쪽으로 두 번',16:'처음보다 왼쪽으로 세 칸',
 19:'두 번째와 세 번째를 바꿔요',20:'둘째 박자에서 얼마나 벌어질까요?',21:'세 번째 박자에서 다시 만나요',
 22:'같은 박자에 같은 칸에 도착',23:'둘째 박자에 갈라진 길을 보세요',24:'순서가 달라지면 길도 달라져요',
 25:'기록은 어떻게 움직임이 될까요?',26:'위에는 할 일이 있어요',27:'아래에는 누른 방향이 있어요',
 28:'첫 번째 할 일을 보세요',29:'첫 칸은 왼쪽이에요',30:'읽은 방향으로 옮겨요',
 33:'출발점과 길도 같아야 해요',34:'같은 조건에서 다시 달려요',35:'차 대신 전구에 연결하면?',
 36:'같은 기록을 다르게 읽을게요',37:'왼쪽이면 전구를 꺼요',38:'오른쪽이면 전구를 켜요',39:'몇 번째 불이 켜질까요?',
 40:'윗줄을 왼쪽부터 읽어요',41:'오른쪽을 한 박자 당겨 볼게요',42:'아래쪽은 두 번째가 켜져요',
 43:'둘째와 셋째가 바뀌었어요',44:'두 줄 모두 같은 규칙이에요',
 45:'다음에 할 일을 어떻게 찾죠?',46:'노란 테두리가 할 일을 가리켜요',47:'명령 위치를 가리키는 책갈피',
 48:'아래는 몇 번째 방향일까요?',49:'파란 테두리가 기록의 위치예요',
 50:'실제 시연에서는 어땠을까요?',51:'새 명령까지 실행한 사례예요',52:'여기서는 두 동작만 준비했어요',
 55:'불빛 하나로 방향이 보이나요?',56:'위에서부터 한 줄씩 채워요',57:'가운데 다섯 개가 모두 켜져요',
 58:'화살촉이 보이나요?',59:'한 칸마다 한 박자가 걸려요',
 60:'이번엔 다섯 줄을 함께 읽어요',61:'한 열을 한꺼번에 채워요',62:'어느 쪽으로 향하나요?',63:'그림은 같고 박자만 줄었어요'
}
assert set(titles)==set(VIEWS)

def guide(d,s):
    i=s['id'];v=s['view']
    tag(d,451,48,titles[i],white,874,40)
    k=s['index']
    if v in (1,2,3,4) or i in (33,34):
        p=s['travel']
        done=min(5,int(p))
        if v==3:
            say(d,249,130,'세 번째에 오른쪽',cyan,36,410)
            say(d,653,130,'두 번째에 오른쪽',gold,36,410)
            return tuple(f"왼쪽  {abs(path[done])}칸" if path[done] else '출발한 열' for path in (s['pathA'],s['pathB']))
        if v==4:
            say(d,451,131,'노랑  할 일     ·     파랑  누른 방향',mint,36)
            say(d,305,234,'한 칸 읽기',white,36,232)
            say(d,597,234,'차 옮기기',white,36,232)
            return ('첫째 칸' if k>=0 else '누른 방향','왼쪽' if i>=29 else '다섯 칸')
        say(d,451,125,'주황 칸  도착     ·     초록 칸  출발' if i>=8 else '초록 칸부터  ·  대각선으로 이동',mint,34)
        if i<6:return ('출발 준비','위로 한 줄')
        if i==11:
            say(d,451,728,'출발과 도착만 남겨 봤어요',white,36)
            return ('도착한 모습','입력 기록은 ?')
        lane=s['pathA'][done]
        return (f'{done}박자 지남','출발한 열' if lane==0 else f'왼쪽  {-lane}칸')
    if v==5:
        if i in (37,38):
            say(d,451,122,'규칙을 한 개만 시험해요',mint,36)
            say(d,451,324,'다섯 칸의 기록',white,34)
        else:
            say(d,451,165,'아래 전구와 위 화살표가 한 쌍이에요',mint,36)
            say(d,451,287,'누른 방향',white,36)
        say(d,451,645,'불이 들어올 자리',white,36)
        return ('왼쪽  끄기','오른쪽  켜기')
    if v==6:
        say(d,451,174,'오른쪽은 몇 번째였죠?' if i==40 and s['lamps'][2]!=1 else '오른쪽을 세 번째에 눌러요',cyan,36)
        say(d,451,475,'다른 순서도 시험해 볼게요' if i<=41 else '오른쪽을 두 번째에 눌러요',gold,36)
        return ('위  셋째' if s['lamps'][2]==1 else '위  읽는 중','아래  둘째' if s['lamps'][6]==1 else '아래  다음 차례')
    if v==7:
        say(d,451,130,'프로그램 카운터' if i==47 else '위쪽에서 다음 할 일을 찾아요' if i in (45,46) else '위  명령 위치    ·    아래  입력 위치' if i<50 else '입력과 명령을 구분하는 모형',mint,36)
        say(d,305,234,'한 칸 읽기',white,36,232)
        say(d,597,234,'불빛 결정',white,36,232)
        say(d,451,682,'시간의 오카리나  ·  2022년 공개 시연' if i in (50,51) else '파랑  ·  기록에서 읽는 칸',white,35)
        if i in (50,51):
            say(d,451,760,'무엇이 달랐을까요?' if i==50 else '게임 밖에서 준비한 새 명령도 실행',gold,36)
        return ('위  할 일','아래  몇 번째?' if i==48 else f'아래  {k+1}번째 칸')
    slow=v==8
    say(d,451,131,'불빛 한 개' if i==55 else '왼쪽부터 한 칸씩' if slow else '다섯 줄에 하나씩  ·  동시에 다섯 개',mint,36)
    if i==55:return ('전구  1개','방향은 아직?')
    return (f"{s['count']} / {25 if slow else 5}박자",f"켜진 불빛  {s['lit']}개")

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
