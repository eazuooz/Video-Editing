"""118, D12 only. Keep the two measured windows still while a third copy slides.

proposal() reads only source and receipt text. Only --verify DIGEST can inspect
PNG bytes or write independent review sheets under the production guard.
panel() receives an already authenticated RGB frame and its native trace.
Word gates in the study are simulated, never a substitute for the final clock.
"""
from hashlib import sha256
import sys

from PIL import Image, ImageDraw, ImageStat

import bind118 as binding
from guide120 import FONT, font
import inspect_pairs as native
from prep118 import state
from scene_windows import digest, require
from series import D, P, W, guard, read, reserve, sha
import table118 as desk


PLAN = '493fb1f7217a0b6979fc526aed7bc15ed3598964bf0ee61f93f744896aa52785'
AUDIT = '0152d8ff51137795ea28e36113ede507a4c5ac1c640bb728086efa25bc67249f'
KEY = '9ddd341c8c4a2c21'
EXTRA = W/('desk118-v2-'+KEY)
PILOT = W/native.cap.PILOT[118]
FONT_HASH = 'e8cbc0b2afcc14fb45dfb6086d5102c0b23a96e7b6e708f3122acde1b86c9082'
FINAL = 'ca86267b59283cbcfa02dc1067c0041ddfeff6d0427793938948e89586684dce'
GATES = {48:('둘 다',60),49:('다시 그리면',30),50:('포개 봐도',30),51:('하나도 없어요',60)}
FLAGGED = (*range(466,473),*range(497,511))
DARK, PAPER, LEFT, RIGHT = '#091c30','#fff8e6','#81dcff','#ffdb77'
CROP = (9,9,14,13)  # exclusive edges of the native 5 x 4 source window


def marks(cue):
    require(type(cue) is int and cue in GATES,'Only D12, cues 48–51')
    return (GATES[cue],)


def address(cue,tick):
    """Same-cue static holds only. Serial zero in the supplement is calibration."""
    marks(cue)
    require(type(tick) is int and 0<=tick<=60,'Expected a model tick')
    if cue==50 and tick not in (0,30,60):
        return 'extra',455+tick-int(tick>30),tick
    serial = {48:140,49:141+tick//30,50:144+tick//30,51:147}[cue]
    return 'pilot',serial,(60 if cue in (48,51) else 30*(tick//30))


def bind(trace,cue,tick):
    bank,i,t = address(cue,tick)
    s,actual = desk.pose(cue,tick),desk.pose(cue,t)
    require(state(s)==state(actual),'Wrong held pose')
    check = native.desk.match(actual,i,trace)
    boards = check['boards']
    require(check['diff']==0 and len(boards)==2 and boards[0]==boards[1],
            'The papers disagree')
    if cue>=50:
        require(boards[0]['bytes']==12 and boards[0]['ink']==3 and check['readback']==[FINAL]*2,
                'Only compare the two completed lines')
    return check


def layout(cue,tick,arrived=(),lang='ko'):
    (word,at), = marks(cue)
    address(cue,tick)
    require(lang in ('ko','en') and isinstance(arrived,(list,tuple)) and
            tuple(arrived) in ((),(word,)),'Expected an exact current whole phrase')
    reached = bool(arrived) and tick>=at
    count = desk.pose(cue,tick)['boards'][0]['count']
    def tr(ko,en):
        return ko if lang=='ko' else en
    before,after = {
        48:(tr('어떻게 맞출까?','How can we match them?'),
            tr('양쪽 모두 10.5를 11로','Both round 10.5 to 11')),
        49:(tr('같은 두 점을 써요','Use the same two points'),
            tr('두 점을 순서대로 이어요','Join the points in order')),
        50:(tr('가운데 칸을 보세요','Watch the middle cell'),
            tr('오른쪽을 왼쪽에 포개요','Slide right over left')),
        51:(tr('어긋난 칸이 있을까요?','Any cells out of place?'),
            tr('다른 칸 0개','0 cells differ')),
    }[cue]
    # Exact original macro centres. All labels and the moving comparison
    # sit outside the two judgement windows, even at the two endpoints.
    windows = [(int(cx)-159,709,int(cx)+159,963) for cx in desk.BOARD]
    copies = []
    if cue>=50:
        t = tick if cue==50 else 60
        copies = [(x-65,571,x+65,675) for x in (425,655-round(230*t/60))]
    return dict(windows=windows,copies=copies,count=count,
                scope=[tr('우리 모형','Model'),tr('순서대로 도착','In order')],
                pen=[tr('한 칸 붓','1-cell pen'),tr(f'받은 점 {count}개',f'Points in: {count}')],
                caption=after if reached else before,showZero=cue==51 and reached)


def _draw(rgb,trace,cue,tick,arrived,lang):
    require(rgb.size==(1080,1080) and rgb.mode=='RGB','Expected the native desk')
    bind(trace,cue,tick)
    s = desk.pose(cue,tick)
    words = layout(cue,tick,arrived,lang)
    out = rgb.copy()
    p = ImageDraw.Draw(out)
    # Preserve the filmed clipboards. Replace the old counters at y=565,
    # stationary loupes, translucent travelling loupe and premature DIFF.
    p.rectangle((0,552,1079,1079),fill=DARK)
    def text(cx,cy,label,width,colour=PAPER):
        face = font(43)
        a,b,c,d = face.getbbox(label)
        require(c-a<=width and d-b<=58,'Check guide fit '+label)
        p.text((round(cx-(a+c)/2),round(cy-(b+d)/2)),label,fill=colour,font=face)
    for side,board in enumerate(s['boards']):
        raw,stats = desk.raster(**board)
        require(sha256(raw).hexdigest()==stats['image']==trace['readback'][side],
                'Wrong side or texture')
        patch = Image.frombytes('RGBA',(128,128),raw).crop(CROP).convert('RGB')
        tint = (LEFT,RIGHT)[side]
        x,y,r,b = words['windows'][side]
        p.rectangle((x-5,y-5,r+4,b+4),fill=tint)
        out.paste(patch.resize((r-x,b-y),Image.Resampling.NEAREST),(x,y))
        for j in range(1,5):
            u = x+round(j*(r-x)/5)
            p.line((u,y,u,b-1),fill='#8ea1b4',width=2)
        for j in range(1,4):
            v = y+round(j*(b-y)/4)
            p.line((x,v,r-1,v),fill='#8ea1b4',width=2)
        for row in (10,11):
            text(x-53,desk.detail(s,side,11,row)[1],str(row),76,tint)
        if words['copies']:
            u,v,h,k = words['copies'][side]
            sample = patch.resize((h-u,k-v),Image.Resampling.NEAREST)
            # Only the small comparison copy may move. The twin border
            # records both papers once their matching cells coincide.
            edge = 9 if side==0 else 5
            p.rectangle((u-edge,v-edge,h+edge-1,k+edge-1),outline=tint,width=edge)
            if side and u<490:
                # Blend only the overlapping part, never the dark background.
                left = out.crop((u,v,490,k))
                right = sample.crop((0,0,490-u,k-v))
                sample.paste(Image.blend(left,right,.65),(0,0))
            out.paste(sample,(u,v))
    for j,cy in enumerate((593,652)):
        text(172,cy,words['scope'][j],312)
        text(908,cy,words['pen'][j],312)
    text(540,1019,words['caption'],1016)
    return out,words


def panel(rgb,trace,cue,tick,arrived=(),lang='ko'):
    """Same call as guide_inset118.panel. Caller checks the PNG pin first."""
    full,_ = _draw(rgb,trace,cue,tick,arrived,lang)
    return full.resize((984,984),Image.Resampling.LANCZOS)


def _contrast(ink,rgb):
    r,g,b = rgb
    return b-r>75 and r<86 if ink else min(r,g,b)>190


def _framed(full):
    square = full.resize((984,984),Image.Resampling.LANCZOS)
    strip = Image.new('RGB',(1080,1080),DARK)
    strip.paste(square,(48,48))
    phone = strip.resize((375,375),Image.Resampling.LANCZOS)
    return phone


def phone_checks(full,s,words):
    """The unchanged 375 square predicate plus 40 cells at actual inset size."""
    original_size = full.resize((375,375),Image.Resampling.LANCZOS)
    raw = native.desk.pixels375(s,original_size)
    phone = _framed(full)
    readings = []
    def probe(u,v,ink):
        a,c = [int((48+x*984/1080)*375/1080) for x in (u,v)]
        colour = ImageStat.Stat(phone.crop((a-1,c-1,a+2,c+2))).mean
        require(_contrast(ink,colour),('In-film cell',a,c,ink,colour))
        return [a,c,*map(round,colour)]
    for side,board in enumerate(s['boards']):
        paper,_ = desk.raster(**board)
        for y in range(9,13):
            for x in range(9,14):
                ink = paper[(x+128*y)*4]!=255
                u,v = desk.detail(s,side,x,y)
                readings.append([side,x,y,*probe(u,v,ink)])
    # Check the blank and inked middle of the separate copy when fully aligned.
    extra = []
    if words['copies'] and words['copies'][0]==words['copies'][1]:
        extra = [probe(425,610,False),probe(425,636,True)]
    return phone,dict(originalScale=raw,inFilm=readings,aligned=extra)


def samples():
    """All 66 native states plus a pre-phrase variant at each reveal."""
    for cue,ticks in [(48,[60]),(49,[0,30,60]),(50,range(61)),(51,[60])]:
        (phrase,at), = marks(cue)
        for tick in ticks:
            if tick==at:
                yield cue,tick,()
            yield cue,tick,((phrase,) if tick>=at else ())


def documents():
    pilot,pin = native._proof(binding.RAW)
    audit,proof = native._proof(binding.Q/(EXTRA.name+'-native-audit.json'))
    require(proof==AUDIT and pin==native.cap.PROOF[118]==audit['inputs']['pilot']
            and audit['n']==118 and audit['count']==699 and audit['missingOffset']==1
            and audit['traceCompared'] and audit['pilotHashesChecked'] and not pilot['flags']
            and audit['capture']==EXTRA.as_posix() and pilot['capture']==PILOT.as_posix()
            and [i for i,reason in audit['flags'] if 'Check visible enlarged cell' in reason]==list(FLAGGED)
            and len(audit['flags'])==21,'Changed native evidence')
    return {'pilot':pilot,'extra':audit}


def proposal():
    """No image, font, guard, or worker on this path."""
    docs = documents()
    audit = docs['extra']
    require(sha(binding.PLAN)==PLAN and
            {r['id']:(r['spokenKo'],r['tick']) for r in read(binding.PLAN)['lines']
             if r['shot']=='D12'}==GATES,'Changed cue schedule')
    pins = {**audit['inputs']['source'],**audit['verifierSources'],'inspect_pairs.py':audit['verifier'],
            'InkGuide118.cs.txt':docs['pilot']['inputs']['unity']['InkGuide118.cs']}
    require(all(sha(P/f)==pin for f,pin in pins.items()),'Changed native checker')
    for f in ('guide_overlap118.py','guide120.py','bind115.py','bind118.py','scene_windows.py'):
        pins[f] = sha(P/f)
    used = set()
    for cue,tick,_ in samples():
        bank,i,t = address(cue,tick)
        row = docs[bank]['checks'][i]
        require((row.get('frame',row.get('serial')),row['id'],row['tick'],row['view'])==(i,cue,t,12)
                and row['diff']==0 and row['boards']==desk.result(desk.pose(cue,t))[0]
                and row['readback']==[b['image'] for b in row['boards']],'Mismatched D12 evidence')
        used.add((bank,i))
    require(used=={('pilot',i) for i in range(140,148)}|{('extra',i) for i in range(456,514)},
            'Expected only D12')
    return dict(n=118,view=12,plan=PLAN,pilot=native.cap.PROOF[118],audit=AUDIT,sources=pins,
                font=FONT_HASH,originalFlags=list(FLAGGED),poses=len(used),gates=GATES,
                simulatedWords=True,voiceTimed=False,visualReview=False,finalCapture=False,
                localReviewOnly=True,humanApproved=False)


def _verify(root,info,pulse):
    docs = documents()
    audit = docs['extra']
    folder,spec,pilot,proof = native.opened(118,KEY,audit['exit'])
    require(folder==EXTRA and spec==audit['inputs'] and pilot==docs['pilot']
            and all(audit[k]==v for k,v in proof.items())
            and all(audit[k]==v for k,v in native._calibration(118,folder,pilot).items()),
            'Native receipt mismatch')
    pulse()
    require(sha(FONT)==FONT_HASH,'Unexpected guide font')
    traces = {}
    for bank,path in [('extra',EXTRA),('pilot',PILOT)]:
        data = native._file(path/'trace.jsonl').read_bytes()
        require(sha256(data).hexdigest()==docs[bank]['trace'],'Changed Unity trace')
        rows = [native._json(line) for line in data.decode('utf-8-sig').splitlines()]
        require(len(rows)==len(docs[bank]['checks']),'Incorrect trace lengths')
        traces[bank] = rows
    # Decode only the eight original and 58 additional D12 sources.
    # Never approve or change the source audit. Check new panels independently.
    records,flags,sheets = [],[],{}
    variants = list(samples())
    for lang in ('ko','en'):
        for j,(cue,tick,arrived) in enumerate(variants):
            if j%9==0:
                pulse()
                sheet = Image.new('RGB',(1125,1215),DARK)
            bank,i,t = address(cue,tick)
            source = PILOT if bank=='pilot' else EXTRA
            proof_row = docs[bank]['checks'][i]
            trace = traces[bank][i]
            measured = bind(trace,cue,tick)
            require(all(proof_row[k]==v for k,v in measured.items()),'D12 was not the checked pose')
            rgb,pin = native.read_frame(source,i)
            require(pin==docs[bank]['frames'][f'{i:05}.png'],'Changed D12 frame')
            s = desk.pose(cue,tick)
            old = dict(frame=i)
            raw_flags = native.visible(118,old,[s],[trace],rgb)
            require(raw_flags==[f for f in docs[bank]['flags'] if f[0]==i]
                    and old.get('cells375')==proof_row.get('cells375'),'Unreproducible native audit')
            full,words = _draw(rgb,trace,cue,tick,arrived,lang)
            try:
                phone,readings = phone_checks(full,s,words)
            except ValueError as exc:
                flags.append([lang,bank,i,cue,tick,list(arrived),str(exc)])
                readings = None
                phone = _framed(full)
            x,y = j%3*375,j//3%3*405
            sheet.paste(phone,(x,y))
            label = f"{bank} {i}   {cue} + {tick}   {'word' if arrived else 'before'}"
            ImageDraw.Draw(sheet).text((x+15,y+375),label,font=font(17),fill=PAPER)
            name = f'{lang}-{j//9:02}.png'
            records.append(dict(lang=lang,bank=bank,serial=i,cue=cue,tick=tick,arrived=list(arrived),
                                source=pin,words=words,readback=trace['readback'],cells=readings,
                                rawFlags=raw_flags,panel1080=sha256(full.tobytes()).hexdigest(),
                                sheet=name,slot=j%9))
            if j%9==8 or j==len(variants)-1:
                sheets[name] = native.desk.save_sheet(sheet,root/name)
    pulse()
    require(len(records)==140 and len(sheets)==16 and info==proposal()
            and all(sha(root/k)==v for k,v in sheets.items()),'Changed D12 guide study')
    for bank,path in [('extra',EXTRA),('pilot',PILOT)]:
        used = {r['serial'] for r in records if r['bank']==bank}
        for j,i in enumerate(sorted(used)):
            if j%24==0:
                pulse()
            name = f'{i:05}.png'
            require(sha(native._file(path/name))==docs[bank]['frames'][name],'D12 changed during audit')
    pulse()
    result = dict(inputs=info,records=records,sheets=sheets,flags=flags,correctedCellsPass=not flags,
                  originalFlags=audit['flags'],originalAuditPassed=False,
                  remaining='Inspect both languages and verify actual speech timing before use. D12 only.',
                  visualReview=False,voiceTimed=False,humanApproved=False,localReviewOnly=True)
    file = root/'proof.json'
    native.desk.write_once(file,binding.data(result))
    return file,sha(file),len(flags)


def verify(key):
    info = proposal()
    require(__debug__ and key==digest(info),'Review proposal digest first')
    root = binding.local(binding.Q/('overlap118-'+key[:16]),D)
    require(not root.exists() and not root.is_symlink(),'Preserve previous proof')
    native.cap.scope(118)
    g = guard()
    require(not g.LEASE.exists() and not any(W.glob('*worker.json')) and not g.busy_reason(),'Busy')
    with reserve('118-d12-overlap'):
        worker = read(W/'worker.json')
        def pulse():
            native.cap.ready(g,worker)
            native.cap.scope(118)
        pulse()
        require(info==proposal(),'Inputs changed')
        pulse()
        root.mkdir()
        return _verify(root,info,pulse)


if __name__=='__main__':
    if len(sys.argv)==1:
        print('D12 proposal only',digest(proposal()))
    elif len(sys.argv)==3 and sys.argv[1]=='--verify':
        path,pin,flags = verify(sys.argv[2])
        print(path,pin,'corrected flags',flags)
        if flags:
            raise SystemExit(2)
    else:
        raise SystemExit('Preview, then --verify DIGEST')
