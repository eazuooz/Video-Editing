"""Capture the 099 fishing and quantity experiment."""
from decisions import *
import score099
from PIL import Image, ImageDraw
import csv,math
editor=R/unity/'Assets/Editor'
root=Q/'099'
file='CatalogDock099.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def probe_rows():
    return [score099.pose(i,j) for i,last in score099.TICKS.items() for j in (last//2,last)]


def pilot_rows():
    return list(score099.testposes())

def inputs(kind,rows,src):
    assert kind in ('probe','pilot','full') and src==file+'.txt'
    draft=P/'drafts/099-pilot.json'
    meta=P/'trials/099-input-v1.json'
    assert sha(meta)=='6d465a50f6023f69d0225a2b83b09c83e525e88687239a4cfe31c88a47bd1cd9'
    a=read(meta)
    assert sha(draft)==a['plan']
    assert all(sha(P/name)==pin for name,pin in a['inputPins'].items())
    if kind in ('pilot','probe'):
        assert (pilot_rows() if kind=='pilot' else probe_rows())==rows and sha(planpath(99))==sha(draft)
    else:
        assert sha(planpath(99))==read(P/'trials/099-voice-gate.json')['plan']
    assert sha(root/a['closeups'])==a['closeupSha']
    assert all(sha(R/(name+'.meta'))==pin for name,pin in a['meta'].items())
    framing=a
    ref=read(P/'trials/099-reference-listening.json')
    assert sha(root/'reference-survey.json')==ref['survey'] and ref['fullAudioReviewedByAssistant']
    math=P/'rewards099.py'
    media=read(P/'trials/099-game-study.json')['source']
    win=root/a['sourceStudy']
    assert sha(win)==a['studySha'] and read(win)['source']==media['sha256']
    p=read(planpath(99))
    assert p['clip']==media['id']=='_S_tG_8bMTA'
    assert sha(D/'game'/media['id']/media['name'])==media['sha256']
    assert check(99,p,inventory(),kind=='full')==framing['checks']
    assert read(O/'status.json')['remaining'][0]==99 and not (P/'delivery/099.json').exists()
    assert not (root/'pass-1.json').exists()
    assets={};paths=[]
    study=read(P/'drafts/099-shot-study.json')
    assert study['frameAudit']['selected']==540 and study['focusMethod']==sha(P/'lakefocus099.py')
    rig=a['assets'].copy()
    for asset,fingerprint in rig.items():
        assert sha(R/asset)==fingerprint
        paths.append(asset.split('unity/VideoEditing/')[1])
        for name in (asset,asset+'.meta'):assets[name]=sha(R/name)
    selection=read(P/'trials/099-props.json')
    import dock099
    assert selection['sources']=={**dock099.visitor()[1],**dock099.signature()}==assets
    assert paths[:4]==selection['rig']==dock099.visitor()[0]
    assert list(rig)==p['assetSelection']['active'] and set(rig)==set(a['meta'])
    assert sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    shader=sha(editor/'DevSpatial.shader')
    models=dock099.kit()
    parts=[*paths,*[json.dumps(model,separators=(',',':'),allow_nan=False)for model in models.values()]]
    setup=('\n'.join(parts)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(99)),
             shader=shader,model=sha(math),route=sha(P/'dock099.py'),engine=inventory()['Unity'],
             game=sha(win),motion=sha(P/'score099.py'),settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('tickets099-'+key)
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
    ticket=g.SingleWorker(W/'tickets099-worker.json')
    ticket.acquire()
    try:
        with reserve('tickets099-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('tickets099-*-attempt.json'))
                archive=W/(prev+'.txt')
                if not archive.exists():
                    with archive.open('xb') as f:f.write(target.read_bytes())
                assert sha(archive)==prev==sha(target)
                target.write_bytes(code)
            if not target.exists():
                with target.open('xb') as f:f.write(code)
            assert sha(target)==cfg['source']
            assert inputs(kind,rows,src)[0]==cfg
            assert sha(editor/'DevSpatial.shader')==cfg['shader']
            store(attempt,cfg)
            for ext,content in [('.txt',settings),('.jsonl',score)]:
                with folder.with_suffix(ext).open('xb') as f:f.write(content)
            cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            print(folder,flush=True)
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogDock099.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG099_KEY=key,CATALOG099_STAGE='pilot' if kind=='probe' else kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
            try:ticket.update(child=g.identity(proc.pid))
            finally:rc=proc.wait()
            assert rc==0,(rc,log)
        assert sha(target)==cfg['source'] and (folder/'done.txt').exists()
    finally:ticket.close()
    return folder,cfg




import math
def validate_points(samples,rows):
    import numpy as np
    assert len(samples)==2*len(rows)
    margins=[]
    errors=[]
    for j,r in enumerate(samples):
        ix,panel=divmod(j,2)
        s=rows[ix]
        assert int(r['frame'])==ix and int(r['panel'])==panel
        assert all(int(r[k])==s[k]for k in ('view','id','tick','step'))
        assert int(r['people'])==len(s['people'])==1 and int(r['route'])==s['route'] and int(r['setup'])==s['setup']
        cam=s['below' if panel else 'above']
        for name,point in zip('pqr',score099.markers(s,panel),strict=True):
            x,y=score099.project(cam,point,panel)
            dx,dy=float(r[name+'X'])-x,float(r[name+'Y'])-y
            margins.append(min(x,1080-x,y-540*panel,540+540*panel-y))
            errors.append(max(abs(dx),abs(dy)))
    assert max(errors)<.01 and min(margins)>52
    return dict(worst=max(errors),minMargin=min(margins),checks=len(errors))


def optical(folder,rows):
    import numpy as np
    tones={}
    for j,s in enumerate(rows):
        if s['tick'] not in (0,score099.TICKS[s['id']]//2,score099.TICKS[s['id']]):
            continue
        with Image.open(folder/f'{j:05}.png') as pic:
            assert pic.size==(1080,1080)
            rgb=np.asarray(pic,dtype=float)
            assert all(block.std()>9 and block.std(axis=(0,1)).max()>9 for block in [rgb[:540],rgb[540:]]),s['id']
            tones[j]=[round(float(p.std(axis=(0,1)).max()),2)for p in (rgb[:540],rgb[540:])]
    return min(min(pair)for pair in tones.values())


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
    assert geo[1:]==['0 272 524','1 112 208','2 96 168','3 19 34','4 26 48','5 453 738']
    rig=read(P/'trials/099-props.json')['rig']
    assert geo[0].startswith(rig[0]+' ')
    count,label,idle,walk,duration,scale=geo[0][len(rig[0]):].split()
    assert label=='vertices' and idle=='Idle_A' and walk=='Walk_A'
    assert int(count)>100 and float(duration)>0 and float(scale)>0
    assert sha(editor/'DevSpatial.shader')==cfg['shader']
    stats=validate_points(samples,rows)
    stats['minPanelSpread']=optical(folder,rows)
    print('Bounds',stats)
    result=dict(config=cfg,folder=folder.name,geometry=sha(folder/'geometry.txt'),trace=sha(path),frames=[sha(folder/f'{i:05}.png')for i in range(len(rows))],stats=stats)
    assert len(set(result['frames']))>=len(score099.SCENES)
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
