"""Readable 375 px contact sheets for the token table. No production titles."""
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import score120 as score

FONT = Path('C:/Windows/Fonts/malgunbd.ttf')
INK, PAPER, GOLD, MINT = '#0a1c29','#fff3d9','#ffd25d','#70f7cd'
KEYS = ((6,60),(7,60),(8,60),(10,60),(12,60),(15,60),(20,60),(24,60),
        (25,30),(31,60),(32,60),(33,60),(34,60),(38,60),(40,60),(44,60),
        (46,60),(49,60),(53,60),(54,60),(56,60),(59,60),(65,60),(68,60))


@lru_cache(None)
def font(size):
    return ImageFont.truetype(str(FONT),size)


def labels(scene):
    i,v,t = (scene[k] for k in ('id','view','tick'))
    items = scene['items']
    count = lambda kind,side:sum(p['kind']==kind and p['group']==side for p in items)
    inside,outside = count('token',0),count('token',1)
    inventory = f'윗줄 안 {inside}개  ·  아랫줄 밖 {outside}개'
    if inside+outside<7:
        inventory += '  ·  이동 중 1개'
    if v==1:
        return ('번호표 일곱 개' if i!=6 else '노란 1번이 긴 막대예요',inventory)
    if v==2:
        heading = {7:'3번을 꺼내요',8:'3번을 돌려놓고 섞어요',9:'아까 뽑은 패는 3번',
                   10:'다음 패는?' if t<20 else '이번에도 3번'}[i]
        return heading,inventory
    if v==3:
        return '다시 넣으면 일곱 패가 그대로', '같은 3번을 다시 뽑을 확률    1 / 7'
    if v==4:
        return (f"1번을 놓친 횟수  ·  왼쪽 {count('miss',0)}회   오른쪽 {count('miss',1)}회",
                '어느 쪽도 다음에 1번이 나올 확률은 1 / 7')
    if v in (5,6):
        pos = score.start(i,t/60)
        n = sum(p['n'] for p in items if p['kind']=='bar')
        heading = {17:'점 하나에 뽑기 한 번',18:'노란 점은 1번',19:f'양 끝을 빼고 {n}개',
                   20:'10 + 10 + 10 + 1  =  31',21:'연속 31번 빗나간 예시',
                   22:'한 판에 1,000번 뽑는다면',23:'31번 이상 연속으로 놓친 적이 있을까?',
                   24:'한 판에 한 번 이상    ·    계산값 70.43%',
                   25:'31칸을 놓을 수 있는 시작점은 970곳'}[i]
        return heading,f'1,000회 예시    ·    {pos+1}번째부터 {pos+31}번째까지'
    if v in (7,8):
        heading = {28:'이번에는 3번을 꺼내서',29:'주머니 밖에 둬요',30:'남은 여섯 패',
                   31:'나온 패는 잠시 쉬어요',32:'남은 패를 차례로 꺼내요',
                   33:'마지막은 무조건 1번',34:'모두 비운 다음 다시 섞어요'}[i]
        return heading,inventory
    if v in (9,10,11,17):
        heading = {35:'윗줄이 첫 번째 묶음이에요',36:'두 묶음이 만나는 곳',37:'첫 묶음의 마지막',
                   38:'다음 묶음의 맨 앞',39:'그다음은 1번일 수 없어요',40:'둘째 묶음은 이미 1번을 썼어요',
                   41:'1번 두 개를 가장 멀리 놓으려면?',42:'두 묶음의 순서를 바꿔요',
                   43:'첫 묶음의 맨 앞',44:'둘째 묶음의 맨 뒤',45:'각 줄에서 1번만 빼고 세요',
                   46:'6 + 6  =  12',47:'다른 패를 섞어도 최대 12개',66:'1번은 묶음마다 딱 한 번',
                   67:'두 1번 사이에 들어가는 패',68:'가장 긴 기다림은 12개'}[i]
        lower = '윗줄은 오른쪽으로    →      아랫줄은 왼쪽으로    ←'
        if i in (45,46,47,67,68):
            a,b = count('bar',0),count('bar',1)
            lower = f'윗줄 {a}개    +    아랫줄 {b}개    =    사이에 {a+b}개'
        if (i==38 and t>=18) or i in (39,40):
            lower = '묶음 경계에서 1번이 두 번 연속'
        return heading,lower
    if v==12:
        return '별도 실험    ·    치명타를 기다리는 동안',f"빗나간 예시    {count('miss',0)}회"
    if v in (13,14):
        p = score.chance(i,t/60)
        heading = {50:'직접 정한 치명타 규칙',51:'처음 10칸',52:'실패할 때마다 9칸을 더해요',
                   53:'10%    →    19%    →    28%',54:'성공하면 다시 10%',
                   55:'다음 한 번과 장기 평균',56:'성공까지 평균 약 3.78번'}[i]
        lower = f'다음 한 번    {p}%'
        if 52<=i<=54:
            lower += f"    ·    실패 {count('miss',0)}회    성공 {count('success',0)}회"
        if i>=55:
            lower += f'         장기 평균    {100*score.RATIO:.2f}%'
        return heading,lower
    heading = {57:'두 규칙의 장기 평균은 모두 26.44%',58:'양쪽 모두 방금 한 번 성공',
               59:'이어서 두 번 더 성공할 확률은?',60:'고정 확률    26.44% × 26.44%',
               61:'오른쪽은 성공할 때마다 초기화',62:'다음 성공률은 10%',
               63:'10% × 10%  =  1%',64:'이미 한 번 성공한 뒤 다음 두 번',
               65:'두 번 더 성공할 확률이 약 1 / 7로'}[i]
    lower = '왼쪽은 고정 확률       오른쪽은 실패할 때 증가'
    if i>=63:
        lower = f"고정 확률    {score.CRITICAL['independentPairPct']:.2f}%          직접 만든 규칙    1%"
    return heading,lower


def panel(rgb,words):
    tile = Image.new('RGB',(1080,1080),INK)
    p = ImageDraw.Draw(tile)
    for j,text in enumerate(words):
        y = 540*j
        face = font(43)
        a,b,c,d = p.textbbox((0,0),text,font=face)
        if c-a>1040:
            raise ValueError(text)
        p.text((round(540-(a+c)/2),round(y+27-(b+d)/2)),text,
               fill=GOLD if j==0 else MINT,font=face)
        tile.paste(rgb.crop((0,y+27,1080,y+513)),(0,y+54))
    return tile.resize((375,375),Image.Resampling.LANCZOS)


def sheet(items):
    result = Image.new('RGB',(1125,402*((len(items)+2)//3)),INK)
    p = ImageDraw.Draw(result)
    for j,(frame,s,tile) in enumerate(items):
        x,y = 375*(j%3),402*(j//3)
        result.paste(tile,(x,y))
        p.text((x+14,y+375),f"{frame:03}       D{s['view']}       {s['id']} + {s['tick']}",
               fill=PAPER,font=font(17))
    return result
