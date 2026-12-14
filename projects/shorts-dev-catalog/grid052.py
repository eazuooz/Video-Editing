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
    k=int(row['clock'])
    left,right=int(row['left']),int(row['right'])
    if i==4:return '실험 막대로 옮겨 볼게요','빨간 칸이 체력','남은 체력 2'
    if i==5:return '한 줄에 10칸씩 열 줄','한 칸에 1점',f'체력 {left}'
    if i==6:return '한 번에 50씩 줄이면?',f'체력 {left}',('두 번 만에 0' if not left else '첫 번째' if t<59 else '두 번째')
    if i in (9,10,11,12,13,14,15,16):
        titles={9:'오른쪽만 갓 모드를 켜요',10:'50의 20%는 10',11:'한 번에 50 대신 40',12:'두 번 뒤에도 20이 남아요',
                13:'갓 모드를 켜고 한 번 쓰러지면?',14:'2%포인트 증가  ·  최대 80%',15:'50의 22%는 11  →  39만 줄어요',16:'민트색 두 칸이 더 남아요'}
        if i==9:return titles[i],'왼쪽은 끄기','오른쪽은 켜기'
        if i==10:return titles[i],'그대로 50','10을 아껴요'
        if i==13:return titles[i],'처음 저항 20%','다음에는?'
        if i==14:return titles[i],'20%일 때','22%일 때'
        return titles[i],f'{"그대로" if i<13 else "20%"}  ·  체력 {left}',f'{"20%" if i<13 else "22%"}  ·  체력 {right}'
    if i==19:return '별도 실험  ·  달리기 코스','오른쪽으로 달려요','쉬울수록 좋을까?'
    if i==20:return '아무것도 가로막지 않으면?', '그냥 달리기', '장애물 0개'
    if i==21:return '두 개를 붙이면?', '한 번은 넘어요' if k>=60 else '첫 번째로', '두 번째에 걸림' if k==105 else '간격 3 m'
    if i==22:return '넘을 때와 걸릴 때를 나눠요',('잘 넘으면' if t<78 else '계속 걸리면'),('하나 더 놓아요' if t<78 else '하나 빼요')
    if i==23:return '동적 난이도 조절','어떻게 했는지 보고','다음 조건을 변경'
    if 24<=i<=35:
        gap=float(row['progress'])
        dist='나란히' if abs(gap)<.001 else f'{"파랑" if gap>0 else "노랑"}이 {abs(gap):.1f} m 앞'
        clock=f'{k/60:.2f}초'
        if i==24:return '오른쪽으로 함께 달려요','파랑이 앞','노랑이 뒤'
        if i==25:return '하얀 선 한 칸은 1 m','출발 직전',dist
        if i==26:return '둘 다 초속 4 m',clock,dist
        if i==27:return '어떤 방법으로 간격을 좁힐까?', '앞에서 기다리기','뒤에서 따라잡기'
        if i==28:return '노랑에게만 가속 아이템','파랑은 그대로','가속 준비' if int(row['boost']) else '아이템'
        if i in (29,30):return '파랑은 초속 4 m  ·  노랑은 6 m',clock,dist
        if i==31:return '도움 종료  ·  둘 다 초속 4 m',clock,dist
        if i in (32,33):return '이번엔 노랑만 계속 초속 7 m',clock,dist
        if i==34:return '앞서던 파랑도 따라잡혔어요','계속 가속한 결과',dist
        return '러버밴딩  ·  벌어진 거리를 좁혀요','중요한 건','언제 멈출까?'
    if i==37:return '두 장애물 사이 3 m','초속 4 m','한 칸은 1 m'
    if i in (38,39,40,42,44):
        phase={38:'첫 점프부터 1초를 재요',39:'다음 점프를 누를 때는?',40:'같은 조건에서 두 번째 시도',
               42:'이번엔 간격만 5 m',44:'간격은 다시 3 m'}[i]
        elapsed=k-(18 if i==44 else 48)
        # Read the visible jump clock. The failed second command is 45 ticks after the first.
        if int(row['blocked']):return '두 번째 장애물에 걸려요',f'출발 후 {k/60:.2f}초','다시 뛸 수 없어요'
        if elapsed<0:return phase, f'출발 후 {k/60:.2f}초','첫 점프 전'
        if int(row['jumped'])==2:
            return phase, '두 점프 사이 1.25초','두 개 통과' if k>=135 else '다시 뛰어요'
        if elapsed>=45 and i!=42:return '두 번째 입력이 빨랐어요', '0.75초에 눌렀어요','아직 대기 중'
        return phase,f'점프 후 {elapsed/60:.2f}초','다시 뛸 수 있어요' if int(row['ready']) else '1초까지 대기'
    if i==41:return '두 번 실패  ·  간격만 넓혀요','첫 번째는 그대로',f'간격 {float(row["progress"]):.1f} m'
    if i==43:return '출발선만 2 m 앞으로','원래 간격 3 m','다시 올 때 단축'
    if i==45:return '다시 올 때와 넘을 때의 차이','0.5초 빨리 도착','간격은 그대로'
    raise ValueError(i)


def guide(d,i,row):
    if i in (9,10,13,14):
        return
    if i in (11,12,15,16):
        delta=int(row['right'])-int(row['left'])
        if delta>0:
            say(d,451,765,f'오른쪽이 {delta}칸 더 남아요',mint,n=42)
    if i in (38,39,40,42,44) and int(row['jumped']) and not int(row['blocked']):
        say(d,451,749,'노란 막대가 다 차면 다시 뛰어요',mint,n=35)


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
