"""Read-only check, guarded Unity pilot and separate review for episode 115."""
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
from series import D, O, P, Q, R, W, guard, read, reserve, sha
import checks115
import guide115 as guide
import hourglass115
import score115 as score

root = Q/'115'
editor = R/unity/'Assets/Editor'
plan = P/'drafts/115-pilot.json'
staged = ('Hourglass115.cs','SandLab115.cs')
PLAN = 'fb63f6dadb7da220c82b3bdf912fb10263a1b9dc10f58b27db27ae17d68d426d'
MODEL = '82d7fcfbf7cdf641a46cfa006c005948b474a4ddd19764a80cf3e02ccdb7b4f5'
SHADER = '91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def prepare():
    """Only hashes, pose arithmetic, font metrics and static project checks."""
    if not __debug__:
        raise RuntimeError('Use the production wrapper without -O')
    assert sha(plan)==PLAN and sha(P/'hourglass115.py')==MODEL
    spec = read(plan)
    lead = P/spec['candidateFile']
    study = read(lead)
    assert spec['n']==study['n']==115 and spec['status']=='draft'
    assert study['code']=='B66' and sha(lead)==spec['study'] and study['localReviewOnly']
    assert spec['clip']==study['id']=='Lr_McFWW_oo' and hourglass115.summary()['plan']==PLAN
    assert 115 in read(O/'status.json')['remaining'] and 115 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/115.json',O/'115/captioned.mp4',P.parent/'shorts-dev-claude/records/115.json',
        D.parents[1]/'shorts-dev-claude/v1/output/115/captioned.mp4'))
    pinned = study['hashes']
    for name,h in pinned.items():
        if sha(Path(name))!=h:
            raise ValueError('Changed 115 input '+name)
    env = inventory()
    demos = check(115,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    assert len(demos)==11 and all(d['inputsFound'] and d['engine']=='Unity' for d in demos)
    assert {r['id']:int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')}==score.VIEWS
    prop,meta = spec['assetSelection']['inputs']
    assert spec['assetSelection']['active']==[prop] and meta==prop+'.meta'
    assert all(prop in d['assets'] for d in demos)
    assets = {name:pinned[(R/name).as_posix()] for name in (prop,meta)}
    file = Path(prop).relative_to(unity)
    assert file.parts[:3]==('Assets','ThirdParty','YamyamAssetLibrary')
    assert file.name=='EA03_Items_Alch_HourGlass_01a.fbx'
    assert file.stem+'_LOD0' in (R/meta).read_text('utf8')
    assert sha(editor/'DevSpatial.shader')==SHADER
    settings = (file.as_posix()+'\n').encode()
    rows = list(score.pilot())
    assert set(guide.KEYS)<={(s['id'],s['tick']) for s in rows}
    for row in rows:
        score.expected(row)
        if row['view']==10:
            score.expected(row,True)
        for lang in ('ko','en'):
            for text,size in zip(guide.captions(row,lang),(39,38),strict=True):
                if guide.font(size).getlength(text)>855:
                    raise ValueError(('Long title',row['id'],text))
            for label,value in guide.sides(row,lang):
                if guide.font(45).getlength(label)>280 or guide.font(60).getlength(value)>280:
                    raise ValueError(('Long board label',label,value))
    data = ''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg = dict(plan=PLAN,study=sha(lead),model=MODEL,shader=SHADER,assets=assets,
               driver=sha(Path(__file__)),font=sha(guide.FONT),
               support={k:sha(P/k) for k in ('score115.py','checks115.py','guide115.py')},
               engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},
               settings=digest(settings),score=digest(data),count=len(rows),source='B66',
               gameplayIncluded=False)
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
    folder = W/('sand115-'+key)
    attempt = root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        return
    g = guard()
    ticket = g.SingleWorker(W/'sand115-worker.json')
    ticket.acquire()
    try:
        with reserve('sand115-pilot'):
            assert not (R/unity/'Temp/UnityLockfile').exists() and not (W/'observe100-session.json').exists()
            if list(W.glob(folder.name+'*')) or attempt.exists():
                raise FileExistsError('Inspect prior hourglass capture '+folder.name)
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
                   '-executeMethod','Yamyam115.SandLab115.Run','-giCustomCacheLocation',cache,
                   '-logFile',str(log)]
            print('Hourglass pilot',cfg['count'],folder,flush=True)
            proc = subprocess.Popen(cmd,env=dict(os.environ,SAND115_KEY=key),cwd=R,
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
    folder = W/('sand115-'+key)
    assert read(root/(folder.name+'-attempt.json'))==cfg
    assert all(sha(editor/name)==value for name,value in cfg['unity'].items())
    assert sha(folder.with_suffix('.jsonl'))==cfg['score'] and sha(folder.with_suffix('.txt'))==cfg['settings']
    assert (folder/'done.txt').read_text('utf8').strip()==f"{cfg['engine']['version']} {cfg['count']}"
    prop = read(folder/'prop.json')
    assert prop['mesh'].endswith('_LOD0') and min(prop['vertices'],prop['triangles'])>0
    assert 40<prop['width']<=252.1 and 180<prop['height']<=408.1 and prop['vertical'] in (0,1,2)
    trace = [json.loads(t) for t in (folder/'trace.jsonl').read_text('utf-8-sig').splitlines()]
    rows = list(score.pilot())
    assert len(trace)==2*cfg['count'] and len(list(folder.glob('*.png')))==cfg['count']
    checks,hashes,flags,sheets = [],{},[],{}
    ids = {(row['id'],row['tick']):i for i,row in enumerate(rows)}

    def save(name,items):
        target = root/(folder.name+'-'+name+'.png')
        buf = BytesIO()
        guide.sheet(items).save(buf,format='PNG')
        write_once(target,buf.getvalue())
        sheets[target.name] = sha(target)

    def pair(i):
        return trace[2*i:2*i+2]

    def image(i):
        path = folder/f'{i:05}.png'
        assert sha(path)==hashes[path.name]
        with Image.open(path) as im:
            assert im.size==(1080,1080) and im.format=='PNG'
            return im.convert('RGB')

    items = []
    for i,row in enumerate(rows):
        path = folder/f'{i:05}.png'
        hashes[path.name] = sha(path)
        info = checks115.match(row,i,pair(i))
        rgb = image(i)
        try:
            pixels = checks115.visible(np.asarray(rgb),row,pair(i))
        except ValueError as err:
            flags.append([i,str(err)])
            pixels = None
        checks.append(dict(frame=i,pose=row,boards=info,pixels=pixels,
                           captions={lang:guide.captions(row,lang) for lang in ('ko','en')}))
        items.append((i,row,guide.panel(rgb,row,pair(i))))
        if len(items)==12 or i+1==len(rows):
            save(f'sheet-{i//12:02}',items)
            items = []
    for lang in ('ko','en'):
        for j in range(0,len(guide.KEYS),12):
            items = []
            for keyframe in guide.KEYS[j:j+12]:
                i = ids[keyframe]
                items.append((i,rows[i],guide.panel(image(i),rows[i],pair(i),lang)))
            save(f'guide-{lang}-{j//12:02}',items)
    assert prepare()[1]==cfg
    report = dict(inputs=cfg,capture=folder.as_posix(),frames=hashes,trace=sha(folder/'trace.jsonl'),
                  prop=sha(folder/'prop.json'),checks=checks,flags=flags,sheets=sheets,phoneWidth=375,
                  guideFrames=[ids[k] for k in guide.KEYS],sampledOnly=True,visualReview=False,
                  humanApproved=False,finalCapture=False,gameplayReviewed=False)
    dest = root/(folder.name+'-check.json')
    record(dest,report)
    print(dest,sha(dest),'flags',len(flags),flags[:3])
    if flags:
        raise ValueError('Inspect the hourglass capture and phone sheets')
    return dest,report


if __name__=='__main__':
    if sys.argv[1:]==['check']:
        key,cfg,_,_ = prepare()
        print('CPU only',key,cfg['count'],cfg['engine']['version'],W/('sand115-'+key))
    elif sys.argv[1:] in (['pilot'],['verify']):
        if sys.argv[1:]==['pilot']:
            capture()
        with reserve('sand115-verify'):
            verify()
    else:
        raise SystemExit('Choose check, pilot or verify')
