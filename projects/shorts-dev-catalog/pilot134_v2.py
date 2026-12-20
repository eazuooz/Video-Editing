"""Restore the missing screen-to-world X offset, preserving the original 134 trial."""
from pathlib import Path
import json
import os
import subprocess
import sys

import pilot134 as first
from pilot134 import checks,guide,score,model
from native_square import digest,editor,lines,record,verify,write_once
from decisions import unity
from series import P,Q,R,D,W,guard,read,reserve,sha

PREFIX='press134'
OLD='press134-5b3c023e39e9b4b8'
REPORT=Q/'134'/(OLD+'-check.json')
PINS={
    'pilot134.py':'ef04de9476a3991bc3b809427e14be04e4bb1a3afd51010866fe240fb765feac',
    'native_square.py':'943026b5e09f93f340bc62e04a2891aa2247bb6a3399b68739cac18fca753fe3',
    'Press134.cs.txt':'ddb64ab6959a5c7d234384124371637f90a15290da2d760a75b7ef50523a5dc2',
    'Pilot134.cs.txt':'27cea4847313ceed278d68bf6a110b60d7fbe27f4d4169d5f006a5b5ce23d267',
}


def prepare():
    if not __debug__ or not all(sha(P/name)==pin for name,pin in PINS.items()):
        raise ValueError('Original printer changed')
    key,cfg,settings,data=first.prepare()
    assert OLD==PREFIX+'-'+key
    assert sha(REPORT)=='82d5a90d87f737269fb8f688e8374f9a02c11a371854798f169a4e4d675ad21a'
    report=read(REPORT)
    assert report['inputs']==cfg and len(report['flags'])==1117
    previous=W/OLD/'trace.jsonl'
    assert sha(previous)=='ad100ad662b529aed66e4280c6e87025a526359178d469f71aa7de2124d982aa'
    for row,pose in zip(lines(previous),score.poses(),strict=True):
        assert row['pose']==pose
        for name,(x,y) in checks.projections(pose).items():
            assert abs(row[name]['x']-x-540)<.001 and abs(row[name]['y']-y)<.001
    active={'Press134.shader':cfg['unity']['Press134.shader']}
    for name in ('Press134','Pilot134'):
        new=name+'V2.cs'
        original=(P/(name+'.cs.txt')).read_text('utf8')
        target=original.replace('Yamyam134','Yamyam134V2')
        if name=='Press134':
            assert target.count('new V(x,0,(540-screenY)/sine)')==1
            target=target.replace('new V(x,0,(540-screenY)/sine)','new V(x-540,0,(540-screenY)/sine)')
        path=P/(new+'.txt')
        assert path.read_text('utf8')==target
        active[new]=sha(path)
    cfg=dict(cfg,unity=active,driver=sha(Path(__file__)),original=sha(REPORT),originalDriver=PINS['pilot134.py'])
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


def capture(n,prefix,prepare):
    root=Q/str(n)
    key,cfg,settings,data = prepare()
    if not __debug__ or not prefix.isalnum() or not prefix.endswith(str(n)):
        raise ValueError('Invalid pilot prefix or disabled checks')
    if any(Path(name).name!=name or not name.endswith(('.shader','.cs')) for name in cfg['unity']):
        raise ValueError('Only stage named editor files')
    folder = W/(prefix+'-'+key)
    attempt = root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        return
    g = guard()
    ticket = g.SingleWorker(W/(prefix+'-worker.json'))
    ticket.acquire()
    try:
        with reserve(prefix+'-pilot-v2'):
            assert not (R/unity/'Temp/UnityLockfile').exists() and not (W/'observe100-session.json').exists()
            if list(W.glob(folder.name+'*')) or attempt.exists():
                raise FileExistsError('Inspect prior capture '+folder.name)
            assert prepare()[1]==cfg
            cache = json.loads(subprocess.check_output(
                ['node','scripts/production-storage.cjs','--job',P.name,'v1'],cwd=R))['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            for name in cfg['unity']:
                path = editor/name
                if path.exists() and sha(path)!=cfg['unity'][name]:
                    raise FileExistsError('Different staged script '+str(path))
            for name in cfg['unity']:
                source = (P/(name+'.txt')).read_bytes()
                assert digest(source)==cfg['unity'][name]
                write_once(editor/name,source)
            write_once(folder.with_suffix('.txt'),settings)
            write_once(folder.with_suffix('.jsonl'),data)
            record(attempt,cfg)
            log = folder.with_suffix('.log')
            cmd = [cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),
                   '-executeMethod','Yamyam134V2.Pilot134.Run','-giCustomCacheLocation',cache,
                   '-logFile',str(log)]
            print(prefix+' pilot',cfg['count'],folder,flush=True)
            proc = subprocess.Popen(cmd,env={**os.environ,prefix.upper()+'_KEY':key},cwd=R,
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


if __name__=='__main__':
    if sys.argv[1:]==['check']:
        key,cfg,_,_=prepare()
        print('CPU only',key,cfg['count'],cfg['engine']['version'])
    elif sys.argv[1:] in (['pilot'],['verify']):
        if sys.argv[1:]==['pilot']:
            capture(134,PREFIX,prepare)
        with reserve('press134-verify-v2'):
            verify(134,PREFIX,prepare,score,guide,checks,model.report())
    else:
        raise SystemExit('Choose check, pilot or verify')
