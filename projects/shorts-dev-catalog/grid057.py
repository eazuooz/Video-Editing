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


from score057 import pose,VIEWS
titles={
 4:'밝기를 높이로 바꾸면?',5:'밝은 점일수록 더 높이',6:'비스듬히 보면 가시밭이에요',
 7:'앞줄의 바로 옆 두 점을 보세요',8:'따로 뽑아 차이가 커요',
 11:'옆 칸과 무엇을 같이 쓸까요?',12:'먼저 큰 칸을 그려요',13:'선이 만난 곳마다 방향 하나',
 14:'방향을 제각각 돌려요',15:'한 번 정하면 그대로 둬요',16:'가운데 두 곳을 같이 써요',
 19:'한가운데 점의 높이를 구해 봐요',20:'꼭짓점에서 점까지 이어요',21:'노란 화살표의 길이는 한 칸',
 22:'오른쪽으로 얼마나 갔죠?',23:'가로로 절반만큼 갔어요',24:'아래쪽은 세지 않아요',25:'여기서는 이 길이가 내적이에요',
 26:'오른쪽 아래에서도 재 볼까요?',27:'노란 화살표는 오른쪽',28:'점은 반대편인 왼쪽',29:'반대라서 마이너스예요',
 30:'나머지 두 곳에서도 재요',31:'양수 세 개와 음수 한 개',32:'네 값으로 높이 하나를 정해요',
 33:'한가운데선 반씩 섞어요',34:'위쪽끼리 절반씩',35:'아래쪽끼리 절반씩',36:'두 줄도 절반씩 섞어요',
 37:'점을 왼쪽으로 옮기면?',38:'내적도 비중도 바뀌어요',39:'끝에서는 비중이 천천히 바뀌어요',
 40:'네 값을 그냥 더한다면?',41:'두 칸 사이로 옮겨요',42:'왼쪽 칸에서 넷을 더해요',
 43:'오른쪽 칸에서 넷을 더해요',44:'파란 점은 하나인데 높이는 둘',
 45:'두 칸이 같이 쓰는 방향만 남겨요',46:'양쪽에서 같은 값이 나와요',
 49:'이번에는 색이 높이예요',50:'옆에서도 같은 계산을 해요',51:'비슷한 높이끼리 이어져요',52:'펄린 노이즈  ·  방향으로 만든 무늬',
 55:'같은 높이 범위로 비교해요',56:'같은 자리에서 한 줄만 잘라요',
 57:'파란 수면을 같은 높이까지',58:'물과 땅의 경계를 세어 봐요',59:'아래쪽도 같은 길이를 재요',
 60:'이웃한 점이 방향을 같이 쓰면?'}
assert set(titles)==set(VIEWS)
def tag(d,x,y,title,color,w=400,n=36):
    left=x-w//2
    d.rounded_rectangle((left,y-26,left+w,y+26),12,fill=ink)
    say(d,x,y,title,color,n,w-16)

def signed(value):
    if abs(value)<.00001:return '0'
    return f"{value:+.2f}".rstrip('0').rstrip('.')


def guide(d,s):
    i=s['id'];v=s['view'];u=s['u']
    tag(d,451,48,titles[i],white,874,41)
    if v==1:
        tag(d,451,110,'점 73 × 73개   ·   높이를 따로 뽑기',mint,800,35)
        return ('어두운 곳  낮게','밝은 곳  높게') if i<7 else ('파란 점  낮아요','주황 점  높아요')
    if v==2:
        msg='선이 만나는 곳을 보세요' if i<13 else '노란 화살표  ·  기준 방향' if i<15 else '왼쪽 위의 색칠한 칸을 보세요'
        say(d,451,121,msg,mint,36)
        say(d,451,786,'옆 칸과 맞닿은 곳을 보세요' if i<13 else '노란 화살표는 한 칸을 줄여 그렸어요',white,34)
        if i<13:return ('큰 격자','6 × 6칸')
        if i==15:return ('왼쪽 위','방향 네 개')
        if i<15:return ('꼭짓점마다','방향 하나')
        return ('파란 칸의 오른쪽','옆 칸의 왼쪽')
    if v in (3,4,5):
        a=s['left'];z=a['dots']
        if i==19:
            msg='가로와 세로가 모두 반 칸'
        elif i<=21:
            msg='파랑  점까지   ·   노랑  기준 방향'
        elif i<=25:
            msg='오른쪽으로 간 거리는 양수'
        elif i<=29:
            msg='이번에도 기준은 오른쪽' if i<=28 else '오른쪽을 기준으로 왼쪽은 음수'
        elif i<=32:
            msg='각 꼭짓점의 기준 방향으로 재요'
        elif i==33:
            msg='가로로 먼저, 세로로 한 번 더'
        elif i<=36:
            msg=['위  (+0.5 + 0.5) ÷ 2 = 0.5','아래  (+0.5 - 0.5) ÷ 2 = 0','두 줄  (0.5 + 0) ÷ 2 = 0.25'][i-34]
        else:
            msg='왼쪽에 가까울수록 왼쪽 비중이 커요'
        tag(d,451,128,msg,mint,868,37)
        if i>=23 and i not in (26,27,28):
            show=[0] if i<26 else [3] if i<30 else range(4)
            for k in show:
                x=151 if k%2==0 else 790
                y=277 if k<2 else 625
                tag(d,x,y,signed(z[k]),mint if z[k]>=0 else orange,184,43)
        if i<=25:
            if i>=24:say(d,451,735,'세로로 반 칸  ×  세로 방향 0  =  0',white,36)
            return ('왼쪽 위에서','오른쪽  +0.5' if i>=23 else '가운데 점까지')
        if i<=29:
            return ('오른쪽 아래에서','왼쪽  -0.5' if i==29 else '가운데 점까지')
        if i<=32:return ('양수  3개','음수  1개')
        if i<=36:
            say(d,451,735,'가로 반씩  ·  세로 반씩',gold,38)
            if i in (34,35):
                y=279 if i==34 else 626
                for x in (151,790):
                    d.rounded_rectangle((x-96,y-33,x+96,y+33),11,outline=gold,width=5)
            if i==36:return ('가운데 높이','0.25')
            return ('위  0.5' if i>=34 else '윗줄 먼저','아래  0' if i==35 else '아랫줄 다음')
        w=a['weights'][0]
        d.rounded_rectangle((140,709,762,736),10,fill='#e89855')
        d.rounded_rectangle((140,709,140+round(622*(1-w)),736),10,fill=cyan)
        say(d,451,777,f"왼쪽  {100-100*w:.1f}%    ·    오른쪽  {100*w:.1f}%",white,36)
        return (f"가로  {s['x']:.2f}칸",f"높이  {a['value']:.3f}")
    if v==6:
        msg='두 칸이 만나는 선을 보세요' if i<=41 else '네 수를 단순히 더한 결과' if i<45 else '양 끝의 비중은 0%  ·  가운데만 반씩'
        tag(d,451,125,msg,mint,860)
        if 42<=i<=44:
            a=s['left']['dots'];b=s['right']['dots']
            for k,z in enumerate([a[0],a[1],b[1],a[2],a[3],b[3]]):
                if i==42 and k%3==2 or i==43 and k%3==0:continue
                x=[120,451,781][k%3]
                y=211 if k<3 else 740
                tag(d,x,y,signed(z),mint if z>=0 else orange,186,41)
        if i>=45:
            tag(d,451,210,'+0.5',mint,192,40)
            tag(d,451,704,'0',mint,180,41)
            say(d,451,773,'(0.5 + 0) ÷ 2 = 0.25',gold,38)
        if i<=41:return ('왼쪽 칸','오른쪽 칸')
        if i<45:return ('왼쪽 합  +2' if i!=43 else '왼쪽 칸','오른쪽 합  -1' if i!=42 else '오른쪽 칸')
        return ('왼쪽  0.25','오른쪽  0.25')
    if v==7:
        say(d,451,122,'색으로 표시한 73 × 73개의 높이',white,35)
        return ('파랑  낮은 곳','연노랑  높은 곳')
    assert v==8
    tag(d,451,129,'처음  ·  따로 뽑은 높이',white,803,36)
    tag(d,451,479,'펄린 노이즈  ·  방향을 공유',mint,756,35)
    if i<=56:return ('같은 가로 길이','두 땅의 18번째 줄')
    if i==57:return ('같은 수면','수면 기준  0')
    return (f"처음  {s['countA']}회",f"펄린  {s['countB']}회" if i>=59 else '다음은 아래쪽')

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
