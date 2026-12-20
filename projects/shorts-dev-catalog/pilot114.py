"""Independent shell-switch pilot. 'check' performs CPU preflight without staging any files."""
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
import checks114
import guide114 as guide
import score114 as score

root = Q/'114'
editor = R/unity/'Assets/Editor'
plan = P/'drafts/114-pilot.json'
staged = ('Tank114.shader','Tank114.cs','ShellTank114.cs','ShellPhysics114.cs')
PLAN = 'dc7ebee22b20fc62c3d391edf5494168ade8f66381f5ac5d09072f7de851fd85'
MODEL = 'a4100ace4f91622f94c566296c929ddc8b22bb009939e6fe73fac1808b60fad5'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def prepare():
    if not __debug__:
        raise RuntimeError('Catalog checks require Python assertions')
    assert sha(plan)==PLAN and sha(P/'shell114.py')==MODEL
    spec = read(plan)
    lead = P/spec['candidateFile']
    study = read(lead)
    assert sha(lead)==spec['study'] and spec['status']=='draft'
    assert study['n']==spec['n']==114 and study['code']=='B65'
    assert study['id']==spec['clip']=='_S_tG_8bMTA'
    assert 114 in read(O/'status.json')['remaining'] and 114 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/114.json', O/'114/captioned.mp4', P.parent/'shorts-dev-claude/records/114.json',
        D.parents[1]/'shorts-dev-claude/v1/output/114/captioned.mp4'))
    # This isolated experiment has no gameplay or reference-media input.
    # Bind the study metadata and the claimed game source without decoding it.
    pinned = study['hashes']
    game = D/'game'/spec['clip']
    evidence = read(game/'evidence.json')
    assert evidence['id']==spec['clip'] and evidence['sha256']==pinned[(game/'game.mp4').as_posix()]
    for name,signature in pinned.items():
        path = Path(name)
        if path.suffix in ('.mp4','.m4a','.wav'):
            continue
        if sha(path)!=signature:
            raise ValueError('Changed study input '+name)
    env = inventory()
    demos = check(114,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    assert len(demos)==11 and all(d['inputsFound'] and d['engine']=='Unity' for d in demos)
    assert {r['id']:int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')}==score.VIEWS
    names = spec['assetSelection']['inputs']
    assets = {name:pinned[(R/name).as_posix()] for name in names}
    props = [Path(p).relative_to(unity) for p in names if not p.endswith('.meta')]
    assert len(names)==6 and [p.name for p in props]==['SM_Shell_A.fbx','M_Atlas_1_TI.mat','T_Atlas_TI.png']
    assert all(p.parts[:3]==('Assets','ThirdParty','YamyamAssetLibrary') for p in props)
    settings = ''.join(p.as_posix()+'\n' for p in props).encode()
    rows = list(score.pilot())
    assert set(score.KEYS)<={(s['id'],s['tick']) for s in rows}
    assert {s['id'] for s in rows}==set(score.VIEWS)
    for row in rows:
        score.state(row)
        for language in ('ko','en'):
            assert all(guide.font(36).getlength(t)<=830 for t in guide.titles(row,language))
    data = ''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg = dict(plan=PLAN,study=sha(lead),model=MODEL,assets=assets,driver=sha(Path(__file__)),
               font=sha(guide.FONT),support={k:sha(P/k) for k in ('score114.py','checks114.py','guide114.py')},
               engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},settings=digest(settings),
               score=digest(data),count=len(rows),source='B65',gameplayIncluded=False,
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
    folder = W/('tank114-'+key)
    attempt = root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        return
    g = guard()
    ticket = g.SingleWorker(W/'tank114-worker.json')
    ticket.acquire()
    try:
        with reserve('tank114-pilot'):
            assert not (R/unity/'Temp/UnityLockfile').exists() and not (W/'observe100-session.json').exists()
            if list(W.glob(folder.name+'*')) or attempt.exists():
                raise FileExistsError('Inspect prior shell capture '+folder.name)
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
                   '-executeMethod','Yamyam114.Tank114.Run','-giCustomCacheLocation',cache,
                   '-logFile',str(log)]
            print('Tank pilot',cfg['count'],folder,flush=True)
            proc = subprocess.Popen(cmd,env=dict(os.environ,TANK114_KEY=key),cwd=R,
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
    folder = W/('tank114-'+key)
    assert read(root/(folder.name+'-attempt.json'))==cfg
    assert all(sha(editor/name)==value for name,value in cfg['unity'].items())
    assert sha(folder.with_suffix('.jsonl'))==cfg['score'] and sha(folder.with_suffix('.txt'))==cfg['settings']
    assert (folder/'done.txt').read_text('utf8').strip()==f"{cfg['engine']['version']} {cfg['count']}"
    paths = lines(folder/'paths.jsonl')
    checks114.compare_paths(paths)
    trace = lines(folder/'trace.jsonl')
    assert len(trace)==2*cfg['count'] and len(list(folder.glob('*.png')))==cfg['count']
    checks,hashes,flags,sheets = [],{},{},{}
    rows = list(score.pilot())
    ids = {(row['id'],row['tick']):i for i,row in enumerate(rows)}
    def save(name,sheet):
        dest = root/(folder.name+'-'+name+'.png')
        buf = BytesIO()
        sheet.save(buf,format='PNG')
        write_once(dest,buf.getvalue())
        sheets[dest.name] = sha(dest)
    lamps = {0:[],1:[]}
    for i,row in enumerate(rows):
        path = folder/f'{i:05}.png'
        hashes[path.name] = sha(path)
        pair = trace[i*2:i*2+2]
        probe = checks114.match(row,i,pair)
        flags.extend([i,*flag] for flag in checks114.coverage(row,pair))
        with Image.open(path) as image:
            assert image.size==(1080,1080) and image.format=='PNG'
            rgb = image.convert('RGB')
        brightness = checks114.read_lamps(row,pair,rgb)
        for lit,luma in brightness:
            lamps[lit].append(luma)
        contrast = []
        for j in (0,1):
            view = rgb.crop((0,j*540,1080,j*540+540))
            contrast.append(round(ImageStat.Stat(view.convert('L')).stddev[0],3))
            if contrast[-1]<7:
                flags.append([i,j,'Low contrast',contrast[-1]])
        probe.update(contrast=contrast,lamps=brightness,captions={lang:guide.titles(row,lang) for lang in ('ko','en')})
        checks.append(probe)
        if i%12==0:
            thumbnails = []
        thumbnails.append(guide.panel(rgb,row,pair))
        if i%12==11 or i+1==len(rows):
            save(f'sheet-{i//12:02}',guide.contact_sheet(thumbnails))
    delta = round(min(lamps[1])-max(lamps[0]),2)
    if delta<65:
        flags.append(['Insufficient lit/unlit lamp separation',delta])
    for lang in ('ko','en'):
        thumbs = []
        for pose in score.KEYS:
            i = ids[pose]
            with Image.open(folder/f'{i:05}.png') as image:
                thumbs.append(guide.panel(image.convert('RGB'),rows[i],trace[2*i:2*i+2],lang))
        save('guide-'+lang,guide.contact_sheet(thumbs))
    report = dict(inputs=cfg,capture=folder.as_posix(),frames=hashes,trace=sha(folder/'trace.jsonl'),
                  geometry=sha(folder/'shell.txt'),physics=sha(folder/'paths.jsonl'),paths=paths,
                  minLampDelta=delta,checks=checks,flags=flags,sheets=sheets,phoneWidth=375,
                  guideFrames=[ids[k] for k in score.KEYS],visualReview=False,humanApproved=False,
                  finalCapture=False,gameplayReviewed=False)
    dest = root/(folder.name+'-check.json')
    record(dest,report)
    print(dest,sha(dest),'flags',len(flags),flags[:4])
    if flags:
        raise ValueError('Inspect the lamp values, raw pixel counts and phone sheets')
    return dest,report


if __name__=='__main__':
    if sys.argv[1:]==['check']:
        key,cfg,_,_ = prepare()
        print('CPU only',key,cfg['count'],cfg['engine']['version'])
    elif sys.argv[1:] in (['pilot'],['verify']):
        if sys.argv[1:]==['pilot']:
            capture()
        with reserve('tank114-verify'):
            verify()
    else:
        raise SystemExit('Choose check, pilot or verify')
