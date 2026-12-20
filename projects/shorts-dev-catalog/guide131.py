"""A bilingual reading guide for the 131 pilot. No annotation touches the scene."""
from functools import lru_cache
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score131 as score

FONT = Path('C:/Windows/Fonts/malgunbd.ttf')
INK, WHITE, MINT, CORAL = '#10282b','#f4fbff','#7cf2dc','#ffab95'
BAND = 150


@lru_cache(None)
def font(size):
    return ImageFont.truetype(str(FONT),size)


@lru_cache(1)
def _glyphs():
    with TTFont(str(FONT),lazy=True) as face:
        return frozenset(face.getBestCmap())


def titles(row,lang='ko'):
    if lang not in ('ko','en'):
        raise ValueError('Unknown language')
    i,v = row['id'],row['view']
    clock,scan,walk = row['clock'],row['scan'],row['walk']
    f = row['focus']
    n = row['cells'][f].bit_count() if f>=0 else 0

    def tr(ko,en):
        return ko if lang=='ko' else en

    if v==1:
        turn = row['turn']
        note = (tr('서로 열려서 통과','Both open  ·  Path connects') if turn==90 else
                tr(f'오른쪽 길 회전  {turn}°',f'Turning the right tile  {turn}°') if turn else
                tr('한쪽만 열린 길','Only one side opens'))
        return tr('온실 산책로  ·  길이 이어질까?', 'Greenhouse  ·  Will it connect?'),note
    if v==2:
        return tr('화단 두 장  ·  둘 다 닫힘','Two beds  ·  Both closed'),tr('경계 일치  ·  통행 불가','Matching edges  ·  No passage')
    if v==3:
        return tr(f'방향별 모양  {clock} / 12',f'Tile shapes  {clock} / 12'),(
            tr('화단 1  ·  직선 2','1 bed  ·  2 straights'),
            tr('모퉁이 4','4 corners'),tr('세 갈래 4','4 forks'),tr('네거리 1','1 crossroads'))[i-8]
    if v in (4,5,7):
        rule = tr('노란 칸  ·  조건 없음','Yellow square  ·  No limits')
        if clock:
            rule = (tr('왼쪽 길을 놓고 검사 전','Left tile placed  ·  Before filtering') if n==12 else
                    tr('왼쪽으로 열린 길','Must open to the left') if clock==1 else
                    tr('왼쪽 열림  ·  위 닫힘','Left open  ·  Top closed') if clock==2 else
                    tr('왼쪽 열림  ·  위아래 닫힘','Left open  ·  Top and bottom closed'))
        return rule,tr(f'노란 칸에 남은 모양  {n}',f'Choices for yellow  {n}')
    if v==6:
        return (tr('가로 길 바로 위  ·  아래가 닫힘','Upper neighbor  ·  Bottom closed') if f==0 else
                tr('가로 길 바로 아래  ·  위가 닫힘','Lower neighbor  ·  Top closed'),
                tr(f'민트 칸에 남은 모양  {n}',f'Choices for mint  {n}'))
    if v==8:
        done = sum(b.bit_count()==1 for b in row['cells'])
        top = (tr('후보가 적은 칸부터 선택','Pick a square with few options') if i==21 else
               tr('이웃의 후보 줄이기','Reduce neighboring choices') if i==22 else
               tr('파동 함수 붕괴','Wave function collapse'))
        return top,tr(f'점 하나가 후보 한 장  ·  확정 {done} / 24',
                      f'One dot per option  ·  {done} / 24 set')
    if v==9:
        return tr('위아래는 화단  ·  두 구역','Two plots  ·  Beds above and below'),(
            tr('양끝에서 시작','Start at opposite ends') if not clock else
            tr('길과 화단  ·  따로 채우기','Path and bed  ·  Fill separately') if row['gap'] else
            tr('가운데 1곳 불일치','One mismatch in the middle'))
    if v==10:
        return (tr('가운데 줄은 열려야 함','Middle row must open') if i==28 else
                tr('오른쪽 끝 화단 고정','Far right bed locked'),
                tr('경계에 맞는 후보 0','No tile fits at the join') if not n else
                tr('경계 칸에 화단만 남음','Only a bed left at the join'))
    if v==11:
        return (tr('경계  ·  닫힘  열림  닫힘','Join  ·  Closed  Open  Closed'),
                tr(f'오른쪽 길  {clock} / 4칸',f'Paths on right  {clock} / 4'))
    if v==12 or i in (41,53):
        top = (tr('두 고리  ·  이웃 검사','Two loops  ·  Check each join') if i!=41 else
               tr('길을 연 뒤  ·  이웃 검사','Check again after joining'))
        return top,tr(f'확인한 경계  {scan} / 38  ·  모두 일치',f'Checked  {scan} / 38  ·  All match') if scan else tr('판 안의 이음새만 확인','Check internal edges only')
    if v==13:
        return tr('왼쪽 입구에서 갈 수 있는 길','Reachable from the left gate'),(
            tr('왼쪽 6칸  ·  출구에 못 닿음','6 squares  ·  No route to exit') if walk==120 else
            tr('노란 수레로 출발','Start with the yellow cart'))
    if i==40:
        return tr('가운데 두 칸만 바꾸기','Change only the middle pair'),(
            tr('두 고리 연결','Loops connected') if row['cells'][8] & (1<<14) else tr('사이 막힘','No path between loops'))
    if i in (42,54):
        return tr('입구부터 출구까지','From entrance to exit'),(
            tr('6칸 경로  ·  출구 도착','6-tile route  ·  Exit reached') if walk==300 else
            tr('갈 수 있는 길 12칸','12 reachable path tiles') if row['cells'][8]==1<<14 else
            tr('갈 수 있는 길 6칸','6 reachable path tiles'))
    if v==15:
        return tr('위는 한 번에  ·  아래는 나눠서','One batch above  ·  Two below'),(
            tr('두 줄 모두 6번과 7번 사이가 끊김','Both break between 6 and 7') if i==45 else
            tr('두 줄의 8칸이 모두 같음','All 8 positions agree') if clock==4 else
            tr('위치마다 정해진 추첨','Same draw at each location'))
    if v==16:
        return tr('첫 칸이 어디까지 영향을 줄까?', 'How far does the first choice reach?'),(
            tr(f'직접 선택 1칸  ·  전파 {clock-1}칸',f'1 chosen  ·  {clock-1} forced') if clock else
            tr('가운데 줄은 길 또는 화단','Middle row  ·  Path or bed'))
    if v==17:
        return tr('처음 만든 정원  ·  길 찾기','First garden  ·  Find a route'),(
            tr('아래 고리 4칸은 따로 떨어짐','4 tiles still cut off below') if i==52 else
            tr('8칸 경로  ·  출구 도착','8-tile route  ·  Exit reached') if walk==420 else
            tr('위로 돌아가는 길','Follow the upper path'))
    raise ValueError(('Unexpected cue',i))


@lru_cache(1024)
def _text(s):
    if set(map(ord,s))-_glyphs():
        raise ValueError(('Missing glyph',s))
    for size in range(53,40,-1):
        face = font(size)
        a,b,c,d = face.getbbox(s)
        if c-a<=980 and d-b<=BAND-48:
            return (1080-a-c)//2,(BAND-b-d)//2,face
    raise ValueError(('Caption too wide',s))


def warning(row):
    return (row['id'] in (4,28,29,30,38,39,45,52) or
            (row['view']==9 and row['gap']==0))


def layout(row,lang='ko'):
    labels = []
    for j,s in enumerate(titles(row,lang)):
        x,y,face = _text(s)
        tone = CORAL if warning(row) else MINT
        labels.append((s,x,y+j*(1080-BAND),face,tone if j else WHITE))
    return labels


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Expected a 1080 square')
    labels = layout(row,lang)
    out = rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    draw = ImageDraw.Draw(out)
    for j,(s,x,y,face,colour) in enumerate(labels):
        base = j*(1080-BAND)
        draw.rectangle((0,base,1079,base+BAND-1),fill=INK)
        draw.text((x,y),s,font=face,fill=colour)
    return out


def contact_sheet(images,cols=4):
    frames = list(images)
    if (not frames or type(cols)!=int or cols<1
            or any(im.size!=(1080,1080) for im in frames)):
        raise ValueError('Expected annotated 1080 squares')
    size = 375
    out = Image.new('RGB',(cols*size,((len(frames)+cols-1)//cols)*size),INK)
    for i,im in enumerate(frames):
        tile = im.resize((size,size),Image.Resampling.LANCZOS)
        out.paste(tile,(i%cols*size,i//cols*size))
    return out
