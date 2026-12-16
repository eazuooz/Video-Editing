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
 with Image.open(Path(folder)/f'{idx:05}.png')as f:return f.convert('RGB').resize((902,902),Image.Resampling.LANCZOS)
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



from score090 import VIEWS,SCENES,TICKS,pose,project

sequences=[['우리 밀밭에서도', '어딘가 이상하다'], ['벽을 세워도', '뒤쪽 풀이 흔들린다'], ['풀 대신', '종이 잎 세 장'], ['오른쪽으로 힘을 주면'], ['세 장 모두 오른쪽으로'], ['파란 잎의 출발점'], ['벽을 넘었을까?', '이미 벽 뒤에 있었다'], ['무엇이 밀었을까?'], ['어느 쪽으로', '얼마나 많이 휠까?'], ['화살표를 그리면', '머리가 방향'], ['길이가 세기', '벡터'], ['잎이 놓인 위치에서', '바람을 읽는다'], ['모든 위치에서 같다면', '벽 뒤도 같은 세기'], ['밀을 한 줄로', '제자리에 고정한 뿌리'], ['위로 갈수록 크게'], ['다 같이 움직이면', '한꺼번에 인사'], ['시작을 뒤섞으면?'], ['순서를 찾기 어렵다'], ['왼쪽에서 오른쪽으로', '차례대로 휜다'], ['처음부터 끝까지 4 m'], ['초당 4 m', '끝은 1초 뒤에'], ['뿌리는 제자리', '휘는 순서가 보인다'], ['한곳에만 바람을 주려면?'], ['송풍기를 중심으로', '반지름 5 m'], ['범위 밖에 놓인 잎'], ['노랑과 파랑', '송풍기까지 각각 4 m'], ['둘 다 원 안', '같은 세기로 밀린다'], ['파란 잎 앞에', '벽을 세우면?'], ['거리만 재면', '중간의 벽을 놓친다'], ['송풍기에서 바라보면'], ['노란 잎만 보인다'], ['위에서 보면?'], ['벽 양 끝을 지나', '선을 연장한다'], ['바람이 가려지는 곳'], ['곧장 갈 수 없는 자리'], ['원 안에 있어도', '가려지면 바람을 끈다'], ['파랑은 제자리', '노랑만 움직인다'], ['이 방법의 한계', '멈추기만 한다'], ['벽을 돌아가려면?'], ['벽 앞에서 두 갈래로'], ['벽을 지나 안쪽으로', '위치마다 다른 방향'], ['벽 끝을 돌아가는 잎'], ['잎마다 길을 찾을까?'], ['바닥을 작게 나눠서', '화살표를 미리 저장'], ['바람의 지도, 벡터장'], ['가까운 네 곳을 섞고', '옮긴 자리에서 다시 읽기'], ['벽만 옮기면 길이 막힌다'], ['같은 벽에서 비교'], ['직선은 막히고', '옆으로는 돌아온다']]
titles={k:sequences[v-1][k-SCENES[v-1][0]] for k,v in VIEWS.items()}
scale=902/1080
small=780/1080


def line(d,points,col,w=7):
    d.line(points,fill=ink,width=w+5,joint='curve')
    d.line(points,fill=col,width=w,joint='curve')


def ring(d,xy,col,r=17):
    x,y=xy
    assert r+3<x<899-r and r+3<y<899-r,(xy,r)
    d.ellipse((x-r-2,y-r-2,x+r+2,y+r+2),outline=ink,width=11)
    d.ellipse((x-r,y-r,x+r,y+r),outline=col,width=6)


def arrow(d,a,b,col):
    line(d,[a,b],col)
    alpha=math.atan2(b[1]-a[1],b[0]-a[0])
    line(d,[(b[0]-23*math.cos(alpha+.5),b[1]-23*math.sin(alpha+.5)),b,
            (b[0]-23*math.cos(alpha-.5),b[1]-23*math.sin(alpha-.5))],col)


def frame(d,label,value,col):
    tag(d,451,863,value,col,34,812)
    if label:tag(d,151,491,label,white,30,268)


def annotate(d,s,j,pt,loc):
    v=s['view']
    a,b,c=map(pt,'pqr')
    if v<=2:
        if j:
            ring(d,a,gold,20)
            ring(d,b,cyan,20)
            frame(d,'뿌리 위치','벽 앞과 뒤에 같은 바람' if v==2 else '노랑과 파랑을 비교해 보세요',white)
        else:
            ring(d,c,cyan,23)
        return
    if s['kind']=='paper':
        if (v>=6 and v<=8 or v==13):
            if j and v in (6,7):
                line(d,[c,b],cyan,5)
                ring(d,c,white,13)
            ring(d,b,cyan,28)
        if j:
            labels={3:'각자 다른 출발점',4:'같은 방향, 같은 길이',5:'세 장이 함께 움직인다',
                6:'오른쪽 파란 잎에 주목',7:'흰 원은 처음 자리',8:'벽 뒤에도 남아 있는 힘',
                12:'위치에 따라 바람을 읽는다',13:'어디서나 같은 화살표'}
            frame(d,'위에서 본 모습',labels[v],gold if v==12 else white)
        return
    if s['kind']=='wheat':
        if not j:
            if v==15:ring(d,a,cyan,17)
            if v in (20,21,22):
                ring(d,a,gold,19)
                ring(d,c,cyan,19)
            return
        if v==15:
            ring(d,a,cyan,20)
            ring(d,c,mint,15)
            ring(d,b,gold,19)
            message='뿌리 고정   ·   끝에서 가장 많이 이동'
        elif v in (9,10,11):
            message={9:'풀과 이삭을 옆에서 보고 위에서 보기',10:'길이는 그대로, 방향만 바꾸기',11:'방향은 그대로, 길이만 바꾸기'}[v]
        elif v==14:message='파란 원은 고정된 뿌리'
        elif v==16:message='다섯 곳의 시작 시각이 같다'
        elif v in (17,18):message='휘기 시작하는 순서가 들쭉날쭉'
        elif v in (19,21,22):
            message='모형 시간   %.2f초     끝 이삭은 1초 뒤에'%s['seconds']
        else:message='1 m  ×  4칸  =  4 m'
        frame(d,'위쪽 시점',message,mint)
        return
    if s['kind']=='fan' or v>=48 and not j:
        if v in (30,31) and not j:
            tag(d,216,99,'송풍기 시점',mint,32)
            ring(d,c,gold,34)
            return
        if not j:
            if v==25:ring(d,loc((3,.45,0)),white,24)
            if v in (28,29,34,35,37,48,49):
                ring(d,b,cyan,24)
                if v in (37,48,49):ring(d,c,gold,25)
            if v>=48:tag(d,205,98,'직선 바람',cyan,32)
            return
        if v in (26,27,28,29,30,31,32,36,37):
            ring(d,b,cyan,24)
            ring(d,c,gold,24)
        if v==25:ring(d,loc((3,.45,0)),white,22)
        if v in (33,34,35):
            for z in (-1,1):ring(d,loc((0,.085,z)),gold,14)
        label={23:'주변만 흔들려면?',24:'중심에서 5 m까지',25:'6 m  >  5 m   원 바깥은 멈춘다',
              26:'파랑 4 m      노랑 4 m',27:'둘 다 5 m 안쪽',28:'파란 잎 앞을 가리는 벽',
              29:'거리만 검사하면 둘 다 움직인다',30:'파란 잎은 벽 뒤에 있다',31:'노란 잎까지는 벽이 없다',
              32:'송풍기와 두 잎의 위치',33:'벽 양 끝을 지나 선을 긋는다',34:'어두운 부분은 벽에 가려진다',
              35:'직선으로 불어오는 바람',36:'원 안쪽이면서 그림자 밖일 때만',
              37:'파랑은 멈춤     노랑은 이동',38:'켜거나 끄는 두 가지뿐'}
        frame(d,'위에서 본 모습',label[v],mint)
        return
    if j:
        if v==47:
            if s['wallZ']>1.1:ring(d,loc((0,2.1,2)),orange,23)
        if v in (40,41,42,48,49):
            ring(d,a,gold,24)
            ring(d,b,cyan,24)
        if v in (44,46):
            x,z=s['corners'][:2]
            for u in (0,.25):
                for w in (0,.25):
                    ring(d,loc((x+u,.04,z+w)),gold,13)
        message={39:'지점마다 다른 방향',40:'벽 앞에서 위와 아래로',41:'벽 뒤에서 다시 모인다',
                 42:'잎 두 장이 따라간 길',43:'한 지도를 여러 잎이 함께 읽는다',
                 44:'칸마다 화살표를 미리 저장',45:'바닥에 방향과 세기를 담은 지도',
                 46:'가까울수록 많이 반영',47:'빨간 점에서 옛 길이 벽을 지난다',
                 48:'아래는 돌아가는 바람',49:'벽 옆으로 휘어지는 두 길'}
        frame(d,'주변 네 지점' if v in (44,46) else '방향 지도',message[v] if v!=47 or s['wallZ']>=1.1 else '벽만 옮기면?',gold if v==47 else mint)


def panel(folder,index,s):
    rows=trace(folder)[index]
    assert len(rows)==2
    im=Image.new('RGB',(902,902),ink)
    pic=plate(folder,index)
    im.paste(pic.crop((0,0,902,451)).resize((780,390),Image.Resampling.LANCZOS),(61,58))
    im.paste(pic.crop((0,451,902,902)),(0,451))
    d=ImageDraw.Draw(im)
    say(d,451,29,titles[s['id']],white,38,837)
    for j,(row,cam) in enumerate(zip(rows,(s['above'],s['below']),strict=True)):
        assert all(int(row[key])==s[key] for key in ('id','tick','view','step'))
        assert int(row['panel'])==j
        def pos(x,y):
            return (x*scale,y*scale) if j else (x*small+61,y*small+58)
        def pt(k):return pos(float(row[k+'X']),float(row[k+'Y']))
        def loc(v):return pos(*project(cam,v,j))
        annotate(d,s,j,pt,loc)
    return im


def grid(c,v,engine):
    folder=engine['folder'];index=c['views'][v][2]
    row=trace(folder)[index][0]
    return panel(folder,index,pose(c['id'],int(row['tick'])))
