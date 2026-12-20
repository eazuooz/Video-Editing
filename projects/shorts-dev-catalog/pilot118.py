"""Guarded pilot for the independent tabletop drawing. 'check' reads inputs only."""
import csv
import hashlib
import io
import json
import math
import os
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageStat

import table118 as ref
from decisions import check, inventory, unity
from production_scope import excluded
from series import D, O, P, Q, R, W, guard, read, refs, reserve, sha, store


root = Q/'118'
editor = R/unity/'Assets/Editor'
plan = P/'drafts/118-pilot.json'
staged = ('Desk118.shader','Desk118.cs','Stroke118.cs','Clipboard118.cs','InkGuide118.cs')
PLAN = 'fe264117967075bdee7686f33f58d64e1ed87856cf5d4d064cbeacf4b1d88b9f'
MODEL = '67e2413eab7b7e06ab9db0b8e3ca9a1d07a4cc320ee4f5babb1a612091724a38'
ATLAS = ('141fe1c73737333126847649ce76a3e56cb6e1ba83d105495df2577b104d8e8b',
         'f20408ac5642c9bd9708cbb585f2399f7a8ee5f520c44698fefac1a58c20d7df')
IDENTITY = ('id','view','tick')
DETAILS = ((18,60),(20,60),(32,60),(35,60),(39,60),(47,60),(51,60),
           (54,60),(55,60),(56,60),(61,60),(65,60))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inputs(spec, study):
    pinned = study['hashes']
    assert sha(P/'ink118.py') == pinned['model'] == MODEL
    assert sha(P/'test_ink118.py') == pinned['tests']
    assert json.loads(json.dumps(ref.ink.report())) == study['testDesign']
    assert sha(root/'reference-survey.json') == study['referenceStudy']['survey']
    source = study['referenceStudy']['sources']
    assert read(root/'reference-survey.json')['B71'] == source
    for key, path in (('source',refs/'B71.analysis.mp4'),('audio',Q/'reference/chunks/B71-scene.wav'),
                      ('transcript',Q/'reference/asr/B71.json'),('sheet',root/'ref-B71-64.jpg')):
        if sha(path) != source[key]:
            raise ValueError('Check prior reference study '+key)
    assert sha(P/'queue.json') == study['queue']
    assert all(sha(P/name) == h for name,h in study['consumer'].items())
    assert all(sha(D/'game'/name) == h for name,h in study['queries'].items())
    assert sha(Q/'leads/118'/(study['preferred']+'.json')) == study['candidates'][0]['metadata']
    assets = dict(pinned['assets'])
    actor, = spec['assetSelection']['active']
    assert set(assets) == set(spec['assetSelection']['inputs']) == {actor,actor+'.meta'}
    assert Path(actor).name == 'Clipboard.fbx'
    atlas = Path(actor).parents[3]/'Textures/City Atlas Map.png'
    for ext, checksum in zip(('', '.meta'), ATLAS):
        assets[atlas.as_posix()+ext] = checksum
    for name, expected in assets.items():
        if sha(R/name) != expected:
            raise ValueError('Check clip or atlas '+name)
    props = [Path(name).relative_to(unity) for name in (actor,atlas)]
    assert all(p.parts[:3] == ('Assets','ThirdParty','YamyamAssetLibrary') for p in props)
    return assets, ''.join(p.as_posix()+'\n' for p in props).encode()


def prepare():
    """Read only. Bind the local ink model, study and clipboard, with no game data in the score."""
    if not __debug__:
        raise RuntimeError('Enable assertions for the catalog safety checks')
    assert sha(plan) == PLAN
    spec = read(plan)
    lead = P/spec['candidateFile']
    assert sha(lead) == spec['study'] and spec['status'] == 'draft'
    study = read(lead)
    assert study['code'] == 'B71' and study['preferred'] == spec['clip'] == 'XYCm3En92_E'
    assert 118 in read(O/'status.json')['remaining'] and 118 not in excluded()
    assert not any(path.exists() for path in (
        P/'delivery/118.json', O/'118/captioned.mp4', P.parent/'shorts-dev-claude/records/118.json',
        D.parents[1]/'shorts-dev-claude/v1/output/118/captioned.mp4'))
    env = inventory()
    checks = check(118, spec, env)
    assert env['Unity']['version'] == '6000.6.0f1'
    assert len(checks) == 15 and all(c['inputsFound'] and c['engine']=='Unity' for c in checks)
    assets, settings = inputs(spec,study)
    rows = list(ref.pilot())
    expected = {r['id']: int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')}
    assert {r['id'] for r in rows} == set(expected)
    assert all(expected[r['id']] == r['view'] for r in rows)
    assert len({tuple(r[x] for x in IDENTITY) for r in rows}) == len(rows)
    score = ''.join(json.dumps(row, separators=(',', ':'), allow_nan=False)+'\n' for row in rows).encode()
    cfg = dict(plan=PLAN, study=sha(lead), model=MODEL, driver=sha(Path(__file__)), assets=assets,
               timeline=sha(P/'table118.py'), engine=env['Unity'], count=len(rows),
               unity={name: sha(P/(name+'.txt')) for name in staged}, settings=digest(settings),
               score=digest(score), gameFootageReviewed=False)
    return digest(json.dumps(cfg, sort_keys=True).encode())[:16], cfg, settings, score


def write_once(path, data):
    if not path.exists():
        with path.open('xb') as f:
            f.write(data)
    if path.read_bytes() != data:
        raise ValueError('Preserve the previous file '+str(path))


def once(path, data):
    if not path.exists():
        store(path, data)
    if read(path) != data:
        raise ValueError('Preserve the previous record '+str(path))


def capture():
    key, cfg, settings, score = prepare()
    folder = W/('desk118-'+key)
    log = folder.with_suffix('.log')
    attempt = root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        return  # verify() below still checks every input and frame
    g = guard()
    ticket = g.SingleWorker(W/'desk118-worker.json')
    ticket.acquire()
    try:
        with reserve('desk118-pilot'):
            assert not (R/unity/'Temp/UnityLockfile').exists() and not (W/'observe100-session.json').exists()
            if list(W.glob(folder.name+'*')) or attempt.exists():
                raise FileExistsError('Inspect the previous attempt or log for '+folder.name)
            assert prepare()[1] == cfg
            cache = json.loads(subprocess.check_output(
                ['node', 'scripts/production-storage.cjs', '--job', P.name, 'v1'], cwd=R))['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            for name in staged:
                path = editor/name
                if path.exists() and sha(path) != cfg['unity'][name]:
                    raise FileExistsError('Review the different staged file '+str(path))
            for name in staged:
                src = (P/(name+'.txt')).read_bytes()
                assert digest(src) == cfg['unity'][name]
                write_once(editor/name, src)
            write_once(folder.with_suffix('.txt'), settings)
            write_once(folder.with_suffix('.jsonl'), score)
            once(attempt, cfg)
            cmd = [cfg['engine']['editor'], '-batchmode', '-quit', '-projectPath', str(R/unity),
                   '-executeMethod', 'Yamyam118.Desk118.Run', '-giCustomCacheLocation', cache,
                   '-logFile', str(log)]
            print('Desk pilot', cfg['count'], folder, flush=True)
            proc = subprocess.Popen(cmd, env=dict(os.environ, DESK118_KEY=key), cwd=R,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                    creationflags=subprocess.CREATE_NO_WINDOW)
            try:
                ticket.update(child=g.identity(proc.pid))
            finally:
                rc = proc.wait()
            if rc:
                raise RuntimeError((rc, log))
    finally:
        ticket.close()


def geometry(text):
    rows = list(csv.reader(text.splitlines()))
    if len(rows)!=2 or rows[0] != ['vertices','triangles','parts','aspect','depth','x','y','z','front','top']:
        raise ValueError('Missing clipboard calibration')
    verts,faces,parts,aspect,depth,x,y,z,front,top=rows[1]
    if (int(verts)<38 or int(faces)<16 or int(parts)<1 or not 1.36<float(aspect)<1.40
            or not .11<float(depth)<.14 or {int(x),int(y),int(z)}!={0,1,2}
            or abs(float(front))!=1 or abs(float(top))!=1):
        raise ValueError('Check imported board size or orientation')
    return dict(zip(rows[0],rows[1]))


def error(actual,expected):
    if len(actual)!=len(expected) or any(type(k) not in (int,float) or not math.isfinite(k) for k in actual):
        raise ValueError('Expected finite pixel coordinates')
    return max((abs(a-b) for a,b in zip(actual,expected)),default=0.)


def match(s,i,row):
    if row['serial']!=i or any(row[k]!=s[k] for k in IDENTITY):
        raise ValueError('Trace does not match the pilot timeline')
    boards,diff=ref.result(s)
    if row['boards']!=boards or row['diff']!=diff:
        raise ValueError('Ink, cursor, cache or payload mismatch')
    if row['readback']!=[b['image'] for b in boards]:
        raise ValueError('Visible cell RGB differs from the CPU replay')
    base,front=row['classes'],row['foreground']
    for area in (base,front):
        if len(area)!=7 or any(type(v) is not int or v<0 for v in area) or sum(area)!=1080**2:
            raise ValueError('Invalid area totals')
    if min(base[1:3])<12000 or min(base[3:5])<135000 or any(base[5:]) or min(front[1:3])<4500:
        raise ValueError('Missing board or paper')
    carrying=0<=s['flight']<1
    pen=boards[0]['cursor']!=[-1,-1] or s['view']==5
    if ((front[6]>10000)!=carrying or (front[5]>120)!=pen and not carrying):
        raise ValueError('Missing pen or moving sheet')
    pins=[]
    detail=[]
    for j in range(2):
        for point in ((0,0),(64,12),(127,127)):
            pins.extend(ref.project(s,j,*point))
        if s['lens']>=0:
            x,y,_,_=ref.LENS[s['lens']]
            detail.extend(ref.detail(s,j,x,y))
            detail.extend(ref.detail(s,j,x+1,y+1))
    drift=max(error(row['pins'],pins),error(row['detail'],detail))
    if drift>.02:
        raise ValueError(('Incorrect cell projection',drift))
    return dict(diff=diff,boards=boards,readback=row['readback'],areas=front,projectionErrorPx=drift)


def pixels375(s,tile):
    """Read actual 375px loupe pixels at the tie, first dot and lost join."""
    if tile.size!=(375,375) or tile.mode!='RGB':
        raise ValueError('Expected a 375 pixel colour tile')
    for region in ((0,0,187,219),(188,0,375,219),(0,225,375,375)):
        if ImageStat.Stat(tile.crop(region).convert('L')).stddev[0]<12:
            raise ValueError(('Missing desk detail',region))
    cells={5:((64,12),),10:((11,10),(11,11)),11:((11,10),(11,11)),
           12:((11,10),(11,11)),13:((64,28),)}.get(s['view'],())
    readings=[]
    for j,b in enumerate(s['boards']):
        raster,_=ref.raster(**b)
        for x,y in cells:
            u,v=ref.detail(s,j,x,y)
            a,c=int(u*375/1080),int(v*375/1080)
            box=tile.crop((a-1,c-1,a+2,c+2))
            red,green,blue=ImageStat.Stat(box).mean
            expected=raster[4*(x+y*128)]!=255
            if not ((blue-red>75 and red<86) if expected else min(red,green,blue)>190):
                raise ValueError(('Check visible enlarged cell',j,x,y,expected,red,green,blue))
            readings.append([j,x,y,round(red),round(green),round(blue)])
    return readings


def save_sheet(sheet,dest):
    stream=io.BytesIO()
    sheet.save(stream,format='PNG')
    write_once(dest,stream.getvalue())
    return sha(dest)


def verify():
    key,cfg,_,_=prepare()
    folder=W/('desk118-'+key)
    assert read(root/(folder.name+'-attempt.json'))==cfg
    assert all(sha(editor/k)==v for k,v in cfg['unity'].items())
    assert sha(folder.with_suffix('.jsonl'))==cfg['score'] and sha(folder.with_suffix('.txt'))==cfg['settings']
    assert (folder/'done.txt').read_text('utf8').strip()==f"{cfg['engine']['version']} {cfg['count']}"
    mesh=geometry((folder/'geometry.csv').read_text('utf-8-sig'))
    assert len(list(folder.glob('*.png')))==cfg['count']
    with (folder/'trace.jsonl').open(encoding='utf-8-sig') as f:
        trace=[json.loads(line) for line in f]
    assert len(trace)==cfg['count']
    checks,hashes,flags,sheets,selected=[],{},[],{},{}
    focus=Image.new('RGB',(1125,1500),'#0d1724')
    for i,s in enumerate(ref.pilot()):
        path=folder/f'{i:05}.png'
        hashes[path.name]=sha(path)
        with Image.open(path) as pic:
            assert pic.format=='PNG' and pic.size==(1080,1080)
            small=pic.convert('RGB').resize((375,375),Image.Resampling.LANCZOS)
        item=dict(serial=i,**{k:s[k] for k in IDENTITY})
        try:
            item.update(match(s,i,trace[i]))
            item['cells375']=pixels375(s,small)
        except ValueError as exc:
            flags.append([i,str(exc)])
        if i%9==0:
            sheet=Image.new('RGB',(1125,1125),'#0d1724')
        sheet.paste(small,(i%3*375,i//3%3*375))
        if i%9==8 or i+1==cfg['count']:
            dest=root/(folder.name+f'-sheet-{i//9:02}.png')
            sheets[dest.name]=save_sheet(sheet,dest)
        pair=s['id'],s['tick']
        if pair in DETAILS:
            pos=DETAILS.index(pair)
            focus.paste(small,(pos%3*375,pos//3*375))
            selected[str(s['id'])]=i
        checks.append(item)
    assert len(selected)==len(DETAILS)
    dest=root/(folder.name+'-details.png')
    sheets[dest.name]=save_sheet(focus,dest)
    report=dict(inputs=cfg,capture=folder.as_posix(),frames=hashes,trace=sha(folder/'trace.jsonl'),
                geometry=sha(folder/'geometry.csv'),mesh=mesh,checks=checks,flags=flags,
                sheets=sheets,comparison=selected,gameFootageReviewed=False,
                humanApproved=False,finalCapture=False,visualReview=False)
    dest=root/(folder.name+'-check.json')
    once(dest,report)
    print(dest,sha(dest),'flags',len(flags),flags[:4])
    if flags:
        raise ValueError('Inspect the projected papers, byte counts and 375px detail crops')
    return dest,report


if __name__ == '__main__':
    if sys.argv[1:] == ['check']:
        key, cfg, _, _ = prepare()
        print(key, cfg['count'], cfg['engine']['version'])
    elif sys.argv[1:] == ['pilot']:
        capture()
        verify()
    elif sys.argv[1:] == ['verify']:
        verify()
    else:
        raise SystemExit('Choose check, pilot or verify')
