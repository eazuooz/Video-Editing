"""Readable external labels for the actual Unity ring and score boards."""
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import score132 as score
import turns132 as model

FONT=Path('C:/Windows/Fonts/malgunbd.ttf')
INK='#0b1a2c'
WHITE='#fff9ec'
GOLD='#ffd875'
MINT='#80efdf'
BAND=150


@lru_cache(None)
def font(n):
    return ImageFont.truetype(str(FONT),n)


@lru_cache(1)
def _glyphs():
    with TTFont(str(FONT),lazy=True) as face:
        return frozenset(face.getBestCmap())


def titles(row,lang='ko'):
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    def tr(ko,en):
        return ko if lang=='ko' else en
    i,v,k,m = [row[key] for key in ('id','view','clock','mode')]
    state = score.snapshot(m,k)
    total = state['total']
    unit = tr('점',' pts')
    if v==8:
        return tr('첫 타격 비교  ·  각각 3대','First impact  ·  3 robots each'),tr(
            '작은 주먹 30점  ·  큰 주먹 75점','Small 30 pts  ·  Large 75 pts')
    if v in (14,15,16):
        rows = score.summary_rows(row)
        if v==16:
            return tr('세로로 겹친 주먹은 동시 적중','Stacked fists hit together'),tr(
                '위부터 5칸  ·  7칸  ·  9칸','Top to bottom  ·  5, 7, 9 slots')
        if v==15 and k>=180 and i!=57:
            completed = [tr(f'{n}칸 {r["end"]//60}초',f'{n} slots {r["end"]//60} s')
                         for n,r in zip((5,7,9),rows) if r['done']]
            return tr('점수와 복귀 완료 시각','Score and time to finish recovery'),(
                tr('완료  ','Done  ')+'   '.join(completed))
        return (tr('처음 2초의 누적 점수','Points in the first 2 seconds') if v==14
                else tr('점수와 복귀 완료 시각','Score and time to finish recovery'),
                '    '.join(tr(f'{n}칸  {r["points"]}점',f'{n} slots  {r["points"]}')
                            for n,r in zip((5,7,9),rows)))
    if v==1:
        return (tr('연습용 로봇 8대','8 training robots'),
                tr('고정 표적  ·  한 대당 한 번','Fixed target  ·  One turn each'))
    if v==2:
        return (tr('모두 허용  ·  동시 적중 8대','All admitted  ·  8 hit together') if k==30
                else tr('모두 허용  ·  표적은 고정','No limit  ·  Fixed target'),
                tr('청록 10점  ·  주황 25점','Teal 10 pts  ·  Orange 25 pts'))
    if v==9:
        return (tr('동시에 빌릴 수 있는 칸 7개','7 slots available at once'),
                {32:tr('공격이 끝나면 반납','Return slots after recovery'),
                 33:tr('작은 주먹  ·  2칸 필요','Small fist  ·  Needs 2 slots'),
                 34:tr('큰 주먹  ·  5칸 필요','Large fist  ·  Needs 5 slots'),
                 35:tr('현재 사용 0칸  ·  빈칸 7개','0 in use  ·  7 free')}[i])
    if 10<=v<=13:
        cap=model.CASES[score.CASES[m]]['budget']
        used=state['spent']
        label=tr(f'사용 {used} / {cap}칸   ·   빈칸 {cap-used}',
                 f'Using {used} of {cap} slots   ·   {cap-used} free')
        if i==46:
            return label,tr('다음은 4번  ·  5칸 필요','Next is 4  ·  Needs 5 slots')
        if i in (42,49) and k==120:
            return label,tr(f'첫 2초 합계  {total}점',f'First 2 seconds  {total} pts')
        if i==40 and k==60:
            return label,tr('1, 2번 반납  ·  3, 4번 출발','1 and 2 return  ·  3 and 4 go')
        active=', '.join(str(a+1) for a in state['holders'])
        return label,(tr(f'공격 허가  {active}번',f'Permits  {active}') if active
                      else tr('번호순으로 대기','Queue in number order'))
    if v in (6,7):
        return (tr('공격 허가 3장  ·  작은 주먹 먼저','3 permits  ·  Small fists first') if v==6
                else tr('공격 허가 3장  ·  큰 주먹 먼저','3 permits  ·  Large fists first'),
                tr('첫 타격  ','First impact  ')+str(total)+unit)
    first=tr('공격 허가 1장','One attack permit')
    if v in (17,18) and k>=24:
        if k<54:
            return first,tr('1번 취소  ·  2번 허가','1 cancelled  ·  2 admitted')
        return first,tr('2번만 적중  ·  10점','Only 2 hits  ·  10 pts')
    if i in (19,20,21):
        return first,(tr('8번 대기 중','8 is waiting') if k<420 else
                      tr('8번 출발  ·  7초 대기','8 starts after 7 seconds') if k==420 else
                      tr('전원 복귀  ·  8초','All back  ·  8 seconds') if k==480 else
                      tr('8번 차례','Robot 8 goes'))
    if k<0:
        return first,tr('한 대씩만 출발','One at a time')
    if i==13:
        return first,tr('1번이 복귀 중에도 보유','1 keeps it through recovery')
    if i in (14,15) and k==60:
        return first,tr('1번 반납  ·  2번 수령','1 returns it  ·  2 receives it')
    who=state['holders'][0]+1
    return first,tr(f'{who}번 허가  ·  {len(state["queue"])}대 대기',
                    f'Robot {who} holds it  ·  {len(state["queue"])} waiting')


def clockline(row,lang):
    v,k=row['view'],row['clock']
    ko=lang=='ko'
    if k<0:
        return '시작 전  ·  아래는 요청 순서' if ko else 'Before start  ·  Request order below'
    if v==16:
        return '가로축  0~6초  ·  한 칸 1초' if ko else '0 to 6 seconds  ·  1 second per division'
    time=f'{k/60:.2f}'+('초' if ko else ' s')
    if v in (8,14,15):
        return time+('   ·   막대 길이는 점수' if ko else '   ·   Bar length shows points')
    total=score.snapshot(row['mode'],k)['total']
    return (f'실험 시각 {time}    ·    누적 {total}점' if ko else
            f'Drill time {time}    ·    Total {total} pts')


@lru_cache(maxsize=2048)
def _fit(text,maximum):
    if set(map(ord,text))-_glyphs():
        raise ValueError(('Unsupported glyph',text))
    for size in range(maximum,37,-1):
        face=font(size)
        x0,y0,x1,y1=face.getbbox(text)
        if x1-x0<=976 and y1-y0<=62:
            return (1080-x0-x1)//2,-(y0+y1)//2,face
    raise ValueError(('Caption too wide',text))


def layout(row,lang):
    a,b=titles(row,lang)
    result=[]
    for text,y,maxsize,color in ((a,47,50,WHITE),(clockline(row,lang),111,42,GOLD),(b,1005,52,MINT)):
        x,dy,face=_fit(text,maxsize)
        result.append((text,x,y+dy,face,color))
    return result


def panel(rgb,row,lang='ko'):
    if rgb.size!=(1080,1080):
        raise ValueError('Need native training square')
    out=rgb.copy() if rgb.mode=='RGB' else rgb.convert('RGB')
    draw=ImageDraw.Draw(out)
    for y in (0,1080-BAND):
        draw.rectangle((0,y,1079,y+BAND-1),fill=INK)
    for text,x,y,face,color in layout(row,lang):
        draw.text((x,y),text,font=face,fill=color)
    return out


def contact_sheet(images,cols=4):
    items=list(images)
    if type(cols)!=int or cols<=0 or not items or any(im.size!=(1080,1080) for im in items):
        raise ValueError('Expected 1080 review panels')
    out=Image.new('RGB',(375*cols,375*((len(items)+cols-1)//cols)),INK)
    for j,pic in enumerate(items):
        out.paste(pic.resize((375,375),Image.Resampling.LANCZOS),(375*(j%cols),375*(j//cols)))
    return out
