"""Local reed experiment. 'check' reads the inputs without staging or running Unity."""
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
import checks116
import guide116 as guide
import reeds116
import score116 as score

root = Q/'116'
editor = R/unity/'Assets/Editor'
plan = P/'drafts/116-pilot.json'
staged = ('ReedGeometry116.cs','ReedLab116.cs','ReedWind116.shader')
PLAN = '484042b5e48de6954a4ca1f0c8e8fbdaacbd8d67ecf95c3ff485c9b96e098084'
SCORE = '651716cd1079dec0fb4437c2a592fa94664e705772da6508497fd735b17acb86'
SHADER = '91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def wind():
    return np.array([[reeds116.texel(c,r) for c in range(256)] for r in range(8)],'<f4').tobytes()


def prepare():
    if not __debug__:
        raise RuntimeError('Use the production wrapper without -O')
    assert sha(plan)==PLAN and sha(P/'score116.py')==SCORE
    spec = read(plan)
    lead = P/spec['candidateFile']
    study = read(lead)
    assert spec['n']==study['n']==116 and spec['status']=='draft'
    assert study['code']=='B67' and sha(lead)==spec['study'] and study['localReviewOnly']
    assert spec['clip']==study['id']=='eisC5bdRlPs'
    assert study['testDesign']==json.loads(json.dumps(reeds116.report(),allow_nan=False))
    assert 116 in read(O/'status.json')['remaining'] and 116 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/116.json',O/'116/captioned.mp4',P.parent/'shorts-dev-claude/records/116.json',
        D.parents[1]/'shorts-dev-claude/v1/output/116/captioned.mp4'))
    pinned = study['hashes']
    assert sha(P/'reeds116.py')==pinned['model'] and sha(P/'test_reeds116.py')==pinned['tests']
    reference = study['referenceStudy']
    survey = root/'reference-survey.json'
    assert sha(survey)==reference['survey'] and read(survey)['B67']==reference['sources']
    for key,file in [('source',refs/source('B67')['local']),('sheet',root/'ref-B67-64.jpg'),
                     ('audio',Q/'reference/chunks/B67-scene.wav'),('transcript',Q/'reference/asr/B67.json')]:
        assert sha(file)==reference['sources'][key], file
    env = inventory()
    demos = check(116,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    assert len(demos)==14 and all(d['inputsFound'] and d['engine']=='Unity' for d in demos)
    assert {r['id']:int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')}==score.VIEWS
    prop,meta = spec['assetSelection']['inputs']
    assert spec['assetSelection']['active']==[prop] and meta==prop+'.meta'
    assert all(prop in d['assets'] for d in demos)
    assets = {name:sha(R/name) for name in (prop,meta)}
    assert assets==pinned['assets']
    file = Path(prop).relative_to(unity)
    assert file.parts[:3]==('Assets','ThirdParty','YamyamAssetLibrary') and file.name=='Reed_1.fbx'
    assert sha(editor/'DevSpatial.shader')==SHADER
    settings = (file.as_posix()+'\n').encode()
    rows = score.pilot_rows()
    assert set(guide.KEYS)<={(s['id'],s['tick']) for s in rows}
    for row in rows:
        for text,size,maximum in zip(score.labels(row),(35,36),(650,864),strict=True):
            if guide.font(size).getlength(text)>maximum-2:
                raise ValueError(('Long title',row['id'],text))
    data = ''.join(json.dumps(score.scene(r),separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg = dict(plan=PLAN,study=sha(lead),model=pinned['model'],shader=SHADER,assets=assets,
               driver=sha(Path(__file__)),font=sha(guide.FONT),timeline=SCORE,
               support={k:sha(P/k) for k in ('checks116.py','guide116.py')},
               engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},
               settings=digest(settings),score=digest(data),count=len(rows),source='B67',
               wind=digest(wind()),gameplayIncluded=False)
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
    folder = W/('reed116-'+key)
    attempt = root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        return
    g = guard()
    ticket = g.SingleWorker(W/'reed116-worker.json')
    ticket.acquire()
    try:
        with reserve('reed116-pilot'):
            assert not (R/unity/'Temp/UnityLockfile').exists() and not (W/'observe100-session.json').exists()
            if list(W.glob(folder.name+'*')) or attempt.exists():
                raise FileExistsError('Inspect prior reed capture '+folder.name)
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
            write_once(folder.with_suffix('.f32'),wind())
            record(attempt,cfg)
            log = folder.with_suffix('.log')
            cmd = [cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),
                   '-executeMethod','Yamyam116.ReedLab116.Run','-giCustomCacheLocation',cache,
                   '-logFile',str(log)]
            print('Reed pilot',cfg['count'],folder,flush=True)
            proc = subprocess.Popen(cmd,env=dict(os.environ,REED116_KEY=key),cwd=R,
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
    folder = W/('reed116-'+key)
    assert read(root/(folder.name+'-attempt.json'))==cfg
    assert all(sha(editor/name)==value for name,value in cfg['unity'].items())
    assert sha(folder.with_suffix('.jsonl'))==cfg['score'] and sha(folder.with_suffix('.txt'))==cfg['settings']
    assert (folder/'done.txt').read_text('utf8').strip()==f"{cfg['engine']['version']} {cfg['count']}"
    prop = read(folder/'prop.json')
    assert sha(folder.with_suffix('.f32'))==cfg['wind']
    assert prop['meshes']>0 and prop['vertices']>0 and prop['triangles']>0
    assert prop['file']==folder.with_suffix('.txt').read_text('utf8').strip()
    assert .04<prop['width']<=.581 and .08<prop['height']<=1.031
    trace = [json.loads(t) for t in (folder/'trace.jsonl').read_text('utf-8-sig').splitlines()]
    rows = score.pilot_rows()
    assert len(trace)==2*cfg['count'] and len(list(folder.glob('*.png')))==cfg['count']
    checks,hashes,flags,sheets = [],{},[],{}
    ids = {(row['id'],row['tick']):i for i,row in enumerate(rows)}
    keyframes = [ids[k] for k in guide.KEYS]
    samples = {}
    corners = folder/'corners.f32'
    signature = sha(corners)
    vertex_count = 0

    def save(name,items):
        target = root/(folder.name+'-'+name+'.png')
        buf = BytesIO()
        guide.sheet(items).save(buf,format='PNG')
        write_once(target,buf.getvalue())
        sheets[target.name] = sha(target)

    items = []
    with corners.open('rb') as stream:
        for i,row in enumerate(rows):
            path = folder/f'{i:05}.png'
            hashes[path.name] = sha(path)
            info = checks116.measure(i,row,trace[2*i:2*i+2],stream)
            vertex_count += sum(d['vertices'] for d in info)
            with Image.open(path) as im:
                assert im.size==(1080,1080) and im.format=='PNG'
                rgb = im.convert('RGB')
            try:
                pixels = checks116.inspect_pixels(np.asarray(rgb),row,info)
            except ValueError as err:
                flags.append([i,str(err)])
                pixels = None
            checks.append(dict(frame=i,id=row['id'],view=row['view'],tick=row['tick'],
                               panels=info,pixels=pixels,labels=score.labels(row)))
            sample = (i,row,guide.panel(rgb,row,info))
            if i in keyframes:
                samples[i] = sample
            items.append(sample)
            if len(items)==12 or i+1==len(rows):
                save(f'sheet-{i//12:02}',items)
                items = []
        assert not stream.read(1) and sha(corners)==signature and vertex_count*16==corners.stat().st_size
    for j in range(0,len(keyframes),12):
        save(f'guide-{j//12:02}',[samples[i] for i in keyframes[j:j+12]])
    assert prepare()[1]==cfg
    report = dict(inputs=cfg,capture=folder.as_posix(),frames=hashes,trace=sha(folder/'trace.jsonl'),
                  prop=sha(folder/'prop.json'),vertices=vertex_count,readback=signature,
                  checks=checks,flags=flags,sheets=sheets,phoneWidth=375,guideFrames=keyframes,
                  sampledOnly=True,visualReview=False,humanApproved=False,finalCapture=False,
                  gameplayReviewed=False,drawCallsMeasured=False)
    dest = root/(folder.name+'-check.json')
    record(dest,report)
    print(dest,sha(dest),'shader corners',vertex_count,'flags',len(flags),flags[:3])
    if flags:
        raise ValueError('Inspect the two reed views and phone sheets')
    return dest,report


if __name__=='__main__':
    if sys.argv[1:]==['check']:
        key,cfg,_,_ = prepare()
        print('CPU only',key,cfg['count'],cfg['engine']['version'],W/('reed116-'+key))
    elif sys.argv[1:] in (['pilot'],['verify']):
        if sys.argv[1:]==['pilot']:
            capture()
        with reserve('reed116-verify'):
            verify()
    else:
        raise SystemExit('Choose check, pilot or verify')
