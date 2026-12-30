"""Missing native views for the four revised 121–124 lessons. Preview before --capture N KEY."""
import importlib
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys

import decisions
import revision_pilots as native
from scene_windows import require
from series import D, P, Q, R, W, read, sha

PILOT = dict(enumerate(["marble121-v2-b4f491e31800acdc","railway122-e068818a80937da5","passage123-dc284ab97585b162","rail124-v2-0d9c5939118fe089"], 121))
OTHER = {
    121:'f695fec7182b48999b29400ec1a5971d4dded7b44cc0be6c3a99838ff9033dd5',
    122:'b13e4e155aceb5efcce3f330a14aaefac389a44bb9b6223e0c82142eecf78b44',
    123:'2ae0283c5b7739ac7030c76fc41687343a9c8cf1b454c86feea1513660119f73',
    124:'69f956c64648cdf9de2f4390bd1154ace01d9b44d98193cd298a4574572bd765'}
ENTRY = {
    121:('MARBLE121_V2_KEY','Yamyam121.Marble121.RunV2',533,1),
    122:('RAILWAY122_KEY','Yamyam122.Railway122.Run',722,2),
    123:('PASSAGE123_KEY','Yamyam123.PassageLab123.Run',2042,2),
    124:('RAIL124_V2_KEY','Yamyam124.Rail124.RunV2',1298,1)}
MODELS = {121:'tickets121',122:'platform122',123:'passage123',124:'sweep124'}
DEMOS = {121:17,122:18,123:17,124:17}
DRIVER = P/'capture_studies.py'
PIN = 'a803e23577aebc5beefb93398369445af64b6165cdae5c3ba75c602bc281b13d'


def states(plan, views, pilot_count, count):
    """Map each camera sample back to all its editorial references."""
    rows = plan['bindings']
    spans = plan.get('nativeRanges',{i:[i,0,61] for i in views})
    todo = plan['toFilm']
    require(len(todo)==count and set(rows)==set(spans),'Missing shots or cues')
    route = {}
    for cue,(i,a,b) in spans.items():
        require(i in views and 0<=a<b<=61 and len(rows[cue])==b-a,'Cue coverage')
        for t,(source,index) in enumerate(rows[cue],a):
            require((i,t) not in route and source in ('pilot','missing') and type(index) is int
                    and 0<=index<(pilot_count if source=='pilot' else count),'Overlapping tick or invalid binding')
            route[i,t] = (source,index)
    require(len(route)==len(views)*61 and all(route[tuple(p)]==('missing',j) for j,p in enumerate(todo)),
            'Pilot selected again, unreachable pose or missing native tick')
    return route


def score(n, plan, module, folder, count):
    timeline = module.score
    route = states(plan,timeline.VIEWS,count,ENTRY[n][2])
    build = timeline.scene if n==123 else timeline.pose
    pilot = [json.loads(b) for b in folder.with_suffix('.jsonl').read_bytes().splitlines()]
    require(len(pilot)==count,'Pilot position count')
    todo = [build(*p) for p in plan['toFilm']]
    keys = {'pilot':[module.key(s) for s in pilot], 'missing':[module.key(s) for s in todo]}
    for (i,t),(source,j) in route.items():
        pose = build(i,t)
        require((pose['id'],pose['tick'],pose['view'])==(i,t,timeline.VIEWS[i])
                and module.key(pose)==keys[source][j],'Cue points to another physical state')
    # The first overhead projection checks the sign of the vertical axis in RunV2.
    # The control is excluded from every editorial binding.
    if n==124:
        require(route[4,0]==('pilot',0) and pilot[0]==build(4,0),'Axis calibration changed')
        todo.insert(0,pilot[0])
    return b''.join(worker.compact(s)+b'\n' for s in todo)


def experiments(n,path,cfg):
    env = decisions.inventory()
    draft = read(path)
    if n>=123:
        base = read(P/draft['base'])
        require(draft['baseSha256']==cfg['plan']==sha(P/draft['base']),'Different demonstration basis')
        # The split explanation at 62–64 has a single physical demonstration.
        # Derive the cue list from the new shot assignments, retaining the engine test.
        draft = {**base,**draft}
        for demo in draft['experiments']:
            demo['cues'] = [s['id'] for s in draft['lines'] if s['shot']==demo['shot']]
    demos = decisions.check(n,draft,env)
    require(len(demos)==DEMOS[n] and env['Unity']==cfg['engine'] and env['Unity']['installed']
            and env['Unity']['version']=='6000.6.0f1' and all(
                d['engine']=='Unity' and d['inputsFound'] and set(d['assets'])<=cfg['assets'].keys()
                for d in demos),'Different cameras, project assets or engine')
    for name,pin in cfg['unity'].items():
        root = P/'revision121' if n==121 and '_v2.' in name else P
        require(sha(root/(name+'.txt'))==sha(native.EDITOR/name)==pin,'Check installed '+name)
    require(sha(native.EDITOR/'DevSpatial.shader')==native.SHADER and
            all(sha(R/k)==pin for k,pin in cfg['assets'].items()),'Shader or asset changed')


def prepare(n):
    worker.scope(n)
    module = importlib.import_module(f'prep{n}')
    plan = module.plan()
    path = P/'drafts'/(f'{n}-revision-20261231.json' if n<123 else f'{n}-lesson-v2.json')
    stem = PILOT[n]
    root,folder = Q/str(n),W/stem
    proof = root/(stem+'-check.json')
    require(sha(proof)==plan['pilot'] and sha(path)==plan.get('draft',plan.get('plan')),'Wrong source')
    doc = read(proof)
    cfg = doc['inputs']
    total = cfg['count']
    require(not doc['flags'] and Path(doc['capture'])==folder and folder.resolve()==D.resolve()/'work'/stem
            and set(doc['frames'])=={f'{j:05}.png' for j in range(total)}
            and read(root/(stem+'-attempt.json'))==cfg and sha(folder.with_suffix('.txt'))==cfg['settings']
            and sha(folder.with_suffix('.jsonl'))==cfg['score']
            and sha(P/f'score{n}.py')==(cfg['support']['score122.py'] if n==122 else cfg['timeline'])
            and sha(P/(MODELS[n]+'.py'))==cfg['model']
            and all(sha(P/k)==v for k,v in cfg.get('support',{}).items()),'Pilot inputs changed')
    experiments(n,path,cfg)
    settings = {'.txt':folder.with_suffix('.txt').read_bytes(), '.jsonl':score(n,plan,module,folder,total)}
    if n==122:
        files = {'geometry.txt':doc['geometry'],'trace.jsonl':doc['trace']}
    elif n==123:
        require(sha(folder.with_suffix('.map'))==cfg['routeMap'],'Map changed')
        settings['.map'] = folder.with_suffix('.map').read_bytes()
        files = {'mesh.json':doc['mesh'],'metrics.json':doc['measured'],'trace.jsonl':doc['trace']}
    else:
        files = dict(doc['native'])
    require(all(sha(folder/k)==v for k,v in files.items()),'Native evidence changed')
    files.pop('trace.jsonl')
    off = int(n==124)
    sources = [Path(__file__).name,DRIVER.name,f'prep{n}.py','revision_pilots.py','series.py',
               'scene_windows.py','revision_windows.py','production_scope.py','decisions.py']
    spec = dict(n=n,draft=sha(path),pilot=sha(proof),sibling=OTHER[n],entry=list(ENTRY[n]),engine=cfg['engine'],
                count=ENTRY[n][2]+off,missingOffset=off,settings={k:native.digest(v) for k,v in settings.items()},
                checks=files,source={k:sha(P/k) for k in sources},route=native.digest(worker.compact(plan['bindings'])),
                voiceTimed=False,localReviewOnly=True,humanApproved=False,uploaded=False,visualReview=False)
    return native.digest(worker.compact(spec))[:16],spec,settings,doc['frames']

def check_trace(n, rows, traces):
    stride = ENTRY[n][3]
    require(len(traces)==len(rows)*stride,'Wrong camera count')
    for j,trace in enumerate(traces):
        frame,side = divmod(j,stride)
        pose = rows[frame]
        require(all(pose[k]==trace[k] for k in ('id','view','tick')) and
                ((trace['frame'],trace['panel'])==(frame,side) if stride==2 else trace['serial']==frame),
                f'Camera or time mismatch at row {j}')


def inventory(folder,spec):
    n,count = spec['n'],spec['count']
    require(count==ENTRY[n][2]+int(n==124) and spec['missingOffset']==int(n==124)
            and folder.resolve()==D.resolve()/'work'/folder.name
            and (folder/'done.txt').read_text('utf-8-sig').strip()==f'6000.6.0f1 {count}'
            and sorted(p.name for p in folder.glob('*.png'))==[f'{i:05}.png' for i in range(count)]
            and all(sha(folder/k)==v for k,v in spec['checks'].items())
            and all(sha(folder.with_suffix(ext))==v for ext,v in spec['settings'].items()),'Check native files')
    lines = (folder/'trace.jsonl').read_text('utf-8-sig').splitlines()
    rows = [json.loads(x) for x in folder.with_suffix('.jsonl').read_bytes().splitlines()]
    require(len(rows)==count,'Score count')
    check_trace(n,rows,[json.loads(x) for x in lines])
    if n==124:
        pilot = W/PILOT[n]
        require(sha(folder/'00000.png')==sha(pilot/'00000.png') and
                lines[0]==(pilot/'trace.jsonl').read_text('utf-8-sig').splitlines()[0],'Axis image differs')


def driver():
    # Retain the reviewed reservation, hashing and process lifecycle. Bind a private
    # module instance so the original 117–120 namespace and fingerprints stay intact.
    require(__debug__ and sha(DRIVER)==PIN,'Recheck native runner')
    spec = spec_from_file_location('_supplemental_labs',DRIVER)
    instance = module_from_spec(spec)
    spec.loader.exec_module(instance)
    instance.PILOT,instance.OTHER = PILOT,OTHER
    instance.prepare,instance.inventory = prepare,inventory
    return instance


worker = driver()
if __name__=='__main__':
    if len(sys.argv)==1 or (len(sys.argv)==3 and sys.argv[1]=='--preview'):
        for n in PILOT if len(sys.argv)==1 else [int(sys.argv[2])]:
            key,spec,_,pilot = prepare(n)
            worker.fresh(n)
            print(n,key,'pilot',len(pilot),'new',ENTRY[n][2],'control',spec['missingOffset'],flush=True)
    elif len(sys.argv)==4 and sys.argv[1]=='--capture':
        worker.capture(int(sys.argv[2]),sys.argv[3])
    else:
        raise SystemExit('Preview, then --capture N KEY for 121–124')
