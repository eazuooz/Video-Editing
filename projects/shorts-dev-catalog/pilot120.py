"""Local numbered-token experiment. 'check' reads the inputs without staging or running Unity."""
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image

from decisions import check, inventory, unity
from production_scope import excluded
from series import D, O, P, Q, R, W, guard, read, reserve, sha, refs, source
import checks120
import guide120 as guide
import tokens120
import score120 as score

root = Q/'120'
editor = R/unity/'Assets/Editor'
plan = P/'drafts/120-pilot.json'
staged = ('TokenRack120.cs','TokenLab120.cs')
PLAN = 'a1ccdf06ba9d9c14afa2bd529b994f09905561f65b2d89d67c95da6f6476a72b'
LEAD = '901f163406ef01cc13587c79edf2872694695854a45d456ec1096071970a7dc2'
SHADER = '91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def prepare():
    if not __debug__:
        raise RuntimeError('Use the production wrapper without -O')
    assert sha(plan)==PLAN
    spec = read(plan)
    lead = P/spec['candidateFile']
    study = read(lead)
    assert spec['n']==study['n']==120 and spec['status']=='draft'
    assert study['code']=='B74' and sha(lead)==spec['study']==LEAD and study['localReviewOnly']
    assert spec['clip']==study['preferred']=='Qhiagc1pmUg'
    assert study['testDesign']==json.loads(json.dumps(tokens120.report(),allow_nan=False))
    assert 120 in read(O/'status.json')['remaining'] and 120 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/120.json',O/'120/captioned.mp4',P.parent/'shorts-dev-claude/records/120.json',
        D.parents[1]/'shorts-dev-claude/v1/output/120/captioned.mp4'))
    pinned = study['hashes']
    assert sha(P/'tokens120.py')==pinned['model'] and sha(P/'test_tokens120.py')==pinned['tests']
    reference = study['referenceStudy']
    survey = root/'reference-survey.json'
    assert sha(survey)==reference['survey'] and read(survey)['B74']==reference['sources']
    for key,file in [('source',refs/source('B74')['local']),('sheet',root/'ref-B74-64.jpg'),
                     ('audio',Q/'reference/chunks/B74-scene.wav'),('transcript',Q/'reference/asr/B74.json')]:
        assert sha(file)==reference['sources'][key], file
    env = inventory()
    demos = check(120,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    assert len(demos)==17 and all(d['inputsFound'] and d['engine']=='Unity' for d in demos)
    assert {r['id']:int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')}==score.VIEWS
    active = spec['assetSelection']['active']
    assert spec['assetSelection']['inputs']==[p for f in active for p in (f,f+'.meta')]
    assert all(any(f in d['assets'] for f in active) for d in demos)
    assets = {name:sha(R/name) for name in spec['assetSelection']['inputs']}
    assert assets==pinned['assets']
    paths = [Path(name).relative_to(unity) for name in active]
    assert all(f.parts[:3]==('Assets','ThirdParty','YamyamAssetLibrary') for f in paths)
    assert sha(P/'queue.json')==study['queue']
    assert [f.name for f in paths]==['EA03_Prop_Container_Bag_01a.fbx']
    assert sha(editor/'DevSpatial.shader')==SHADER
    settings = (paths[0].as_posix()+'\n').encode()
    rows = list(score.pilot())
    assert set(guide.KEYS)<=set(rows)
    output = BytesIO()
    for i,t in rows:
        for j in (0,1):
            s = score.scene(i,t,j)
            checks120.describe(s)
            if j==0:
                for label in guide.labels(s):
                    if guide.font(43).getlength(label)>1038:
                        raise ValueError(('Long title',label))
            output.write((json.dumps(s,separators=(',',':'),allow_nan=False)+'\n').encode())
    data = output.getvalue()
    cfg = dict(plan=PLAN,study=LEAD,model=pinned['model'],shader=SHADER,assets=assets,
               driver=sha(Path(__file__)),font=sha(guide.FONT),timeline=sha(P/'score120.py'),
               support={k:sha(P/k) for k in ('checks120.py','guide120.py')},
               engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},
               settings=digest(settings),score=digest(data),count=len(rows),source='B74',
               example=digest(bytes(score.example())),gameplayIncluded=False)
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
    folder = W/('token120-'+key)
    attempt = root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        return
    g = guard()
    ticket = g.SingleWorker(W/'token120-worker.json')
    ticket.acquire()
    try:
        with reserve('token120-pilot'):
            assert not (R/unity/'Temp/UnityLockfile').exists() and not (W/'observe100-session.json').exists()
            if list(W.glob(folder.name+'*')) or attempt.exists():
                raise FileExistsError('Inspect prior token capture '+folder.name)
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
                   '-executeMethod','Yamyam120.TokenLab120.Run','-giCustomCacheLocation',cache,
                   '-logFile',str(log)]
            print('Token pilot',cfg['count'],folder,flush=True)
            proc = subprocess.Popen(cmd,env=dict(os.environ,TOKEN120_KEY=key),cwd=R,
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
    folder = W/('token120-'+key)
    assert read(root/(folder.name+'-attempt.json'))==cfg
    assert all(sha(editor/name)==value for name,value in cfg['unity'].items())
    assert sha(folder.with_suffix('.jsonl'))==cfg['score'] and sha(folder.with_suffix('.txt'))==cfg['settings']
    assert (folder/'done.txt').read_text('utf8').strip()==f"{cfg['engine']['version']} {cfg['count']}"
    geometry = read(folder/'mesh.json')
    assert geometry['path']==folder.with_suffix('.txt').read_text('utf8').strip()
    assert geometry['parts']>0 and geometry['points']>10 and geometry['triangles']>5
    assert abs(max(geometry['normalised'].values())-1)<.0001 and min(geometry['normalised'].values())>0
    rows = list(score.pilot())
    assert len(list(folder.glob('*.png')))==cfg['count']==len(rows)
    trace = folder/'trace.jsonl'
    signature = sha(trace)
    checks,hashes,flags,sheets = [],{},[],{}
    samples,items = {},[]
    keys = [rows.index(pair) for pair in guide.KEYS]

    def save(name,batch):
        target = root/(folder.name+'-'+name+'.png')
        buf = BytesIO()
        guide.sheet(batch).save(buf,format='PNG')
        write_once(target,buf.getvalue())
        sheets[target.name] = sha(target)

    with trace.open(encoding='utf-8-sig') as stream:
        for f,(i,t) in enumerate(rows):
            path = folder/f'{f:05}.png'
            hashes[path.name] = sha(path)
            with Image.open(path) as im:
                assert im.format=='PNG' and im.size==(1080,1080)
                rgb = im.convert('RGB')
            scenes = [score.scene(i,t,j) for j in (0,1)]
            words = guide.labels(scenes[0])
            phone = guide.panel(rgb,words)
            panels = []
            for s in scenes:
                lens = json.loads(next(stream))
                panel = checks120.measure(f,s,lens)
                try:
                    panel['pixels'] = checks120.pixels(np.asarray(phone),lens)
                    if panel['pixels']['inspect']:
                        flags.append([f,s['panel'],panel['pixels']['inspect']])
                except ValueError as e:
                    flags.append([f,s['panel'],str(e)])
                panels.append(panel)
            checks.append(dict(frame=f,id=i,tick=t,view=scenes[0]['view'],labels=words,panels=panels))
            sample = (f,scenes[0],phone)
            if f in keys:
                samples[f] = sample
            items.append(sample)
            if len(items)==12 or f+1==len(rows):
                save(f'sheet-{f//12:02}',items)
                items = []
        assert not stream.read(1) and sha(trace)==signature
    for j in range(0,len(keys),12):
        save(f'guide-{j//12:02}',[samples[k] for k in keys[j:j+12]])
    assert prepare()[1]==cfg
    report = dict(inputs=cfg,capture=folder.as_posix(),frames=hashes,trace=signature,
                  sourceGeometry=geometry,mesh=sha(folder/'mesh.json'),checks=checks,
                  illustrativeDraws=score.example(),calculation=tokens120.report(),
                  flags=flags,sheets=sheets,phoneWidth=375,guideFrames=keys,sampledOnly=True,
                  humanApproved=False,finalCapture=False,visualReview=False,gameplayReviewed=False)
    dest = root/(folder.name+'-check.json')
    record(dest,report)
    print(dest,sha(dest),'flags',len(flags),flags[:5])
    if flags:
        raise ValueError('Check the token projections and the two 375 px views')
    return dest,report


if __name__=='__main__':
    if sys.argv[1:]==['check']:
        key,cfg,_,_ = prepare()
        print('CPU only',key,cfg['count'],cfg['engine']['version'],W/('token120-'+key))
    elif sys.argv[1:] in (['pilot'],['verify']):
        if sys.argv[1:]==['pilot']:
            capture()
        with reserve('token120-verify'):
            verify()
    else:
        raise SystemExit('Choose check, pilot or verify')
