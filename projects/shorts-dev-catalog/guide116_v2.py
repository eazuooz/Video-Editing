"""Bilingual marks for the 116 teaching model. Pilot references are not film times."""
from functools import lru_cache
import json
from math import dist
from pathlib import Path

from PIL import Image, ImageDraw
import field116_v2 as model
import guide116 as old
import score116 as score
from checks116 import header, require
from guide116 import INK, GOLD, MINT, PAPER, arrow, ring, caption, font


RECORD = Path(__file__).resolve().parent/'trials/116-revision-guides-v2.json'


@lru_cache(maxsize=1)
def _samples():
    record = json.loads(RECORD.read_bytes())
    v1,v2 = record['v1'],record['v2']
    require(v2['shots']==list(model.CHANGES),'Changed pilot scope')
    index = {(s,t):('v1',v1['trial'],i) for s,keys in v1['keys'].items() for t,i in keys}
    rows = [r for r in model.pilot_packets() if r['shot'] in model.CHANGES]
    require(len(rows)==v2['samples']==37 and len(index)==15,'Pilot count changed')
    for i,r in enumerate(rows):
        index[r['shot'],r['tick']] = ('v2',v2['proposedTrial'],i)
    require(len(index)==52 and {s for s,t in index}==set(model.CUES),'Incomplete 116 index')
    return index


def resolve(shot,tick):
    """Exact comparison only. Return None between samples, including reverse tick 61."""
    require(type(shot) is str and shot in model.CUES and type(tick) is int
            and 0<=tick<=model.LAST_TICK[shot],'Invalid 116 clock')
    sample = _samples().get((shot,tick))
    if not sample:
        return None
    source,trial,frame = sample
    return dict(source=source,trial=trial,frame=frame,shot=shot,tick=tick)


def captions(row,lang='ko'):
    """Phase-local wording. A new result is not announced before its first visible tick."""
    require(lang in ('ko','en'),'Use ko or en')
    s,t = row['shot'],row['tick']
    require(s in model.CUES and type(t) is int and 0<=t<=model.LAST_TICK[s],'Bad guide clock')
    def pair(a,b,c,d):
        return (a,b) if lang=='ko' else (c,d)
    if s=='D1':
        return pair('노란 고리 아래를 보세요','밝을수록 더 깊게 휘어요',
                    'Watch the yellow rings','Brighter ground bends each blade farther')
    if s=='D2':
        if t<=60:
            return pair('한꺼번에 밀면?','끝과 뿌리가 같은 만큼 이동해요',
                        'Slide the whole blade','Root and tip move the same distance')
        root,mid,tip = [round(row['probeOffsets'][j]*100) for j in (0,2,4)]
        return pair('끝은 그대로 두고 뿌리를 고정해요',f'뿌리 {root}  ·  중간 {mid}  ·  끝 {tip} cm',
                    'Keep the tip still and pin the root',f'Root {root}  ·  Middle {mid}  ·  Tip {tip} cm')
    if s=='D3':
        p = row['phaseIndex']
        require((p,row['phaseTick'])==divmod(t,121),'Wrong phase')
        return (pair('1 / 3  한꺼번에','모든 잎이 같은 박자로 움직여요',
                     '1 / 3  Together','Every blade bends to the same beat'),
                pair('2 / 3  제각각','어느 쪽이 먼저일까요?',
                     '2 / 3  Scattered','Which side bends first?'),
                pair('3 / 3  차례로','이번엔 왼쪽부터 오른쪽으로',
                     '3 / 3  In sequence','Now watch the wave move to the right'))[p]
    if s in ('D4','D5'):
        speed = int(row['speed'])
        lag = row['peakTicks'][1]
        top = f'거리 2 m  ·  초속 {speed} m'
        title = f'2 m apart  ·  {speed} m/s'
        if t<lag:
            return pair(top,f'왼쪽이 가장 깊게 휜 뒤  {t/60:.2f}초',
                        title,f'{t/60:.2f} s since the left blade peaked')
        delay = f'{lag/60:g}'
        return pair(top,f'두 잎의 최대 굽힘 시차  {delay}초',title,f'Peak bends are {delay} s apart')
    if s=='D6':
        return pair('풀잎 하나에 점 10개',f"CPU가 매번 보낸 위치  72 × 10 = {row['uploads']}개",
                    '10 points on each blade',f"CPU sends 72 × 10 = {row['uploads']} positions per frame")
    if s=='D7':
        return pair('정점 셰이더로 같은 잎을 휘면?',f"CPU가 다시 보낸 정점 위치  {row['uploads']}개",
                    'A vertex shader bends the blades',f"CPU resends {row['uploads']} vertex positions")
    if s=='D8':
        if row['groups']==1:
            return pair('한 구역씩 묶어요','8줄 × 8포기 = 64포기','Start with one patch','8 rows × 8 blades = 64 blades')
        return pair('네 구역을 나란히 놓으면?','64포기 × 4구역 = 256포기',
                    'Now put four patches together','64 blades × 4 patches = 256 blades')
    if s=='D9':
        n = row['segments'][2]
        return pair(f'먼 두 구역  ·  잎마다 {n}마디',f"풀 256포기  ·  삼각형 {row['triangles']:,}개",
                    f"Far blades  ·  {n} section{'s' if n>1 else ''}",f"256 blades  ·  {row['triangles']:,} triangles")
    if s=='D10':
        state = 3 if row['behind'][3] else 2 if not row['submit'][3] else 1 if row['partial'][3] else 0
        return pair(('카메라를 오른쪽으로','D 구역이 일부 걸쳐 있어요','D 구역이 시야 밖으로','이제 D 전체가 카메라 뒤에')[state],
                    f"{row['groups']}구역  ·  삼각형 {row['triangles']:,}개",
                    ('Turn the camera right','D still overlaps the view','D is out of view','All of D is now behind us')[state],
                    f"{row['groups']} patches  ·  {row['triangles']:,} triangles")
    if s=='D11':
        if not row['rippleWeight']:
            return pair('큰 물결만 있을 때','잎 끝이 움직이는 박자를 보세요',
                        'One broad wave','Watch the rhythm of the tips')
        return pair('작은 무늬를 더하면?','아래는 뿌리마다 읽은 밝기예요',
                    'Add a finer ripple','Below, each square samples a root')
    if s=='D12':
        state = 0 if t<=30 else 1 if t<90 else 2
        return pair('같은 바람  ·  풀과 깃발',('위에서 본 바람  ·  오른쪽','바람의 방향을 돌리는 중','위에서 본 바람  ·  화면 위쪽')[state],
                    'One wind for grass and flag',('Wind on the map points right','Turning the wind','Wind on the map points up')[state])
    if t<60:
        return pair('두 고리로 돌아오면?','왼쪽에서 오른쪽으로','Back to the two rings','Left to right')
    if t==60:
        return pair('오른쪽이 가장 깊게 휘었어요','여기서 띠의 방향을 바꾸면?',
                    'The right blade peaks','What if the band turns back here?')
    return pair('같은 속력  ·  반대 방향','오른쪽에서 왼쪽으로',
                'Same speed, opposite direction','Right to left')


def match(row,panels):
    """Require measurements for the very pose used to place arrows and markers."""
    require(row==model.packet(row['shot'],row['tick']) and len(panels)==2,'Mismatched views')
    for j,p in enumerate(panels):
        require(p['vertices']==header(0,row,j)['vertices'] and p['maxPosition']<=.00010
                and p['maxBrightness']<=.00020,'Unverified geometry')
        cam = row['bottom' if j else 'top']
        probes = row.get('probeRoot',[]) if p['vertices'] else []
        require(len(p['marks'])==len(probes),'Wrong probe count')
        for k,mark in zip(probes,p['marks']):
            expected = model.centreline(row,k)
            require(mark['x']==row['roots'][3*k] and len(mark['positions'])==len(mark['pixels'])==5,
                    'Wrong probe')
            for pt,pos,xy in zip(expected,mark['positions'],mark['pixels']):
                require(dist(pt,pos)<=.00018 and dist(score.project(cam,pos,j),xy)<=.06,'Check probe projection')
        if row['shot']=='D9' and j==0:
            blade = model.centreline(row,128)
            require(p['blocked']==[1,0] and len(p['sight'])==2 and
                    all(dist(xy,score.project(cam,point))<=.06 for xy,point in zip(p['sight'],(blade[0],blade[-1]))),
                    'Check visible tip and hidden root')


def points(centres):
    """Ten enlarged vertices from the first measured strip at its true width."""
    return [(918+264*(x+dx),950-264*y) for x,y,z in centres for dx in (-score.HALF,score.HALF)]


def wind_arrow(row):
    x,z = row['windXZ']
    return (49,880),(49+94*x,880-94*z)


def _lanes(d,row,panels,lang):
    s = row['shot']
    for j,p in enumerate(panels):
        cam = row['bottom' if j else 'top']
        for x in row['rings']:
            ring(d,score.project(cam,[x,0,0],j),20)
        for mark in p['marks']:
            x,y = mark['pixels'][-1]
            d.ellipse((x-10,y-10,x+10,y+10),fill=MINT,outline=INK,width=4)
    if s=='D2':
        for k,pt in enumerate(panels[1]['marks'][0]['pixels']):
            if k in (0,2,4):
                arrow(d,score.project(row['bottom'],[0,k/4,0],1),pt)
            ring(d,pt,12,PAPER)
        caption(d,(292,1000),'바닥 핀' if lang=='ko' else 'Ground pin',40,GOLD,230,True)
    elif s in ('D4','D5','D13'):
        a,b = [score.project(row['bottom'],[x,0,0],1)[0] for x in (0,2)]
        d.line((a,1029,b,1029),PAPER,width=5)
        for x in (a,b):
            d.line((x,1015,x,1044),GOLD,width=7)
        caption(d,((a+b)/2,1029),'2 m',44,PAPER,130,True)
        if s=='D13' and row['tick']!=60:
            sign = 1 if row['tick']<60 else -1
            arrow(d,(540-sign*78,584),(540+sign*78,584))
    elif s in ('D6','D7'):
        vertices = points(panels[0]['marks'][0]['positions'])
        d.rounded_rectangle((896,602,1048,969),radius=12,fill=INK)
        caption(d,(972,640),'확대' if lang=='ko' else 'Zoom',36,GOLD,142)
        for side in (0,1):
            d.line(vertices[side::2],MINT,width=4)
        for a,b in zip(vertices[::2],vertices[1::2]):
            d.line([a,b],MINT,width=4)
        for x,y in vertices:
            d.ellipse((x-8,y-8,x+8,y+8),fill=PAPER)
    elif s=='D12':
        arrow(d,*wind_arrow(row))
        ring(d,score.project(row['top'],row['flagXYZ'][-3:]),14)


def _field(canvas,d,rgb,row,p,lang):
    if row['shot']=='D10':
        old.field(canvas,d,rgb,row,p)  # Only the projected frustum and A–D labels.
        return
    if row['groups']==1:
        caption(d,(170,797),'8 × 8',53,GOLD,220,True)
        return
    for j,(x,z) in enumerate(score.ORIGINS):
        u,v = score.project(row['bottom'],[x+.875,0,z],1)
        caption(d,(u,v+42),chr(65+j),41,old.PALETTE[j],68,True)
    if row['shot']=='D9':
        root,tip = p['sight']
        x,y = [round((a+b)/2) for a,b in zip(root,tip)]
        require(79<=x<=1001 and 79<=y<=461,'Clipped far patch')
        rect = (x-79,y-79,x+79,y+79)
        canvas.paste(rgb.crop(rect).resize((237,237),Image.Resampling.LANCZOS),(53,808))
        d.rectangle((52,807,291,1045),outline=GOLD,width=4)
        d.rectangle(rect,outline=GOLD,width=4)
        ring(d,tip,13)
        caption(d,(173,765),'C 확대' if lang=='ko' else 'C zoom',37,GOLD,218,True)
        # An isolated strip diagram distinguishes one section from four despite occlusion.
        n = row['segments'][2]
        for j in range(n):
            a,b = 792+j*224/n,792+(j+1)*224/n
            d.rectangle((885,a,976,b),outline=MINT,width=4)
            d.line((885,a,976,b),PAPER,width=3)


def panel(rgb,row,measured,lang='ko'):
    """Return a marked 984-square tile. Never write or change the native image."""
    require(rgb.size==(1080,1080) and rgb.mode=='RGB','Expected paired native cameras')
    match(row,measured)
    upper,lower = captions(row,lang)
    mid = rgb.copy()
    d = ImageDraw.Draw(mid)
    if row['field']:
        _field(mid,d,rgb,row,measured[0],lang)
    else:
        _lanes(d,row,measured,lang)
    tile = Image.new('RGB',(984,984),INK)
    for j in (0,1):
        part = mid.crop((0,j*540,1080,j*540+540))
        tile.paste(part.resize((864,432),Image.Resampling.LANCZOS),(60,60+j*492))
    d = ImageDraw.Draw(tile)
    caption(d,(157,29),'자체 모형' if lang=='ko' else 'Our model',34,MINT,210)
    caption(d,(605,29),upper,35,GOLD,650)
    caption(d,(492,522),lower,36,PAPER,864)
    return tile
