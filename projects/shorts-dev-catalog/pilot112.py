"""Read-only check, guarded Unity pilot and evidence for the episode 112 mine."""
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import struct
import subprocess
import sys

from PIL import Image, ImageStat

from decisions import check, inventory, unity
from production_scope import excluded
from series import D, O, P, Q, R, W, guard, read, reserve, sha
import checks112
import guide112 as guide
import mine112
import score112 as score

root = Q/'112'
editor = R/unity/'Assets/Editor'
plan = P/'drafts/112-pilot.json'
listening = P/'trials/112-reference-listening.json'
staged = ('MineLab112.cs', 'MineWorld112.cs')
PLAN = '9b3edf99ae7aca156a67c7151ce658cf5ca7c9071387ded940aaefec0cf483ab'
MODEL = 'cb52e3806261a9324ee8e5f40305c1f153fde6dcc7731f6064bf89fc8a30f47f'
SHADER = '91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
LISTENING = '627005688ec41de49f79bb342f2434ad505db511da49e2715d309d6e8f831b3b'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def seeds():
    return {name+'.bin':mine112.initial(name) for name in mine112.CHUNKS}


def prepare():
    """The isolated teaching mine has no gameplay dependency or game recording."""
    if not __debug__:
        raise RuntimeError('Catalog checks require Python assertions')
    assert sha(plan)==PLAN and sha(P/'mine112.py')==MODEL and sha(listening)==LISTENING
    spec = read(plan)
    lead = P/spec['candidateFile']
    study, heard = read(lead), read(listening)
    assert sha(lead)==spec['study']==heard['priorLead'] and heard['script']==PLAN
    assert heard['episode']==spec['n']==112 and spec['status']=='draft'
    assert study['code']==heard['source']=='B62' and spec['clip']==study['id']=='HDFGr0RhMB0'
    assert 112 in read(O/'status.json')['remaining'] and 112 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/112.json', O/'112/captioned.mp4', P.parent/'shorts-dev-claude/records/112.json',
        D.parents[1]/'shorts-dev-claude/v1/output/112/captioned.mp4'))
    pinned = study['hashes']
    assert heard['sha']==pinned[(Q/'reference/chunks/B62-scene.wav').as_posix()]
    for name, signature in pinned.items():
        if sha(Path(name))!=signature:
            raise ValueError('Changed study input '+name)
    env = inventory()
    demos = check(112,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    assert len(demos)==12 and all(d['inputsFound'] and d['engine']=='Unity' for d in demos)
    assert {r['id']:int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')}==score.VIEWS
    names = spec['assetSelection']['inputs']
    assets = {name:pinned[(R/name).as_posix()] for name in names}
    props = [Path(p).relative_to(unity) for p in names if not p.endswith('.meta')]
    assert len(names)==6 and [p.name for p in props]==['Pickaxe.fbx','Metal_1 M.mat','Wood_3 M.mat']
    assert all(p.parts[:3]==('Assets','ThirdParty','YamyamAssetLibrary') for p in props)
    assert sha(editor/'DevSpatial.shader')==SHADER
    settings = ''.join(p.as_posix()+'\n' for p in props).encode()
    rows = list(score.pilot())
    assert set(guide.KEYS)<={(s['id'],s['tick']) for s in rows}
    for row in rows:
        score.expected(row)
        for language in ('ko','en'):
            assert all(guide.font(36).getlength(t)<=860 for t in guide.captions(row,language))
    data = ''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg = dict(plan=PLAN,study=sha(lead),listening=LISTENING,model=MODEL,shader=SHADER,
               assets=assets,driver=sha(Path(__file__)),font=sha(guide.FONT),
               support={k:sha(P/k) for k in ('score112.py','checks112.py','guide112.py')},
               engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},
               seeds={k:digest(v) for k,v in seeds().items()},settings=digest(settings),score=digest(data),
               count=len(rows),source='B62',gameplayIncluded=False)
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
    folder = W/('mine112-'+key)
    attempt = root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        return
    g = guard()
    ticket = g.SingleWorker(W/'mine112-worker.json')
    ticket.acquire()
    try:
        with reserve('mine112-pilot'):
            assert not (R/unity/'Temp/UnityLockfile').exists() and not (W/'observe100-session.json').exists()
            if list(W.glob(folder.name+'*')) or attempt.exists():
                raise FileExistsError('Inspect prior mine capture '+folder.name)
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
            bank = folder.with_suffix('.inputs')
            bank.mkdir()
            for name,raw in seeds().items():
                assert digest(raw)==cfg['seeds'][name]
                write_once(bank/name,raw)
            record(attempt,cfg)
            log = folder.with_suffix('.log')
            cmd = [cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),
                   '-executeMethod','Yamyam112.MineLab112.Run','-giCustomCacheLocation',cache,
                   '-logFile',str(log)]
            print('Mine pilot',cfg['count'],folder,flush=True)
            proc = subprocess.Popen(cmd,env=dict(os.environ,MINE112_KEY=key),cwd=R,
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


def verify():
    key,cfg,_,_ = prepare()
    folder = W/('mine112-'+key)
    assert read(root/(folder.name+'-attempt.json'))==cfg
    assert all(sha(editor/name)==value for name,value in cfg['unity'].items())
    assert sha(folder.with_suffix('.jsonl'))==cfg['score'] and sha(folder.with_suffix('.txt'))==cfg['settings']
    assert all(sha(folder.with_suffix('.inputs')/k)==v for k,v in cfg['seeds'].items())
    assert (folder/'done.txt').read_text('utf8').strip()==f"{cfg['engine']['version']} {cfg['count']}"
    edits = list(struct.iter_unpack('<HB',(folder/'B.edits.bin').read_bytes()))
    assert edits==score.reference()[2]
    prop = read(folder/'prop.json')
    assert (prop['head'],prop['shaft'])==('Metal_1 M','Wood_3 M') and prop['vertices']>0
    assert all(prop[k]>0 and prop[k]%3==0 for k in ('metalIndices','woodIndices'))
    trace = [json.loads(t) for t in (folder/'trace.jsonl').read_text('utf-8-sig').splitlines()]
    assert len(trace)==2*cfg['count'] and len(list(folder.glob('*.png')))==cfg['count']
    checks,hashes,flags,sheets,titles = [],{},[],{},{}
    prev = None
    same = {}
    rows = list(score.pilot())
    ids = {(row['id'],row['tick']):i for i,row in enumerate(rows)}
    for i,row in enumerate(rows):
        path = folder/f'{i:05}.png'
        hashes[path.name] = sha(path)
        pair = trace[i*2:i*2+2]
        probe = checks112.match(row,i,pair,prev)
        prev = row
        with Image.open(path) as image:
            assert image.size==(1080,1080) and image.format=='PNG'
            rgb = image.convert('RGB')
        contrast = []
        for j in (0,1):
            view = rgb.crop((0,j*540,1080,j*540+540))
            contrast.append(round(ImageStat.Stat(view.convert('L')).stddev[0],3))
            if contrast[-1]<5:
                flags.append([i,j,'Low contrast',contrast[-1]])
            if row['id'] in (4,7):
                same[row['id'],j] = digest(view.tobytes())
        probe.update(contrast=contrast,captions={lang:guide.captions(row,lang) for lang in ('ko','en')})
        checks.append(probe)
        preview = guide.panel(rgb,row,pair)
        if i%12==0:
            thumbnails = []
        thumbnails.append(preview)
        if i%12==11 or i+1==len(rows):
            titles[f'sheet-{i//12:02}'] = guide.contact_sheet(thumbnails)
    if same[4,0]!=same[7,0] or same[4,1]==same[7,1]:
        flags.append(['B comparison','Expected the same work view and two different maps'])
    for lang in ('ko','en'):
        thumbs = []
        for pose in guide.KEYS:
            i = ids[pose]
            with Image.open(folder/f'{i:05}.png') as image:
                thumbs.append(guide.panel(image.convert('RGB'),rows[i],trace[2*i:2*i+2],lang))
        titles['guide-'+lang] = guide.contact_sheet(thumbs)
    for name,sheet in titles.items():
        dest = root/(folder.name+'-'+name+'.png')
        buf = BytesIO()
        sheet.save(buf,format='PNG')
        write_once(dest,buf.getvalue())
        sheets[dest.name] = sha(dest)
    report = dict(inputs=cfg,capture=folder.as_posix(),frames=hashes,trace=sha(folder/'trace.jsonl'),
                  prop=sha(folder/'prop.json'),edits=sha(folder/'B.edits.bin'),checks=checks,flags=flags,
                  sheets=sheets,phoneWidth=375,guideFrames=[ids[k] for k in guide.KEYS],
                  visualReview=False,humanApproved=False,finalCapture=False,gameplayReviewed=False)
    dest = root/(folder.name+'-check.json')
    record(dest,report)
    print(dest,sha(dest),'flags',len(flags),flags[:3])
    if flags:
        raise ValueError('Inspect the trace and phone sheets')
    return dest,report


if __name__=='__main__':
    if sys.argv[1:]==['check']:
        key,cfg,_,_ = prepare()
        print('CPU only',key,cfg['count'],cfg['engine']['version'])
    elif sys.argv[1:] in (['pilot'],['verify']):
        if sys.argv[1:]==['pilot']:
            capture()
        with reserve('mine112-verify'):
            verify()
    else:
        raise SystemExit('Choose check, pilot or verify')
