"""Frozen Walker125 pilot audit. No Unity entry point or registration.

No arguments: text-only proposal. --verify KEY: use the catalog lease to
check the 168 archived frames and save separate diagnostic phone sheets.
A clean automatic audit is not permission to lock a script or use a game.
"""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys

import checks125
import decisions
import guide125 as guide
import prep125 as prep
from prep125 import need, score
from production_scope import excluded, production_order
import revision_windows
from series import D, P, O, Q, R, W, guard, read, reserve, sha


NAME = 'walker125-1de3998f9d81ca9e'
FOLDER = W/NAME
ROOT = Q/'125'
DRAFT = '4757fbd8aa3314ed2446900498fc3ca2537900e4068e724b11b4ad73526ce779'
SIBLING = '5c1faef4418e0673079f05ee5ce29f0fdd99e1bf8de99acce809fc814b2beef4'
ATTEMPT = 'b4f20e46724e86739016549b40448acad26dbce19fa8c68ad752d665411bb49e'
PREP = '31e54e9b935612b84922cdc43ae63f23b1580ebc3bae6af7892dd0e08968e54a'
PHASE = 'audit-'+NAME


def packed(value):
    return json.dumps(value,sort_keys=True,ensure_ascii=False,allow_nan=False,
                      separators=(',',':')).encode('utf-8')


def proposal():
    """Compute a verification key from source text alone. Never query resources here."""
    d = json.loads(prep.read(P/'drafts/125-lesson-v2.json',DRAFT))
    need(__debug__ and P==prep.P and FOLDER==prep.W and d['n']==125
         and d['pilot']['name']==NAME and d['pilot']['attempt']==ATTEMPT
         and d['siblingRecord']==SIBLING and prep.DRAFT==DRAFT and sha(P/'prep125.py')==PREP,
         'Check the exact #125 study')
    modules = ('inspect_walker125','prep125','checks125','score125','guide125','gait125',
               'pilot125','production_scope','revision_windows','scene_windows','decisions','series')
    spec = dict(n=125,lesson=DRAFT,pilot=d['pilot'],sibling=SIBLING,
                verifierSources={name+'.py':sha(P/(name+'.py')) for name in modules})
    return sha256(packed(spec)).hexdigest()[:16],spec


def scope():
    status = read(O/'status.json')
    need(125 not in excluded() and 125 in status['remaining']==production_order(status['newReady'])
         and sha(P.parent/'shorts-dev-claude/records/125.json')==SIBLING
         and not any(p.exists() for p in (W/'remaining98.stop',P/'delivery/125.json',
                      P/'plans/125.json',O/'125')), 'Stopped, excluded, registered or sibling changed')
    need(ROOT.resolve()==D.resolve()/'review/125' and FOLDER.resolve()==D.resolve()/'work'/NAME
         and not (ROOT/(NAME+'-check.json')).exists() and not any(ROOT.glob(NAME+'-audit-*')),
         'Preserve prior check or inspect displaced path')


def foreign():
    return ((R/'unity/VideoEditing/Temp/UnityLockfile').exists()
            or any((D.parents[1]/'shorts-dev-claude/v1/work').glob('*worker.json'))
            or any((W/name).exists() for name in ('continue-corners130.json','verify113-follow.json'))
            or any(W.glob('*-wait.json')))


def available(g):
    need(not foreign() and not any(W.glob('*worker.json')) and not g.LEASE.exists()
         and not g.busy_reason(), 'No free resource window')
    for path in W.glob('*-session.json'):
        old = read(path)
        need(g.ours(old) and not g.alive(old) and not g.alive(old.get('child')), 'Inspect active session')


def active(g,worker,lease):
    revision_windows.active(g)
    need(not foreign() and not any((p.info['name'] or '').lower().startswith('unrealeditor')
                                   for p in g.psutil.process_iter(['name']))
         and not worker.get('child') and read(W/'worker.json')==worker and read(g.LEASE)==lease
         and lease['phase']==PHASE and Path(lease['output'])==D,
         'Ownership or editor changed')


def own(path,root):
    need(path.is_file() and path.resolve()==root.resolve()/path.relative_to(root),
         'Missing or displaced '+path.name)
    return path


def _inputs():
    """Preserve all original pilot checks except the obsolete *capture* prerequisite.

    Catalog exclusions, an exact existing sibling record and unused local scope
    are required instead. Only the old catalog pilot is a source of pixels.
    """
    scope()
    d,base,lead,alt,get = prep.documents()
    ranges,_ = prep.lesson(d,base)
    need(base['status']=='draft' and base['n']==lead['n']==125 and lead['code']=='B79'
         and lead['id']==base['clip']==prep.CLIP and not lead['publicUseConfirmed']
         and sha(P/'test_gait125.py')==lead['hashes']['tests']
         and {l['id']:int(l['shot'][1:]) for l in base['lines'] if l['shot'].startswith('D')}==score.VIEWS,
         'Expected the frozen pilot')
    for path in (FOLDER.with_suffix('.txt'),FOLDER.with_suffix('.jsonl'),FOLDER/'geometry.txt',
                 FOLDER/'done.txt',FOLDER/'trace.jsonl',ROOT/(NAME+'-attempt.json')):
        own(path,D)
    cfg = json.loads(prep.read(ROOT/(NAME+'-attempt.json'),ATTEMPT))
    known,comparisons = prep.native(d,base,lead)
    routes = prep.coverage(ranges,known)
    need((routes['pilotStates'],routes['pilotTicks'],routes['missingStates'])==(110,2431,306),
         'Different reuse proposal')
    prep.game(d,lead,alt,get)
    ref = lead['referenceStudy']
    need(sha(ROOT/'reference-survey.json')==ref['survey']
         and sha(own(ROOT/'ref-B79-64.jpg',D))==ref['sources']['sheet']
         and all(sha(own(Q/r['path'],D))==r['sha256'] for r in lead['sampledEvidence']),
         'Changed historical sample')
    env = decisions.inventory()
    demos = decisions.check(125,base,env)
    editor = R/'unity/VideoEditing/Assets/Editor'
    need(env['Unity']==cfg['engine'] and env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
         and len(demos)==17 and all(x['engine']=='Unity' and x['inputsFound']
                                    and set(x['assets'])<=set(cfg['assets']) for x in demos)
         and {k:sha(own(R/k,R)) for k in base['assetSelection']['inputs']}==cfg['assets']
         and all(sha(own(editor/name,R))==pin for name,pin in cfg['unity'].items())
         and sha(guide.FONT)==cfg['font'], 'Installed source, asset, font or engine changed')
    need(sorted(p.name for p in FOLDER.glob('*.png'))==[f'{i:05}.png' for i in range(168)],
         'Unexpected pilot inventory')
    return cfg,comparisons,sha256(packed(routes['bindings'])).hexdigest()


def _frame(i):
    """Read the exact bytes whose digest is included in the audit."""
    from PIL import Image
    need(type(i) is int and 0<=i<168, 'Invalid serial')
    raw = own(FOLDER/f'{i:05}.png',D).read_bytes()
    with Image.open(BytesIO(raw),formats=('PNG',)) as im:
        need(im.size==(1080,1080) and im.format=='PNG' and im.mode=='RGB' and im.n_frames==1,
             'Expected the original Unity RGB24 square')
        im.verify()
    with Image.open(BytesIO(raw),formats=('PNG',)) as im:
        return im.convert('RGB'),sha256(raw).hexdigest()


def record(row,serial,readings,contrast,pin,first,flags):
    """Compare both panels and refuse ambiguous PNG reuse before routing."""
    data,problems = checks125.assess(row,serial,readings)
    flags.extend(problems)
    for side,value in enumerate(contrast):
        if value<6:
            flags.append([serial,side,'Low contrast',value])
    old,expected = first.setdefault(prep.key(row),(serial,pin))
    if pin!=expected:
        flags.append([serial,old,'Unequal PNGs for the same camera state'])
    data.update(contrast=contrast,captions={k:guide.titles(row,k) for k in ('ko','en')},reuseSerial=old)
    return data


def toe_color(counts,contact):
    # Workshop125.Leg uses a pale cap for contact and a coral one in air.
    # Cylinder shading changes gain. Preserve the cap's color ordering.
    if contact:
        return sum(n for n,(r,g,b) in counts if r>=100 and r<=g<=b and b-r<.16*b)
    return sum(n for n,(r,g,b) in counts if r>=110 and r>1.8*g and g>b)


def toe_probe(rgb,lower):
    """Look near the recorded toe in isolated close-ups only.

    A plan view can hide it under the knee. The scan tests for a cap, not
    exact object IDs: Unity retained those counts in the trace, not the PNG.
    """
    if lower['kind']=='plan':
        return None
    viewport = {'edge':66,'toe':78,'triangle':{9:146,16:144}.get(lower['view'],130)}
    px = 1080/viewport[lower['kind']]
    x,y = lower['marks'][4:6]
    # RGB24 lower panel, 3.12 cm cap radius, 1.65..2.83 cm above toe.
    box = (max(0,int(x-3.5*px)),540+max(0,int(y-4*px)),
           min(1080,int(x+3.5*px)+1),540+min(540,int(y)+1))
    crop = rgb.crop(box)
    hits = toe_color(crop.getcolors(crop.width*crop.height),lower['state']['legs'][0]['contact'])
    return dict(bounds=list(box),capCandidates=hits)


def page(cells):
    """Three rows at the actual 984 / 1080 phone insert scale."""
    from PIL import Image, ImageDraw
    sheet = Image.new('RGB',(1500,1125),guide.INK)
    draw = ImageDraw.Draw(sheet)
    for j,(i,row,tile) in enumerate(cells):
        x,y = (j%4)*375,(j//4)*375
        sheet.paste(tile,(x+16,y+28))
        draw.text((x+16,y+1),f'#{i:03}   D{row["view"]}   {row["id"]} / {row["tick"]}',
                  font=guide.font(18),fill=guide.WHITE)
    buf = BytesIO()
    sheet.save(buf,format='PNG')
    return buf.getvalue()


def _inspect(spec,cfg,metrics,routing,pulse):
    from PIL import Image, ImageStat
    pilot = spec['pilot']
    raw = prep.read(FOLDER/'trace.jsonl',pilot['trace'])
    trace = [json.loads(line) for line in raw.splitlines()]
    rows = list(score.pilot())
    ids = {(r['id'],r['tick']):i for i,r in enumerate(rows)}
    need(len(trace)==336 and len(rows)==len(ids)==168 and set(score.KEYS)<=set(ids), 'Pilot keys')
    hashes,first,sheets = {},{},{}
    checks,flags = [],[]
    cells = {'ko':[],'en':[]}
    for i,row in enumerate(rows):
        if i%12==0:
            pulse()
        pair = trace[2*i:2*i+2]
        rgb,pin = _frame(i)
        hashes[f'{i:05}.png'] = pin
        contrast = [round(ImageStat.Stat(rgb.crop((0,y,1080,y+540)).convert('L')).stddev[0],3)
                    for y in (0,540)]
        data = record(row,i,pair,contrast,pin,first,flags)
        data['toeProbe'] = toe_probe(rgb,pair[1])
        if data['toeProbe'] and not data['toeProbe']['capCandidates']:
            flags.append([i,1,'Check projected contact cap color'])
        checks.append(data)
        for lang,batch in cells.items():
            need(all(guide.font(36).getlength(t)<=830 for t in data['captions'][lang]), 'Label width')
            tile = guide.panel(rgb,row,pair,lang).resize((342,342),Image.Resampling.LANCZOS)
            batch.append((i,row,tile))
            if len(batch)==12:
                sheets[f'{lang}-{i//12:02}.png'] = page(batch)
                batch.clear()
    need(len(first)==110 and len(sheets)==28 and checks125.comparisons(ids,checks)==metrics,
         'Incomplete audit')
    return dict(spec,n=125,inputs=cfg,capture=FOLDER.as_posix(),count=len(rows),frames=hashes,
                trace=pilot['trace'],geometry=pilot['geometry'],done=pilot['done'],attempt=ATTEMPT,
                allNativePngRead=True,duplicateStatesCompared=True,traceCompared=True,guideSamplesOnly=True,
                verifier=spec['verifierSources']['inspect_walker125.py'],
                checks=checks,comparisons=metrics,model=prep.gait125.report(),guideFrames=[ids[x] for x in score.KEYS],
                routing=routing,pilotStates=len(first),sheets={k:sha256(v).hexdigest() for k,v in sheets.items()},
                flags=flags,ok=not flags,phoneWidth=375,panelWidth=342,automaticOnly=True,
                localReviewOnly=True,sampledOnly=True,originalGuideLabels=True,visualReview=False,
                voiceTimed=False,continuousPlayback=False,gameplayReviewed=False,humanApproved=False,
                finalCapture=False,videoComplete=False,uploaded=False,publicUseConfirmed=False),sheets


def verify(key):
    actual,spec = proposal()
    need(key==actual,'Check the proposed key')
    scope()
    out = ROOT/(NAME+'-audit-'+key)
    need(out.resolve()==D.resolve()/'review/125'/out.name and not out.exists(), 'Existing audit')
    g = guard()
    available(g)
    with reserve(PHASE):
        worker,lease = read(W/'worker.json'),read(g.LEASE)

        def pulse():
            active(g,worker,lease)

        pulse()
        need(proposal()==(key,spec), 'Verification source changed')
        before = _inputs()
        pulse()
        report,pages = _inspect(spec,*before,pulse)
        pulse()
        for i,(name,pin) in enumerate(report['frames'].items()):
            if i%42==0:
                pulse()
            need(sha(own(FOLDER/name,D))==pin, 'Image changed during audit '+name)
        need(_inputs()==before and proposal()==(key,spec), 'Study changed during audit')
        report['key'] = key
        payload = packed(report)+b'\n'
        pulse()
        scope()
        out.mkdir(exist_ok=False)
        for name,data in [*pages.items(),('report.json',payload)]:
            if name=='report.json':
                pulse()
            with (out/name).open('xb') as dst:
                dst.write(data)
            need(sha(own(out/name,D))==sha256(data).hexdigest(), 'Saved file changed')
        print(out,sha256(payload).hexdigest(),len(report['flags']),'flags',flush=True)
        need(report['ok'], 'Preserve audit and inspect flagged samples before reuse')
        return out/'report.json'


if __name__=='__main__':
    if len(sys.argv)==1:
        print(NAME,proposal()[0],'proposal only, no media opened')
    elif len(sys.argv)==3 and sys.argv[1]=='--verify':
        verify(sys.argv[2])
    else:
        raise SystemExit('No arguments or --verify KEY. No capture option.')
