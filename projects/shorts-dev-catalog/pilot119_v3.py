"""Retarget the 119 outfit over the exact archived V2 trajectories. No solver rerun."""
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image

import checks119
import checks119_v3 as audit
import guide119 as guide
import pilot119_v2 as old
import score119 as score
from pilot119_v2 import digest,editor,record,root,runs,unity,write_once
from series import D,P,R,W,guard,read,reserve,sha


PREFIX='impact119v3-'
BASE=W/'impact119-df76aad4a9adc55d'
RECEIPT=root/(BASE.name+'-check.json')
PIN='053dff200487e0e2317104c87d9d9f05448d098ecb5f10f3f613d26bca26cbb7'
staged=('ImpactLab119V3.cs','Outfit119V3.cs')


def script(name):
    if name not in staged:
        raise ValueError('Only V3 editor sources')
    return P/'revision119v3'/(name+'.txt')


def baseline():
    assert sha(RECEIPT)==PIN
    report=read(RECEIPT)
    assert Path(report['capture'])==BASE and len(report['frames'])==208
    assert len(report['observed']['flags'])==2
    assert set(report['native'])=={s+'.jsonl' for s in score.TRIALS}|{'assets.json','trace.jsonl'}
    for name,expected in report['native'].items():
        assert sha(BASE/name)==expected,('Original native evidence changed',name)
    assert read(BASE/'assets.json')==report['sourceGeometry']
    return report


def prepare():
    if not __debug__:
        raise RuntimeError('Use the production wrapper without -O')
    key,inputs,settings,data=old.prepare()
    report=baseline()
    assert key=='df76aad4a9adc55d' and inputs==report['inputs']
    assert inputs['count']==208 and inputs['gameplayIncluded'] is False
    assert digest(data)==inputs['score']==sha(BASE.with_suffix('.jsonl'))
    assert digest(settings)==inputs['settings']==sha(BASE.with_suffix('.txt'))
    assert digest(runs())==inputs['runs']==sha(BASE.with_suffix('.runs'))
    cfg=dict(inputs,driver=sha(Path(__file__)),priorDriver=inputs['driver'],replay=BASE.as_posix(),
             priorReceipt=PIN,solverRerun=False,unity={name:sha(script(name)) for name in staged},
             support={**inputs['support'],'checks119_v3.py':sha(P/'checks119_v3.py')})
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


def capture():
    key,cfg,settings,data = prepare()
    folder = W/(PREFIX+key)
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
                   '-executeMethod','Yamyam119V3.ImpactLab119V3.Run','-giCustomCacheLocation',cache,
                   '-logFile',str(log)]
            print('Impact pilot',cfg['count'],folder,flush=True)
            proc = subprocess.Popen(cmd,env=dict(os.environ,IMPACT119V3_KEY=key),cwd=R,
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
    folder = W/(PREFIX+key)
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
    prior=baseline()
    audit.asset(prop,prior['sourceGeometry'])
    paths = [BASE/(k+'.jsonl') for k in score.TRIALS]+[folder/'trace.jsonl',folder/'assets.json']
    signatures = {f.name:sha(f) for f in paths}
    meta,archive = checks119.read_trials(BASE)
    firsts = {k:r['first'] for k,r in meta.items()}
    results = json.loads(json.dumps(checks119.summary(meta,archive),allow_nan=False))
    assert results==prior['observed'],'V2 solver measurements changed'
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
        array=np.asarray(rgb)
        fit,issues=audit.assess(i,cameras,archive,array)
        flags.extend(issues)
        pixels = checks119.coverage(array)
        if min(pixels)<450:
            flags.append([i,'Inspect content in each quadrant',pixels])
        checks.append(dict(frame=i,id=row['id'],view=row['view'],tick=row['tick'],time=t,
                           exposures=[r['time'] for r in cameras],pixels=pixels,
                           labels=guide.labels(row,cameras,archive),fit=fit))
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
    assert sum(len(r['fit']) for r in checks)==235
    report = dict(replay=BASE.as_posix(),sourceReceipt=PIN,sourceTrialsReused=True,inputs=cfg,capture=folder.as_posix(),frames=hashes,native=signatures,
                  sourceGeometry=prop,observed=results,checks=checks,flags=flags,sheets=sheets,
                  phoneWidth=375,guideFrames=keyframes,sampledOnly=True,visualReview=False,
                  humanApproved=False,finalCapture=False,gameplayReviewed=False,
                  contactSources='solver events or marked collider tests. Offset and overlap give no impulse.')
    dest = root/(folder.name+'-check.json')
    record(dest,report)
    print(dest,sha(dest),'trials',len(meta),'visual flags',flags[:3],'physical flags',results['flags'])
    print('V2 physical objections retained. Narration and visual review are pending.')
    if flags:
        raise ValueError('Inspect V3 outfit, alignment and framing.')
    return dest,report


if __name__=='__main__':
    if sys.argv[1:]==['check']:
        key,cfg,_,_ = prepare()
        print('CPU only',key,cfg['count'],cfg['engine']['version'],W/(PREFIX+key))
    elif sys.argv[1:] in (['pilot'],['verify']):
        if sys.argv[1:]==['pilot']:
            capture()
        with reserve('impact119-verify'):
            verify()
    else:
        raise SystemExit('Choose check, pilot or verify')
