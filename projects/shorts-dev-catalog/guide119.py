"""Phone-size reading marks from observed contact and impulse records."""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from checks119 import project, vec

FONT = Path('C:/Windows/Fonts/malgunbd.ttf')
GOLD, MINT, PAPER, INK, ROSE = '#ffd174','#65ecd8','#faf8eb','#0b1e31','#ff8062'
KEYS = ((5,30),(6,60),(7,60),(9,11),(12,30),(15,9),(18,60),(19,60),
        (22,60),(26,60),(27,60),(31,60),(34,60),(37,12),(39,60),(40,30),
        (42,60),(46,60),(49,60),(50,60),(52,30),(55,60),(62,60),(65,60))
TITLES = (('달리기 유지','전환 준비'),('달리기 유지','물리 계산'),('인형의 겉모습','충돌 모양'),
          ('연결 해제','관절 연결'),('기준 0°','제한 없음'),('제한 없음','0~110° 제한'),
          ('평지','계단'),('같은 높이','단차 18 cm'),('평지','계단'),
          ('자유 상자  ·  전','자유 상자  ·  후'),('자유 상자  ·  중앙','자유 상자  ·  위 25 cm'),('힘을 주기 전','어깨 밀기'),
          ('겉모습','관절과 충돌 모양'),('속도 지우기','속도 이어받기'),('평지','계단'))


@lru_cache(None)
def font(size):
    return ImageFont.truetype(str(FONT),size)


def labels(row,records,archive):
    view,i = row['view'],row['id']
    top = TITLES[view-1]
    if view==1 and records[1]['time']>=0:
        top = ('달리기 유지','물리 전환')
    if i==27:
        top = ('앞으로 제한','뒤로 접기')
    if i==50:
        top = ('자유 상자  ·  위 25 cm','자유 상자  ·  아래 25 cm')
    if view==14 and records[0]['time']<0:
        top = ('같은 출발 자세','같은 출발 자세')
    if view==7 and i<30:
        top = ('같은 자세','같은 자세') if i==28 else ('낙하 전 36 cm','낙하 전 36 cm')
    lower = []
    for r in records[:2]:
        trial,t = r['trial'],r['time']
        f = archive[trial][t]
        if view in (5,6):
            line = f"각도 {f['angle']:.1f}°"
        elif view==10:
            line = f"속도 {vec(f['pieces'][0]['v'])[0]:.1f} m/s"
        elif view==11:
            rate = vec(f['pieces'][0]['w'])[2]
            turn = '시계 방향' if rate<-.01 else '반시계 방향' if rate>.01 else '회전 없음'
            line = f"{f['travel']*100:.0f} cm  ·  {turn}"
        elif view==4:
            line = '나무 마디' if trial=='loose' else '관절 12개'
        elif view==12:
            shoulder = float(sum(vec(f['shoulderVelocity'])**2))**.5
            arm = float(sum(vec(f['pieces'][3]['v'])**2))**.5
            line = f"어깨 {shoulder:.2f}  팔 {arm:.2f} m/s"
        elif view==14 and t>=0:
            line = f"전진 {f['travel']*100:.0f} cm"
        elif view==8:
            status = '접촉권' if any(h['method']=='offset' for h in f['hits']) else '접촉'
            line = f"{status} {len(set(h['item'] for h in f['hits']))}개  ·  {t/120:.2f}초"
        elif view==13:
            line = '물리 전환' if t==0 else f"전환 {'전' if t<0 else '후'} {abs(t)}틱"
        elif view in (1,2,3):
            line = '동작 제어' if f['mode']=='pose' else f'전환 후 {t}틱'
        else:
            pending = any(h['method']=='offset' for h in f['hits'])
            line = f"{t/120:.2f}초  ·  "+('접촉권' if pending else '접촉' if f['hits'] else '공중')
        lower.append(line)
    return list(top)+lower


def text(d,x,y,s,color):
    for size in range(41,34,-1):
        face = font(size)
        a,b,c,e = d.textbbox((0,0),s,font=face)
        if c-a<=406:
            d.text((round(x-(a+c)/2),round(y-(b+e)/2)),s,fill=color,font=face)
            return
    raise ValueError(('Label width',s))


def ring(d,p,color,r=14):
    x,y = p
    if min(x,y,540-x,540-y)<=r+4:
        return
    for size,width,ink in ((r+3,9,INK),(r,5,color)):
        d.ellipse((x-size,y-size,x+size,y+size),outline=ink,width=width)


def annotate(im,row,record,archive,meta):
    d = ImageDraw.Draw(im)
    i,v = row['id'],row['view']
    k,t = record['trial'],record['time']
    f = archive[k][t]
    pts = record['centres']
    def xy(j):
        return pts[j*2:j*2+2]
    if v in (1,2,13):
        ring(d,record['knee'],MINT)
        ring(d,xy(9),GOLD)
        if v==13:
            for p in (xy(0),record['shoulder']):
                ring(d,p,MINT)
    if v==3 and record['panel']:
        focus = 2 if i==13 else 4 if i==14 else -1
        if focus>=0:
            ring(d,xy(focus),GOLD,25)
    if v in (7,8):
        # Brackets follow measured support elevations in each camera.
        floors = {s['tread']:s for s in meta[k]['floors']}
        top = vec(floors[0]['p'])[1]+vec(floors[0]['size'])[1]/2
        low = floors.get(1,floors[0])
        bottom = vec(low['p'])[1]+vec(low['size'])[1]/2
        def mark(x,y):
            return tuple(project(record,[x,y,0]))
        if i in (28,29):
            for foot in (9,12):
                ring(d,xy(foot),GOLD)
            if i==29:
                y = vec(f['pieces'][9]['p'])[1]-f['pieces'][9]['radius']
                d.line((mark(.15,y),mark(.15,y+(top-y)*row['tick']/60)),GOLD,6)
        if (i==30 and not record['column']) or i in (31,35,36,37):
            u = row['tick']/60 if i in (30,35) else 1.
            d.line((mark(.15,top),mark(.15+u*.30,top)),MINT,5)
            if bottom<top and i!=35:
                u = row['tick']/60 if i in (31,36) else 1.
                d.line((mark(.45,top),mark(.45,top+u*(bottom-top))),GOLD,7)
                d.line((mark(.40,bottom),mark(.50,bottom)),GOLD,6)
    if v in (5,6):
        x,y = record['point']
        for j in range(0,200,20):
            d.line((x,y+j,x,y+j+10),PAPER,width=4)
        ring(d,record['ankle'],GOLD,22)
    if v in (10,11,12) and (k!='rest' and not (v==10 and record['column']==0)):
        if t<=8:
            x,y = record['point']
            d.line((x-110,y,x-20,y),GOLD,width=8)
            d.polygon([(x-12,y),(x-38,y-15),(x-38,y+15)],fill=GOLD)
            ring(d,(x,y),GOLD,13)
        if v==12:
            ring(d,record['shoulder'],GOLD)
            ring(d,xy(3),MINT,19)
        else:
            ring(d,xy(0),PAPER,12)
    if v==14:
        a,b = record['launch'],xy(0)
        if t>=0:
            d.line((tuple(a),tuple(b)),GOLD,width=5)
            ring(d,a,PAPER,12)
        ring(d,b,GOLD,13)
    if 12<=i<=15 or v in (2,7,8,9,15):
        for j,h in enumerate(f['hits']):
            ring(d,record['contacts'][2*j:2*j+2],ROSE,15)
    if v in (9,15) and record['panel'] and t>=meta[k]['first']:
        # Retain the first measured mark as the later contacts move.
        hit = archive[k][meta[k]['first']]['hits'][0]
        first = project(record,vec(hit['point']))
        ring(d,first,GOLD,21)


def panel(rgb,row,records,archive,meta):
    if rgb.size!=(1080,1080) or len(records)!=4:
        raise ValueError('Need both columns and both views')
    tile = Image.new('RGB',(984,984),INK)
    pen = ImageDraw.Draw(tile)
    for j,(r,label) in enumerate(zip(records,labels(row,records,archive),strict=True)):
        x,y = j%2*540,j//2*540
        part = rgb.crop((x,y,x+540,y+540))
        annotate(part,row,r,archive,meta)
        tile.paste(part.resize((432,432),Image.Resampling.LANCZOS),(60+j%2*432,60+j//2*492))
        text(pen,276+j%2*432,29+j//2*492,label,MINT if j==0 else GOLD if j==1 else PAPER)
    pen.line((492,60,492,491),INK,width=5)
    pen.line((492,552,492,983),INK,width=5)
    return tile


def sheet(items):
    result = Image.new('RGB',(1125,375*((len(items)+2)//3)),INK)
    pen = ImageDraw.Draw(result)
    for j,(i,row,im) in enumerate(items):
        x,y = j%3*375,j//3*375
        result.paste(im.resize((342,342),Image.Resampling.LANCZOS),(x+16,y))
        pen.text((x+20,y+344),f'{i:03}     D{row["view"]}     {row["id"]} + {row["tick"]}',
                 fill=PAPER,font=font(17))
    return result
