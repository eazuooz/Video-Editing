"""Capture the 085 forest spacing experiment."""
from decisions import *
import score085
from PIL import Image, ImageDraw
import csv,math
editor=R/unity/'Assets/Editor'
root=Q/'085'
file='CatalogGrove085.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def probe_rows():
    return [score085.pose(i,j) for i,last in score085.TICKS.items() for j in (last//2,last)]


def pilot_rows():
    return list(score085.testposes())

def inputs(kind,rows,src):
    assert kind in ('probe','pilot','full') and src==file+'.txt'
    draft=P/'drafts/085-pilot.json'
    meta=P/'trials/085-input-v2.json'
    assert sha(meta)=='1ac98f41615a1bc8fcc303bf2d7e66cf34f2b907313de383d825ff133f216375'
    a=read(meta)
    assert sha(draft)==a['plan']
    assert all(sha(P/name)==pin for name,pin in a['inputPins'].items())
    if kind in ('pilot','probe'):
        assert (pilot_rows() if kind=='pilot' else probe_rows())==rows and sha(planpath(85))==sha(draft)
    else:
        assert sha(planpath(85))==read(P/'trials/085-voice-gate.json')['plan']
    assert sha(root/a['closeups'])==a['closeupSha']
    assert all(sha(R/(name+'.meta'))==pin for name,pin in a['meta'].items())
    framing=a
    ref=read(P/'trials/085-reference-listening.json')
    assert sha(root/'reference-survey.json')==ref['survey'] and ref['fullAudioReviewedByAssistant']
    math=P/'orchard085.py'
    media=read(P/'trials/085-game-study.json')['source']
    win=root/a['sourceStudy']
    assert sha(win)==a['studySha'] and read(win)['source']==media['sha256']
    p=read(planpath(85))
    assert p['clip']==media['id']=='n-K89JlUang'
    assert sha(D/'game'/media['id']/media['name'])==media['sha256']
    assert check(85,p,inventory(),kind=='full')==framing['checks']
    assert read(O/'status.json')['remaining'][0]==85 and not (P/'delivery/085.json').exists()
    assert not (root/'pass-1.json').exists()
    assets={};paths=[]
    study=read(P/'drafts/085-shot-study.json')
    assert study['frameAudit']['selected']==936 and study['focusMethod']==sha(P/'focus085.py')
    rig=a['assets'].copy()
    for asset,fingerprint in rig.items():
        assert sha(R/asset)==fingerprint
        paths.append(asset.split('unity/VideoEditing/')[1])
        for name in (asset,asset+'.meta'):assets[name]=sha(R/name)
    selection=read(P/'trials/085-props.json')
    assert list(rig)==selection['selected'] and set(rig)==set(a['meta'])
    assert [Path(x).name for x in paths]==[Path(p['path']).name for p in selection['props']]
    assert sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    shader=sha(editor/'DevSpatial.shader')
    from tree085 import tree
    parts=[]
    for rel,asset in zip(paths,selection['props'],strict=True):
        f=R/asset['path']
        mesh=tree(f)
        data=json.dumps(mesh,separators=(',',':'),allow_nan=False)
        assert digest(data.encode())==asset['mesh'] and f==R/unity/rel
        parts.extend([rel,data])
    setup=('\n'.join(parts)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(85)),
             shader=shader,model=sha(math),route=sha(P/'tree085.py'),engine=inventory()['Unity'],
             game=sha(win),motion=sha(P/'score085.py'),settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('grove085-'+key)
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
    ticket=g.SingleWorker(W/'grove085-worker.json')
    ticket.acquire()
    try:
        with reserve('grove085-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('grove085-*-attempt.json'))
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
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogGrove085.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG085_KEY=key,CATALOG085_STAGE='pilot' if kind=='probe' else kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
            try:ticket.update(child=g.identity(proc.pid))
            finally:rc=proc.wait()
            assert rc==0,(rc,log)
        assert sha(target)==cfg['source'] and (folder/'done.txt').exists()
    finally:ticket.close()
    return folder,cfg




import math
def witnesses(m):
    marks=m['marks']
    assert marks and len(marks)%3==0
    for j in range(0,len(marks),3):
        yield tuple(marks[j:j+3])

def projections(m):
    for x,y,z in witnesses(m):
        yield score085.project(m,(x,y,z))


def validate_points(samples,rows):
    count=visible=0
    error=delta=0.
    for i,(rec,m) in enumerate(zip(samples,rows,strict=True)):
        head=[int(rec[n]) for n in ('frame','id','tick','view','count','step','active','trees','dots')]
        assert head==[i,m['id'],m['tick'],m['view'],len(list(witnesses(m))),m['step'],m['active'],len(m['trees'])//6,len(m['dots'])//5]
        visible+=head[-2]
        delta=max(delta,abs(float(rec['nearest'])-m['nearest']))
        values=list(map(float,[rec['centres'],*rec[None]]))
        assert len(values)==head[4]*2
        for j,((x,y),px,py) in enumerate(zip(projections(m),values[::2],values[1::2],strict=True)):
            err=math.hypot(x-px,y-py)
            assert err<.01,(head,j,err)
            assert 65<px<1015 and 130<py<925,(head,j,px,py)
            count+=1
            error=max(error,err)
    assert delta<=.00001 and len({m['view'] for m in rows})==33
    return dict(centres=count,maxError=error,frames=len(rows),treeInstances=visible,distanceError=delta)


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
    geo=(folder/'geometry.txt').read_text('utf-8-sig').strip().splitlines()
    for detail,prop,n in zip(geo,read(P/'trials/085-props.json')['props'],(246,370,181,544),strict=True):
        model,imported,vertices,faces=detail.split(',')
        assert model==Path(prop['path']).name and n in map(int,imported.split('+')),detail
        assert [int(vertices),int(faces)]==[prop['vertices'],prop['triangles']]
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
