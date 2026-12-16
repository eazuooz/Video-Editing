"""Capture the 088 hinged door experiment."""
from decisions import *
import score088
from PIL import Image, ImageDraw
import csv,math
editor=R/unity/'Assets/Editor'
root=Q/'088'
file='CatalogHinge088.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def probe_rows():
    return [score088.pose(i,j) for i,last in score088.TICKS.items() for j in (last//2,last)]


def pilot_rows():
    return list(score088.testposes())

def inputs(kind,rows,src):
    assert kind in ('probe','pilot','full') and src==file+'.txt'
    draft=P/'drafts/088-pilot.json'
    meta=P/'trials/088-input-v1.json'
    assert sha(meta)=='ebfe2739e9a80dae8cbde515d983bed2f81ce12e1269eb88398906846d74f9b6'
    a=read(meta)
    assert sha(draft)==a['plan']
    assert all(sha(P/name)==pin for name,pin in a['inputPins'].items())
    if kind in ('pilot','probe'):
        assert (pilot_rows() if kind=='pilot' else probe_rows())==rows and sha(planpath(88))==sha(draft)
    else:
        assert sha(planpath(88))==read(P/'trials/088-voice-gate.json')['plan']
    assert sha(root/a['closeups'])==a['closeupSha']
    assert all(sha(R/(name+'.meta'))==pin for name,pin in a['meta'].items())
    framing=a
    ref=read(P/'trials/088-reference-listening.json')
    assert sha(root/'reference-survey.json')==ref['survey'] and ref['fullAudioReviewedByAssistant']
    math=P/'swing088.py'
    media=read(P/'trials/088-game-study-v2.json')['source']
    win=root/a['sourceStudy']
    assert sha(win)==a['studySha'] and read(win)['source']==media['sha256']
    p=read(planpath(88))
    assert p['clip']==media['id']=='8Hj5lBrMTtM'
    assert sha(D/'game'/media['id']/media['name'])==media['sha256']
    assert check(88,p,inventory(),kind=='full')==framing['checks']
    assert read(O/'status.json')['remaining'][0]==88 and not (P/'delivery/088.json').exists()
    assert not (root/'pass-1.json').exists()
    assets={};paths=[]
    study=read(P/'drafts/088-shot-study.json')
    assert study['frameAudit']['selected']==984 and study['focusMethod']==sha(P/'focus088.py')
    rig=a['assets'].copy()
    for asset,fingerprint in rig.items():
        assert sha(R/asset)==fingerprint
        paths.append(asset.split('unity/VideoEditing/')[1])
        for name in (asset,asset+'.meta'):assets[name]=sha(R/name)
    selection=read(P/'trials/088-props.json')
    assert list(rig)==[*selection['actor']['files'],selection['door']['file']]
    assert set(rig)==set(a['meta'])
    assert sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    shader=sha(editor/'DevSpatial.shader')
    from hingemesh088 import geometry,rig as model
    leaf=geometry()
    assert model()==selection['actor']
    assert all(leaf[k]==v for k,v in selection['door'].items())
    parts=[*paths[:2],*selection['actor']['parts'],json.dumps(leaf,separators=(',',':'),allow_nan=False)]
    setup=('\n'.join(parts)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(88)),
             shader=shader,model=sha(math),route=sha(P/'hingemesh088.py'),engine=inventory()['Unity'],
             game=sha(win),motion=sha(P/'score088.py'),settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('hinge088-'+key)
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
    ticket=g.SingleWorker(W/'hinge088-worker.json')
    ticket.acquire()
    try:
        with reserve('hinge088-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('hinge088-*-attempt.json'))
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
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogHinge088.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG088_KEY=key,CATALOG088_STAGE='pilot' if kind=='probe' else kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
            try:ticket.update(child=g.identity(proc.pid))
            finally:rc=proc.wait()
            assert rc==0,(rc,log)
        assert sha(target)==cfg['source'] and (folder/'done.txt').exists()
    finally:ticket.close()
    return folder,cfg




import math
def xyz(rec,name):
    return [float(rec[name+'W'+axis]) for axis in 'xyz']


def validate_points(samples,rows):
    assert len(samples)==len(rows)*2
    worst=error=0.
    grips=feet=0
    for index,r in enumerate(samples):
        i,j=divmod(index,2)
        s=rows[i]
        p=(s['actor'],s['second'])[j]
        cam=(s['above'],s['below'])[j]
        assert [int(r[k]) for k in ('frame','id','tick','view','step','panel')]==[
            i,s['id'],s['tick'],s['view'],s['step'],j]
        err=float(r['miss'])
        worst=max(worst,err)
        assert err<.0002,(i,j,s['id'],s['step'],err)
        for label in ('shoulder','elbow','wrist','palm','grip','ankle','left','knee','hip','hinge','edge','centre'):
            x,y=score088.project(cam,xyz(r,label),j)
            d=math.hypot(float(r[label+'X'])-x,float(r[label+'Y'])-y)
            error=max(error,d)
            assert d<.01,(i,j,label,d)
        assert math.dist(xyz(r,'grip'),p['grip'])<.00001
        for link in ('palm','wrist'):
            x,y,z=p[link]
            expected=[.76+p['side']*(x-.76),y,p['side']*z]
            assert math.dist(xyz(r,link),expected)<.0002,(i,j,link,xyz(r,link),expected)
        if p['error']==0:
            assert math.dist(xyz(r,'palm'),xyz(r,'grip'))<.0002
            grips+=1
        for h,name in enumerate(('ankle','left')):
            z,y=p['feet'][h*2:h*2+2]
            assert math.dist(xyz(r,name)[1:],(y,p['side']*z))<.0002
            feet+=1
    assert len({s['view']for s in rows})==44
    return dict(frames=len(rows),centres=len(samples)*12,maxError=error,ikError=worst,
                feet=feet,aligned=grips)


def optical(folder,rows):
    import numpy as np
    minimum=1080**2
    for i,s in enumerate(rows):
        with Image.open(folder/f'{i:05}.png') as f:
            assert f.size==(1080,1080)
            a=np.asarray(f)
            for j,buf in enumerate(np.split(a,2)):
                assert buf.std()>18
                if (s['main'],s['close'])[j]=='foot':continue
                r,g,b=buf[:,:,:3].astype('int16').transpose(2,0,1)
                red=((r>85)&(r>g*2)&(r>b*2)).sum()
                assert red>170,(i,j,red)
                minimum=min(minimum,red)
    return int(minimum)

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
    assert geo[-1]=='leaf 196 200'
    assert len(geo)==27 and [row.split()[0] for row in geo[:10]]==read(P/'trials/088-props.json')['actor']['parts']
    stats=validate_points(samples,rows)
    stats['minimumRedPixels']=optical(folder,rows)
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
