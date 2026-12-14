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


from score060 import pose,VIEWS
def tag(d,x,y,title,color,w=400,n=36):
    left=x-w//2
    d.rounded_rectangle((left,y-26,left+w,y+26),12,fill=ink)
    say(d,x,y,title,color,n,w-16)

titles={3: '어제 상자에서 뭐가 나왔죠?', 4: '같은 보상을 다시 받으려면?', 5: '진열대에서 숫자 하나를 골라요', 6: '그 자리에 있는 물건을 꺼내요', 7: '어떤 규칙으로 고를까요?', 10: '계산을 어디서 시작할까요?', 11: '구슬 하나를 놓고 시작해요', 12: '두 배로 늘려요', 13: '다섯이 넘으면 어떻게 할까요?', 14: '다음 수도 두 배로 늘려요', 15: '네 개를 두 배로 늘려요', 16: '다섯 개를 빼면 몇 개 남죠?', 17: '첫 번째로 뽑은 수를 보세요', 18: '두 번째 칸에 있던 보석이에요', 19: '다음은 네 번째 칸이에요', 20: '네 번째 칸에 있던 왕관이에요', 21: '같은 숫자로 다시 출발해요', 22: '두 줄의 순서를 비교해 보세요', 25: '시작 숫자를 시계로 정한다면?', 26: '둘이 동시에 멈춰요', 27: '맨 위 숫자를 읽어 보세요', 28: '오른쪽만 더 돌리면?', 29: '시작 숫자가 달라졌어요', 30: '첫 상자부터 비교해 보세요', 31: '포켓몬 에메랄드의 경우는?', 32: '시작은 같아요', 33: '기다리는 동안 계산이 진행돼요', 34: '언제 만나게 될까요?', 35: '만난 순간에 따라 색이 달라질 수도!', 36: '다음 세대는 날짜와 시각도 봐요', 37: '시작하기까지의 시간도 달라요', 40: '같은 수에서 시작했는데…', 41: '왕관은 어디로 갔을까요?', 42: '첫 뽑기까지는 같아요', 43: '반짝일 위치도 뽑아 볼까요?', 44: '네 번째 칸을 효과가 썼어요', 45: '다음 상자는 무엇을 받죠?', 46: '왕관을 지킬 방법이 있을까요?', 47: '계산을 두 줄로 나눠요', 48: '이번에는 아래에서만 뽑아요', 49: '위쪽엔 여전히 보석 하나예요', 50: '위쪽에서 한 번 더 뽑아요', 53: '목록을 바꾸면 어떻게 될까요?', 54: '사과와 왕관만 바꿔 볼게요', 55: '뽑은 숫자는 그대로예요', 56: '같은 번호에서 사과가 나와요', 57: '발라트로도 용도별로 나눠요', 58: '뽑을 때의 목록도 중요해요', 59: '기록을 단축하려면?', 60: '왕관을 찾을 수 있는 길은?', 61: '중간에 한 번 더 뽑았다면?', 62: '처음 숫자만 알아도 될까요?', 63: '첫 팩을 다시 열어 볼까요?'}
assert set(titles)==set(VIEWS)
def guide(d,s):
    i=s['id'];v=s['view'];u=s['u'];k=s['cursor']
    tag(d,451,48,titles[i],white,874,40)
    if v in (1,8):
        if i<5:
            say(d,451,138,'보물 뽑기 실험',mint,39)
            return ('어제의 보상','왕관' if i>3 or u>.5 else '무엇일까요?')
        say(d,451,135,'위치는 바뀌어도 번호는 제자리' if v==8 else '각 칸에는 보물 하나씩',mint,37)
        if i==54:return ('움직이는 보물','고정된 번호')
        if i==55:return ('같은 규칙','선택한 번호  4')
        if i==57:return ('우리 실험','상자와 반짝임')
        if i==58:return ('고를 수 있는 목록','4번은 사과')
        if i>=56:return ('선택한 번호  4','사과')
        if i==5:return ('번호를 먼저 선택','선택한 번호  4')
        return ('선택한 번호  4','왕관')
    if v==2:
        say(d,451,132,'네 칸짜리 뽑기 실험',mint,36)
        if i<12:return ('출발 숫자','1')
        if i==13:return ('5를 넘으면','5를 빼요')
        if i==15:return ('4 × 2',f"구슬  {s['counters']}개")
        if i==16:return ('8에서 5 빼기',f"남은 구슬  {s['counters']}개")
        return ('두 배로',f"구슬  {s['counters']}개")
    if v==4:
        say(d,451,465,'첫 번째 보상' if i==30 else '멈춘 칸이 출발 숫자',mint,38)
        if i==30:return ('왼쪽  보석','오른쪽  왕관')
        if i>=27:return ('왼쪽  1',f"오른쪽  {s['seed']}")
        return ('왼쪽 시계','오른쪽 시계')
    if v==5:
        say(d,451,454,('계산이 진행된 순서' if i<35 else '색 차이를 보여 주는 예') if i<36 else '달력과 시계',mint,36)
        if i>=36:return ('날짜와 시각','기다린 시간')
        return ('처음 값은 고정','만난 순간은 다름' if i>=34 else '계속 진행')
    labels={3:('처음 출발','같은 수로 재출발'),6:('상자만 두 번','상자와 효과가 한 줄'),7:('보물 전용','효과 전용'),9:('원래 가려던 길','한 번 더 뽑은 길')}
    a,b=labels[v]
    if i==46:a,b='왕관이 나올 차례','반짝임이 끼어들면?'
    say(d,451,148,a,mint,37)
    say(d,451,465,b,white,37)
    if v==3:
        if i in (17,19):return ('첫 번째 뽑기','2번') if i==17 else ('두 번째 뽑기','4번')
        if i<=20:return ('첫 번째 상자','보석') if i<19 else ('두 번째 상자','왕관')
        return ('같은 수로 출발','둘 다 보석과 왕관' if k==2 else '다시 뽑기')
    if v==7:
        if i==46:return ('왕관 자리','어떻게 지킬까요?')
        if i==49:return ('위쪽은 그대로','2번  보석')
        return [('보상과 효과','분리'),('보물의 첫 수','2번  보석'),('효과의 첫 수','2번  반짝임'),('보물의 다음 수','4번  왕관')][k]
    if v==9 and i>=62:return ('계산한 순서','뽑을 때의 목록')
    return [('시작 숫자  1','같은 조건'),('2번  보석','다음은 뭘까요?'),('4번  반짝임','왕관 자리 사용'),('3번  진주','다음 보상 변경')][k]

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
