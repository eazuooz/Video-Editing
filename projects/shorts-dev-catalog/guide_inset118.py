"""Correct D8/D9 below the original Unity clipboards, using per-side ReadCanvas hashes.

panel() expects the exact 1080 square and its verified native trace. The source
resolver supplies the already timed pose. 'arrived' is the ordered list of
verified whole phrases in that cue. The pilot simulates these gates, not speech.
Only --pilot DIGEST reads source PNGs or creates new, local guide QA sheets.
"""
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw

import bind118 as binding
import desk_inset118 as inset
from guide120 import FONT, font
import inspect_pairs as native
from scene_windows import digest, require
from series import D, P, W, disk, guard, read, reserve, sha
import table118 as desk


PAPER, DARK, LEFT, RIGHT = '#fff8e6','#091c30','#81dcff','#ffdb77'
TARGET, SAMPLE = '#c53423','#007359'
FONT_HASH = 'e8cbc0b2afcc14fb45dfb6086d5102c0b23a96e7b6e708f3122acde1b86c9082'
PILOT = binding.desk.WORK


@lru_cache(1)
def _lines():
    lesson = json.loads(binding.desk.read(P/'drafts/118-lesson-v2.json',binding.desk.LESSON))
    return {r['id']:r for r in lesson['lines'] if r['shot'] in ('D8','D9')}


def marks(cue):
    require(type(cue) is int and cue in _lines(),'Only desk cues 31–39')
    row = _lines()[cue]
    return ((row['spokenKo'],row['tick']),)


def labels(cue,tick,arrived=(),lang='ko'):
    """Do not advance either board to obtain a result. A late word delays the label."""
    (word,last), = marks(cue)
    require(lang in ('ko','en') and type(tick) is int and 0<=tick<=60
            and isinstance(arrived,(list,tuple)) and tuple(arrived) in ((),(word,)),
            'Expected ko/en, a model tick and the current cue’s whole word')
    reached = bool(arrived) and tick>=last
    def tr(ko,en):
        return ko if lang=='ko' else en

    # The lower image is a whole sheet for five points, a pixel crop otherwise.
    # Count the nearest point only after its paper has that point.
    pose = desk.pose(cue,tick)
    headers, ordinals = [],[]
    target = cue>32 or (cue==32 and reached)
    for side,board in enumerate(pose['boards']):
        rate,count = board['rate'],board['count']
        ordinal = inset.sample(rate)[0]
        visible = cue>=34 and count>=ordinal
        ordinals.append(ordinal if visible else None)
        if cue<=33:
            text = (tr('전체 · 점만 찍기','Full · dots'),tr('전체 · 선 잇기','Full · lines'))[side]
        elif side and cue in (34,38) and not reached:
            text = tr('확대 · 그리는 중','Zoom · drawing')
        else:
            require(visible and count==rate,'Rate label before samples arrived')
            kind = tr('전체','Full') if rate==5 else tr('확대','Zoom')
            text = tr(f'{kind} · {rate}점 중 {ordinal}번',f'{kind} · #{ordinal} of {rate}')
        headers.append(text)
    before,after = {
        31:(tr('같은 경로를 그려요','Drawing the same path'),tr('같은 1초 · 양쪽 다 점 5개','Same second · 5 points each')),
        32:(tr('왼쪽 끝을 볼까요?','Look at the left tip'),tr('목표 칸을 놓쳤어요','The points missed the tip')),
        33:(tr('두 그림을 비교해요','Compare the two drawings'),tr('선이 안쪽을 가로질러요','The line cuts across')),
        34:(tr('점을 더 보내 볼게요','Sending more points'),tr('같은 1초 · 5점과 20점','Same second · 5 vs 20 points')),
        35:(tr('모서리를 비교해요','Compare the corners'),tr('모서리가 더 뾰족해져요','The corner looks sharper')),
        36:(tr('점 하나에 몇 바이트?','How many bytes per point?'),tr('점 하나에 6바이트','6 bytes per point')),
        37:(tr('한 점에 6바이트라면?','At 6 bytes per point?'),tr('20점 × 6바이트 = 120바이트','20 points × 6 bytes = 120 bytes')),
        38:(tr('더 촘촘하게 보내면?','What if we sample more often?'),tr('1초 · 120바이트 → 360바이트','One second · 120 to 360 bytes')),
        39:(tr('목표 칸까지 닿았을까?','Did we reach the target cell?'),tr('양쪽 다 목표 칸은 흰색이에요','Both target cells are still white')),
    }[cue]
    return dict(headers=headers,target=target,ordinals=ordinals,
                scope=tr('우리 모형 · 순서대로','Model · in order'),
                targetLabel=tr('목표 칸','Target') if target else '',
                pointLabel=tr('보낸 점','Point') if any(ordinals) else '',
                caption=after if reached else before,reached=reached)


def _box(text,width):
    face = font(43)
    x,y,r,b = face.getbbox(text)
    require(r-x<=width and b-y<=58,'Check label fit '+text)
    return (x+r)/2,(y+b)/2


def _draw(rgb,trace,cue,tick,arrived,lang):
    require(rgb.size==(1080,1080) and rgb.mode=='RGB','Expected original RGB desk')
    layout = inset.bind(cue,tick,trace)
    words = labels(cue,tick,arrived,lang)
    pose = desk.pose(cue,tick)
    out = rgb.copy()
    p = ImageDraw.Draw(out)
    # Native paper ends above y=515. Hide the entire old pair of counters,
    # loupe, ideal-path dashes and byte labels. Preserve the tilted papers.
    p.rectangle((0,552,1079,1079),fill=DARK)
    def text(cx,cy,label,width,colour):
        u,v = _box(label,width)
        p.text((round(cx-u),round(cy-v)),label,font=font(43),fill=colour)
    for j,pane in enumerate(layout['panes']):
        tint = (LEFT,RIGHT)[j]
        text(desk.BOARD[j],590,words['headers'][j],506,tint)
        x,y,r,b = pane['deskXYXY']
        raw,receipt = desk.raster(**pose['boards'][j])
        require(sha256(raw).hexdigest()==receipt['image']==trace['readback'][j]==pane['textureSha256'],
                'Unity and CPU paper differ')
        texture = Image.frombytes('RGBA',(128,128),raw).convert('RGB')
        patch = texture.crop(pane['sourceXYXY']).resize((r-x,b-y),Image.Resampling.NEAREST)
        p.rectangle((x-4,y-4,r+3,b+3),fill=tint)
        out.paste(patch,(x,y))
        target,nearest = pane['target'],pane['nearest']
        if words['target']:
            p.polygon([tuple(pt) for pt in target['pointer']],fill=TARGET)
        require((nearest and nearest['ordinal'])==words['ordinals'][j],'Marker timing changed')
        if nearest:
            p.polygon([tuple(pt) for pt in nearest['pointer']],fill=SAMPLE)
        # Even a correctly placed pointer must not repaint a target or a line.
        for mark in (target,nearest):
            if mark:
                box = mark.get('cell') or mark['cornerCell']
                expected = tuple(desk.ink.INK) if mark is nearest else (255,255,255)
                require(out.crop(box).getcolors()==[(pane['pxPerCell']**2,expected)],'Occluded ink')
    text(266,660,words['scope'],502,PAPER)
    for cx,key,colour in [(684,'targetLabel','#ff9987'),(934,'pointLabel','#63f3c6')]:
        if words[key]:
            text(cx,660,words[key],218,colour)
    text(540,1018,words['caption'],1016,PAPER)
    return out.resize((984,984),Image.Resampling.LANCZOS),layout,words


def panel(rgb,trace,cue,tick,arrived=(),lang='ko'):
    """Return a complete 984-square panel. Caller must verify the source PNG pin."""
    return _draw(rgb,trace,cue,tick,arrived,lang)[0]


def phone_checks(square,layout):
    """Check the in-film width on a 375 wide display. Never classify 0.63 px cells."""
    require(square.size==(984,984) and square.mode=='RGB','Unexpected panel geometry')
    strip = Image.new('RGB',(1080,1080),DARK)
    strip.paste(square,(48,48))
    phone = strip.resize((375,375),Image.Resampling.LANCZOS)
    readings = []
    for pane in layout['panes']:
        if pane['showWhole']:
            continue
        require(pane['screenCellPx375']>5.6,'Detail would be too small')
        for kind,mark in [('corner',pane['target']),('point',pane['nearest'])]:
            if not mark:
                continue
            x,y,r,b = mark.get('cell') or mark['cornerCell']
            def sample(a,b):
                return int((48+(a+b)*.5*984/1080)*375/1080)
            point = sample(x,r),sample(y,b)
            colour = phone.getpixel(point)
            expected = (255,255,255) if kind=='corner' else tuple(desk.ink.INK)
            require(max(abs(u-v) for u,v in zip(colour,expected))<=32,
                    ('Inspect the actual 375 px cell',pane['board'],kind,colour))
            readings.append(dict(board=pane['board'],kind=kind,xy=list(point),rgb=list(colour)))
    return phone,readings

def proposal():
    """Metadata only. No worker, image reads or changes."""
    disk()
    docs = binding.build()
    plan = binding.signature(docs[binding.PLAN])
    if binding.PLAN.exists():
        require(sha(binding.PLAN)==plan,'Narration plan changed')
    pilot = read(binding.RAW)
    require(sha(FONT)==FONT_HASH and sha(PILOT/'trace.jsonl')==pilot['trace'],'Font or trace changed')
    source = {name:sha(P/name) for name in (
        'guide_inset118.py','bind118.py','desk_inset118.py','guide120.py','inspect_pairs.py',
        'table118.py','ink118.py','pilot118.py','pilot118_v2.py','capture_studies.py','series.py')}
    return dict(n=118,lesson=binding.desk.LESSON,plan=plan,pilot=binding.studies.PROOF[118],
                inset=binding.INSET_SHA,font=FONT_HASH,sources=source,trace=pilot['trace'],
                serialRange=[90,126],panel=984,display=375,simulatedWordGates=True,
                noNativeFrameGeneration=True,voiceTimed=False,localReviewOnly=True,
                fullPlayback=False,humanApproved=False,visualApproval=False)


def samples(rows):
    """All 36 actual serials, plus one pre-word text check for each final pose."""
    primary,early = [],[]
    for i in range(90,126):
        row = rows[i]
        cue,t = row['id'],row['tick']
        (word,at), = marks(cue)
        require(i==row['serial'] and row['view']==desk.VIEWS[cue],'Pilot order')
        primary.append((i,(word,) if t>=at else ()))
        if t==at:
            early.append((i,()))
    require([rows[i]['id'] for i,_ in early]==list(range(31,40)),'Incomplete gate samples')
    return primary+early


def _pilot(root,info,pulse):
    doc = read(binding.RAW)
    native.recheck_pilot(118,doc,pulse)
    traces = [native._json(line) for line in (PILOT/'trace.jsonl').read_bytes().splitlines()]
    require(len(traces)==208,'Incomplete trace')
    frames = samples(traces)
    sheets,records = {},[]
    for lang in ('ko','en'):
        for k,(i,arrived) in enumerate(frames):
            if k%9==0:
                pulse()
                sheet = Image.new('RGB',(1125,1215),DARK)
            trace = traces[i]
            cue,t = trace['id'],trace['tick']
            measurements = native.desk.match(desk.pose(cue,t),i,trace)
            require(all(doc['checks'][i][key]==v for key,v in measurements.items()),'Pilot drift')
            rgb,pin = native.read_frame(PILOT,i)
            require(pin==doc['frames'][f'{i:05}.png'],'Changed original frame')
            square,layout,words = _draw(rgb,trace,cue,t,arrived,lang)
            phone,cells = phone_checks(square,layout)
            x,y = (k%3)*375,(k//3%3)*405
            sheet.paste(phone,(x,y))
            label = f"{i:03}   D{trace['view']}   {cue} + {t}   {'word' if arrived else 'before'}"
            ImageDraw.Draw(sheet).text((x+15,y+375),label,font=font(17),fill=PAPER)
            name = f'{lang}-{k//9:02}.png'
            records.append(dict(lang=lang,serial=i,cue=cue,tick=t,source=pin,words=words,arrived=list(arrived),
                                textures=trace['readback'],layout=digest(layout),cells=cells,
                                panelRGB=sha256(square.tobytes()).hexdigest(),sheet=name,slot=k%9))
            if k%9==8:
                sheets[name] = native.desk.save_sheet(sheet,root/name)
            if k<36 and i in (95,108,125):
                key = f'{lang}-{i:05}.png'
                sheets[key] = native.desk.save_sheet(square,root/key)
    require(len(sheets)==16 and len(records)==90,'Missing view')
    pulse()
    require(info==proposal() and all(sha(root/k)==v for k,v in sheets.items()),'Changed guide pilot')
    pulse()
    output = root/'proof.json'
    proof = dict(inputs=info,sheets=sheets,records=records,uniqueNativeFrames=36,
                 simulatedGatesPerLanguage=9,mobileFullSheetCellsTested=False,
                 remaining='Inspect labels and pointers. Time the guides only from whole words. '
                           '55 additional distinct poses remain outside this pilot.')
    native.desk.write_once(output,binding.data(proof))
    return output,sha(output)


def pilot(key):
    info = proposal()
    require(key==digest(info),'Review the proposal first')
    root = binding.local(binding.Q/('inset118-'+key[:16]),D)
    require(not root.exists() and not root.is_symlink(),'Check the prior guide pilot')
    g = guard()
    require(not g.LEASE.exists() and not any(W.glob('*worker.json')) and not g.busy_reason(),'Busy')
    with reserve('118-inset-pilot'):
        worker = read(W/'worker.json')
        def pulse():
            binding.studies.ready(g,worker)
            binding.studies.scope(118)
        pulse()
        require(proposal()==info,'Check changed sources')
        pulse()
        root.mkdir()
        return _pilot(root,info,pulse)


if __name__=='__main__':
    if len(sys.argv)==1:
        print('Guide proposal only',digest(proposal()))
    elif len(sys.argv)==3 and sys.argv[1]=='--pilot':
        print(*pilot(sys.argv[2]))
    else:
        raise SystemExit('Preview, then --pilot DIGEST')
