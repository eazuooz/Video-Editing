"""069. Validate native rig contact and image coordinates against the drill clock."""
from decisions import *
import score069
from PIL import Image, ImageDraw
import csv,math
editor=R/unity/'Assets/Editor'
root=Q/'069'
file='CatalogCatch069.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def probe_rows():
    points=[(3,0),(4,30),(5,60),(6,60),(12,60),(14,60),(17,60),(18,60),
            (23,60),(24,60),(28,60),(29,60),(33,14),(33,15),(34,58),
            (37,60),(38,60),(39,60),(43,60),(47,0),(47,30),(47,60),
            (49,60),(51,60),(52,30),(53,60),(57,60),(63,30),(64,60),(67,60)]
    return [score069.pose(i,t) for i,t in points]


def pilot_rows():
    return list(score069.testposes())

def inputs(kind,rows,src):
    assert kind in ('probe','pilot','full') and src==file+'.txt'
    draft=P/'drafts/069-pilot.json'
    meta=P/'trials/069-input.json'
    assert sha(meta)=='89e97bf7c908c3ede4d4686a1028b7d6204ddadd4e203bf43f98212f917c246c'
    a=read(meta)
    assert sha(draft)==a['plan']
    assert all(sha(P/name)==pin for name,pin in a['inputPins'].items())
    if kind in ('pilot','probe'):
        assert (pilot_rows() if kind=='pilot' else probe_rows())==rows and sha(planpath(69))==sha(draft)
    else:
        assert sha(planpath(69))==read(P/'trials/069-voice-gate.json')['plan']
    assert sha(root/a['closeups'])==a['closeupSha']
    assert all(sha(R/(name+'.meta'))==pin for name,pin in a['meta'].items())
    framing=a
    ref=read(P/'trials/069-reference-listening.json')
    assert sha(root/'reference-survey.json')==ref['survey'] and ref['fullAudioReviewedByAssistant']
    math=P/'catch069.py'
    media=read(P/'trials/069-game-study.json')['source']
    win=root/a['sourceStudy']
    assert sha(win)==a['studySha'] and read(win)['source']==media['sha256']
    p=read(planpath(69))
    assert p['clip']==media['id']=='8_5rN5jNrFw'
    assert sha(D/'game'/media['id']/media['name'])==media['sha256']
    assert check(69,p,inventory(),kind=='full')==framing['checks']
    assert read(O/'status.json')['remaining'][0]==69 and not (P/'delivery/069.json').exists()
    assert not (root/'pass-1.json').exists()
    assets={};paths=[]
    rig=a['assets'].copy()
    for asset,fingerprint in rig.items():
        assert sha(R/asset)==fingerprint
        paths.append(asset.split('unity/VideoEditing/')[1])
        for name in (asset,asset+'.meta'):assets[name]=sha(R/name)
    selection=read(P/'trials/069-catch-study.json')
    assert rig==selection['assets'] and a['meta']==selection['meta']
    assert len(paths)==2 and len(set(selection['parts']))==10
    fbx,=[p for p in paths if Path(p).name=='Tourist_male.fbx']
    palette,=[p for p in paths if p.endswith('_Palette.png')]
    paths=[fbx,palette,*selection['parts']]
    assert sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    shader=sha(editor/'DevSpatial.shader')
    setup=('\n'.join(paths)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(69)),
             shader=shader,model=sha(math),engine=inventory()['Unity'],
             game=sha(win),motion=sha(P/'score069.py'),settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('catch069-'+key)
    log=folder.with_suffix('.log')
    attempt=root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        assert read(attempt)==cfg and sha(folder.with_suffix('.txt'))==cfg['settings']
        assert sha(folder.with_suffix('.jsonl'))==cfg['score']
        return folder,cfg
    assert not any(p.exists()for p in (folder,log,attempt)), 'Existing start. Read the attempt and log before continuing.'
    assert not any(folder.with_suffix(x).exists() for x in ('.txt','.jsonl'))
    target=editor/file
    g=guard()
    ticket=g.SingleWorker(W/'catch069-worker.json')
    ticket.acquire()
    try:
        with reserve('catch069-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('catch069-*-attempt.json'))
                archive=W/(prev+'.txt')
                if not archive.exists():
                    with archive.open('xb') as f:f.write(target.read_bytes())
                assert sha(archive)==prev==sha(target)
                target.write_bytes(code)
            if not target.exists():
                with target.open('xb') as f:f.write(code)
            assert sha(target)==cfg['source']
            assert inputs(kind,rows,src)[0]==cfg
            store(attempt,cfg)
            for ext,content in [('.txt',settings),('.jsonl',score)]:
                with folder.with_suffix(ext).open('xb') as f:f.write(content)
            cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            print(folder,flush=True)
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogCatch069.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG069_KEY=key,CATALOG069_STAGE='pilot' if kind=='probe' else kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
            try:ticket.update(child=g.identity(proc.pid))
            finally:rc=proc.wait()
            assert rc==0,(rc,log)
        assert sha(target)==cfg['source'] and (folder/'done.txt').exists()
    finally:ticket.close()
    return folder,cfg




from test_score069 import project
POINTS=['ball','goal']+[side+b for side in 'RL' for b in ('Shoulder','Elbow','Wrist','Palm','Hip','Knee','Heel','Toe')]

def at(row,name):
    return tuple(float(row[name+'W'+k]) for k in 'xyz')

def xy(row,name):
    return tuple(float(row[name+k])*902/1080 for k in 'XY')

def validate_points(samples,rows):
    projected=[];errors=[];hands=[];goal=[];feet=[]
    assert len(rows)==len(samples)>0
    for j,(r,s) in enumerate(zip(samples,rows,strict=True)):
        assert int(r['frame'])==j
        for k in ('view','id','tick','clock','visible','linked'):
            assert int(r[k])==s[k],(j,k)
        assert r['status']==s['status']
        errors.append(float(r['error']))
        for name in POINTS:
            p=at(r,name)
            assert all(math.isfinite(x) for x in (*p,*xy(r,name)))
            projected.append(math.dist(project(s,*p),xy(r,name)))
        assert math.dist(at(r,'ball'),[*s['ball'],0])<.00002
        assert math.dist(at(r,'goal'),[.35,s['height'],0])<.00002
        for side,sign in [('R',-1),('L',1)]:
            hands.append(math.dist(at(r,side+'Wrist'),[*s['wrist'],sign*(.145-.026*s['weight'])]))
            feet.append(math.dist(at(r,side+'Heel')[:2],[-.194 if sign<0 else .049,.05225]))
            if s['linked']:
                palm=at(r,side+'Palm')
                goal.append(math.dist(palm,at(r,'ball')))
        for name in (['ball'] if s['visible'] else [])+['RWrist','LWrist']:
            x,y=xy(r,name)
            assert 5<x<897 and 73<y<690,(j,name,x,y)
    stats=dict(centers=len(projected),pixel=max(projected),joint=max(errors),wrist=max(hands),foot=max(feet),
               minFingerBase=min(goal),maxFingerBase=max(goal),linkedFrames=len(goal)//2)
    assert max(projected)<.01 and max(errors)<=.0009 and max(hands)<.001 and max(feet)<.001,stats
    return stats

def validate(folder,cfg,rows):
    path=folder/'trace.csv'
    ver,total=(folder/'done.txt').read_text('utf-8-sig').split()
    assert ver==cfg['engine']['version'] and int(total)==len(rows)==len(list(folder.glob('*.png')))
    assert sha(folder.with_suffix('.jsonl'))==cfg['score']
    assert sha(folder.with_suffix('.txt'))==cfg['settings']
    assert sha(editor/file)==cfg['source']
    log=folder.with_suffix('.log').read_text('utf8',errors='replace')
    assert not re.search(r'(?i)shader error|error CS[0-9]{4}|InvalidOperationException|NullReferenceException|ArgumentException|IndexOutOfRangeException',log)
    samples=list(csv.DictReader(path.read_text('utf-8-sig').splitlines()))
    assert sha(folder/'geometry.txt')==read(P/'trials/069-catch-study.json')['bind']
    stats=validate_points(samples,rows)
    print('Bounds',stats)
    result=dict(config=cfg,folder=folder.name,geometry=sha(folder/'geometry.txt'),trace=sha(path),frames=[sha(folder/f'{i:05}.png')for i in range(len(rows))],stats=stats)
    output=root/(folder.name+'-record.json')
    if not output.exists():store(output,result)
    assert read(output)==result
    print('Native frames',len(rows),len(set(result['frames'])),sha(output),flush=True)
    return result

if __name__=='__main__':
    kind,=sys.argv[1:]
    assert kind in ('probe','pilot')
    rows=probe_rows() if kind=='probe' else pilot_rows()
    folder,cfg=capture(kind,rows)
    validate(folder,cfg,rows)
