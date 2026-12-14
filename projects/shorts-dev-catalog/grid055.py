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


from score055 import pose
palette=['#ffc650','#53e7a5','#65e5ff','#ff957f','#cfafff','#56efe4']
names=['등속','양 끝을 천천히','더 부드럽게','반동','가운데를 빠르게','베지에']
titles={3: '두 상자를 동시에 열면?', 4: '왼쪽은 속도가 일정해요', 5: '오른쪽은 끝에서 천천히', 6: '둘 다 같은 순간에 도착해요', 7: '끝에서 튕긴다면?', 8: '어떤 움직임이 눈에 띄나요?', 11: '뚜껑 끝에 점을 찍었어요', 12: '가로는 시간  ·  세로는 열린 정도', 13: '같은 시간 간격 네 칸', 14: '같은 각도씩 열면 직선', 15: '마지막 칸까지 같은 속도', 16: '끝에서 조금만 움직이려면?', 17: '첫 칸도 조금만 열어요', 18: '평평한 순간에는 속도가 0', 19: '처음과 끝의 기울기를 0으로', 20: '스무드스텝  ·  양 끝에서 천천히', 23: '출발하는 순간의 차이', 24: '얼마나 빨리 속도가 붙을까?', 25: '속도가 바뀌는 빠르기', 26: '오른쪽은 양 끝 가속도도 0', 27: '첫 칸까지 얼마나 열릴까?', 28: '같은 시간에 오른쪽이 덜 열려요', 29: '오른쪽은 스무더스텝', 32: '반동으로 눈길을 끌어 볼까요?', 33: '위는 공의 높이  ·  아래는 떨어진 비율', 34: '처음 높이의 4분의 1까지', 35: '한 번 더 튀면 처음의 16분의 1', 36: '점점 작아지는 포물선', 37: '공이 닿을 때마다 활짝', 38: '공이 올라가면 뚜껑은 내려가요', 39: '바운스  ·  점점 작은 반동', 42: '가운데를 빠르게 지나가려면?', 43: '앞 절반과 뒤 절반을 따로', 44: '가운데가 가장 가파른 보라색 선', 45: '같은 위치에서 속도를 비교해요', 46: '이즈 인 아웃 큐빅', 47: '다른 곡선으로 맞춰 볼게요', 48: '청록색 손잡이 두 개를 보세요', 49: '양 끝은 고정하고 손잡이만 이동', 50: '첫 칸에서는 얼마나 다를까?'}

def tag(d,x,y,title,color,w=332,n=34):
    left=x-w//2
    d.rounded_rectangle((left,y-24,left+w,y+24),13,fill=ink)
    say(d,x,y,title,color,n,w-10)

def unit(amount):
    return f'{100*amount:.0f}%'

def guide(d,s):
    i=s['id'];v=s['view'];modes=s['modes'];op=s['open']
    d.rounded_rectangle((26,5,876,88),radius=22,fill=ink)
    say(d,451,46,titles[i],white,40,828)
    if i==8:
        for j,m in enumerate(modes):
            tag(d,243+416*(j%2),128+320*(j//2),names[m],palette[m])
        say(d,451,765,'같은 시간에 열리는 모양을 비교해요',mint,35)
        return ('시간  '+unit(s['elapsed']), '각도  0° ~ 90°')
    if len(modes)==2:
        for j,m in enumerate(modes):
            title=names[m]
            if v==5:title=['3차 곡선','5차 곡선'][j]
            if v==9 and not j:title='목표 곡선'
            tag(d,257+388*j,128,title,palette[m])
    if v==6:
        tag(d,450,122,'공의 높이',white)
    if v==7:
        tag(d,240,128,'뚜껑이 열린 정도',palette[3])
        tag(d,652,128,'공의 높이',white)
    say(d,79,498,'100%',white,32,124)
    say(d,79,700,'0%',white,32,124)
    say(d,79,582,'낙하' if v==6 else '열림',mint,35,124)
    if i==50:
        # Zoom the same one-percentage-point interval for both curves.
        for x,color,y in zip((249,656),(palette[4],palette[5]),op,strict=True):
            a=x-139;extent=round((100*y-6)*278)
            assert 0<extent<=278
            d.rectangle((a,730,a+278,752),fill=ink)
            d.rectangle((a,730,a+extent,752),fill=color)
        say(d,451,787,'두 막대 모두 6%부터 7%까지만 확대',white,33)
        return tuple(f'{t}  {100*y:.2f}%'for t,y in zip(('목표','베지에'),op,strict=True))
    if i==45:
        say(d,451,764,'가운데 흰 선  ·  순간 속도',white,35)
        return ('등속  1배','보라  3배')
    say(d,451,767,'시작           시간  '+unit(s['elapsed'])+'           끝',white,35)
    if v in (6,7):
        return ('공 높이  '+unit(1-op[0]),('낙하  'if v==6 else '열림  ')+unit(op[0]))
    if len(modes)==2:
        return ('왼쪽  '+unit(op[0]),'오른쪽  '+unit(op[1]))
    return ('열림  '+unit(op[0]),f'각도  {op[0]*90:.1f}°')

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
