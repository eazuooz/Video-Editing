"""Bilingual guide for the original 115 capture, independent of the stored v1 sheets."""
from PIL import Image, ImageDraw
from checks115 import match
from guide115 import DARK, FONT, GOLD, KEYS, MINT, PAPER, font, sheet, text
from score115 import expected

# Keep the original 24 comparison points. A second set covers both sides of
# the gate, registration, stamp reset, playback and pending-list transitions.
REVIEW_KEYS = (
    (4,44),(4,45),(7,28),(8,30),(8,60),(12,23),(12,24),(17,30),(17,32),
    (20,30),(20,36),(21,31),(21,32),(21,60),(27,44),(27,45),(29,60),
    (30,0),(30,30),(30,60),(31,0),(31,24),(31,25),(32,22),(32,60),
    (33,44),(33,45),(35,60),(36,60),(37,28),(37,60),(38,60),(39,0),
    (39,60),(40,0),(40,12),(40,29),(40,30),(40,42),(40,60),(41,0),
    (41,12),(41,29),(41,30),(41,46),(41,51),(41,52),(41,60),
)


def _ko(lang):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    return lang=='ko'


def registered(board):
    # D9 opens with a completed empty pass. ready alone also holds there.
    return board['op']=='manual' and board['order']==[40]


def next_value(b):
    # The set can still grow until the last visit of this turn.
    return str(len(b['following'])) if b['done'] else '…'


def moving(b):
    # During sub-cell interpolation the completed move counter must not be
    # read as the motion currently being drawn.
    return (b['x'],b['y'])!=(b['cell']%9,b['cell']//9)


def columns(row,lang='ko'):
    ko = _ko(lang)
    if row['id'] not in (35,36):
        return ()
    labels = ('전체','문 주변') if ko else ('All','Near gate')
    return tuple(f'{name}  {len(expected(row,j==1)["order"])}'+('칸' if ko else ' cells')
                 for j,name in enumerate(labels))


def captions(row,lang='ko'):
    ko = _ko(lang)
    def tr(a,b):
        return a if ko else b
    i,v = row['id'],row['view']
    b = expected(row)
    n,m = b['visits'],b['moves']
    opening = bool(row['door'] and not b['open'])
    gate = tr('문이 열렸어요','Gate open') if b['open'] else tr('닫힌 문','Gate closed')
    if opening:
        return (tr('문을 빼는 중','Removing the gate'),
                tr('아래 판에는 다 빼면 반영해요','Grid updates once the gate is out'))
    if v==1:
        return tr('내 모래시계  ·  목 부분 확대','My hourglass  ·  A closer look'),gate
    if v==2:
        diagonal = i==8
        top = tr('오른쪽 아래만 빈 경우','Only the lower right starts open') if diagonal else tr(
            '바로 아래가 빈 경우','The cell below starts empty')
        if b['done']:
            bottom = tr('오른쪽 아래로 한 칸','One step down and right') if diagonal else tr(
                '바로 아래로 한 칸','One step straight down')
        elif moving(b):
            bottom = tr('오른쪽 아래로 이동 중','Moving down and right') if diagonal else tr(
                '아래로 이동 중','Moving straight down')
        else:
            bottom = tr('출발 칸 하나를 검사해요','Check the starting cell')
        return top,bottom
    if v==3:
        return tr('아래 세 칸을 모두 막으면?','All three cells below are blocked'),(
            tr('물  ·  옆으로도 이동','Water can also move sideways') if b['water'] else
            tr('모래  ·  아래쪽만 검사','Sand only checks below'))
    if v in (4,5):
        top = tr('같은 차례를 다시 볼게요','Replay of the same pass') if i==15 else (
            tr('위에서 아래로  ·  표시 없이','Top to bottom  ·  No stamp') if v==4 else
            tr('아래에서 위로  ·  표시 없이','Bottom to top  ·  No stamp'))
        bottom = tr(f'검사 {n}칸   ·   이동 {m}번',f'Checked {n} cells   ·   Moves {m}')
        if moving(b):
            bottom = tr(f'검사 {n}칸 완료  ·  이동 중',f'{n} checked  ·  Moving')
        return top,bottom
    if v==6:
        top = (tr('다음 차례에는 다시 움직여요','A fresh turn allows another move')
               if row['op']=='later' else tr('흰 점은 이번 차례의 처리 표시','White dot marks this turn'))
        t,h = b['turn'],b['skipped']
        if moving(b):
            return top,tr(f'{t}번째 차례  ·  이동 중',f'Turn {t}  ·  Moving')
        return top,tr(f'{t}번째 차례   ·   이동 {m}번   ·   건너뜀 {h}번',
                      f'Turn {t}   ·   Moves {m}   ·   Skips {h}')
    if v==7:
        return gate,tr(f'다음에 볼 칸 {next_value(b)}개',f'Next list  ·  {next_value(b)} cells') if b['done'] else (
            tr('멈춘 모래를 검사해요','Check the resting grain'))
    if v==8:
        return gate,tr(f'{b["turn"]}번째 차례   ·   검사 {n}칸',f'Turn {b["turn"]}   ·   Checked {n} cells')
    if v==9:
        top = tr('문은 그대로  ·  밀지 않아요','Gate stays open  ·  No push')
        if not registered(b):
            return top,tr('목록은 아직 비어 있어요','The list is still empty')
        if moving(b):
            return top,tr('등록한 한 칸  ·  이동 중','One cell listed  ·  Moving')
        return top,tr(f'목록에 넣은 칸 1개   ·   이동 {m}번',f'Cells listed 1   ·   Moves {m}')
    if v==10:
        top = tr('같은 한 알  ·  문을 연 첫 차례','One grain  ·  First pass after opening')
        labels = columns(row,lang)
        if labels:
            return top,'   ·   '.join(labels)
        if i<37:
            return top,gate if not b['ready'] else tr('왼쪽은 전체  ·  오른쪽은 문과 둘레','All cells  ·  Gate and neighbors')
        c = expected(row,True)
        return top,tr(f'왼쪽 검사 {n}칸   ·   오른쪽 검사 {c["visits"]}칸',
                      f'Left {n} checked   ·   Right {c["visits"]} checked')
    if i==38:
        return tr('먼저 출발 영역을 표시해요','First outline the starting area'),tr(
            '떠난 자리와 둘레  ·  9칸','Old cell and neighbors  ·  9 cells')
    if i==39:
        return tr('도착한 자리도 더해요','Include the destination too'),tr(
            '겹치는 6칸은 한 번만  ·  총 12칸','6 cells overlap  ·  12 distinct cells')
    t = b['turn']-1
    pending = next_value(b)
    suffix = '칸' if b['done'] else ''
    return (tr(f'문을 연 뒤 {t}번째 차례',f'Pass {t} since opening'),
            tr(f'검사 {n}칸   ·   다음 목록 {pending}{suffix}',f'Checked {n}   ·   Next list {pending}'))


def sides(row,lang='ko'):
    ko = _ko(lang)
    b = expected(row)
    v = row['view']
    if v==10:
        return ()
    if v==1:
        status = (('열림','Open') if b['open'] else
                  ('대기','Wait') if row['door'] else ('닫힘','Closed'))
        return (('아래 판' if ko else 'Grid',status[0 if ko else 1]),
                ('모래','1알') if ko else ('Grain','1'))
    if v in (4,5,6):
        direction = ('위부터' if ko else 'Top') if v!=5 else ('아래부터' if ko else 'Bottom')
        return ((direction,'↓' if v!=5 else '↑'),
                (('완료' if ko else 'Done') if moving(b) else ('이동' if ko else 'Moves'),str(b['moves'])))
    if v==9:
        return (('칸 등록' if ko else 'List cell','(4, 4)' if registered(b) else '—'),
                ('검사 완료' if ko else 'Checked',str(b['visits'])))
    if v in (7,8,11):
        return (('검사' if ko else 'Checked',str(b['visits'])),
                ('다음 목록' if ko else 'Next list',next_value(b)))
    return (('물' if b['water'] else '모래','1') if ko else ('Water' if b['water'] else 'Sand','1'),
            (('완료' if ko else 'Done') if moving(b) else ('이동' if ko else 'Moves'),str(b['moves'])))


def registration_colour(row,pair):
    if row['view']!=9:
        raise ValueError('Only D9 has a manual registration field')
    actual = registered(pair[1]['boards'][0])
    if actual!=registered(expected(row)):
        raise ValueError('Registration disagrees with the recorded order')
    return '#125445' if actual else '#19344b'


def neighborhood_lines(board,count):
    """Open a gap only where a horizontal boundary would cross the falling grain."""
    if count not in (1,2):
        raise ValueError(count)
    x,y = board['origin']
    gx,gy = board['grain']
    half = .5*board['scale']+4
    for j in range(count):
        cy = y+540+j*board['scale']
        r = 1.5*board['scale']+(4 if j==0 else -3)
        colour = GOLD if j==0 else MINT
        for edge in (x-r,x+r):
            yield (edge,cy-r,edge,cy+r),colour
        for edge in (cy-r,cy+r):
            if abs(edge-(540+gy))>half:
                yield (x-r,edge,x+r,edge),colour
            else:
                yield (x-r,edge,gx-half,edge),colour
                yield (gx+half,edge,x+r,edge),colour


def panel(rgb,row,pair,lang='ko'):
    if rgb.size!=(1080,1080) or rgb.mode!='RGB' or len(pair)!=2:
        raise ValueError('Need two 1080 by 540 Unity views')
    match(row,pair[0]['frame'],pair)
    marked = rgb.copy()
    pen = ImageDraw.Draw(marked)
    i = row['id']
    for j,(label,value) in enumerate(sides(row,lang)):
        x = (160,920)[j]
        if j==0 and row['view']==9:
            pen.rounded_rectangle((x-123,715,x+123,906),radius=23,
                                  fill=registration_colour(row,pair),outline=MINT,width=5)
        text(pen,x,765,label,45,PAPER,214 if j==0 and row['view'] in (4,5,6) else 285)
        text(pen,x,850,value,60,MINT if j==0 else GOLD,285)
    if row['view']==11 and i in (38,39):
        # The first two lists share six addresses. Trace their individual
        # boundaries before showing the union. Neither draws on the grain.
        for line,colour in neighborhood_lines(pair[1]['boards'][0],1 if i==38 else 2):
            pen.line(line,fill=colour,width=5)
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
    if columns(row,lang):
        for x,value in zip((282,702),columns(row,lang),strict=True):
            text(pen,x,522,value,38,MINT if (i==35)==(x<500) else PAPER,395)
    else:
        text(pen,492,522,bottom,38,PAPER,860)
    return tile
