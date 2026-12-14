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


def guidance(i,row):
    t=int(row['tick'])
    chance=float(row['chance'])
    miss=int(row['miss'])
    left=int(row['left'])
    win=int(row['win'])
    if i<=6:
        title={3:'꺼낸 표를 제자리에',4:'금색 별은 한 장뿐',5:'돌려놓고 다시 섞어요',6:'네 번 뽑으면 꼭 나올까?'}[i]
        return title,'금색 별 1장','네 장 중 하나'
    if i<=10:
        title={7:'빨간 구슬은 실패예요',8:'세 번 놓친 뒤에도?',9:'이럴 수도 있어요',10:'오래 기다리면 지치겠죠?'}[i]
        return title,f'연속 실패 {miss}회','다음에도 25%'
    if i<=14:
        title={11:'세 번 놓치면 넷째는 별',12:'별을 받으면 처음부터',13:'네 번째 보장  ·  천장',14:'별 하나에 걸리는 평균 횟수'}[i]
        if i==14:return title,'원래 4회','보장하면 약 2.73회'
        if i==13:return title,'세 번 실패 뒤','네 번째 100%'
        if i==12 and miss==3:return title,'넷째에 별 획득','다시 시작해요'
        if i==11 and win:return title,'네 번째','별 획득'
        return title,f'연속 실패 {miss}회','다음은 보장' if miss==3 else '세 번 놓치면 보장'
    if i<=22:
        title={19:'뽑은 표는 밖에 둬요',20:'안에 남은 표만 보세요',21:'꽝 하나를 더 빼면?',22:'마지막에 별만 남아요'}[i]
        return title,f'남은 표 {left}장',f'{left}장 중에 별 1장' if left>1 else '지금 뽑으면 100%'
    if i==23:
        return '모두 쓴 뒤에만 다시 채워요',f'남은 표 {left}장',('첫 묶음' if t<=34 else '비었어요') if t<57 else '새 묶음'
    if i==24:return '한 묶음씩 섞는 셔플 백','한 묶음 4장','별은 한 번'
    if i==25:return '묶음의 시작과 끝을 볼게요','네 장에 별 하나','항상 넷째까지?'
    if i in (26,27,28):
        title={26:'첫 묶음의 별은 첫 장',27:'다음 별은 마지막 장',28:'가운데서 꽝만 세어 봐요'}[i]
        return title,'첫 묶음' if i!=28 else '양쪽 세 장씩','다음 묶음' if i!=28 else f'연속 실패 {miss}회'
    if i<=34:
        title={31:'구슬이 금색 안에 들면 성공',32:'처음은 100칸에 8칸 조금 더',33:'한 번씩 더 놓칠 때마다',34:'성공 뒤엔 처음 크기로'}[i]
        position='처음' if i<=32 else '두 번 실패' if i==33 and t>=65 else '첫 실패' if i==33 and t>=18 else '첫 기회'
        if i==34:position='별 획득' if win else '새 시작' if t>=54 else '세 번째'
        return title,position,f'금색 {chance:.2%}'
    if i in (35,36,39,40,41):
        title={35:'둘 다 25%로 시작하면?',36:'파랑만 갈수록 유리해요',39:'평균을 같게 맞추는 실험',40:'빨강은 매번 25%',41:'파랑의 첫 기회를 낮춰요'}[i]
        return title,'빨강 25%',f'파랑 {chance:.2%}'
    if i<=45:
        title={42:'구슬 하나가 한 사람이에요',43:'16명 중 12명이 실패해요',44:'남은 12명 중 3명은 성공',45:'두 번째에 처음 성공한 비율'}[i]
        return title,('아직 ' if i>42 else '처음 ')+f'{left}명','3 / 16 = 18.75%' if i>=44 and left==9 else f'성공 {win}명'
    if i==46:return '처음 별을 받은 순서','빨강  ·  고정','파랑  ·  실패 보정'
    if i in (47,48):
        return '여덟 번 모두 놓친 비율','빨강 10.01%','파랑 1.39%' if i==48 else '9번째 이후 합계'
    if i==49:return '파랑은 셋째와 넷째에 집중','막대가 높을수록','첫 성공이 많아요'
    if i==50:return '처음 별을 받는 순서별 비율','가로  ·  뽑은 횟수','세로  ·  최고 25%'
    if i==51:return '지금까지 못 받았다면 다음은?','빨강  ·  매번 25%','파랑  ·  최대 100%'
    if i==52:return '각 횟수에 그 비율을 곱해요','둘째  ·  2 × 3/16','다른 횟수도 더해요'
    if i==53:return '별 하나까지 걸리는 평균 횟수','빨강 4회','파랑 4회'
    raise ValueError(i)


def guide(d,i,row):
    if i in (31,32,33,34):
        say(d,117,551,'0',white,30,70)
        say(d,789,551,'100%',white,29,116)
    if i in (35,36,39,40,41,53):
        say(d,209,267,'빨강  ·  고정',white,38,309)
        say(d,252,452,'파랑  ·  실패하면 증가',white,36,381)
    if i in (42,43,44,45):
        say(d,653,221,'첫 뽑기에 성공',gold,35,288)
        say(d,653,442,'두 번째에 성공',gold,35,329)
        if i==45:say(d,451,708,'3/4 × 1/4 = 3/16',white,48)
    if 46<=i<=52:
        line=i==51
        for k in range(12 if line else 13):
            x=round(451+(-408+68*k+(34 if line else 0))*902/1080)
            say(d,x,666,str(k+1) if k<12 else '13+',white,n=29,w=58)
        if i in (47,48):
            say(d,569,163,'확대  ·  한 줄이 12%',gold,32,w=393)
            say(d,241,268,'빨강',white,39,w=139)
            say(d,241,343,'파랑',white,39,w=139)
        elif line:
            say(d,205,170,'위쪽 100%',gold,32,w=295)
        else:
            say(d,608,160,'위쪽 눈금 25%',white,32,w=365)
        if i!=51:say(d,451,753,'13+는 13번째 이후를 합한 값',mint,34,w=797)
        else:say(d,451,753,'조건부 확률  ·  계속 실패한 경우',mint,34,w=797)

def grid(c,v,engine):
    i=c['id'];folder=engine['folder'];index=c['views'][v][2]
    row=trace(folder)[index]
    assert i==int(row['id']) and int(row['frame'])==index
    im=plate(folder,index).copy();d=ImageDraw.Draw(im)
    guide(d,i,row)
    title,a,b=guidance(i,row)
    d.rounded_rectangle((26,5,876,74 if i<=6 else 91),radius=22,fill=ink)
    say(d,451,38 if i<=6 else 49,title,white,41,821)
    for j,(word,col) in enumerate(((a,white),
                                   (b,gold))):
        x=232+438*j
        d.rounded_rectangle((x-209,828,x+209,897),radius=21,fill='#192f49',outline='#335775',width=3)
        say(d,x,861,word,col,36,402)
    return im
