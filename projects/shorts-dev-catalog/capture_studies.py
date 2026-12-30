"""Complete four native studies using only missing states. Default is text-only.
Run --capture N KEY once per approved score. A score does not select game clips.
"""
import json
import os
from pathlib import Path
import subprocess
import sys

import decisions
import prep118
import prep120
import revision_pilots as native
from production_scope import excluded, production_order
from revision_windows import save_new
from scene_windows import require
from series import D, R, P, W, Q, O, guard, disk, read, reserve, sha, approved


# Pilot identifiers refer only to the catalog. The sibling is never a source of frames.
PILOT = {118: 'desk118-v2-4a6c5f42f6da7450', 120: 'token120-8ed76d75caea7771'}
PILOT.update({117:'exposure117-v3-f01d932f99eff297',119:'impact119v3-1802c4f145d92800'})
PROOF = {
    117: '83ce9e40ac95feefb1f23b60b676188901e5a88b43e719583e528f83f0d511a7',
    119: '1f38e8565eae9043fcf96a97696ff05080895902b3bad29c6728cf7452f62fbf',
    118: 'f08e88725020c17d5dcd9f4d0eff4d0583faaa1c5d71edc185af104dc3a9d06d',
    120: 'ff482ae30f04d518957053ea02af33de62f5e8c7a09de56e1a69ad7878d5a01d'}
OTHER = {
    117: '5d756df9b95aee2b95b40a66c595d35ecf26063c6ff124a97ee226279e392838',
    119: '3f220f57e65c3f2a8214fb753a9bc28d0fd885558491912afa949e5a8254984c',
    118: '04f1458823e12537bf7b25834f40072d57501f053cc2718a92a2ef9f37e76920',
    120: 'f1398d0fe87715c7c6d45982050fde53de08872e13c2ffe6dfbdcb5ff80a2fba'}
ENTRY = {
    117: ('EXPOSURE117_V3_KEY', 'Yamyam117.Exposure117.RunV3', 960, None),
    119: ('IMPACT119V3_KEY', 'Yamyam119V3.ImpactLab119V3.Run', 1169, 4),
    118: ('DESK118_V2_KEY', 'Yamyam118.Desk118.RunV2', 698, 1),
    120: ('TOKEN120_KEY', 'Yamyam120.TokenLab120.Run', 746, 2)}


def compact(value):
    return json.dumps(value,sort_keys=True,allow_nan=False,separators=(',',':')).encode()


def scope(n):
    status = read(O/'status.json')
    require(__debug__ and n in PILOT and n not in excluded()
            and n in status['remaining'] == production_order(status['newReady'])
            and sha(P.parent/f'shorts-dev-claude/records/{n}.json') == OTHER[n]
            and not any(p.exists() for p in (P/f'delivery/{n}.json', O/str(n), W/'remaining98.stop')),
            'Scope or recorded sibling changed')


def proposal(n):
    require(n in (118,120),'Use the motion proposal')
    if n == 118:
        data = prep118.plan()
        d = read(P/'drafts/118-lesson-v2.json')
        lesson = dict(read(P/d['base']),lines=d['lines'],title=d['title'])
        return data, lesson, prep118.desk, prep118.desk.ink
    return prep120.plan(), read(P/'drafts/120-lesson-v3.json'), prep120.score, prep120.model


def score(n, plan, timeline, pilot):
    todo = plan['toFilm']
    mapping = plan['bindings']
    count, stride = ENTRY[n][2:]
    require(len(todo)==count and set(mapping)==set(timeline.VIEWS) and
            len({tuple(row) for row in todo})==count,'Missing or repeated poses')
    used = {key for steps in mapping.values() for key in steps}
    require(all(k in ('pilot','missing') and type(j) is int and 0<=j<(pilot if k=='pilot' else count)
                for k,j in used) and {j for k,j in used if k=='missing'}==set(range(count)),
            'Unreachable pose or invalid serial')
    out = bytearray()
    for j,(i,t) in enumerate(todo):
        require(0<=t<len(mapping[i]) and mapping[i][t]==('missing',j),'Pose was already filmed')
        for side in range(stride):
            pose = timeline.pose(i,t) if n==118 else timeline.scene(i,t,side)
            require((pose['id'],pose['tick'],pose['view'],pose.get('panel',0))==
                    (i,t,timeline.VIEWS[i],side),'Panel order')
            out.extend(compact(pose)+b'\n')
    return bytes(out)


def prepare(n):
    scope(n)
    trial = Q/str(n)/(PILOT[n]+'-check.json')
    require(sha(trial)==PROOF[n], 'Different pilot')
    doc = read(trial)
    folder = W/PILOT[n]
    cfg = doc['inputs']
    require(not doc['flags'] and Path(doc['capture'])==folder and folder.resolve()==D.resolve()/'work'/folder.name
            and cfg==read(Q/str(n)/(folder.name+'-attempt.json')) and
            sha(folder/'trace.jsonl')==(doc['native'] if n==119 else doc)[('trace.jsonl' if n==119 else 'trace')]
            and sha(folder.with_suffix('.txt'))==cfg['settings']
            and sha(folder.with_suffix('.jsonl'))==cfg['score'] and len(doc['frames'])==cfg['count'],
            'Pilot trace, score or settings changed')
    if n in (117,119):
        import motion_scores
        plan,lesson,settings,extra,helpers = motion_scores.prepare(n,folder,doc)
    else:
        plan,lesson,timeline,model = proposal(n)
        require(sha(Path(timeline.__file__))==cfg['timeline'] and sha(Path(model.__file__))==cfg['model'],
                'Timeline or model changed')
        helpers = [f'prep{n}.py']
        rows = score(n,plan,timeline,cfg['count'])
        extra = ({'geometry.csv':doc['geometry'],'axis.json':doc['axisSha']} if n==118
                 else {'mesh.json':doc['mesh']})
        settings = {'.txt':folder.with_suffix('.txt').read_bytes(), '.jsonl':rows}
    env = decisions.inventory()
    demos = decisions.check(n,lesson,env)
    scripts = P/'revision119v3' if n==119 else P
    require(env['Unity']==cfg['engine'] and env['Unity']['installed'] and env['Unity']['version']=='6000.6.0f1'
            and len(demos)=={117:16,118:15,119:15,120:17}[n]
            and all(d['engine']=='Unity' and d['inputsFound'] and set(d['assets'])<=set(cfg['assets']) for d in demos)
            and all(sha(R/k)==v for k,v in cfg['assets'].items())
            and all(sha(scripts/(k+'.txt'))==sha(native.EDITOR/k)==v for k,v in cfg['unity'].items())
            and sha(native.EDITOR/'DevSpatial.shader')==native.SHADER,
            'Compare Unity, timeline, installed editor scripts and assets')
    # RunV2 calibrates the orientation of both papers from its very first shot.
    # This control is checked against the pilot and never enters the cut.
    offset = 1 if n==118 else 0
    if offset:
        first = timeline.pose(3,0)
        require(first['stack']==0 and plan['bindings'][3][0]==('pilot',0) and
                first==json.loads(folder.with_suffix('.jsonl').read_bytes().splitlines()[0]),'Desk calibration')
        settings['.jsonl'] = compact(first)+b'\n'+settings['.jsonl']
    sources = [Path(__file__).name,*helpers,'series.py','decisions.py','production_scope.py',
               'revision_windows.py','revision_pilots.py']
    require(all(sha(folder/k)==v for k,v in extra.items()),'Calibration changed')
    spec = dict(n=n,draft=plan['draft'],pilot=PROOF[n],sibling=OTHER[n],engine=cfg['engine'],
                entry=list(ENTRY[n]),missingOffset=offset,count=ENTRY[n][2]+offset,
                checks=extra,source={p:sha(P/p) for p in sources},
                settings={k:native.digest(v) for k,v in settings.items()},
                route=native.digest(compact(plan['bindings'])),voiceTimed=False,localReviewOnly=True,
                humanApproved=False,uploaded=False,visualReview=False)
    return native.digest(compact(spec))[:16],spec,settings,doc['frames']


def fresh(n):
    prefix = PILOT[n][:-16]
    for path,rel in [(W,'work'),(Q/str(n),f'review/{n}')]:
        require(path.resolve()==D.resolve()/rel,'Unexpected capture folder')
        for entry in path.glob(prefix+'*'):
            require(entry.name.startswith(PILOT[n]) or entry.name==prefix+'worker.guard',
                    'Inspect the existing launch '+entry.name)


def ready(g,worker):
    native.ready(g,worker)
    require(approved.headroom()[0]>=8192 and not any(
        (p.info['name'] or '').lower().startswith('unrealeditor') for p in g.psutil.process_iter(['name']))
        and not any((D.parents[1]/'shorts-dev-claude/v1/work').glob('*worker.json')),
        'Foreign job or insufficient capacity')


def inventory(folder,spec):
    n = spec['n']
    count,stride = spec['count'],spec['entry'][3]
    require(spec['missingOffset']==int(n==118) and count==spec['entry'][2]+spec['missingOffset'],
            'Wrong first missing pose')
    if n==118:
        pilot = W/PILOT[n]
        require(sha(folder/'00000.png')==sha(pilot/'00000.png') and
                (folder/'trace.jsonl').read_bytes().splitlines()[0]==(pilot/'trace.jsonl').read_bytes().splitlines()[0],
                'Calibrated drawing differs from the pilot')
    require(folder.resolve()==D.resolve()/'work'/folder.name and
            (folder/'done.txt').read_text('utf-8-sig').strip()==f'6000.6.0f1 {count}' and
            sorted(p.name for p in folder.glob('*.png'))==[f'{i:05}.png' for i in range(count)]
            and all(sha(folder/name)==v for name,v in spec['checks'].items())
            and all(sha(folder.with_suffix(ext))==v for ext,v in spec['settings'].items()),'Check calibration or count')
    lines = (folder/'trace.jsonl').read_text('utf-8-sig').splitlines()
    if n in (117,119):
        import motion_scores
        motion_scores.verify(n,folder,lines)
        return
    require(len(lines)==count*stride,'Trace length')
    for j,(raw,proof) in enumerate(zip(folder.with_suffix('.jsonl').read_bytes().splitlines(),lines,strict=True)):
        row,trace = json.loads(raw),json.loads(proof)
        require(all(row[k]==trace[k] for k in ('id','tick','view')) and
                (trace['serial']==j if n==118 else (trace['frame'],trace['panel'])==divmod(j,2)),
                f'Missing or swapped panel at trace {j}')


def capture(n,expected):
    disk()
    key,spec,settings,originals = prepare(n)
    require(expected==key,'Confirm current proposal key')
    fresh(n)
    root = Q/str(n)
    folder = W/(PILOT[n][:-16]+key)
    attempt,child,exit_file = [root/(folder.name+'-'+t+'.json') for t in ('attempt','child','exit')]
    g = guard()
    require(not g.LEASE.exists() and not g.busy_reason() and not any(W.glob('*worker.json'))
            and not any(W.glob('*-wait.json')) and not (native.PROJECT/'Temp/UnityLockfile').exists(),'Busy')
    with reserve('capture-'+folder.name):
        worker = read(W/'worker.json')
        for j,(name,pin) in enumerate(originals.items()):
            if j%64==0:
                ready(g,worker)
            file = W/PILOT[n]/name
            require(file.resolve()==D.resolve()/'work'/PILOT[n]/name and sha(file)==pin,'Changed reuse '+name)
        cache = json.loads(subprocess.check_output(
            ['node','scripts/production-storage.cjs','--job',P.name,'v1'],cwd=R))['unityGiCache']
        require(Path(cache).resolve().is_relative_to(D.resolve()) and prepare(n)[1]==spec,'Cache or request changed')
        ready(g,worker)
        fresh(n)
        save_new(attempt,spec)
        for ext,content in settings.items():
            path = folder.with_suffix(ext)
            with path.open('xb') as f:
                f.write(content)
            require(sha(path)==spec['settings'][ext],'Partial score')
        variable,entry,missing,_ = spec['entry']
        cmd = [spec['engine']['editor'],'-batchmode','-quit','-projectPath',str(native.PROJECT),
               '-executeMethod',entry,'-giCustomCacheLocation',cache,'-logFile',str(folder.with_suffix('.log'))]
        ready(g,worker)
        proc = subprocess.Popen(cmd,cwd=R,env=dict(os.environ,**{variable:key}),
                                stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            save_new(child,dict(pid=proc.pid,created=g.identity(proc.pid)['createTime'],launch=sha(attempt)))
        finally:
            rc = proc.wait()
        require(rc==0,'Check Unity exit and log')
        inventory(folder,spec)
        save_new(exit_file,dict(exitCode=rc,count=spec['count'],newStates=missing,child=sha(child),pilotImagesVerified=len(originals),
                                trace=sha(folder/'trace.jsonl'),nativeAuditPending=True))
        print(n,folder.name,sha(exit_file),'inventory only')


if __name__=='__main__':
    if len(sys.argv)==1:
        for n in PILOT:
            key,spec,_,originals = prepare(n)
            fresh(n)
            print(n,key,'pilot',len(originals),'new',spec['entry'][2],'total',spec['count'],spec['settings']['.jsonl'],flush=True)
    elif len(sys.argv)==4 and sys.argv[1]=='--capture':
        capture(int(sys.argv[2]),sys.argv[3])
    else:
        raise SystemExit('Inspect or --capture N KEY for 117 through 120')
