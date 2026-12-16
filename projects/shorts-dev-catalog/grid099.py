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
 out=[]
 with open(Path(folder)/'trace.csv',encoding='utf-8-sig') as fp:
  for row in csv.DictReader(fp):
   n=int(row['frame'])
   if len(out)==n:out.append([])
   out[n].append(row)
 return out

@lru_cache(maxsize=12)
def plate(folder,idx):
 with Image.open(Path(folder)/f'{idx:05}.png')as f:return f.convert('RGB').resize((780,780),Image.Resampling.LANCZOS)
def say(d,x,y,s,color=white,n=36,w=853):
 f=face(n)
 a,b,z,t=d.textbbox((0,0),s,font=f)
 assert z-a<=w and 0<=x-(z-a)/2 and x+(z-a)/2<=902,(s,z-a,w)
 d.text((round(x-(a+z)/2),round(y-(b+t)/2)),s,font=f,fill=color)


def tag(d,x,y,s,color=white,n=33,w=370):
 f=face(n)
 a,b,r,t=d.textbbox((0,0),s,font=f)
 k=(r-a)//2+14
 d.rounded_rectangle((x-k,y-n//2-9,x+k,y+n//2+9),12,fill=ink)
 say(d,x,y,s,color,n,w)






from score099 import VIEWS, SCENES, TICKS, pose, project, markers, table_point, SLOT

small=780/1080
parts="낚싯대에 바다의 행운|무엇이 더 잘 나올까?\n곡괭이에도 행운을 붙이면|하필 한 개라니?\n무엇을 낚을까?|색마다 한 종류\n세 가지 낚시 보상|칸 하나가 추첨표 한 장\n자바 에디션 1.21.4|보물을 낚을 수 있는 조건\n처음엔 모두 100장|가로 한 줄은 열 장\n열다섯 장이 남았어요|주황 열 장과 노랑 다섯 장\n어떤 색이 가장 넓을까?|표의 수가 바로 가중치\n왼쪽 위부터 차례로|표 한 장을 골라요\n같은 판에서 번호만 바꾸면|물건의 종류가 달라져요\n바다의 행운 I|처음 표에서 시작\n한 단계씩 계산하는 중|먼저 표를 빼요\n바다의 행운 I 완성|그다음 두 장을 더해요\n바다의 행운 III|보물은 5장 → 11장\n11장이면 11%일까?|전체 표가 몇 장이지?\n세 장 빼고 두 장 더하면|한 단계마다 한 장 감소\n바다의 행운 III|보물 표 수 ÷ 전체 표 수\n번호는 94번 그대로|주황색이 노란색으로\n다른 조건으로 실험|처음 표에서 주황만 뺀다면?\n노랑은 똑같이 다섯 장|전체가 줄면 비율은 커져요\n실제 마법은 여기까지|일반적인 최대 단계는 III\n수식만 더 늘린 가정|실제 마법 단계와 구분해요\n이번엔 다이아몬드 광석|도구를 바꿔 봅시다\n광석을 그대로 얻지 않게|두 조건을 맞춰요\n달라지는 건 개수|종류는 이미 정해졌어요\n곡괭이에 행운 III|다섯 장의 크기는 같아요\n표마다 개수가 달라요|한 장만 골라요\n한 개짜리를 찾아보면|앞의 두 장을 보세요\n다이아가 한 개일 확률|두 장 모두 한 개\n여러 번 캔다면|다 합쳐서 다섯으로 나누기\n평균은 보장이 아니에요|한 번에는 1개도 나와요\n다시 처음의 낚시 표|표와 보상 수는 고정\n직접 만든 규칙|이번엔 두 번 뽑아요\n뽑은 표도 다시 넣어요|두 번 다 백 장에서\n더 좋은 쪽만 남겨요|보물 > 물고기 > 쓰레기\n두 번 다 쓰레기라면|가로와 세로로 한 장씩\n주황 구역만 세어 보면|가로 10칸 × 세로 10칸\n보물은 한 번만 나와도 성공|두 번 중 한 번 이상\n가로 띠에 세로 띠를 더하면|빨간 모서리가 두 번 겹쳐요\n모서리는 한 번만 세기|중복된 25칸을 빼요\n세 가지 행운의 차이|무엇을 바꾸었나요?".splitlines()
assert len(parts)==len(SCENES)
titles={i:parts[j-1].split('|')[0] for i,j in VIEWS.items()}
notes={i:parts[j-1].split('|')[1] for i,j in VIEWS.items()}
tokens=(cyan,orange,gold)

side={
    2:('주황색','쓰레기','덜 나와요'),
    3:('노란색','보물','더 나와요'),
    4:('곡괭이','행운 III','다이아 몇 개?'),
    5:('첫 번째 예','한 개','왜 그럴까요?'),
    7:('무엇을','낚을까?','세 종류 중 하나'),
    10:('보물 조건','열린 물','찌 주변이 탁 트인 곳'),
    11:('비교 조건','추가 운 없음','다른 효과는 제외'),
    18:('각 칸은','똑같은 확률','백 장 중 한 장'),
    23:('한 단계씩','변화량','합계도 살펴봐요'),
    29:('보물 11장','11 ÷ ?','전체도 세어 볼까요?'),
    30:('한 단계마다','－3 + 2','합계는 한 장 감소'),
    31:('세 단계','100 － 3','전체 97장'),
    32:('전체 97장','11 ÷ 97','보물 11장'),
    33:('보물 비율','약 11.3%','11 ÷ 97'),
    36:('별도 실험','처음 표로','되돌렸어요'),
    37:('쓰레기만 제거','100 － 10','전체 90장'),
    38:('보물 수 유지','5장 그대로','처음엔 100장 중 5장'),
    39:('전체만 변경','5 ÷ 90','90장 중 5장'),
    40:('보물의 확률','5% → 5.56%','약 0.56%p 증가'),
    45:('이번엔','다이아몬드','광석 한 덩이'),
    46:('조건 하나','채굴 가능','철 곡괭이 등'),
    47:('조건 둘','섬세한 손길','효과 없음'),
    48:('정해진 종류','다이아몬드','물건은 그대로'),
    49:('이번 목표','몇 개?','수량을 뽑아요'),
    60:('기본 표','백 장','보상 한 개'),
    61:('바꾸는 건','뽑는 횟수','한 번 → 두 번'),
    62:('직접 만든 규칙','두 번 뽑기','지급은 한 번'),
    63:('첫째 · 94번','쓰레기','다시 넣어요'),
    64:('둘째 · 62번','물고기','백 장에서 다시'),
    65:('물고기와 쓰레기','하나만 선택','더 좋은 물건'),
    66:('두 장 중','물고기','하나만 남겨요'),
    67:('가로줄 · 첫째','세로줄 · 둘째','100 × 100칸'),
    68:('둘 다 주황','10 × 10','100칸'),
    69:('100 ÷ 10,000','쓰레기 1%','둘 다 걸릴 때만'),
    70:('노란색 한 번','또는 두 번','전부 보물'),
    71:('첫째가 보물','5 × 100','500칸'),
    72:('둘째도 세면','500 + 500','겹친 곳은 5 × 5'),
    73:('겹친 25칸','1,000 － 25','975칸이 남아요'),
    74:('975 ÷ 10,000','보물 9.75%','한 번이면 5%'),
}
cards={
    50:'행운 III에서 나오는 개수',51:'한 장이 뽑힐 확률은 각각 20%',
    52:'왼쪽부터 보석을 세어 보세요',53:'한 개짜리가 두 장',54:'다섯 장 중 두 장',
    55:'2 ÷ 5 = 40%',56:'1 + 1 + 2 + 3 + 4 = 11',57:'11 ÷ 5 = 평균 2.2개',
    58:'첫째 표가 나오면 한 개'
}


def fit(d,x,y,label,color,n,width):
    while n>31 and d.textlength(label,font=face(n))>width-4:n-=1
    say(d,x,y,label,color,n,width)


def ring(d,x,y):
    r=22
    d.ellipse((x-r,y-r,x+r,y+r),outline=ink,width=8)
    d.ellipse((x-r+2,y-r+2,x+r-2,y+r-2),outline=white,width=4)


def diagram(image,d,s,pt,loc):
    i=s['id']
    if i in cards:
        for j,(x,n) in enumerate(zip(SLOT,s['amounts'],strict=True)):
            u,v=loc([x,0.,1.15])
            if i==52 and j>=s['active']:continue
            say(d,u,v,str(n),gold if j<s['active']else white,67,85)
        fit(d,451,787,cards[i],gold if i>52 else white,48,719)
        return
    if i>=75:
        for j,(a,b,c) in enumerate([('낚시','종류','무엇을'),('채굴','수량','몇 개를'),('내 실험','기회','몇 번 뽑을지')]):
            x,_=loc([(j-1)*3.8,0.,0.])
            say(d,x,628,a,white,39,211)
            say(d,x,705,b,tokens[j],50,215)
            fit(d,x,784,c,white,34,211)
        return
    if s['ticket']:
        ordinal=s['ticket']-1
        row,col=divmod(ordinal,10)
        # Leading values for rows 7 and 10 let a viewer count across.
        sx,sy=loc(table_point(row*10+1))
        say(d,sx,sy,str(10*row+1),ink,21,34)
        x,y=loc(table_point(s['ticket']))
        ring(d,x,y)
        say(d,x,y,str(s['ticket']),ink,20,34)
    x=638
    if 67<=i<=74:
        a,b,c=side[i]
        fit(d,x,567,a,white,36,369)
        fit(d,x,640,b,orange if i<=69 else gold,44,362)
        fit(d,x,711,c,white,32,364)
        # Magnify the same twenty by twenty corner at the current instant.
        u,v=loc([-.3,0.,-2.7])
        crop=(round(u)-69,round(v)-69,round(u),round(v))
        patch=image.crop(crop)
        d.line([(u-2,v-35),(486,v-35),(500,811)],fill=mint,width=4)
        d.rectangle(crop,outline=mint,width=2)
        d.rectangle((499,747,631,879),outline=mint,width=3)
        image.paste(patch.resize((126,126),Image.Resampling.NEAREST),(502,750))
        say(d,727,790,'모서리',white,34,173)
        say(d,727,841,'확대',mint,34,175)
        return
    if i in side:
        a,b,c=side[i]
        fit(d,x,607,a,white,37,372)
        color=(orange if i in (2,63,68,69) else cyan if i in (64,66) else gold)
        fit(d,x,694,b,color,50,366)
        fit(d,x,791,c,white,35,372)
    elif s['ticket']:
        pick={'fish':('물고기',cyan),'junk':('쓰레기',orange),'treasure':('보물',gold)}
        label,col=pick[s['pick']]
        say(d,x,601,str(s['ticket'])+'번',white,47,360)
        say(d,x,700,label,col,57,364)
        say(d,x,796,'기본 표' if i<35 else '바다의 행운 III',white,36,370)
    else:
        for j,(kind,count,c) in enumerate(zip(('물고기','쓰레기','보물'),s['weights'],tokens,strict=True)):
            y=591+66*j
            d.rounded_rectangle((477,y-16,509,y+16),5,fill=c)
            say(d,594,y,kind,white,37,151)
            say(d,754,y,str(count)+'장',c,38,145)
        total=str(s['total'])+'장'
        if i in (24,25):total='계산 중 · '+total
        elif i in (42,43):total='가정 V · '+total
        elif i in (27,28,41):total='III · '+total
        else:total='전체 '+total
        fit(d,x,816,total,mint,38,368)


def panel(folder,index,s):
    rows=trace(folder)[index]
    assert len(rows)==2
    im=Image.new('RGB',(902,902),ink)
    pic=plate(folder,index)
    im.paste(pic.crop((0,0,780,390)),(61,58))
    im.paste(pic.crop((0,390,780,780)),(61,509))
    d=ImageDraw.Draw(im)
    say(d,451,29,titles[s['id']],white,38,837)
    say(d,451,479,notes[s['id']],mint,37,837)
    for j,(row,cam) in enumerate(zip(rows,(s['above'],s['below']),strict=True)):
        assert all(int(row[key])==s[key] for key in ('id','tick','view','step'))
        assert int(row['panel'])==j
        def pos(x,y):return (x*small+61,(y-j*540)*small+(509 if j else 58))
        def pt(k):return pos(float(row[k+'X']),float(row[k+'Y']))
        def loc(v):return pos(*project(cam,v,j))
        assert all(math.dist(pt(k),loc(m))<.001 for k,m in zip('pqr',markers(s,j),strict=True))
        if j:
            diagram(im,d,s,pt,loc)
    return im


def grid(c,v,engine):
    folder=engine['folder'];index=c['views'][v][2]
    row=trace(folder)[index][0]
    return panel(folder,index,pose(c['id'],int(row['tick'])))
