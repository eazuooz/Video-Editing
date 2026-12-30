"""Read and revalidate native lab supplements. No launch or disk writes here."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re

from PIL import Image

import capture_labs as labs
from inspect_pairs import _file, _hashes, _json, _proof, _receipt
from series import D, P, Q, W, sha
from scene_windows import require


def opened(n, key, exit_sha):
    require(__debug__ and type(n) is int and n in labs.PILOT
            and re.fullmatch('[0-9a-f]{16}',key) and key!=labs.PILOT[n][-16:]
            and re.fullmatch('[0-9a-f]{64}',exit_sha), 'Unexpected request')
    stem = labs.PILOT[n]
    folder = W/(stem[:-16]+key)
    require(folder.resolve()==D.resolve()/'work'/folder.name, 'Moved supplement')
    pilot,pin = _proof(Q/str(n)/(stem+'-check.json'))
    actual,spec,_,frames = labs.prepare(n)
    require(actual==key and spec['n']==n and spec['pilot']==pin and spec['entry']==list(labs.ENTRY[n])
            and spec['count']==spec['entry'][2]+int(n==124) and spec['missingOffset']==int(n==124)
            and len(frames)==pilot['inputs']['count'] and pilot['frames']==frames and not pilot['flags'],
            'Changed experiment or pilot')
    for name in ['done.txt','trace.jsonl',*spec['checks']]:
        _file(folder/name)
    for ext in spec['settings']:
        _file(folder.with_suffix(ext))
    if n==124:
        _file(folder/'00000.png')
        _file(W/stem/'00000.png')
    proof = _receipt(folder,spec,exit_sha,len(frames),labs.worker.guard().alive)
    labs.inventory(folder,spec)
    return folder,spec,pilot,proof


def read_frame(folder,i,dimensions=(1080,1080)):
    """Read, hash and decode the same bytes, never a path from the trace."""
    require(folder.parent==W and type(i) is int and 0<=i<100000
            and folder.name[:-16] in {s[:-16] for s in labs.PILOT.values()}
            and re.fullmatch('[0-9a-f]{16}',folder.name[-16:]),'Invalid frame address')
    raw = _file(folder/f'{i:05}.png').read_bytes()
    with Image.open(BytesIO(raw),formats=('PNG',)) as source:
        require(source.size==dimensions and source.format=='PNG' and source.n_frames==1,
                'Expected a single native image')
        source.verify()
    with Image.open(BytesIO(raw),formats=('PNG',)) as source:
        return source.convert('RGB'),sha256(raw).hexdigest()


def _rows(path,pin):
    raw = _file(path).read_bytes()
    require(sha256(raw).hexdigest()==pin, 'Changed '+path.name)
    return [_json(line) for line in raw.decode('utf-8-sig').splitlines()]


def verify(n,key,exit_sha,*,pulse,assess,pins,dimensions=(1080,1080)):
    """Test every pose with its episode's pilot tests and recheck both banks."""
    pulse()
    verifier = sha(Path(__file__))
    sources = {**pins, Path(assess.__code__.co_filename).name:sha(Path(assess.__code__.co_filename))}
    require(all(sha(P/k)==v for k,v in sources.items()), 'Changed pilot checks')
    start = opened(n,key,exit_sha)
    folder,spec,pilot,proof = start
    cfg = pilot['inputs']
    require(sha(Path('C:/Windows/Fonts/malgunbd.ttf'))==cfg['font'], 'Changed font')
    _hashes(W/labs.PILOT[n],pilot['frames'],pulse)
    rows = _rows(folder.with_suffix('.jsonl'),spec['settings']['.jsonl'])
    logs = _rows(folder/'trace.jsonl',proof['trace'])
    stride = spec['entry'][3]
    require(len(logs)==len(rows)*stride and len(rows)==spec['count'], 'Missing images or traces')
    frames,checks,flags = {},[],[]
    for i,row in enumerate(rows):
        if not i%16:
            pulse()
        raw,pin = read_frame(folder,i,dimensions)
        frames[f'{i:05}.png'] = pin
        part = logs[i*stride:(i+1)*stride]
        item = dict(frame=i, id=row['id'], view=row['view'], tick=row['tick'])
        try:
            item['metrics'] = assess(i,raw,row,part)
        except ValueError as error:
            flags.append([i,str(error)])
        checks.append(item)
    pulse()
    _hashes(folder,frames,pulse)
    require(opened(n,key,exit_sha)==start and sha(Path(__file__))==verifier
            and all(sha(P/k)==v for k,v in sources.items()),'Inputs changed during audit')
    pulse()
    return dict(n=n,inputs=spec,verifier=verifier,verifierSources=sources,capture=folder.as_posix(),
                **proof,count=len(rows),newStates=spec['entry'][2],missingOffset=spec['missingOffset'],
                frames=frames,checks=checks,flags=flags,ok=not flags,done=sha(folder/'done.txt'),
                pilotHashesChecked=True,phoneWidth=375,phoneReviewPending=True,traceCompared=True,
                traceRows=len(logs),humanApproved=False,visualReview=False,gameplayReviewed=False,
                voiceTimed=False,finalCapture=False,localReviewOnly=True)
