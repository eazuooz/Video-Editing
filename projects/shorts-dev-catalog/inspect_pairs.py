"""Read-only CPU audit of supplemental desk and token shots.

Call verify(n, key, exit_sha, pulse=active) INSIDE the existing project guard.
active() must raise on an ownership or resource change. No locks, capture,
record writing or acceptance here. Initial pixel checks use the pilot's own
375 px geometry, not the final narration-timed guides.
"""
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
import re

import numpy as np
from PIL import Image

import capture_studies as cap
import checks120 as tokens
import guide120
import pilot118_v2 as desk
from scene_windows import require
from series import D, P, Q, W, sha


def _file(path):
    rel = path.relative_to(D)
    require('..' not in rel.parts and path.resolve()==D.resolve()/rel and path.is_file(),
            'Missing or redirected '+path.name)
    return path


def _unique(pairs):
    value = dict(pairs)
    require(len(pairs)==len(value),'Repeated field')
    return value


def _number(s):
    value = float(s)
    require(math.isfinite(value),'Non-finite field')
    return value


def _json(raw):
    return json.loads(raw,object_pairs_hook=_unique,parse_float=_number,parse_constant=_number)


def _proof(path):
    data = _file(path).read_bytes()
    return _json(data),sha256(data).hexdigest()


def _receipt(folder,spec,exit_sha,pilot_count,alive):
    root = Q/str(spec['n'])
    attempt,child,end = [_proof(root/(folder.name+'-'+name+'.json')) for name in ('attempt','child','exit')]
    proc = child[0]
    require(cap.compact(attempt[0])==cap.compact(spec) and proc['launch']==attempt[1]
            and type(proc['pid']) is int and proc['pid']>0 and type(proc['created']) in (int,float)
            and math.isfinite(proc['created']) and proc['created']>0
            and not alive(dict(pid=proc['pid'],createTime=proc['created'])),
            'Changed launch or active Unity child')
    expected = dict(exitCode=0,count=spec['count'],newStates=spec['entry'][2],child=child[1],
                    pilotImagesVerified=pilot_count,trace=sha(_file(folder/'trace.jsonl')),
                    nativeAuditPending=True)
    require(end[1]==exit_sha and cap.compact(end[0])==cap.compact(expected),'Missing or inconsistent exit')
    return dict(attempt=attempt[1],child=child[1],exit=end[1],trace=expected['trace'])


def opened(n,key,exit_sha):
    """Shared 117–120 provenance check. The pilot bank is never a supplemental run."""
    require(__debug__ and type(n) is int and n in cap.PILOT and isinstance(key,str)
            and re.fullmatch('[0-9a-f]{16}',key) and key!=cap.PILOT[n][-16:]
            and isinstance(exit_sha,str) and re.fullmatch('[0-9a-f]{64}',exit_sha),'Unexpected request')
    folder = W/(cap.PILOT[n][:-16]+key)
    require(folder.resolve()==D.resolve()/'work'/folder.name,'Moved supplemental capture')
    pilot,pin = _proof(Q/str(n)/(cap.PILOT[n]+'-check.json'))
    require(pin==cap.PROOF[n],'Wrong pilot proof')
    actual,spec,_,frames = cap.prepare(n)
    require(key==actual and spec['n']==n and spec['pilot']==pin and spec['entry']==list(cap.ENTRY[n])
            and spec['count']==spec['entry'][2]+int(n==118) and spec['missingOffset']==int(n==118)
            and pilot['frames']==frames and not pilot['flags'],'Score, offset or pilot changed')
    for name in ['done.txt',*spec['checks']]:
        _file(folder/name)
    for ext in spec['settings']:
        _file(folder.with_suffix(ext))
    if n==118:
        _file(folder/'00000.png')
        _file(W/cap.PILOT[n]/'00000.png')
    proof = _receipt(folder,spec,exit_sha,len(frames),cap.guard().alive)
    cap.inventory(folder,spec)
    return folder,spec,pilot,proof


def _hashes(folder,pins,pulse):
    require(set(pins)=={f'{i:05}.png' for i in range(len(pins))},'Gaps in the image inventory')
    for i,(name,pin) in enumerate(pins.items()):
        if i%32==0:
            pulse()
        require(sha(_file(folder/name))==pin,'Changed '+folder.name+'/'+name)


def recheck_pilot(n,pilot,pulse):
    """Re-hash every original image before combining any routes."""
    doc,pin = _proof(Q/str(n)/(cap.PILOT[n]+'-check.json'))
    require(pin==cap.PROOF[n] and doc==pilot and len(doc['frames'])==doc['inputs']['count']
            and not doc['flags'],'Unverified pilot')
    _hashes(W/cap.PILOT[n],doc['frames'],pulse)


def read_frame(folder,i):
    """Read, hash and decode the same bytes, never a path from the trace."""
    require(folder.parent==W and type(i) is int and 0<=i<100000
            and folder.name[:-16] in {s[:-16] for s in cap.PILOT.values()}
            and re.fullmatch('[0-9a-f]{16}',folder.name[-16:]),'Invalid frame address')
    raw = _file(folder/f'{i:05}.png').read_bytes()
    with Image.open(BytesIO(raw),formats=('PNG',)) as source:
        require(source.size==(1080,1080) and source.format=='PNG' and source.n_frames==1,
                'Expected a single native 1080 square')
        source.verify()
    with Image.open(BytesIO(raw),formats=('PNG',)) as source:
        return source.convert('RGB'),sha256(raw).hexdigest()


def _sources(n,pilot):
    cfg = pilot['inputs']
    if n==118:
        pins = {'pilot118_v2.py':cfg['driver'],'pilot118.py':cfg['baseDriver'],
                'ink118.py':cfg['model'],'table118.py':cfg['timeline']}
    else:
        pins = {'pilot120.py':cfg['driver'],'score120.py':cfg['timeline'],
                'tokens120.py':cfg['model'],**cfg['support']}
        require(sha(guide120.FONT)==cfg['font'],'Changed token guide font')
    require(all(sha(P/k)==v for k,v in pins.items()),'Changed pilot audit source')
    return pins


def _calibration(n,folder,pilot):
    if n==118:
        axis = desk.orientation(_proof(folder/'axis.json')[0])
        mesh = desk.geometry(_file(folder/'geometry.csv').read_text('utf-8-sig'))
        require(axis==pilot['axis'] and mesh==pilot['mesh'] and pilot['geometry']==desk.GEOMETRY,
                'Changed paper axes or clipboard')
        return dict(axis=axis,mesh=mesh)
    mesh = _proof(folder/'mesh.json')[0]
    dimensions = list(mesh['normalised'].values())
    require(mesh==pilot['sourceGeometry'] and mesh['path']==_file(folder.with_suffix('.txt')).read_text('utf8').strip()
            and mesh['parts']>0 and mesh['points']>10 and mesh['triangles']>5
            and abs(max(dimensions)-1)<.0001 and min(dimensions)>0,'Changed token mesh')
    return dict(sourceGeometry=mesh)


def measure(n,i,rows,logs):
    """Both 120 panels share one time. Desk serial zero remains a calibration."""
    require(n in (118,120) and type(i) is int and i>=0
            and len(rows)==len(logs)==cap.ENTRY[n][3],'Wrong frame or panel count')
    first = rows[0]
    cue,tick = first['id'],first['tick']
    for side,(row,log) in enumerate(zip(rows,logs,strict=True)):
        keys = ('id','view','tick') + (('serial',) if n==118 else ('frame','panel'))
        require(all(type(log[k]) is int for k in keys),'Malformed native clock')
        expected = desk.ref.pose(cue,tick) if n==118 else tokens.score.scene(cue,tick,side)
        require(cap.compact(row)==cap.compact(expected),'Score differs from original experiment')
    info = dict(frame=i,id=cue,tick=tick,view=first['view'])
    if n==118:
        if i==0:
            require((cue,tick,first['stack'])==(3,0,0),'Wrong initial sheet')
        info.update(desk.match(first,i,logs[0]),calibration=i==0)
    else:
        info['panels'] = [tokens.measure(i,row,log) for row,log in zip(rows,logs,strict=True)]
    return info


def visible(n,info,rows,logs,rgb):
    """Run the unchanged pilot phone checks. Pixel objections always remain flags."""
    flags = []
    i = info['frame']
    if n==118:
        small = rgb.resize((375,375),Image.Resampling.LANCZOS)
        try:
            info['cells375'] = desk.pixels375(rows[0],small)
        except ValueError as exc:
            flags.append([i,str(exc)])
    else:
        tile = np.asarray(guide120.panel(rgb,guide120.labels(rows[0])))
        require(tile.shape==(375,375,3),'Token guide dimensions')
        for j,(panel,log) in enumerate(zip(info['panels'],logs,strict=True)):
            try:
                result = panel['pixels'] = tokens.pixels(tile,log)
                if result['inspect']:
                    flags.append([i,j,result['inspect']])
            except ValueError as exc:
                flags.append([i,j,str(exc)])
    return flags


def _groups(score,trace,count,stride):
    for i in range(count):
        rows,logs = [],[]
        for _ in range(stride):
            a,b = next(score,None),next(trace,None)
            require(a and b,f'Incomplete frame {i}')
            rows.append(_json(a))
            logs.append(_json(b))
        yield i,rows,logs
    require(next(score,None) is None and next(trace,None) is None,'Unmapped score or trace')


def verify(n,key,exit_sha,*,pulse):
    """Return a serializable audit. No records written. Preserve flags for review."""
    require(n in (118,120) and callable(pulse),'Use the guarded desk or token verifier')
    pulse()
    verifier = sha(Path(__file__))
    folder,spec,pilot,proof = opened(n,key,exit_sha)
    sources = _sources(n,pilot)
    calibration = _calibration(n,folder,pilot)
    recheck_pilot(n,pilot,pulse)
    frames,checks,flags = {},[],[]
    with folder.with_suffix('.jsonl').open(encoding='utf-8-sig') as score, \
            (folder/'trace.jsonl').open(encoding='utf-8-sig') as trace:
        for i,rows,logs in _groups(score,trace,spec['count'],spec['entry'][3]):
            if i%32==0:
                pulse()
            try:
                info = measure(n,i,rows,logs)
                rgb,pin = read_frame(folder,i)
                frames[f'{i:05}.png'] = pin
                flags.extend(visible(n,info,rows,logs,rgb))
                checks.append(info)
            except (IndexError,KeyError,TypeError,ValueError,OSError) as exc:
                raise ValueError(f'{folder.name}/{i:05}.png: {exc}') from exc
    if n==118:
        require(frames['00000.png']==pilot['frames']['00000.png']
                and checks[0].get('cells375')==pilot['checks'][0]['cells375'],'Calibration mismatch')
    _hashes(folder,frames,pulse)
    recheck_pilot(n,pilot,pulse)
    pulse()
    require(opened(n,key,exit_sha)==(folder,spec,pilot,proof) and sha(Path(__file__))==verifier
            and _sources(n,pilot)==sources,'Inputs changed during audit')
    pulse()
    return dict(n=n,inputs=spec,verifier=verifier,verifierSources=sources,capture=folder.as_posix(),
                **proof,**calibration,count=spec['count'],newStates=spec['entry'][2],
                missingOffset=spec['missingOffset'],frames=frames,checks=checks,flags=flags,ok=not flags,
                done=sha(folder/'done.txt'),pilotHashesChecked=True,phoneWidth=375,traceCompared=True,
                humanApproved=False,visualReview=False,gameplayReviewed=False,voiceTimed=False,
                finalCapture=False,localReviewOnly=True)
