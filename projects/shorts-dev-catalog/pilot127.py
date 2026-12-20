"""Independent harbour pilot. 'check' performs CPU preflight without staging any files."""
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
import checks127
import guide127 as guide
import score127 as score
import depot127

root = Q/'127'
editor = R/unity/'Assets/Editor'
plan = P/'drafts/127-pilot.json'
staged = ('Harbor127.shader','Pilot127.cs','Harbor127.cs','Scene127.cs')
PLAN = 'f5d6c901479af131d28b82db3a20d9eb26c85e53e0cc7442f004bffe7469eb4e'
MODEL = '095e453a84b3f80b3c22f9a21f3bb952a24dffe828c794b2808116bff36fa421'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def prepare():
    if not __debug__:
        raise RuntimeError('Catalog checks require Python assertions')
    assert sha(plan)==PLAN and sha(P/'depot127.py')==MODEL
    spec = read(plan)
    lead = P/spec['candidateFile']
    study = read(lead)
    assert sha(lead)==spec['study'] and spec['status']=='draft'
    assert study['n']==spec['n']==127 and study['code']=='B81'
    assert study['id']==spec['clip']=='3MhcRPm7Zhg'
    assert 127 in read(O/'status.json')['remaining'] and 127 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/127.json', O/'127/captioned.mp4', P.parent/'shorts-dev-claude/records/127.json',
        D.parents[1]/'shorts-dev-claude/v1/output/127/captioned.mp4'))
    pinned = study['hashes']
    assert MODEL==pinned['model'] and sha(P/'test_depot127.py')==pinned['tests']
    assert depot127.report()==study['testDesign']
    assert sha(P/'queue.json')==study['queueCheck']['queue']
    ref = study['referenceStudy']
    assert sha(root/'reference-survey.json')==ref['survey']
    assert sha(root/'ref-B81-64.jpg')==ref['sources']['sheet']
    assert sha(Q/'reference/asr/B81.json')==ref['sources']['transcript']
    # The media file itself is outside this isolated experiment.
    evidence = D/'game'/spec['clip']/'evidence.json'
    assert sha(evidence)==pinned['media'] and read(evidence)['sha256']==pinned['file']
    sample=study['sampledEvidence']
    target=Q/sample['path']
    assert sha(target)==sample['sha256']
    assert all(sha(target.parent/name)==h for name,h in sample['pages'].items())
    env = inventory()
    demos = check(127,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    assert len(demos)==22 and all(d['inputsFound'] and d['engine']=='Unity' for d in demos)
    assert {r['id']:int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')}==score.VIEWS
    names = spec['assetSelection']['inputs']
    assets = {name:sha(R/name) for name in names}
    assert assets==pinned['assets']
    props = [Path(p).relative_to(unity) for p in names if not p.endswith('.meta')]
    assert len(names)==2 and [p.name for p in props]==['Box_1.fbx']
    assert all(p.parts[:3]==('Assets','ThirdParty','YamyamAssetLibrary') for p in props)
    settings = ''.join(p.as_posix()+'\n' for p in props).encode()
    rows = score.poses()
    assert set(score.KEYS)<={(s['id'],s['tick']) for s in rows}
    assert {s['id'] for s in rows}==set(score.VIEWS)
    assert len(rows)==len({(r['id'],r['tick']) for r in rows})<=220
    assert set(score.VIEWS.values())==set(range(1,23))
    for row in rows:
        assert set(row)=={'id','view','tick','clock'} and all(type(val) is int for val in row.values())
        assert row==score.pose(row['id'],row['tick']) and 0<=row['clock']<=11
        for language in ('ko','en'):
            assert all(guide.titles(row,language))
    data = ''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg = dict(plan=PLAN,study=sha(lead),model=MODEL,assets=assets,driver=sha(Path(__file__)),
               font=sha(guide.FONT),support={k:sha(P/k) for k in ('score127.py','checks127.py','guide127.py')},
               engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},settings=digest(settings),
               score=digest(data),count=len(rows),source='B81',gameplayIncluded=False,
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
    folder = W/('harbor127-'+key)
    attempt = root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        return
    g = guard()
    ticket = g.SingleWorker(W/'harbor127-worker.json')
    ticket.acquire()
    try:
        with reserve('harbor127-pilot'):
            assert not (R/unity/'Temp/UnityLockfile').exists() and not (W/'observe100-session.json').exists()
            if list(W.glob(folder.name+'*')) or attempt.exists():
                raise FileExistsError('Inspect prior harbor capture '+folder.name)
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
                   '-executeMethod','Yamyam127.Pilot127.Run','-giCustomCacheLocation',cache,
                   '-logFile',str(log)]
            print('Harbor pilot',cfg['count'],folder,flush=True)
            proc = subprocess.Popen(cmd,env=dict(os.environ,HARBOR127_KEY=key),cwd=R,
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
    folder = W/('harbor127-'+key)
    assert read(root/(folder.name+'-attempt.json'))==cfg
    assert all(sha(editor/name)==value for name,value in cfg['unity'].items())
    assert sha(folder.with_suffix('.jsonl'))==cfg['score'] and sha(folder.with_suffix('.txt'))==cfg['settings']
    assert (folder/'done.txt').read_text('utf8').strip()==f"{cfg['engine']['version']} {cfg['count']}"
    trace = lines(folder/'trace.jsonl')
    rows = score.poses()
    assert len(trace)==len(rows)
    assert len(list(folder.glob('*.png')))==cfg['count']
    geometry = (folder/'geometry.txt').read_text('utf-8-sig').splitlines()
    paths = folder.with_suffix('.txt').read_text('utf-8-sig').splitlines()
    for entry,expected in zip(geometry,paths,strict=True):
        prop,name,points,triangles,bounds = entry.split(' | ')
        assert prop==expected and name and int(points)>=3 and int(triangles)>0 and bounds
    checks,hashes,flags,sheets = [],{},[],{}
    ids = {(row['id'],row['tick']):i for i,row in enumerate(rows)}
    report_model = depot127.report()
    def save(name,sheet):
        dest = root/(folder.name+'-'+name+'.png')
        buf = BytesIO()
        sheet.save(buf,format='PNG')
        write_once(dest,buf.getvalue())
        sheets[dest.name] = sha(dest)
    for i,row in enumerate(rows):
        path = folder/f'{i:05}.png'
        hashes[path.name] = sha(path)
        probe,issues = checks127.assess(row,i,trace[i],report_model)
        flags.extend(issues)
        with Image.open(path) as image:
            assert image.size==(1080,1080) and image.format=='PNG'
            rgb = image.convert('RGB')
        contrast = round(ImageStat.Stat(rgb.crop((28,150,1052,930)).convert('L')).stddev[0],3)
        if contrast<5:
            flags.append([i,'Low contrast',contrast])
        probe.update(contrast=contrast,captions={lang:guide.titles(row,lang) for lang in ('ko','en')})
        checks.append(probe)
        if i%12==0:
            thumbnails = []
        thumbnails.append(guide.panel(rgb,row))
        if i%12==11 or i+1==len(rows):
            save(f'sheet-{i//12:02}',guide.contact_sheet(thumbnails))
    comparisons = checks127.comparisons(ids,trace,hashes,flags)
    for lang in ('ko','en'):
        thumbs = []
        for pose in score.KEYS:
            i = ids[pose]
            with Image.open(folder/f'{i:05}.png') as image:
                thumbs.append(guide.panel(image.convert('RGB'),rows[i],lang))
        save('guide-'+lang,guide.contact_sheet(thumbs))
    report = dict(inputs=cfg,capture=folder.as_posix(),frames=hashes,trace=sha(folder/'trace.jsonl'),
                  geometry=sha(folder/'geometry.txt'),model=report_model,
                  checks=checks,comparisons=comparisons,flags=flags,
                  sheets=sheets,phoneWidth=375,guideFrames=[ids[k] for k in score.KEYS],
                  visualReview=False,humanApproved=False,finalCapture=False,gameplayReviewed=False)
    dest = root/(folder.name+'-check.json')
    record(dest,report)
    print(dest,sha(dest),'flags',len(flags),flags[:4])
    if flags:
        raise ValueError('Inspect harbor coverage, timing and phone sheets')
    return dest,report


if __name__=='__main__':
    if sys.argv[1:]==['check']:
        key,cfg,_,_ = prepare()
        print('CPU only',key,cfg['count'],cfg['engine']['version'])
    elif sys.argv[1:] in (['pilot'],['verify']):
        if sys.argv[1:]==['pilot']:
            capture()
        with reserve('harbor127-verify'):
            verify()
    else:
        raise SystemExit('Choose check, pilot or verify')
