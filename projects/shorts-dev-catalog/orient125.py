"""Second, orientation-only Walker125 audit. No capture or registration.

The default proposal reads pinned text. --verify KEY rechecks every original
record under the normal guard and saves new diagnostic sheets and a report.
Label wording is intentionally unchanged to isolate the alignment defect.
Neither ok nor upright RGB byte hashes constitute a visible lesson approval.
"""
from hashlib import sha256
import json
from math import ceil, floor
from pathlib import Path
import sys

import inspect_walker125 as old
from inspect_walker125 import (D, P, R, O, W, Q, ROOT, NAME, FOLDER, checks125,
                               guide, need, own, packed, prep, read, score, sha)


PRIOR = ROOT/(NAME+'-audit-23510b580dfb4400')
REPORT = '670c45cf3e006ca62bcda49f454e4145b6ad1f6c83758212503ff1a31a532712'
NOTE = P/'trials/125-walker-findings-v1.json'
FINDINGS = 'c79dbfe0ec2ef5e8a42eab360d585f367435c776275ab1da8a1b11c488f97e62'
PHASE = 'orient-'+NAME
PREFIX = NAME+'-orientation-'
TRANSFORM = 'RGB24 1080x1080. For panel j=0,1, output row 540*j+y reads input row 540*j+539-y.'


def prior():
    note = json.loads(prep.read(own(NOTE,P),FINDINGS))
    report = json.loads(prep.read(own(PRIOR/'report.json',D),REPORT))
    key,spec = old.proposal()
    need(note['n']==report['n']==125 and note['status']=='hold' and not note['correctedPixelsTested']
         and note['basis']['reportSha256']==REPORT and Path(note['basis']['report'])==PRIOR/'report.json'
         and note['basis']['sheetHashesChecked']==report['sheets'] and len(report['sheets'])==28
         and report['key']==key==note['basis']['priorAuditKey'] and all(report[k]==v for k,v in spec.items())
         and report['allNativePngRead'] and not report['ok'] and len(report['flags'])==102
         and report['count']==len(report['checks'])==len(report['frames'])==168
         and all(x[1:]==[1,'Check projected contact cap color'] for x in report['flags']),
         'Different Walker125 findings or source version')
    return report


def proposal():
    r = prior()
    spec = dict(n=125, priorReport=REPORT, findings=FINDINGS, lesson=r['lesson'],
                transform=TRANSFORM, verifier=sha(Path(__file__)), verifierSources=r['verifierSources'])
    return sha256(packed(spec)).hexdigest()[:16],spec


def scope():
    # The first inspector demands an empty audit set. Only the pinned failed
    # audit is permitted now. Keep the queue, sibling and stop checks.
    status = read(O/'status.json')
    need(125 not in old.excluded() and 125 in status['remaining']==old.production_order(status['newReady'])
         and sha(P.parent/'shorts-dev-claude/records/125.json')==old.SIBLING
         and not any(p.exists() or p.is_symlink() for p in (W/'remaining98.stop',P/'delivery/125.json',
             P/'plans/125.json',P/'trials/125.json',O/'125',ROOT/'pilot.json',ROOT/(NAME+'-check.json'))),
         'Registered, excluded, stopped or sibling changed')
    need(ROOT.resolve()==D.resolve()/'review/125' and FOLDER.resolve()==D.resolve()/'work'/NAME
         and list(ROOT.glob(NAME+'-audit-*'))==[PRIOR] and not any(ROOT.glob(PREFIX+'*')),
         'Inspect prior or partial Walker125 results')


def inputs(report):
    scope()
    d,base,lead,alt,get = prep.documents()
    ranges,_ = prep.lesson(d,base)
    need(base['status']=='draft' and base['n']==lead['n']==125 and lead['code']=='B79'
         and lead['id']==base['clip']==prep.CLIP and not lead['publicUseConfirmed']
         and sha(P/'test_gait125.py')==lead['hashes']['tests']
         and {l['id']:int(l['shot'][1:]) for l in base['lines'] if l['shot'].startswith('D')}==score.VIEWS,
         'Check the exact pilot')
    for path in (FOLDER.with_suffix('.txt'),FOLDER.with_suffix('.jsonl'),FOLDER/'geometry.txt',
                 FOLDER/'trace.jsonl',FOLDER/'done.txt',ROOT/(NAME+'-attempt.json')):
        own(path,D)
    cfg = json.loads(prep.read(ROOT/(NAME+'-attempt.json'),old.ATTEMPT))
    known,metrics = prep.native(d,base,lead)
    routes = prep.coverage(ranges,known)
    need(cfg==report['inputs'] and metrics==report['comparisons']
         and (routes['pilotStates'],routes['pilotTicks'],routes['missingStates'])==(110,2431,306)
         and sha256(packed(routes['bindings'])).hexdigest()==report['routing'], 'Recheck assignments')
    prep.game(d,lead,alt,get)
    ref = lead['referenceStudy']
    need(sha(ROOT/'reference-survey.json')==ref['survey']
         and sha(own(ROOT/'ref-B79-64.jpg',D))==ref['sources']['sheet']
         and all(sha(own(Q/r['path'],D))==r['sha256'] for r in lead['sampledEvidence'])
         and all(sha(own(PRIOR/f,D))==pin for f,pin in report['sheets'].items()), 'Changed review material')
    env = old.decisions.inventory()
    demos = old.decisions.check(125,base,env)
    editor = R/'unity/VideoEditing/Assets/Editor'
    need(env['Unity']==cfg['engine'] and cfg['engine']['version']=='6000.6.0f1' and cfg['engine']['installed']
         and len(demos)==17 and all(x['engine']=='Unity' and x['inputsFound']
                                    and set(x['assets'])<=set(cfg['assets']) for x in demos)
         and {k:sha(own(R/k,R)) for k in base['assetSelection']['inputs']}==cfg['assets']
         and all(sha(own(editor/k,R))==v for k,v in cfg['unity'].items())
         and sha(guide.FONT)==cfg['font'], 'Changed engine, geometry, source or font')
    need(sorted(p.name for p in FOLDER.glob('*.png'))==[f'{j:05}.png' for j in range(168)],
         'Unexpected raw inventory')
    return prep.events()


def flip_rows(raw,width=1080,height=540):
    """Lossless row permutation, no panel exchange, drawing, resizing or color changes."""
    stride = 3*width
    need(width>0 and height>0 and len(raw)==2*height*stride,'Two RGB24 panels required')
    view = memoryview(raw)
    return b''.join(view[y*stride:(y+1)*stride] for j in (0,1)
                    for y in range((j+1)*height-1,j*height-1,-1))


def dark_foot(c):
    # Workshop125.InkBlue * lighting gain. Allow RGB8 rounding per channel.
    r,g,b = c
    return 24<=b<=62 and abs(56*r-21*b)<=56 and abs(56*g-35*b)<=56


def cap_profile(pixel,lower):
    """Count vertical cap-over-base columns near the projected toe, before guides.

    White contact paint alone also matches the central knee drum (#108).
    Require a band of the correct paint OVER the foot's dark base. The toe
    camera pitches down; its nearer rim projects below the cap's midpoint.
    """
    kind = lower['kind']
    width = {'edge':66,'toe':78,'triangle':{9:146,16:144}.get(lower['view'],130)}[kind]
    scale = 1080/width
    x,y = lower['marks'][4:6]
    contact = lower['state']['legs'][0]['contact']
    y += 540
    longest = run = 0
    for a in range(ceil(x-2*scale),floor(x+2*scale)+1):
        paint = base = 0
        for b in range(ceil(y-3*scale),floor(y+scale)+1):
            c = pixel[a,b]
            if old.toe_color([(1,c)],contact):
                paint += 1
            elif paint>=scale*.35 and dark_foot(c):
                base += 1
        run = run+1 if base>=scale*.4 else 0
        longest = max(longest,run)
    return dict(longestBand=longest,required=ceil(scale),contact=contact)


def roof(row):
    """Project a clear amber patch on the robot roof, beyond the last dark vent."""
    forward = score.unit([-.35,-.65,-1])
    right = score.unit(score.cross(forward,[0,1,0]))
    up = score.cross(right,forward)
    # Roof at body+(11,14,0); camera follows body x, y=21.
    b = score.expected(row)['body']
    depth = 15 if row['view']==16 else 0
    d = [6,b[1]+14-21,b[2]-depth]
    scale = 1080/(304 if row['view']==16 else 264)
    def dot(axis):
        return scale*sum(a*v for a,v in zip(axis,d))
    return round(540+dot(right)),round(270-dot(up))


def landmarks(pixel,row,lower):
    """Upper direction and lower landmarks are independent of the old toe-color box."""
    x,y = roof(row)
    colors = [pixel[a,b] for a in range(x-3,x+4) for b in range(y-3,y+4)]
    info = dict(roof=[x,y],amber=sum(r>240 and 180<g<230 and 65<b<105 for r,g,b in colors))
    flags = []
    if info['amber']<20:
        flags.append((0,'Check amber roof position'))
    if lower['kind']=='plan':
        # A knee can hide its own foot from above. Check each endpoint
        # for a dark joint or matching leg paint, not six visible caps.
        hits = []
        for i in range(6):
            cx,cy = map(round,lower['marks'][26+2*i:28+2*i])
            def part(c):
                r,g,b = c
                paint = (r>100 and r>g>b and 2*g>r and g>2*b if i<3
                         else g>95 and g>b>r and b>2*r)
                return dark_foot(c) or paint
            hits.append(sum(part(pixel[a,540+b]) for a in range(cx-12,cx+13)
                            for b in range(cy-12,cy+13)))
        info['planJointHits'] = hits
        if min(hits)<20:
            flags.append((1,'Check overhead joints'))
    else:
        info['cap'] = c = cap_profile(pixel,lower)
        if c['longestBand']<c['required']:
            flags.append((1,'Check paint over dark toe base'))
        if lower['kind']=='triangle':
            # Validate both projected axle centers independently from the foot.
            counts = []
            for k in (0,2):
                cx,cy = map(round,lower['marks'][k:k+2])
                counts.append(old.toe_color([(1,pixel[a,540+b]) for a in range(cx-4,cx+5)
                                             for b in range(cy-4,cy+5)],True))
            info['hipKneeHits'] = counts
            if min(counts)<35:
                flags.append((1,'Check hip and knee centers'))
    return info,flags


def inspect(report,spec,pulse):
    from PIL import Image, ImageStat
    rows = list(score.pilot())
    trace = [json.loads(line) for line in prep.read(FOLDER/'trace.jsonl',report['trace']).splitlines()]
    need(len(rows)==168 and len(trace)==336, 'Check camera pairs')
    ids = {(r['id'],r['tick']):i for i,r in enumerate(rows)}
    flags,checks,first,hashes,source,sheets = [],[],{},{},{},{}
    cells = {'ko':[],'en':[]}
    for i,row in enumerate(rows):
        if i%12==0:
            pulse()
        name = f'{i:05}.png'
        pair = trace[2*i:2*i+2]
        raw,pin = old._frame(i)
        need(pin==report['frames'][name], 'Unexpected native bytes '+name)
        src = raw.tobytes()
        dst = flip_rows(src)
        need(dst!=src and flip_rows(dst)==src, 'Panel reversal '+name)
        source[name],hashes[name] = sha256(src).hexdigest(),sha256(dst).hexdigest()
        rgb = Image.frombytes('RGB',(1080,1080),dst)
        contrast = [round(ImageStat.Stat(rgb.crop((0,y,1080,y+540)).convert('L')).stddev[0],3)
                    for y in (0,540)]
        data = old.record(row,i,pair,contrast,hashes[name],first,flags)
        data['toeProbe'] = old.toe_probe(raw,pair[1])
        need(packed(data)==packed(report['checks'][i]), 'Could not reproduce old sample '+name)
        data['toeProbe'] = old.toe_probe(rgb,pair[1])
        if data['toeProbe'] and not data['toeProbe']['capCandidates']:
            flags.append([i,1,'Check projected contact cap color'])
        data['landmarks'],problems = landmarks(rgb.load(),row,pair[1])
        flags.extend([i,*p] for p in problems)
        checks.append(data)
        for lang,batch in cells.items():
            need(all(guide.font(36).getlength(t)<=830 for t in data['captions'][lang]), 'Guide width')
            tile = guide.panel(rgb,row,pair,lang).resize((342,342),Image.Resampling.LANCZOS)
            batch.append((i,row,tile))
            if len(batch)==12:
                sheets[f'{lang}-{i//12:02}.png'] = old.page(batch)
                batch.clear()
    need(len(first)==110 and set(sheets)==set(report['sheets']) and set(score.KEYS)<=set(ids)
         and sum(x['toeProbe'] is not None for x in checks)==116
         and checks125.comparisons(ids,checks)==report['comparisons'], 'Incomplete orientation audit')
    result = dict(spec,checks=checks,flags=flags,ok=not flags,priorFlags=len(report['flags']),
                  pilotStates=len(first),count=len(rows),capture=FOLDER.as_posix(),
                  frames=report['frames'],originalRGB24=source,uprightRGB24=hashes,
                  trace=report['trace'],attempt=report['attempt'],routing=report['routing'],
                  comparisons=report['comparisons'],sheets={n:sha256(b).hexdigest() for n,b in sheets.items()},
                  sampledOnly=True,automaticOnly=True,visualReview=False,phoneWidth=375,panelWidth=342,
                  originalGuideLabels=True,correctedGuideApproved=False,pilotAccepted=False,finalCapture=False,
                  remaining=['Review upright samples in both languages including overhead occlusion.',
                             'Replace legacy labels and check reveal order against real whole words.',
                             'Verify supplementary poses and matched game footage separately.'],
                  voiceTimed=False,continuousPlayback=False,gameplayReviewed=False,humanApproved=False,
                  videoComplete=False,uploaded=False,publicUseConfirmed=False,localReviewOnly=True)
    return result,sheets


def verify(key):
    expected,spec = proposal()
    need(key==expected,'Check proposal key')
    scope()
    out = ROOT/(PREFIX+key)
    need(out.resolve()==D.resolve()/'review/125'/out.name and not out.exists(), 'Displaced output')
    g = old.guard()
    old.available(g)
    with old.reserve(PHASE):
        worker,lease = read(W/'worker.json'),read(g.LEASE)
        def pulse():
            old.revision_windows.active(g)
            need(not old.foreign() and not any((p.info['name'] or '').lower().startswith('unrealeditor')
                     for p in g.psutil.process_iter(['name'])) and not worker.get('child')
                 and read(W/'worker.json')==worker and read(g.LEASE)==lease
                 and lease['phase']==PHASE and Path(lease['output'])==D,'Ownership or editor changed')
        pulse()
        need(proposal()==(key,spec),'Source changed')
        report = prior()
        events = inputs(report)
        pulse()
        result,pages = inspect(report,spec,pulse)
        pulse()
        for i,(name,pin) in enumerate(report['frames'].items()):
            if i%42==0:
                pulse()
            need(sha(own(FOLDER/name,D))==pin,'Changed original '+name)
        need(inputs(report)==events and proposal()==(key,spec),'Changed input while checking')
        result.update(key=key,events=events)
        payload = packed(result)+b'\n'
        pulse()
        scope()
        out.mkdir(exist_ok=False)
        for i,(name,raw) in enumerate([*pages.items(),('report.json',payload)]):
            if i%7==0:
                pulse()
            with (out/name).open('xb') as fd:
                fd.write(raw)
            need(sha(own(out/name,D))==sha256(raw).hexdigest(),'Changed output '+name)
        print(out,sha256(payload).hexdigest(),len(result['flags']),'flags',flush=True)
        need(result['ok'],'Retain the orientation report and inspect its flags')
        return out/'report.json'


if __name__=='__main__':
    if len(sys.argv)==1:
        print(NAME,proposal()[0],'text proposal only')
    elif len(sys.argv)==3 and sys.argv[1]=='--verify':
        verify(sys.argv[2])
    else:
        raise SystemExit('Use no arguments or --verify KEY')
