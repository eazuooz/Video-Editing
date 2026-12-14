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
    x=float(row['px'])
    y=float(row['py'])
    count=int(row['flood'])
    advance=float(row['progress'])
    tick=int(row['tick'])
    if i==3:return '탁자까지 새로 그릴까?', '원탁이 있는 방','직접 만든 예'
    if i==4:return '방 하나를 미리 만들어 둬요', '빵과 찻잔','원탁과 의자'
    if i==5:return '같은 입구에 다른 방을 붙이면?', '왼쪽 문턱은 고정','큰 방' if tick>=29 else '작은 방'
    if i==6:return '어떤 순서로 만날까?', '입구에서 출발','방의 역할과 순서'
    if i==8:return '문만 맞으면 끝일까?', '왼쪽에서 시작','오른쪽으로 이동'
    if i==9:return '빵집 지하의 배달원', '흰 고리가 내 위치','빵을 들고 출발'
    if i==10:return '오른쪽 벽에 문을 내요', '우리 방','옆방'
    if i==11:return '두 방 사이에 벽이 남았어요', '여기까지 이동','빨간 × 앞에서 멈춤'
    if i==12:return '왼쪽 문이 있는 방으로 바꾸면?', '양쪽 문을 맞춰요','옆방에 도착' if x>6.5 else '통과해 볼까요?'
    if i==13:return '맞은편 문은 전부 열려 있어요', '청록 깃발에서','노란 깃발까지'
    if i==14:return '왼쪽 위에서 출발', '빵을 들고','출구로 갈까요?'
    if i==15:return '세 문을 지나면?', f'{min(3,int(advance+.5))}개 통과','벽에서 멈춤' if advance>2.95 else '흰 고리를 따라가요'
    if i in (16,17):return '출구 쪽은 따로 이어졌어요', '위쪽 방 네 개','아래쪽 방 세 개'
    if i==18:return '길부터 만들면 어떨까요?', '왼쪽 위 입구','오른쪽 아래 출구'
    if i==19:return '한 칸에 방 하나씩', '가로 네 칸','세로 네 칸'
    if i==20:return '어디서 아래로 갈까요?', '첫 줄에서 고르기','세 번째 칸' if tick>=32 else '노란 칸에 주목'
    if i==21:return '세 번째 칸에서 아래로', '오른쪽 두 칸','아래 한 칸'
    if i==22:return '두 번째 줄에서도 골라요', '지금 있는 칸','바로 아래로'
    if i==23:return '이번엔 왼쪽 끝에서 내려가요', '왼쪽 두 칸','아래 한 칸'
    if i==24:return '이제 출구까지 한 줄로', '오른쪽 세 칸','방 11개 연결' if advance==10 else '마지막 줄'
    if i==26:return '첫 줄의 모퉁이 확대', '왼쪽으로 들어와','아래로 나가요'
    if i==27:return '일자 방을 끼우면?', '왼쪽과 오른쪽','아래가 막혔어요'
    if i==28:return '길이 꺾이는 방으로 교체', '왼쪽 문','아래쪽 문'
    if i==29:return '바구니만 옮겨 봐요', '왼쪽 구석에서','오른쪽 구석으로'
    if i==30:return '배달원이 지나갈 수 있나요?', '바구니는 구석에','길은 그대로'
    if i==31:return '큰길 옆에도 방을 하나', '큰길은 그대로','보라색 곁방'
    if i==32:return '옆으로 뻗은 길', '출구까지 가는 길','곁방은 모두 세 곳' if tick>=39 else '곁방을 하나씩'
    if i==33:return '막다른 방에 보물을 두면?', '오른쪽 위 곁방','노란 상자'
    if i==35:return '가운데 빈자리를 볼까요?', '네 면에 이웃한 방','비밀방 후보'
    if i==36:return '이번엔 정해 둔 길이 없어요', '노란 방부터 선택','아래는 기둥'
    if i==37:return '아래 문을 고르면 어디로 갈까?', '문은 열려도','기둥이 가로막아요'
    if i==38:return '한 단계 돌아가서 다시 선택', '아래 문을 취소','오른쪽 문 선택'
    if i==39:return '이웃 방 세 개 중 무엇이 맞을까?', '왼쪽 문이 필요해요','후보 두 개' if tick>=31 else '후보 세 개'
    if i==40:return '남은 후보에서 하나를 골라요', '왼쪽 문으로 연결','아래로 꺾인 방'
    if i==41:return '웨이브 펑션 콜랩스의 한 원리', '이웃의 조건으로','선택지를 좁혀요'
    if i==42:return '방 안에 물건을 놓은 뒤엔?', '왼쪽 위에서','다시 검사해요'
    if i in (43,44,45):
        title={43:'걸어갈 수 있는 바닥을 칠해요',44:'상자 하나가 문을 막았어요',45:'상자를 구석으로 옮기고 재검사'}[i]
        from score051 import pose
        state=pose(i,tick)
        assert len(state['flood'])==count
        label='출구까지 연결' if state['passable'] else '문 앞에서 멈춤' if i==44 else '갈 수 있는 바닥'
        return title,label,f'{count}칸'
    if i==46:return '마지막 문을 잠그면?', '빨간 자물쇠','오른쪽이 출구'
    if i==47:return '열쇠가 문 뒤에 있어요', '먼저 열어야','가져올 수 있어요'
    if i==48:return '열쇠 위치만 옮기고 다시 출발', '왼쪽 곁방에 둬요','점은 지나온 길'
    if i==49:
        got=int(row['hasKey'])
        return '열쇠를 들고 문으로 돌아가요' if got and y>11 else '곁방에 먼저 다녀오면?', '열쇠 획득' if got else '열쇠를 향해', '문이 열렸어요' if int(row['gateOpen']) else '문으로 복귀' if got else '곁방에 들러요'
    if i==50:return '실제로 걸어서 확인한 길', '열린 문 통과','배달 성공' if x>=17 else '출구까지'
    raise ValueError(i)


def guide(d,i,row):
    # Leave the route open. The pointer marks the courier, not their destination.
    if i not in (13,14,15,16,17,49):return
    x=round(float(row['x1'])*902/1080)
    y=round(float(row['y1'])*902/1080)
    if i==49 and int(row['hasKey']) and float(row['py'])<12.4:return
    tip=y-39
    if tip-45<98 or tip>796:return
    d.polygon([(x,tip),(x-23,tip-40),(x+23,tip-40)],fill=ink)
    d.polygon([(x,tip-6),(x-15,tip-35),(x+15,tip-35)],fill=white)


def grid(c,v,engine):
    i=c['id'];folder=engine['folder'];index=c['views'][v][2]
    row=trace(folder)[index]
    assert i==int(row['id']) and int(row['frame'])==index
    im=plate(folder,index).copy();d=ImageDraw.Draw(im)
    guide(d,i,row)
    title,a,b=guidance(i,row)
    d.rounded_rectangle((26,9,876,91),radius=22,fill=ink)
    say(d,451,49,title,white,43,821)
    for j,(word,col) in enumerate(((a,white),
                                   (b,gold))):
        x=232+438*j
        d.rounded_rectangle((x-209,828,x+209,897),radius=21,fill='#192f49',outline='#335775',width=3)
        say(d,x,861,word,col,36,402)
    return im
