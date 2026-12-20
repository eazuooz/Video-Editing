"""Harbour labels. The central 1080 x 780 is the original, unannotated viewport."""
from functools import lru_cache
from math import hypot
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
import score127 as score


FONT = Path('C:/Windows/Fonts/malgunbd.ttf')
INK, WHITE, GOLD, MINT = '#071b2b','#f4fcff','#ffde70','#72f5dd'
BAND = 150


@lru_cache(None)
def font(size):
    return ImageFont.truetype(str(FONT),size)


@lru_cache(1)
def _glyphs():
    with TTFont(str(FONT),lazy=True) as face:
        return frozenset(face.getBestCmap())


def _caption(row,lang):
    """One heading and one to three lower readouts aligned to the Unity scene."""
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')

    def tr(ko,en):
        return ko if lang=='ko' else en

    q = score.readings(row)
    i,v,t = row['id'],row['view'],row['clock']
    n,r,c = q['count'],q['radius'],q['center']
    phase = q['group']
    group = q['staggered']
    if v in (1,22):
        return (tr('자체 실험  ·  함께 항해하는 배들','Our experiment  ·  Sailing together') if v==1
                else tr(f'{n:,}척은 같은 속도로 이동',f'{n:,} boats hold the same speed'),
                tr(f'{phase}조  ·  지금 판단하는 배 {group}척',f'Group {phase}  ·  {group} boats decide now'))
    if v==2:
        x,z = q['grid']
        return (tr('직접 만든 항구  ·  배치 실험','Our harbour  ·  A test formation'),
                tr(f'{x}열 {z}행    {n:,}척    간격 {q["spacing"]} m',
                   f'{x} by {z}    {n:,} boats    {q["spacing"]} m apart'))
    if v==3:
        return (tr(f'노란 배 {c}번의 이웃 찾기',f'Find neighbours of yellow boat {c}'),
                tr(f'두 배의 중심 거리 {r} m 이하',f'Centres at most {r} m apart'))
    if v==4:
        return (tr('가장 먼 배까지 확인할까요?','Check the farthest boat too?'),
                tr(f'중심 거리 약 {q["farthest"]:.1f} m  ·  반경 밖',
                   f'About {q["farthest"]:.1f} m apart  ·  Out of range'))
    if v==5:
        return (tr('각자 나를 뺀 모든 배를 확인','Each captain checks every other boat'),
                tr(f'한 척이 {n-1:,}번 확인',f'{n-1:,} checks per boat') if i==12 else
                tr(f'{n:,}척  ×  {n-1:,}번  =  {q["allTests"]:,}번',
                   f'{n:,} × {n-1:,} = {q["allTests"]:,} checks'))
    if v==6:
        direction = {15:tr('서로 한 번씩 확인','One check each way'),
                     16:tr('노란 배가 청록 배를 확인','Yellow checks teal'),
                     17:tr('청록 배도 노란 배를 확인','Teal checks yellow too')}
        return (tr('선장마다 따로 셉니다','Count each captain’s check'),
                direction[i]+tr('  ·  한 쌍에 두 번','  ·  Two per pair') if i==17 else direction[i])
    if v==7:
        return (tr('각 구간의 시작과 끝을 표시','Mark the start and end of each step'),
                (tr('이웃 찾기','Find neighbours'),tr('항로 결정','Choose course')))
    if v==8:
        return (tr('이웃 찾기  ·  바다에 격자 그리기','Finding neighbours with a grid'),
                tr(f'한 칸의 너비 {r} m  ·  반경 {r} m',f'Cell width {r} m  ·  Radius {r} m'))
    if v in (9,10):
        a,b = r-.1,r+.1
        if v==9:
            return (tr(f'경계 확대  ·  {a:g} m와 {b:g} m',f'Zoom in  ·  {a:g} m and {b:g} m'),
                    tr(f'칸은 달라도 중심 거리 {b-a:.1f} m',f'Different cells  ·  Only {b-a:.1f} m apart'))
        gap = hypot(b-a,b-a)
        return (tr('모서리 너머도 이웃일 수 있어요','Across a corner can be close too'),
                tr(f'대각선으로 약 {gap:.2f} m',f'About {gap:.2f} m diagonally') if i!=29 else
                tr('내 칸 1개 + 옆 4개 + 대각선 4개','1 home cell + 4 sides + 4 corners'))
    if v==11:
        return (tr(f'반지름 {r} m  ·  한 칸 너비와 같아요',f'Radius {r} m  ·  One cell wide'),
                tr('원이 아홉 칸을 벗어나지 않아요','The circle fits inside the nine cells'))
    if v==12:
        return (tr(f'{c}번을 뺀 후보 {q["candidates"]}척',f'{q["candidates"]} candidates besides boat {c}'),
                tr(f'중심 거리 {r} m 이하  ·  {q["neighbours"]}척',
                   f'{q["neighbours"]} boats within {r} m') if i==35 else
                tr('원 밖에 있는 후보도 있어요','Some candidates are out of range'))
    if v==13:
        return (tr(f'{n:,}척의 이웃 목록 모두 일치',f'All {n:,} neighbour lists match') if i==38 else
                tr(f'{n:,}척  ·  같은 배치에서 검사',f'{n:,} boats  ·  Same positions'),
                tr(f'이웃 합계 {q["accepted"]:,}건  ·  방향별 집계',
                   f'{q["accepted"]:,} matches, counting both ways') if i==38 else
                tr(f'거리 검사 {q["allTests"]:,}번에서 {q["localTests"]:,}번',
                   f'Checks fall from {q["allTests"]:,} to {q["localTests"]:,}'))
    if v==14:
        return (tr(f'{q["localTests"]:,}번은 거리 검사만 센 값',
                   f'{q["localTests"]:,} counts only distance checks') if i==39 else
                tr('칸에 등록하는 시간은 별도로 측정','Time the grid setup separately'),
                (tr('칸에 등록','Fill grid'),tr('거리 검사','Test distance'),tr('항로 결정','Set course')))
    if v==15:
        return (tr(f'밀집 예시  ·  한 칸에 점 {n:,}개',f'Crowding test  ·  {n:,} dots in one cell'),
                tr(f'거리 검사도 다시 {q["oneCell"]:,}번',f'Back to {q["oneCell"]:,} distance checks') if i==44
                else tr('같은 칸이면 모두 후보예요','All other dots become candidates'))
    if v==16:
        fps,period = q['fps'],q['period']
        return (tr(f'설정  ·  화면 {fps} Hz    항로 판단 {fps//period} Hz',
                   f'Setup  ·  Draw {fps} Hz    Decide {fps//period} Hz'),
                f'{t+1} / {period}    '+(tr('항로 결정','Pick a course') if t==0 else
                                        tr('같은 항로로 계속 이동','Keep moving on course')))
    if v in (17,18):
        active = q['simultaneous'] if v==17 else group
        return (tr('한꺼번에 항로 결정','Everyone decides together') if v==17 else
                tr(f'여섯 조 중 {phase}조 차례',f'Group {phase} of six takes its turn'),
                tr(f'화면 {t+1} / 6  ·  {active:,}척 판단',
                   f'Frame {t+1}  ·  {active:,} decisions'))
    if v==19:
        left,right = q['peak']
        return (tr(f'여섯 장의 판단 합계는 각각 {n:,}건',f'{n:,} decisions each over six frames'),
                (tr(f'동시 최고 {left:,}건',f'Together  ·  Peak {left:,}'),
                 tr(f'분산 최고 {right:,}건',f'Split  ·  Peak {right:,}')))
    if v in (20,21):
        if t<q['event']:
            header = tr('경과 0장  ·  정기 판단 완료','Frame 0  ·  Course just set')
        elif t==q['event']:
            header = tr('경과 1장  ·  장애물 등장','Frame 1  ·  Barrier appears')
        elif t<q['nextQuery']:
            header = tr(f'경과 {t}장  ·  정기 판단까지 {q["nextQuery"]-t}장',
                        f'Frame {t}  ·  Next turn in {q["nextQuery"]-t}')
        else:
            header = tr(f'경과 {t}장  ·  정기 판단은 {q["delay"]}장 늦게',
                        f'Frame {t}  ·  Turn comes {q["delay"]} frames late')
        if t==0:
            return header,(tr('정기 확인','Scheduled'),tr('매 장 확인','Every frame'))
        return header,(
            tr('정기  ·  목표 속도 0','Target speed 0') if t>=q['nextQuery'] else
            tr('정기  ·  목표 속도 유지','Hold target speed'),
            tr('매 장  ·  목표 속도 0','Target speed 0'))
    raise ValueError('Unknown harbour view')


def titles(row,lang='ko'):
    heading,lower = _caption(row,lang)
    return heading,lower if isinstance(lower,str) else '    '.join(lower)


@lru_cache(512)
def _fit(s,width,preferred):
    """At 375 px a 38 px label stays over 13 px. Never shrink past that."""
    if set(map(ord,s))-_glyphs():
        raise ValueError(('Missing glyph',s))
    for size in range(preferred,37,-1):
        face = font(size)
        a,b,c,d = face.getbbox(s)
        if c-a<=width and d-b<=BAND-48:
            return face,a,b,c,d
    raise ValueError(('Label too wide',s,width))


def layout(row,lang='ko'):
    """Centre by ink bounds, leaving margins at both panel edges and dividers."""
    head,lower = _caption(row,lang)
    cells = (lower,) if isinstance(lower,str) else lower
    colors = (GOLD,MINT) if row['view'] in (20,21) else (MINT,)*len(cells)
    result = []
    for j,items in enumerate(((head,),cells)):
        w = 1080//len(items)
        for k,s in enumerate(items):
            face,a,b,c,d = _fit(s,w-(96 if len(items)==1 else 48),48 if j==0 else 46)
            x = k*w+(w-a-c)//2
            y = j*(1080-BAND)+(BAND-b-d)//2
            result.append((s,x,y,face,WHITE if not j else colors[k]))
    return result


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Expected one 1080 square')
    labels = layout(row,lang)
    out = rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    draw = ImageDraw.Draw(out)
    draw.rectangle((0,0,1079,BAND-1),fill=INK)
    base = 1080-BAND
    draw.rectangle((0,base,1079,1079),fill=INK)
    for i in range(1,len(labels)-1):
        x = i*1080//(len(labels)-1)
        draw.line((x,base+34,x,1045),fill='#496274',width=3)
    for s,x,y,face,color in labels:
        draw.text((x,y),s,font=face,fill=color)
    return out


def contact_sheet(images,cols=4):
    frames = list(images)
    if (not frames or type(cols)!=int or cols<1
            or any(im.size!=(1080,1080) for im in frames)):
        raise ValueError('Expected annotated 1080 squares')
    w = 375
    out = Image.new('RGB',(cols*w,((len(frames)+cols-1)//cols)*w),INK)
    for i,im in enumerate(frames):
        tile = im.resize((w,w),Image.Resampling.LANCZOS)
        out.paste(tile,(i%cols*w,i//cols*w))
    return out
