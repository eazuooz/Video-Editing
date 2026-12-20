"""Independent model railway pilot. 'check' performs CPU preflight without staging any files."""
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
import checks122
import guide122 as guide
import score122 as score
import platform122

root = Q/'122'
editor = R/unity/'Assets/Editor'
plan = P/'drafts/122-pilot.json'
staged = ('Railway122.shader','Railway122.cs','RailModel122.cs','RailStage122.cs')
PLAN = 'a5b946713286c997d51393b5eb6d19727f9ee45e38f2b7211aeba833ebe63f9b'
MODEL = 'f78408873525754fcc8750ae179ad5d1a9d11356c4a669a5af1606027eae70f1'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def prepare():
    if not __debug__:
        raise RuntimeError('Catalog checks require Python assertions')
    assert sha(plan)==PLAN and sha(P/'platform122.py')==MODEL
    spec = read(plan)
    lead = P/spec['candidateFile']
    study = read(lead)
    assert sha(lead)==spec['study'] and spec['status']=='draft'
    assert study['n']==spec['n']==122 and study['code']=='B76'
    assert study['id']==spec['clip']=='MKi0sz3Nso4'
    assert 122 in read(O/'status.json')['remaining'] and 122 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/122.json', O/'122/captioned.mp4', P.parent/'shorts-dev-claude/records/122.json',
        D.parents[1]/'shorts-dev-claude/v1/output/122/captioned.mp4'))
    pinned = study['hashes']
    assert MODEL==pinned['model'] and sha(P/'test_platform122.py')==pinned['tests']
    assert platform122.report()==study['testDesign']
    assert sha(P/'queue.json')==study['queueCheck']['queue']
    ref = study['referenceStudy']
    assert sha(root/'reference-survey.json')==ref['survey']
    assert sha(root/'ref-B76-64.jpg')==ref['sources']['sheet']
    assert sha(Q/'reference/asr/B76.json')==ref['sources']['transcript']
    # The media file itself is outside this isolated experiment.
    evidence = D/'game'/spec['clip']/'evidence.json'
    assert sha(evidence)==pinned['media'] and read(evidence)['sha256']==pinned['file']
    env = inventory()
    demos = check(122,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    assert len(demos)==18 and all(d['inputsFound'] and d['engine']=='Unity' for d in demos)
    assert {r['id']:int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')}==score.VIEWS
    names = spec['assetSelection']['inputs']
    assets = {name:sha(R/name) for name in names}
    assert assets==pinned['assets']
    props = [Path(p).relative_to(unity) for p in names if not p.endswith('.meta')]
    assert len(names)==4 and [p.name for p in props]==['Tree_A_1.fbx','EA_Enviro_Lamp_01a.fbx']
    assert all(p.parts[:3]==('Assets','ThirdParty','YamyamAssetLibrary') for p in props)
    settings = ''.join(p.as_posix()+'\n' for p in props).encode()
    rows = list(score.pilot())
    assert set(score.KEYS)<={(s['id'],s['tick']) for s in rows}
    assert {s['id'] for s in rows}==set(score.VIEWS)
    for row in rows:
        score.expected(row)
        for language in ('ko','en'):
            assert all(guide.font(36).getlength(t)<=830 for t in guide.titles(row,language))
    data = ''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg = dict(plan=PLAN,study=sha(lead),model=MODEL,assets=assets,driver=sha(Path(__file__)),
               font=sha(guide.FONT),support={k:sha(P/k) for k in ('score122.py','checks122.py','guide122.py')},
               engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},settings=digest(settings),
               score=digest(data),count=len(rows),source='B76',gameplayIncluded=False,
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
    folder = W/('railway122-'+key)
    attempt = root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        return
    g = guard()
    ticket = g.SingleWorker(W/'railway122-worker.json')
    ticket.acquire()
    try:
        with reserve('railway122-pilot'):
            assert not (R/unity/'Temp/UnityLockfile').exists() and not (W/'observe100-session.json').exists()
            if list(W.glob(folder.name+'*')) or attempt.exists():
                raise FileExistsError('Inspect prior railway capture '+folder.name)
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
                   '-executeMethod','Yamyam122.Railway122.Run','-giCustomCacheLocation',cache,
                   '-logFile',str(log)]
            print('Railway pilot',cfg['count'],folder,flush=True)
            proc = subprocess.Popen(cmd,env=dict(os.environ,RAILWAY122_KEY=key),cwd=R,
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
    folder = W/('railway122-'+key)
    assert read(root/(folder.name+'-attempt.json'))==cfg
    assert all(sha(editor/name)==value for name,value in cfg['unity'].items())
    assert sha(folder.with_suffix('.jsonl'))==cfg['score'] and sha(folder.with_suffix('.txt'))==cfg['settings']
    assert (folder/'done.txt').read_text('utf8').strip()==f"{cfg['engine']['version']} {cfg['count']}"
    trace = lines(folder/'trace.jsonl')
    rows = list(score.pilot())
    assert len(trace)==2*len(rows)
    assert len(list(folder.glob('*.png')))==cfg['count']
    geometry = (folder/'geometry.txt').read_text('utf-8-sig').splitlines()
    paths = folder.with_suffix('.txt').read_text('utf-8-sig').splitlines()
    for entry,expected in zip(geometry,paths,strict=True):
        prop,name,points,triangles,bounds = entry.split(' | ')
        assert prop==expected and name and int(points)>=3 and int(triangles)>0 and bounds
    checks,hashes,flags,sheets = [],{},[],{}
    ids = {(row['id'],row['tick']):i for i,row in enumerate(rows)}
    offsets = [trace[2*i:2*i+2] for i in range(len(rows))]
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
        probe,issues = checks122.assess(row,i,readings)
        flags.extend(issues)
        with Image.open(path) as image:
            assert image.size==(1080,1080) and image.format=='PNG'
            rgb = image.convert('RGB')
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
    # The two workload samples during the pause use the same actual train
    # geometry. The separate white reference advances only on the guide.
    hitch = [hashes[f"{ids[11,t]:05}.png"] for t in (14,27,28)]
    if hitch[0]!=hitch[1] or hitch[1]==hitch[2]:
        flags.append([11,'Expected a held pose and then recovery'])
    for lang in ('ko','en'):
        thumbs = []
        for pose in score.KEYS:
            i = ids[pose]
            with Image.open(folder/f'{i:05}.png') as image:
                thumbs.append(guide.panel(image.convert('RGB'),rows[i],offsets[i],lang))
        save('guide-'+lang,guide.contact_sheet(thumbs))
    report = dict(inputs=cfg,capture=folder.as_posix(),frames=hashes,trace=sha(folder/'trace.jsonl'),
                  geometry=sha(folder/'geometry.txt'),model=platform122.report(),
                  checks=checks,flags=flags,
                  sheets=sheets,phoneWidth=375,guideFrames=[ids[k] for k in score.KEYS],
                  visualReview=False,humanApproved=False,finalCapture=False,gameplayReviewed=False)
    dest = root/(folder.name+'-check.json')
    record(dest,report)
    print(dest,sha(dest),'flags',len(flags),flags[:4])
    if flags:
        raise ValueError('Inspect railway coverage, timing and phone sheets')
    return dest,report


if __name__=='__main__':
    if sys.argv[1:]==['check']:
        key,cfg,_,_ = prepare()
        print('CPU only',key,cfg['count'],cfg['engine']['version'])
    elif sys.argv[1:] in (['pilot'],['verify']):
        if sys.argv[1:]==['pilot']:
            capture()
        with reserve('railway122-verify'):
            verify()
    else:
        raise SystemExit('Choose check, pilot or verify')
