"""Independent motion-blur pilot. 'check' performs CPU preflight without staging any files."""
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageStat

from decisions import check, inventory, unity
from production_scope import excluded
from series import D, O, P, Q, R, W, guard, read, reserve, sha
import checks117
import guide117 as guide
import score117 as score
import shutter117

root = Q/'117'
editor = R/unity/'Assets/Editor'
plan = P/'drafts/117-pilot.json'
staged = ('Exposure117.shader','Exposure117.cs','Stage117.cs')
PLAN = '16cf6010edb6b176647e146a091defbeb0688bff818c72f2e1d82dc99a550069'
MODEL = 'bf5cfb017a5f22054ad93215f4218ad2f0aaf8ab3cf7370af7b9168ce16a9ad3'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def prepare():
    if not __debug__:
        raise RuntimeError('Catalog checks require Python assertions')
    assert sha(plan)==PLAN and sha(P/'shutter117.py')==MODEL
    spec = read(plan)
    lead = P/spec['candidateFile']
    study = read(lead)
    assert sha(lead)==spec['study'] and spec['status']=='draft'
    assert study['n']==spec['n']==117 and study['code']=='B70'
    assert study['id']==spec['clip']=='50MIn15K04I'
    assert 117 in read(O/'status.json')['remaining'] and 117 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/117.json', O/'117/captioned.mp4', P.parent/'shorts-dev-claude/records/117.json',
        D.parents[1]/'shorts-dev-claude/v1/output/117/captioned.mp4'))
    pinned = study['hashes']
    assert MODEL==pinned['model'] and sha(P/'test_shutter117.py')==pinned['tests']
    assert shutter117.report()==study['testDesign']
    assert sha(P/'queue.json')==study['queueCheck']['queue']
    ref = study['referenceStudy']
    assert sha(root/'reference-survey.json')==ref['survey']
    assert sha(root/'ref-B70-64.jpg')==ref['sources']['sheet']
    assert sha(Q/'reference/asr/B70.json')==ref['sources']['transcript']
    # The media file itself is outside this isolated experiment.
    evidence = D/'game'/spec['clip']/'evidence.json'
    assert sha(evidence)==pinned['media'] and read(evidence)['sha256']==pinned['file']
    env = inventory()
    demos = check(117,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    assert len(demos)==16 and all(d['inputsFound'] and d['engine']=='Unity' for d in demos)
    assert {r['id']:int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')}==score.VIEWS
    names = spec['assetSelection']['inputs']
    assets = {name:sha(R/name) for name in names}
    assert assets==pinned['assets']
    props = [Path(p).relative_to(unity) for p in names if not p.endswith('.meta')]
    assert len(names)==2 and [p.name for p in props]==['EAThe80_Prop_Toy_WindMill_01a.fbx']
    assert all(p.parts[:3]==('Assets','ThirdParty','YamyamAssetLibrary') for p in props)
    settings = ''.join(p.as_posix()+'\n' for p in props).encode()
    rows = list(score.pilot())
    assert set(score.KEYS)<={(s['id'],s['tick']) for s in rows}
    assert {s['id'] for s in rows}==set(score.VIEWS)
    for row in rows:
        score.validate(row)
        for language in ('ko','en'):
            assert all(guide.font(36).getlength(t)<=830 for t in guide.titles(row,language))
    data = ''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg = dict(plan=PLAN,study=sha(lead),model=MODEL,assets=assets,driver=sha(Path(__file__)),
               font=sha(guide.FONT),support={k:sha(P/k) for k in ('score117.py','checks117.py','guide117.py')},
               engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},settings=digest(settings),
               score=digest(data),count=len(rows),source='B70',gameplayIncluded=False,
               gameAndReferenceMediaRehashed=False)
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


def write_once(path,data):
    if not path.exists():
        with path.open('xb') as f:
            f.write(data)
    if path.read_bytes()!=data:
        raise ValueError('Preserve the previous file '+str(path))


def record(path,value):
    path.parent.mkdir(exist_ok=True,parents=True)
    write_once(path,(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode())


def capture():
    key,cfg,settings,data = prepare()
    folder = W/('exposure117-'+key)
    attempt = root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        return
    g = guard()
    ticket = g.SingleWorker(W/'exposure117-worker.json')
    ticket.acquire()
    try:
        with reserve('exposure117-pilot'):
            assert not (R/unity/'Temp/UnityLockfile').exists() and not (W/'observe100-session.json').exists()
            if list(W.glob(folder.name+'*')) or attempt.exists():
                raise FileExistsError('Inspect prior exposure capture '+folder.name)
            assert prepare()[1]==cfg
            cache = json.loads(subprocess.check_output(
                ['node','scripts/production-storage.cjs','--job',P.name,'v1'],cwd=R))['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            for name in staged:
                path = editor/name
                if path.exists() and sha(path)!=cfg['unity'][name]:
                    raise FileExistsError('Different staged script '+str(path))
            for name in staged:
                source = (P/(name+'.txt')).read_bytes()
                assert digest(source)==cfg['unity'][name]
                write_once(editor/name,source)
            write_once(folder.with_suffix('.txt'),settings)
            write_once(folder.with_suffix('.jsonl'),data)
            record(attempt,cfg)
            log = folder.with_suffix('.log')
            cmd = [cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),
                   '-executeMethod','Yamyam117.Exposure117.Run','-giCustomCacheLocation',cache,
                   '-logFile',str(log)]
            print('Exposure pilot',cfg['count'],folder,flush=True)
            proc = subprocess.Popen(cmd,env=dict(os.environ,EXPOSURE117_KEY=key),cwd=R,
                                    stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                                    creationflags=subprocess.CREATE_NO_WINDOW)
            try:
                ticket.update(child=g.identity(proc.pid))
            finally:
                rc = proc.wait()
            if rc:
                raise RuntimeError((rc,log))
    finally:
        ticket.close()


def lines(path):
    return [json.loads(t) for t in path.read_text('utf-8-sig').splitlines()]


def verify():
    key,cfg,_,_ = prepare()
    folder = W/('exposure117-'+key)
    assert read(root/(folder.name+'-attempt.json'))==cfg
    assert all(sha(editor/name)==value for name,value in cfg['unity'].items())
    assert sha(folder.with_suffix('.jsonl'))==cfg['score'] and sha(folder.with_suffix('.txt'))==cfg['settings']
    assert (folder/'done.txt').read_text('utf8').strip()==f"{cfg['engine']['version']} {cfg['count']}"
    trace = lines(folder/'trace.jsonl')
    rows = list(score.pilot())
    assert len(trace)==sum(len(r['lanes']) for r in rows)
    assert len(list(folder.glob('*.png')))==cfg['count']
    assert len((folder/'toy.txt').read_text('utf-8-sig').splitlines())==2
    checks,hashes,flags,sheets = [],{},{},{}
    ids = {(row['id'],row['tick']):i for i,row in enumerate(rows)}
    offsets = []
    offset = 0
    for r in rows:
        offsets.append(trace[offset:offset+len(r['lanes'])])
        offset += len(r['lanes'])
    def save(name,sheet):
        dest = root/(folder.name+'-'+name+'.png')
        buf = BytesIO()
        sheet.save(buf,format='PNG')
        write_once(dest,buf.getvalue())
        sheets[dest.name] = sha(dest)
    for i,row in enumerate(rows):
        path = folder/f'{i:05}.png'
        hashes[path.name] = sha(path)
        readings = offsets[i]
        probe,issues = checks117.assess(row,i,readings)
        flags.extend(issues)
        with Image.open(path) as image:
            assert image.size==(1080,1080) and image.format=='PNG'
            rgb = image.convert('RGB')
        if row['view']==15:
            if rgb.crop((0,540,540,1080)).tobytes()!=rgb.crop((540,540,1080,1080)).tobytes():
                flags.append([i,'1/120 s sensor crops differ'])
        contrast = []
        for j in (0,1):
            view = rgb.crop((0,j*540,1080,j*540+540))
            contrast.append(round(ImageStat.Stat(view.convert('L')).stddev[0],3))
            if contrast[-1]<6:
                flags.append([i,j,'Low contrast',contrast[-1]])
        probe.update(contrast=contrast,captions={lang:guide.titles(row,lang) for lang in ('ko','en')})
        checks.append(probe)
        if i%12==0:
            thumbnails = []
        thumbnails.append(guide.panel(rgb,row,readings))
        if i%12==11 or i+1==len(rows):
            save(f'sheet-{i//12:02}',guide.contact_sheet(thumbnails))
    for cue in (23,35,66):
        a,b,c = [hashes[f"{ids[cue,t]:05}.png"] for t in (0,1,2)]
        if a!=b or b==c:
            flags.append([cue,'Invalid 30-to-60 cadence'])
    blurred,sharp = [checks[ids[i,30]]['lanes'][0]['spotEdge'] for i in (40,46)]
    if sharp<=blurred*3:
        flags.append(['Star edge recovery too small',blurred,sharp])
    for lang in ('ko','en'):
        thumbs = []
        for pose in score.KEYS:
            i = ids[pose]
            with Image.open(folder/f'{i:05}.png') as image:
                thumbs.append(guide.panel(image.convert('RGB'),rows[i],offsets[i],lang))
        save('guide-'+lang,guide.contact_sheet(thumbs))
    report = dict(inputs=cfg,capture=folder.as_posix(),frames=hashes,trace=sha(folder/'trace.jsonl'),
                  geometry=sha(folder/'toy.txt'),model=shutter117.report(),
                  starEdge=dict(uniform=blurred,following=sharp),checks=checks,flags=flags,
                  sheets=sheets,phoneWidth=375,guideFrames=[ids[k] for k in score.KEYS],
                  visualReview=False,humanApproved=False,finalCapture=False,gameplayReviewed=False)
    dest = root/(folder.name+'-check.json')
    record(dest,report)
    print(dest,sha(dest),'flags',len(flags),flags[:4])
    if flags:
        raise ValueError('Inspect linear exposures, star edge and phone sheets')
    return dest,report


if __name__=='__main__':
    if sys.argv[1:]==['check']:
        key,cfg,_,_ = prepare()
        print('CPU only',key,cfg['count'],cfg['engine']['version'])
    elif sys.argv[1:] in (['pilot'],['verify']):
        if sys.argv[1:]==['pilot']:
            capture()
        with reserve('exposure117-verify'):
            verify()
    else:
        raise SystemExit('Choose check, pilot or verify')
