"""Reading marks for the two actual Unity views of the teaching hourglass."""
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from score115 import expected

FONT = Path('C:/Windows/Fonts/malgunbd.ttf')
PAPER, GOLD, MINT, ROSE, DARK = '#f8f7ed','#ffd66f','#65f3d1','#ff9583','#0c1c2b'
KEYS = ((3,0),(4,22),(5,60),(7,60),(8,60),(10,60),(11,60),(13,35),
        (14,60),(17,32),(20,36),(21,10),(21,60),(26,60),(28,60),(29,60),
        (31,25),(32,60),(35,60),(37,60),(38,60),(39,0),(41,29),(41,60))


@lru_cache(None)
def font(size):
    return ImageFont.truetype(str(FONT),size)


def captions(row,lang='ko'):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    i,v = row['id'],row['view']
    b = expected(row)
    def tr(ko,en):
        return ko if lang=='ko' else en
    moves,visits,nxt = b['moves'],b['visits'],len(b['following'])
    gate = tr('문이 열렸어요','Gate open') if b['open'] else (
        tr('문을 빼는 중','Removing gate') if row['door'] else tr('닫힌 문','Gate closed'))
    if v==1:
        return tr('내 모래시계  ·  목 부분 확대','My hourglass  ·  A closer look'),gate
    if v==2:
        return tr('모래 한 알  ·  한 칸만 검사','One grain  ·  One cell checked'),(
            tr('바로 아래가 비었어요','Clear just below') if i<8 else
            tr('오른쪽 아래만 비었어요','Only the lower right is open'))
    if v==3:
        return tr('아래 세 칸을 모두 막으면?','All three cells below are blocked'),(
            tr('물  ·  옆으로도 이동','Water can also move sideways') if b['water'] else
            tr('모래  ·  아래쪽만 검사','Sand only checks below'))
    if v in (4,5):
        top = tr('같은 차례를 다시 볼게요','Replay of the same pass') if i==15 else (
            tr('위에서 아래로  ·  표시 없이','Top to bottom  ·  No stamp') if v==4 else
            tr('아래에서 위로  ·  표시 없이','Bottom to top  ·  No stamp'))
        return top,tr(f'검사 {visits}칸   ·   이동 {moves}번',f'Checked {visits} cells   ·   Moves {moves}')
    if v==6:
        t = b['turn']
        return (tr('흰 점은 이번 차례의 처리 표시','White dot marks this turn'),
                tr(f'{t}번째 차례   ·   이동 {moves}번   ·   건너뜀 {b["skipped"]}번',
                   f'Turn {t}   ·   Moves {moves}   ·   Skips {b["skipped"]}'))
    if v==7:
        return gate,tr(f'다음에 볼 칸 {nxt}개',f'Next list  ·  {nxt} cells') if b['done'] else (
            tr('멈춘 모래를 검사해요','Check the resting grain'))
    if v==8:
        return gate,tr(f'{b["turn"]}번째 차례   ·   검사 {visits}칸',f'Turn {b["turn"]}   ·   Checked {visits} cells')
    if v==9:
        return (tr('문은 그대로  ·  밀지 않아요','Gate stays open  ·  No push'),
                tr(f'목록에 넣은 칸 {len(b["order"])}개   ·   이동 {moves}번',
                   f'Cells listed {len(b["order"])}   ·   Moves {moves}'))
    if v==10:
        top = tr('같은 한 알  ·  문을 연 첫 차례','One grain  ·  First pass after opening')
        if i<37:
            return top, gate if not b['ready'] else tr('왼쪽은 전체  ·  오른쪽은 문과 둘레','All cells  ·  Gate and neighbors')
        c = expected(row,True)
        return top,tr(f'왼쪽 검사 {visits}칸   ·   오른쪽 검사 {c["visits"]}칸',
                      f'Left {visits} checked   ·   Right {c["visits"]} checked')
    if i==38:
        return tr('떠난 자리부터 봐요','Start around the old cell'),tr('떠난 자리와 둘레  ·  9칸','Old cell and neighbors  ·  9 cells')
    if i==39:
        return tr('도착한 자리도 봐요','Include the destination too'),tr('겹치는 6칸은 한 번만  ·  총 12칸','6 cells overlap  ·  12 distinct cells')
    t = b['turn']-1
    return (tr(f'문을 연 뒤 {t}번째 차례',f'Pass {t} since opening'),
            tr(f'검사 {visits}칸   ·   다음 목록 {nxt}칸',f'Checked {visits}   ·   Next list {nxt}'))


def sides(row,lang):
    if row['view']==10:
        return ()
    b = expected(row)
    ko = lang=='ko'
    v = row['view']
    if v==1:
        status = (('열림','Open') if b['open'] else
                  ('이동','Pull') if row['door'] else ('닫힘','Closed'))
        return (('문' if ko else 'Gate',status[0 if ko else 1]),
                ('모래','1알') if ko else ('Grain','1'))
    if v in (4,5,6):
        direction = ('위부터' if ko else 'Top first') if v!=5 else ('아래부터' if ko else 'Bottom first')
        return ((direction,'↓' if v!=5 else '↑'),('이동' if ko else 'Moves',str(b['moves'])))
    if v==9:
        return (('칸 등록' if ko else 'List cell','(4, 4)' if b['ready'] else '—'),
                ('검사' if ko else 'Checked',str(b['visits'])))
    if v in (7,8,11):
        return (('검사' if ko else 'Checked',str(b['visits'])),
                ('다음 목록' if ko else 'Next list',str(len(b['following'])) if b['done'] else '…'))
    return (('물' if b['water'] else '모래', '1') if ko else ('Water' if b['water'] else 'Sand','1'),
            ('이동' if ko else 'Moves',str(b['moves'])))


def text(pen,x,y,value,size,color,width):
    face = font(size)
    a,b,c,d = pen.textbbox((0,0),value,font=face)
    if c-a>width:
        raise ValueError(('Label too long',value))
    pen.text((round(x-(a+c)/2),round(y-(b+d)/2)),value,font=face,fill=color)


def panel(rgb,row,pair,lang='ko'):
    if rgb.size!=(1080,1080) or rgb.mode!='RGB' or len(pair)!=2:
        raise ValueError('Need two 1080 by 540 Unity views')
    marked = rgb.copy()
    pen = ImageDraw.Draw(marked)
    i = row['id']
    for j,(label,value) in enumerate(sides(row,lang)):
        x = (160,920)[j]
        if j==0 and row['view']==9:
            selected = pair[1]['boards'][0]['ready']
            pen.rounded_rectangle((x-123,715,x+123,906),radius=23,
                                  fill='#125445' if selected else '#19344b',outline=MINT,width=5)
        text(pen,x,765,label,45,PAPER,285)
        text(pen,x,850,value,60,MINT if j==0 else GOLD,285)
    if row['view']==11 and i in (38,39):
        # The first two lists share six addresses. Trace their individual
        # boundaries before showing the union. Neither draws on the grain.
        b = pair[1]['boards'][0]
        x,y = b['origin']
        for j in range(1 if i==38 else 2):
            dy,r = y+540+j*b['scale'],1.5*b['scale']+(4 if j==0 else -3)
            pen.rectangle((x-r,dy-r,x+r,dy+r),outline=GOLD if j==0 else MINT,width=5)
    if row['view']==10:
        x,y = pair[1]['boards'][0]['grain']
        u,v = pair[1]['boards'][1]['grain']
        if abs(y-v)>.05:
            raise ValueError('Grain heights differ')
        if i==37:
            for center in range(round(x+215),round(u-208),16):
                pen.line((center,y+540,center+8,y+540),GOLD,width=4)
    if row['view'] in (4,5,6):
        b = pair[1]['boards'][0]
        x,y = b['origin']
        for j in range(b['moves']):
            cy = 540+y+(j+.5+(1 if row['op']=='later' else 0))*b['scale']
            pen.line((x-259,cy,x-225,cy),GOLD,width=7)
    tile = Image.new('RGB',(984,984),DARK)
    for k in (0,1):
        part = marked.crop((0,k*540,1080,k*540+540))
        tile.paste(part.resize((864,432),Image.Resampling.LANCZOS),(60,60+492*k))
    pen = ImageDraw.Draw(tile)
    top,bottom = captions(row,lang)
    text(pen,492,29,top,39,GOLD,860)
    if row['view']==10 and i in (35,36):
        for x,name in zip((282,702),('전체','문 주변') if lang=='ko' else ('All','Near gate')):
            b = pair[1]['boards'][int(x>500)]
            value = f'{name}  {len(b["order"])}'+('칸' if lang=='ko' else ' cells')
            text(pen,x,522,value,38,MINT if (i==35)==(x<500) else PAPER,395)
    else:
        text(pen,492,522,bottom,38,PAPER,860)
    return tile


def sheet(items):
    result = Image.new('RGB',(3*375,((len(items)+2)//3)*375),'#050d16')
    pen = ImageDraw.Draw(result)
    for j,(i,row,im) in enumerate(items):
        x,y = (j%3)*375,(j//3)*375
        result.paste(im.resize((342,342),Image.Resampling.LANCZOS),(x+16,y))
        pen.text((x+18,y+344),f'{i:03}     D{row["view"]}     {row["id"]} + {row["tick"]}',
                 fill=PAPER,font=font(17))
    return result
