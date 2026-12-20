"""Prepare and verify the two views of the fictional planet in the existing Unity project."""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from PIL import Image
from series import D, P, Q, R, W, guard, read, reserve, sha, store
from decisions import inventory, check, unity
from score103 import pilot, scene
from ascent103 import check_source, destination
from scatter103 import pixel, rgb8

root = Q/'103'
editor = R/unity/'Assets/Editor'
staged = ('CatalogSky103.shader','SkyLabLayers103.shader','SkyLab103.cs','SectionLab103.cs')
plan = P/'drafts/103-pilot.json'
survey = root/'ascent-0965ffab0d7d16b4/contacts.json'


def write_once(path, data):
    if not path.exists():
        with path.open('xb') as f:
            f.write(data)
    if path.read_bytes()!=data:
        raise ValueError('Preserve the existing file at '+str(path))


def prepare():
    proof=check_source()
    assert sha(destination/'game.mp4')==proof['sha256']
    assert sha(plan)=='aba0ddee5ad9d116574f74c911f0898e5a8dc64e293d801ef9fef0a8ce0253fa'
    spec=read(plan)
    assert spec['study']==sha(P/spec['candidateFile'])
    assert all(sha(P/name)==h for name,h in read(P/spec['candidateFile'])['sha256'].items())
    env=inventory()
    checks=check(103,spec,env)
    assert len(checks)==8 and all(c['inputsFound'] for c in checks)
    assert env['Unity']['version']=='6000.6.0f1'
    file=P/spec['assetSelection']['choiceEvidence']
    assert sha(file)=='2b35fc48155d6bfa4d1036d6b5198065626727788506dd80b9abd8b76def5ac0'
    camera=read(file)
    assets={}
    for item in (camera,camera['texture']):
        assets[item['path']]=item['sha256']
        assets[item['path']+'.meta']=item['meta']
    assert all(sha(R/path)==h for path,h in assets.items())
    rows=list(pilot())
    assert len(rows)==193 and {r['id']for r in rows}=={r['id'] for r in spec['lines'] if r['shot'].startswith('D')}
    lines=''.join(json.dumps(scene(r),allow_nan=False,separators=(',',':'))+'\n' for r in rows).encode()
    paths=''.join(Path(f['path']).relative_to(unity).as_posix()+'\n' for f in (camera,camera['texture'])).encode()
    scripts=['pilot103.py','score103.py','horizon103.py','scatter103.py','section103.py','ascent103.py','survey103.py']
    cfg=dict(plan=sha(plan),assets=assets,source=proof['sha256'],count=len(rows),camera=sha(file),
             scripts={k:sha(P/k) for k in scripts},unity={k:sha(P/(k+'.txt')) for k in staged},
             engine=env['Unity'],score=hashlib.sha256(lines).hexdigest(),settings=hashlib.sha256(paths).hexdigest())
    key=hashlib.sha256(json.dumps(cfg,sort_keys=True).encode()).hexdigest()[:16]
    return key,cfg,paths,lines


def capture():
    key,cfg,paths,lines=prepare()
    stem='sky103-'+key
    folder=W/stem
    attempt=root/(stem+'-attempt.json')
    log=folder.with_suffix('.log')
    ticket=guard().SingleWorker(path=W/'sky103-worker.json')
    ticket.acquire()
    try:
        assert not (W/'observe100-session.json').exists()
        candidate=read(survey)
        assert candidate['source']==cfg['source'] and candidate['method']==cfg['scripts']['survey103.py']
        assert candidate['indexSha']=='d9b0f9c11e3c453ab34c43b873ece571b2ad6f5316bc1f4089120c096ebdfc8f'
        assert all(len(p['decodedPts'])==360 and [t for t,_ in p['ptsRgb']]==p['decodedPts'][::15] for p in candidate['pages'])
        assert len(candidate['pages'])==6 and all(sha(survey.parent/q['path'])==q['sha256'] for q in candidate['pages'])
        with reserve('sky103-pilot'):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert not list(W.glob(stem+'*')) and not attempt.exists()
            assert prepare()[1]==cfg
            for name,h in cfg['unity'].items():
                data=(P/(name+'.txt')).read_bytes()
                assert hashlib.sha256(data).hexdigest()==h
                target=editor/name
                if name=='CatalogSky103.shader' and target.exists() and sha(target)!=h:
                    previous=root/'sky103-0d689ef94aba4caf-check.json'
                    assert sha(previous)=='7b29e780c453c64b27cea2733c73758d358e8e14315145673f01d7b98e512d7e'
                    old=read(previous)['config']['unity'][name]
                    assert sha(root/'prior-0d689ef94aba4caf-CatalogSky103.shader.txt')==old==sha(target)
                    target.write_bytes(data)
                write_once(target,data)
            write_once(folder.with_suffix('.txt'),paths)
            write_once(folder.with_suffix('.jsonl'),lines)
            store(attempt,dict(config=cfg,survey=sha(survey)))
            cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod',
                 'Yamyam103.SkyLab103.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,SKY103_KEY=key),creationflags=subprocess.CREATE_NO_WINDOW,
                                  stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            try:ticket.update(child=guard().identity(proc.pid))
            finally:rc=proc.wait()
            if rc:raise RuntimeError(('Review the editor log',rc,log))
    finally:
        ticket.close()


def verify():
    key,cfg,_,_=prepare()
    stem='sky103-'+key
    folder=W/stem
    assert read(root/(stem+'-attempt.json'))==dict(config=cfg,survey=sha(survey))
    assert sha(folder.with_suffix('.jsonl'))==cfg['score'] and sha(folder.with_suffix('.txt'))==cfg['settings']
    assert all(sha(editor/name)==h for name,h in cfg['unity'].items())
    assert (folder/'done.txt').read_text('utf8').strip()==cfg['engine']['version']+' 193'
    assert len(list(folder.glob('*.png')))==193
    baseline=rgb8(pixel(2,540,164).linear())
    samples=[]
    flags=[]
    for i,r in enumerate(pilot()):
        d=scene(r)['sky']
        path=folder/f'{i:05}.png'
        item=dict(frame=i,pose=r,sha256=sha(path),checks=[])
        with Image.open(path) as im:
            assert im.size==(1080,1080) and im.mode in ('RGB','RGBA')
            def match(x,y,expected):
                measured=im.getpixel((x,y))[:3]
                error=max(abs(a-b)for a,b in zip(measured,expected,strict=True))
                item['checks'].append([x,y,list(measured),list(expected),error])
                if error>2:flags.append([i,x,y,error])
            match(540,164,d['rgbA'])
            if not d['hitB']:match(540,444,d['rgbB'])
            if r['view']==6:match(540,704,baseline)
            if r['view']==4:match(909,644,d['rgb'])
        samples.append(item)
    review=dict(config=cfg,checks=samples,flags=flags,lens=sha(folder/'lens.txt'),sampledOnly=True,
                humanApproved=False,finalCapture=False)
    report=root/(stem+'-check.json')
    if not report.exists():store(report,review)
    assert read(report)==review
    print(report,sha(report),len(flags))
    if flags:raise ValueError('Check projection, color and orientation before editing')


if __name__=='__main__':
    if sys.argv[1:]==['pilot']:
        capture()
        verify()
    elif sys.argv[1:]==['check']:
        print(prepare()[0],survey.exists())
    else:raise SystemExit('Choose check or pilot')
