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


from score059 import pose,VIEWS
def tag(d,x,y,title,color,w=400,n=36):
    left=x-w//2
    d.rounded_rectangle((left,y-26,left+w,y+26),12,fill=ink)
    say(d,x,y,title,color,n,w-16)

titles={3: '종이에 진행 상황을 적는다고요?', 4: '나중에 같은 종이로 이어 가요', 5: '캐슬바니아 II  ·  미국판', 6: '게임 오버 뒤의 두 선택지', 7: '지금 바로 계속할까요?', 8: '암호를 적어 둘까요?', 11: '전원을 꺼도 뭐가 남을까요?', 12: '젤다의 전설  ·  미국판', 13: '배터리가 기록을 지켜 줘요', 14: '종이에는 그대로 남아요', 15: '캐슬바니아 II  ·  암호로 재개', 16: '다시 출발하는 곳은 같아요', 19: '섬 번호부터 찾아볼까요?', 20: '광산에서 광석을 모았어요', 21: '사과도 모아 뒀어요', 22: '무엇을 적을까요?', 23: '첫 칸에 섬 번호를 적어요', 24: '다음엔 사과 수를 적어요', 25: '두 숫자로 어디까지 되돌릴까요?', 26: '다시 시작해 볼게요', 27: '첫 숫자로 섬을 찾아요', 28: '광산이었는지도 알 수 있나요?', 29: '어디에서 시작하면 좋을까요?', 30: '둘째 숫자만큼 사과가 돌아와요', 31: '광석은 어디 갔을까요?', 32: '두 칸에 광석 수는 없었어요', 35: '종이가 두 장이라면?', 36: '셋째 칸은 종이 번호예요', 37: '앞의 세 숫자를 더하면?', 38: '왼쪽부터 더해 봐요', 39: '합의 끝자리만 옮겨 적어요', 40: '사과 7개로 한 번 더 해 볼까요?', 41: '이번엔 두 번째 종이예요', 42: '마지막 숫자도 달라져요', 43: '앞 두 칸을 비교해 보세요', 44: '둘 다 같은 결과가 나와요', 45: '섬과 사과 수는 그대로예요', 46: '사과 수를 잘못 베꼈어요', 47: '방금 쓴 숫자로 더해 봐요', 48: '종이에 남은 숫자는요?', 49: '합이 다르면 다시 확인해요', 52: '섬과 사과의 자리를 바꿔요', 53: '더하는 순서가 달라졌어요', 54: '다시 더해 보면?', 55: '몇 번째 섬으로 왔을까요?', 56: '사과 수도 바뀌었어요', 57: '합은 맞아도 결과는 달라요', 58: '친구에게 첫 종이를 줘요', 59: '첫 두 칸에 어떤 뜻이 있었죠?', 60: '섬과 사과가 돌아와요', 61: '광석도 돌려받을 수 있을까요?', 62: '빈칸에는 무엇을 적을까요?'}
assert set(titles)==set(VIEWS)
def guide(d,s):
    i=s['id'];v=s['view']
    tag(d,451,48,titles[i],white,874,40)
    if v<=2:
        if v==1:
            say(d,451,130,'두 방법을 나눠 본 모형',mint,36)
            say(d,239,718,'바로 계속',gold if i==7 else white,36)
            say(d,663,718,'암호 받기',gold if i==8 else white,36)
            return ('게임 안에서','종이에 적기')
        say(d,451,132,'전원 꺼짐' if i>=15 or i==14 and s['u']>=.3 else '전원 켜짐',mint,36)
        say(d,239,718,'게임 팩',white,36)
        say(d,663,718,'종이',white,36)
        if i==15:return ('남는 정보','물건과 시간')
        if i==16:return ('다시 시작','조바 마을')
        return ('배터리로 보존','글자로 보존')
    if v in (3,4,9) or i>=55:
        show=s['island']>0
        if show:
            say(d,149,192,'섬 번호',mint,33,190)
            if i!=23:tag(d,291,480 if i==29 else 434,'선착장',gold if v!=3 else white,177,32)
            if i!=23:tag(d,585,480 if i==29 else 434,'광산',gold if v==3 else white,165,32)
        elif i==26:
            tag(d,451,324,'섬 안의 어느 곳일까요?',white,634,41)
        elif i in (58,59):
            tag(d,451,313,'2518    ·    첫 번째 종이' if i==58 else '두 칸의 뜻을 떠올려 봐요',mint,686,35)
            say(d,305,409,'나',white,40)
            say(d,456,409,'→',gold,49)
            say(d,599,409,'친구',white,40)
        if i in (19,20,21,22):return (f"사과   {s['apples']}개",f"광석   {s['ore']}개")
        if i in (23,24,25,26,27,28,29):return ('왼쪽  섬 번호','오른쪽  사과 수')
        if i in (30,31,32,60,61,62):return (f"사과   {s['apples']}개",'광석 수 추가' if i==62 else '광석  0개')
        if i in (58,59):return ('원래 종이','첫 두 칸')
        return (f"섬 번호   {s['island']}",f"사과   {s['apples']}개")
    if v==6:
        say(d,451,156,'첫째 장    ·    2 + 5 + 1 = 8',white,39)
        say(d,451,418,'둘째 장    ·    2 + 5 + 2' + (' = 9' if s['count']==4 else ''),gold,39)
        if i<44:return ('앞 두 칸  진행','뒤 두 칸  구분과 확인')
        return ('같은 섬 번호','같은 사과 수')
    for j,label in enumerate(['섬','사과','종이','확인']):
        say(d,round((280.5+j*173)*902/1080),149,label,mint,36,130)
    if i in (35,36,46):
        say(d,451,460,'아래는 원래 종이' if i==46 else '아래는 두 번째 종이',white,35)
        if i==46:return ('아래  원래 값','위  옮겨 적은 값')
        return ('셋째  종이 번호','넷째  확인')
    if i==37 or i==52:
        say(d,451,635,'2 + 5 + 1 = ?' if i==37 else '합이 달라질까요?',white,51)
        return ('앞 세 숫자','더해 보기')
    if v==7:
        say(d,431,461,'다시 더한 값',white,37)
        return ('새 합  9' if i>47 or s['u']>=.46 else '2 + 6 + 1','적힌 값  8' if i>=48 else '끝칸과 대조')
    if i==40:return ('합은  10','끝자리  0')
    if i==38:return ('앞 세 숫자의 합','2 + 5 + 1')
    if v==8:return ('5 + 2 + 1','합은 여전히  8' if i>=54 else '순서만 바뀌었어요')
    return ('앞 세 숫자의 합','끝자리  8')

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
