"""Local ragdoll experiment. 'check' reads the inputs without staging or running Unity."""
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
import checks119
import guide119 as guide
import impact119
import score119 as score

root = Q/'119'
editor = R/unity/'Assets/Editor'
plan = P/'drafts/119-pilot.json'
staged = ('Runner119.cs','Bench119.cs','Outfit119.cs','ImpactLab119.cs')
PLAN = '6f76a1c180a04fc2358fb95187f263907a1ee148dc2143c73ae8b8d29bd724e3'
LEAD = 'e7fd6e784c76cbb4e9ed3b64e8f10b22d8d8aa55a65f1da62c61d8ab24603173'
SHADER = '91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def script(name):
    if name=='ImpactLab119.cs':
        previous=P/'ImpactLab119.cs.txt'
        assert sha(previous)=='01fd1a245d28c1ef4383c5b93d213727d0a9b9651e6946fef39229e9c243c43e'
        path=P/'revision119/ImpactLab119.cs.txt'
        original=b'Capsule(Runner119.Pivot(j,f.pieces),Q.identity,.030f,0xffc86b);'
        assert previous.read_bytes().count(original)==1
        assert path.read_bytes()==previous.read_bytes().replace(original,original.replace(b'.030f,',b'.030f,0f,'))
        return path
    return P/(name+'.txt')


def runs():
    return json.dumps(dict(names=list(score.TRIALS),last=list(score.TRIALS.values())),separators=(',',':')).encode()


def prepare():
    if not __debug__:
        raise RuntimeError('Use the production wrapper without -O')
    assert sha(plan)==PLAN
    spec = read(plan)
    lead = P/spec['candidateFile']
    study = read(lead)
    assert spec['n']==study['n']==119 and spec['status']=='draft'
    assert study['code']=='B73' and sha(lead)==spec['study']==LEAD and study['localReviewOnly']
    assert spec['clip']==study['id']=='OMgQXnziN-U'
    assert study['testDesign']==json.loads(json.dumps(impact119.report(),allow_nan=False))
    assert 119 in read(O/'status.json')['remaining'] and 119 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/119.json',O/'119/captioned.mp4',P.parent/'shorts-dev-claude/records/119.json',
        D.parents[1]/'shorts-dev-claude/v1/output/119/captioned.mp4'))
    pinned = study['hashes']
    assert sha(P/'impact119.py')==pinned['model'] and sha(P/'test_impact119.py')==pinned['tests']
    reference = study['referenceStudy']
    survey = root/'reference-survey.json'
    assert sha(survey)==reference['survey'] and read(survey)['B73']==reference['sources']
    for key,file in [('source',refs/source('B73')['local']),('sheet',root/'ref-B73-64.jpg'),
                     ('audio',Q/'reference/chunks/B73-scene.wav'),('transcript',Q/'reference/asr/B73.json')]:
        assert sha(file)==reference['sources'][key], file
    env = inventory()
    demos = check(119,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    assert len(demos)==15 and all(d['inputsFound'] and d['engine']=='Unity' for d in demos)
    assert {r['id']:int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')}==score.VIEWS
    active = spec['assetSelection']['active']
    assert spec['assetSelection']['inputs']==[p for f in active for p in (f,f+'.meta')]
    assert all(any(f in d['assets'] for f in active) for d in demos)
    assets = {name:sha(R/name) for name in spec['assetSelection']['inputs']}
    assert assets==pinned['assets']
    paths = [Path(name).relative_to(unity) for name in active]
    assert all(f.parts[:3]==('Assets','ThirdParty','YamyamAssetLibrary') for f in paths)
    assert [f.name for f in paths]==['CH_1_1_A_MC.fbx','Stairs_1_A.fbx']
    assert sha(editor/'DevSpatial.shader')==SHADER
    settings = ''.join(f.as_posix()+'\n' for f in paths).encode()
    rows = list(score.pilot())
    assert set(guide.KEYS)<={(s['id'],s['tick']) for s in rows}
    data = ''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg = dict(plan=PLAN,study=LEAD,model=pinned['model'],shader=SHADER,assets=assets,
               driver=sha(Path(__file__)),font=sha(guide.FONT),timeline=sha(P/'score119.py'),
               support={k:sha(P/k) for k in ('checks119.py','guide119.py')},
               engine=env['Unity'],unity={k:sha(script(k)) for k in staged},
               settings=digest(settings),score=digest(data),count=len(rows),source='B73',
               runs=digest(runs()),hz=score.HZ,gameplayIncluded=False)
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
    folder = W/('impact119-'+key)
    attempt = root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        return
    g = guard()
    ticket = g.SingleWorker(W/'impact119-worker.json')
    ticket.acquire()
    try:
        with reserve('impact119-pilot'):
            assert not (R/unity/'Temp/UnityLockfile').exists() and not (W/'observe100-session.json').exists()
            if list(W.glob(folder.name+'*')) or attempt.exists():
                raise FileExistsError('Inspect prior impact capture '+folder.name)
            assert prepare()[1]==cfg
            cache = json.loads(subprocess.check_output(
                ['node','scripts/production-storage.cjs','--job',P.name,'v1'],cwd=R))['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            for name in staged:
                path = editor/name
                if path.exists() and sha(path)!=cfg['unity'][name]:
                    raise FileExistsError('Different staged script '+str(path))
            for name in staged:
                source = script(name).read_bytes()
                assert digest(source)==cfg['unity'][name]
                write_once(editor/name,source)
            write_once(folder.with_suffix('.txt'),settings)
            write_once(folder.with_suffix('.jsonl'),data)
            write_once(folder.with_suffix('.runs'),runs())
            record(attempt,cfg)
            log = folder.with_suffix('.log')
            cmd = [cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),
                   '-executeMethod','Yamyam119.ImpactLab119.Run','-giCustomCacheLocation',cache,
                   '-logFile',str(log)]
            print('Impact pilot',cfg['count'],folder,flush=True)
            proc = subprocess.Popen(cmd,env=dict(os.environ,IMPACT119_KEY=key),cwd=R,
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
    folder = W/('impact119-'+key)
    assert read(root/(folder.name+'-attempt.json'))==cfg
    assert all(sha(editor/name)==value for name,value in cfg['unity'].items())
    assert sha(folder.with_suffix('.jsonl'))==cfg['score'] and sha(folder.with_suffix('.txt'))==cfg['settings']
    assert (folder/'done.txt').read_text('utf8').strip()==f"{cfg['engine']['version']} {cfg['count']}"
    assert sha(folder.with_suffix('.runs'))==cfg['runs']
    prop = read(folder/'assets.json')
    assert prop['points']==prop['weights']==sum(prop['counts']) and len(prop['counts'])==13
    assert prop['points']>100 and prop['triangles']>0 and prop['stairVertices']>0 and prop['stairFaces']>0
    assert [prop['skin'],prop['stairs']]==folder.with_suffix('.txt').read_text('utf8').splitlines()
    assert 0<prop['factor']<10000
    paths = [folder/(k+'.jsonl') for k in score.TRIALS]+[folder/'trace.jsonl',folder/'assets.json']
    signatures = {f.name:sha(f) for f in paths}
    meta,archive = checks119.read_trials(folder)
    firsts = {k:r['first'] for k,r in meta.items()}
    results = checks119.summary(meta,archive)
    trace = [json.loads(t) for t in (folder/'trace.jsonl').read_text('utf-8-sig').splitlines()]
    rows = list(score.pilot())
    assert len(trace)==4*cfg['count'] and len(list(folder.glob('*.png')))==cfg['count']
    checks,hashes,flags,sheets = [],{},[],{}
    if not all(prop['counts']):
        flags.append(['Inspect unweighted skin regions',prop['counts']])
    ids = {(row['id'],row['tick']):i for i,row in enumerate(rows)}
    keyframes = [ids[k] for k in guide.KEYS]
    samples = {}

    def save(name,items):
        target = root/(folder.name+'-'+name+'.png')
        buf = BytesIO()
        guide.sheet(items).save(buf,format='PNG')
        write_once(target,buf.getvalue())
        sheets[target.name] = sha(target)

    items = []
    for i,row in enumerate(rows):
        path = folder/f'{i:05}.png'
        hashes[path.name] = sha(path)
        cameras = trace[4*i:4*i+4]
        t = checks119.check_views(i,row,cameras,firsts,archive)
        with Image.open(path) as im:
            assert im.size==(1080,1080) and im.format=='PNG'
            rgb = im.convert('RGB')
        pixels = checks119.coverage(np.asarray(rgb))
        if min(pixels)<450:
            flags.append([i,'Inspect content in each quadrant',pixels])
        checks.append(dict(frame=i,id=row['id'],view=row['view'],tick=row['tick'],time=t,
                           exposures=[r['time'] for r in cameras],pixels=pixels,
                           labels=guide.labels(row,cameras,archive)))
        sample = (i,row,guide.panel(rgb,row,cameras,archive,meta))
        if i in keyframes:
            samples[i] = sample
        items.append(sample)
        if len(items)==12 or i+1==len(rows):
            save(f'sheet-{i//12:02}',items)
            items = []
    for j in range(0,len(keyframes),12):
        save(f'guide-{j//12:02}',[samples[i] for i in keyframes[j:j+12]])
    assert prepare()[1]==cfg and signatures=={f.name:sha(f) for f in paths}
    report = dict(inputs=cfg,capture=folder.as_posix(),frames=hashes,native=signatures,
                  sourceGeometry=prop,observed=results,checks=checks,flags=flags,sheets=sheets,
                  phoneWidth=375,guideFrames=keyframes,sampledOnly=True,visualReview=False,
                  humanApproved=False,finalCapture=False,gameplayReviewed=False,
                  contactSources='solver events or marked collider tests. Offset and overlap give no impulse.')
    dest = root/(folder.name+'-check.json')
    record(dest,report)
    print(dest,sha(dest),'trials',len(meta),'visual flags',flags[:3],'physical flags',results['flags'])
    if flags or results['flags']:
        raise ValueError('Inspect contact sheets and measured outcomes before accepting the narration')
    return dest,report


if __name__=='__main__':
    if sys.argv[1:]==['check']:
        key,cfg,_,_ = prepare()
        print('CPU only',key,cfg['count'],cfg['engine']['version'],W/('impact119-'+key))
    elif sys.argv[1:] in (['pilot'],['verify']):
        if sys.argv[1:]==['pilot']:
            capture()
        with reserve('impact119-verify'):
            verify()
    else:
        raise SystemExit('Choose check, pilot or verify')
