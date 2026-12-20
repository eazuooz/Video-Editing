"""Desk 118, measured render-target orientation. Read-only default and check.

The original two papers, per-cell RGB digests and 375 px tests are reused
without adjustment. Only a new shader and partial class may be staged.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
from PIL import Image

import pilot118 as base
import table118 as ref
from decisions import unity
from pilot118 import (DETAILS, IDENTITY, digest, editor, geometry, match, once,
                      pixels375, root, save_sheet, write_once)
from series import D,P,R,W,guard,read,reserve,sha


PREVIOUS='f1d533c1ae8917fc'
PREFIX='desk118-v2-'
PREVIOUS_ATTEMPT='0c1826ea46280ecdc8d21e58ae1d5fc7dabea1bb3a0572545e290e5b67a7a68d'
GEOMETRY='0feda5b01fc89a38dbed1f551e5cef7a17d3495d0dab3a89fee3c6788cfb8098'
staged=('Desk118_v2.cs','Desk118_v2.shader')


def prepare():
    key,old,settings,score=base.prepare()
    name='desk118-'+PREVIOUS
    folder=W/name
    proof=root/(name+'-attempt.json')
    if (key!=PREVIOUS or old['count']!=208 or sha(proof)!=PREVIOUS_ATTEMPT or read(proof)!=old
            or sha(folder.with_suffix('.jsonl'))!=old['score']
            or sha(folder.with_suffix('.txt'))!=old['settings']
            or sha(folder/'geometry.csv')!=GEOMETRY or sha(folder/'trace.jsonl')!=digest(b'')
            or (folder/'done.txt').exists() or any(folder.glob('*.png'))):
        raise ValueError('First desk attempt or empty trace changed')
    geometry((folder/'geometry.csv').read_text('utf-8-sig'))
    if any(sha(editor/file)!=h for file,h in old['unity'].items()):
        raise ValueError('Original staged desk files changed')
    sources=dict(old['unity'])
    sources.update({file:sha(P/(file+'.txt')) for file in staged})
    cfg=dict(old,previous=key,previousAttempt=PREVIOUS_ATTEMPT,previousGeometry=GEOMETRY,
             baseDriver=old['driver'],driver=sha(Path(__file__)),unity=sources,
             entry='Yamyam118.Desk118.RunV2')
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    assert key!=PREVIOUS
    return key,cfg,settings,score


def orientation(probe):
    """Check both signs, passes and real projected sheet tags at the failing cell."""
    forward=[0xff0000,3,0x0000ff,4,0xffff00,255,0x00ffff,255]
    reverse=forward[2:4]+forward[:2]+forward[6:]+forward[4:6]
    normal=dict(plus=forward,minus=reverse,plusPaper=[3,0,4,0],minusPaper=[0,3,0,4])
    swapped=dict(plus=reverse,minus=forward,plusPaper=[0,3,0,4],minusPaper=[3,0,4,0])
    sign=probe.get('sign')
    if (type(sign)!=int or sign not in (1,-1)
            or probe!=dict(normal if sign==1 else swapped,sign=sign)
            or any(type(n)!=int for k,v in probe.items() if k!='sign' for n in v)):
        raise ValueError('Invalid desk direction, depth or paper calibration')
    return probe


def capture():
    key, cfg, settings, score = prepare()
    folder = W/(PREFIX+key)
    log = folder.with_suffix('.log')
    attempt = root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        return  # verify() below still checks every input and frame
    g = guard()
    ticket = g.SingleWorker(W/'desk118-worker.json')
    ticket.acquire()
    try:
        with reserve('desk118-pilot-v2'):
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
                   '-executeMethod', cfg['entry'], '-giCustomCacheLocation', cache,
                   '-logFile', str(log)]
            print('Desk v2 pilot', cfg['count'], folder, flush=True)
            proc = subprocess.Popen(cmd, env=dict(os.environ, DESK118_V2_KEY=key), cwd=R,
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


def verify():
    key,cfg,_,_=prepare()
    folder=W/(PREFIX+key)
    assert read(root/(folder.name+'-attempt.json'))==cfg
    assert all(sha(editor/k)==v for k,v in cfg['unity'].items())
    assert sha(folder.with_suffix('.jsonl'))==cfg['score'] and sha(folder.with_suffix('.txt'))==cfg['settings']
    assert (folder/'done.txt').read_text('utf8').strip()==f"{cfg['engine']['version']} {cfg['count']}"
    if sha(folder/'geometry.csv')!=GEOMETRY:
        raise ValueError('Imported clipboard calibration changed')
    axis=orientation(read(folder/'axis.json'))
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
    report=dict(inputs=cfg,axis=axis,axisSha=sha(folder/'axis.json'),capture=folder.as_posix(),frames=hashes,trace=sha(folder/'trace.jsonl'),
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
    if sys.argv[1:] in ([],['check']):
        key, cfg, _, _ = prepare()
        print(key, cfg['count'], cfg['engine']['version'])
    elif sys.argv[1:] == ['pilot']:
        capture()
        verify()
    elif sys.argv[1:] == ['verify']:
        verify()
    else:
        raise SystemExit('Choose check, pilot or verify')
