"""Pilot just the changed material for Noita and Ghost of Tsushima. No output registration."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

import decisions
import revision_windows as windows
from scene_windows import require
from production_scope import excluded
from series import D, P, Q, W, O, R, disk, guard, read, reserve, sha

PROJECT=R/decisions.unity
EDITOR=PROJECT/'Assets/Editor'
SHADER='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
PROPS={
    115:('08060ac659b6f68d264fcf22f10e01d4865f86893351c4dab7364f91c7410918',
         'ed21b668da91cca570dc4d493193954f84fe0950c7cf3392dfd8a08ff1f256a9'),
    116:('e11c1913952d4d75c3832becaa2403f559b57ecc3115f6f27fc3ebaa66db6ea2',
         'fc54b8eeed30c349e6988aedccb52904269a4c4902f45fb010c495581a73573a')}
ENTRY={
    115:('drop115','DROP115_KEY','Yamyam115.Drop115.Run'),
    116:('field116-v2','REED116_V2_KEY','Yamyam116V2.ReedLab116V2.Run')}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def inputs(n,spec,prop):
    if n==115:
        import drop115
        data=drop115.prepare()
        code={'Hourglass115.cs':(P/'Hourglass115.cs.txt').read_bytes(),
              'Drop115.cs':data['source'].encode('utf8')}
        config={'.txt':data['settings'].encode(),'.jsonl':data['score'].encode()}
        require(data['count']==54,'Changed D12 test count')
        libs=['drop115.py','SandLab115.cs.txt','Drop115.cs.txt','test_drop115.py','hourglass115.py']
        shots=['D12']
    else:
        import field116_v2 as model
        from pilot116 import wind
        names=['ReedGeometry116V2.cs','ReedLab116V2.cs','ReedWind116V2.shader']
        code={name:(P/(name+'.txt')).read_bytes() for name in names}
        libs=['field116_v2.py','test_field116_v2.py','score116.py','reeds116.py','pilot116.py']
        shots=list(model.CHANGES)
        require(set(shots)=={'D1','D3','D5','D9','D11','D12'},'Changed field scope')
        rows=[r for r in model.pilot_packets() if r['shot'] in shots]
        cues={e['shot']:e['cues'] for e in spec['experiments']}
        require(all(r['cueIds']==cues[r['shot']] for r in rows),'Remap revised cues')
        require({r['shot'] for r in rows}==set(shots),'Missing plot')
        config={'.txt':(prop+'\n').encode(),'.f32':wind(),
                '.jsonl':b''.join((json.dumps(r,allow_nan=False,separators=(',',':'))+'\n').encode() for r in rows)}
    require(config['.txt']==(prop+'\n').encode(),'Different shared prop')
    return code,config,libs,shots

def prepare(n):
    disk()
    draft=P/f'drafts/{n}-revision-20261230.json'
    require(n in ENTRY and sha(draft)==windows.DRAFT[n] and sha(P/'queue.json')==windows.QUEUE
            and n in read(O/'status.json')['remaining'] and n not in excluded()
            and not any(path.exists() for path in (P/f'delivery/{n}.json',O/str(n),P/f'plans/{n}.json')),
            'Review the current catalog')
    plan=read(draft)
    require(plan['localReviewOnly'] and not plan['scriptLocked'] and not plan['humanApproved'] and
            not plan['publicUseConfirmed'] and not plan['finalCapture'],'Only unfinished local experiments')
    env=decisions.inventory()
    checks=decisions.check(n,plan,env)
    prop,meta=plan['assetSelection']['inputs']
    require(plan['assetSelection']['active']==[prop] and meta==prop+'.meta' and
            all(t['inputsFound'] and prop in t['assets'] and t['engine']=='Unity' for t in checks)
            and env['Unity']['version']=='6000.6.0f1','Project, model or Unity changed')
    asset=Path(prop).relative_to(decisions.unity)
    require(asset.parts[:3]==('Assets','ThirdParty','YamyamAssetLibrary') and
            (sha(R/prop),sha(R/meta))==PROPS[n] and sha(EDITOR/'DevSpatial.shader')==SHADER,'Asset changed')
    code,settings,libs,shots=inputs(n,plan,asset.as_posix())
    existing={name:sha(EDITOR/name) for name in code if (EDITOR/name).exists()}
    require(all(existing[name]==digest(code[name]) for name in existing),'Conflicting shared editor sources')
    cfg=dict(n=n,plan=sha(draft),reference=sha(windows.REVIEW),entry=list(ENTRY[n]),engine=env['Unity'],
             asset=prop,assetSha=list(PROPS[n]),shader=SHADER,localReviewOnly=True,shots=shots,
             sources={k:sha(P/k) for k in libs+['revision_pilots.py','revision_windows.py']},
             code={k:digest(data) for k,data in code.items()},settings={k:digest(data) for k,data in settings.items()},
             count=len(settings['.jsonl'].splitlines()),humanApproved=False,finalCapture=False,uploaded=False)
    key=digest(json.dumps(cfg,sort_keys=True,allow_nan=False).encode())[:16]
    return key,cfg,code,settings

def job_dir(n,key):
    folder=W/(ENTRY[n][0]+'-'+key)
    require(folder.resolve()==D.resolve()/'work'/folder.name,'Moved pilot path')
    return folder

def ready(g,worker):
    windows.active(g)
    require(read(W/'worker.json')==worker and
            all(not (W/name).exists() for name in ('continue-corners130.json','verify113-follow.json')),
            'Prior job changed')

def capture(n,expected):
    key,cfg,code,settings=prepare(n)
    require(expected==key,'Edited input')
    folder=job_dir(n,key)
    attempt=Q/str(n)/(folder.name+'-attempt.json')
    g=guard()
    require(not g.LEASE.exists() and not g.busy_reason(),'No free resource window')
    with reserve('pilot-'+folder.name):
        worker=read(W/'worker.json')
        ready(g,worker)
        require(not list(W.glob(folder.name+'*')) and not attempt.exists(),'Inspect prior launch')
        require(prepare(n)[1]==cfg,'Changed configuration')
        cache=json.loads(subprocess.check_output(
            ['node','scripts/production-storage.cjs','--job',P.name,'v1'],cwd=R))['unityGiCache']
        require(Path(cache).resolve().is_relative_to(D.resolve()),'Cache outside job')
        ready(g,worker)
        for k,raw in code.items():
            file=EDITOR/k
            require(file.resolve()==EDITOR.resolve()/k,'Unexpected editor path')
            if not file.exists():
                with file.open('xb') as out:out.write(raw)
            require(sha(file)==cfg['code'][k],'Editor source differs')
        for ext,raw in settings.items():
            file=folder.with_suffix(ext)
            with file.open('xb') as out:out.write(raw)
            require(sha(file)==cfg['settings'][ext],'Pilot input differs')
        ready(g,worker)
        windows.save_new(attempt,cfg)
        _,variable,entry=ENTRY[n]
        cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(PROJECT),
             '-executeMethod',entry,'-giCustomCacheLocation',cache,'-logFile',str(folder.with_suffix('.log'))]
        proc=subprocess.Popen(cmd,env=dict(os.environ,**{variable:key}),cwd=R,stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            child=g.identity(proc.pid)
            windows.save_new(Q/str(n)/(folder.name+'-child.json'),dict(
                pid=proc.pid,created=child['createTime'],launch=sha(attempt)))
        finally:
            rc=proc.wait()
        require(rc==0 and (folder/'done.txt').read_text('utf8').strip()==
                f"{cfg['engine']['version']} {cfg['count']}",'Check Unity exit and trial receipt')
        require(len(list(folder.glob('*.png')))==cfg['count'] and (folder/'trace.jsonl').stat().st_size>0,
                'Missing captured data')
        print(folder.name,'pilot only',cfg['count'],sha(folder/'trace.jsonl'))

if __name__=='__main__':
    args=sys.argv[1:]
    if len(args)==1:
        key,cfg,_,_=prepare(int(args[0]))
        print(key,cfg['entry'][2],cfg['count'],cfg['shots'])
    elif len(args)==3 and args[1]=='--capture':
        capture(int(args[0]),args[2])
    else:raise SystemExit('Episode number, optionally --capture with the inspected key')
