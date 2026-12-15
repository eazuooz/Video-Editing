"""Inspect the 064 water shader and project assets before scheduling the complete pilot."""
from decisions import *
from puddle064 import height
from PIL import Image
import csv
import math

root=Q/'064'
editor=R/unity/'Assets/Editor'
names=('PondSurface064.cs','CatalogPond064.shader','PondLab064.cs')


def frames():
    shots=[]
    def add(tick,light,steps,pitch,extent,pins=0,wire=0,lit=1):
        t=tick/60
        shots.append(dict(seconds=t,light=light,grid=steps,pitch=pitch,extent=extent,
                          pins=pins,wire=wire,lit=lit,lilyY=height(1.09,.68,t)))
    # The wide sample made a vertex displacement hard to distinguish on a phone.
    # Keep the view still and sample the advancing wave every two frames.
    for tick in range(0,49,2):
        add(tick,1,32,41,.456,1,.76,.24)
        shots[-1]['centerX']=.25
    # Rotate the light on a level arc, preserving the brightness of flat water.
    for i in range(13):
        add(30,math.cos(i*math.pi/12),224,90,.936)
    return shots


def digest(data):
    return hashlib.sha256(data).hexdigest()


def config():
    game=P/'trials/064-input.json'
    assert sha(game)=='b19983e96885f4ad15d305833daeacbdd63da3874fae1d345dad30864f562ff1'
    meta=read(game)
    assert sha(planpath(64))==meta['plan']==sha(P/'drafts/064-pilot.json')
    assert all(sha(P/k)==v for k,v in meta['inputPins'].items())
    assert sha(root/meta['sourceStudy'])==meta['studySha']
    assert sha(root/meta['closeups'])==meta['closeupSha']
    assert check(64,read(planpath(64)),inventory())==meta['checks']
    assert read(O/'status.json')['remaining'][0]==64 and not (P/'delivery/064.json').exists()
    assert not (root/'pass-1.json').exists()
    assert sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    paths=[]
    for f,h in meta['assets'].items():
        assert sha(R/f)==h and sha(R/(f+'.meta'))==meta['meta'][f]
        paths.append(f.split('unity/VideoEditing/')[1])
    assert [Path(f).name for f in paths]==['Flat Rock_1.fbx','Water Lily Flower.fbx','Water Lily Single.fbx']
    settings=('\n'.join(paths)+'\n').encode()
    data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in frames()).encode()
    cfg=dict(source=sha(Path(__file__)),study=sha(game),engine=inventory()['Unity'],
             code={n:sha(P/(n+'.txt')) for n in names},settings=digest(settings),poses=digest(data))
    return cfg,settings,data


def capture():
    cfg,settings,data=config()
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('pondlab064-'+key)
    log=folder.with_suffix('.log')
    attempt=root/(folder.name+'-attempt.json')
    if (folder/'done.txt').is_file():
        assert read(attempt)==cfg
        return folder,cfg
    def ready():
        assert not any(p.exists() for p in (folder,log,attempt,folder.with_suffix('.txt'),
                                            folder.with_suffix('.jsonl'),R/unity/'Temp/UnityLockfile'))
        for name in names:
            t=editor/name
            if t.is_file() and sha(t)!=cfg['code'][name]:
                assert any(read(f)['code'].get(name)==sha(t) for f in root.glob('pondlab064-*-attempt.json'))
    ready()
    g=guard()
    ticket=g.SingleWorker(W/'pondlab064-worker.json')
    ticket.acquire()
    try:
        with reserve('pondlab064-test'):
            assert config()[0]==cfg
            ready()
            cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            for name in names:
                t=editor/name
                code=(P/(name+'.txt')).read_bytes()
                if not t.exists():
                    with t.open('xb') as f:f.write(code)
                elif sha(t)!=cfg['code'][name]:
                    prior=sha(t)
                    assert any(read(f)['code'].get(name)==prior for f in root.glob('pondlab064-*-attempt.json'))
                    backup=root/(prior+'-'+name+'.txt')
                    if not backup.exists():
                        with backup.open('xb') as f:f.write(t.read_bytes())
                    assert sha(backup)==sha(t)==prior
                    t.write_bytes(code)
                assert sha(t)==cfg['code'][name]
            store(attempt,cfg)
            for ext,blob in [('.txt',settings),('.jsonl',data)]:
                with folder.with_suffix(ext).open('xb') as f:f.write(blob)
            print(folder,flush=True)
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),
                 '-executeMethod','PondLab064.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,POND_LAB_064_KEY=key),stdout=subprocess.DEVNULL,
                                  stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
            try:ticket.update(child=g.identity(proc.pid))
            finally:rc=proc.wait()
            assert rc==0 and (folder/'done.txt').is_file(),(rc,log)
            assert all(sha(editor/n)==cfg['code'][n] for n in names)
    finally:ticket.close()
    return folder,cfg


def check_result(folder,cfg):
    assert sha(folder.with_suffix('.jsonl'))==cfg['poses'] and sha(folder.with_suffix('.txt'))==cfg['settings']
    version,count=(folder/'done.txt').read_text('utf-8-sig').split()
    assert version==cfg['engine']['version'] and int(count)==len(frames())==len(list(folder.glob('*.png')))
    rows=list(csv.DictReader((folder/'trace.csv').read_text('utf-8-sig').splitlines()))
    report=root/(folder.name+'-sample.jpg')
    page=Image.new('RGB',(6*245,7*245),'#101d32')
    hashes=[]
    for i,(a,b) in enumerate(zip(rows,frames(),strict=True)):
        assert int(a['frame'])==i and int(a['steps'])==b['grid']
        assert all(int(a[k])>=3 for k in ['rockFaces','flowerFaces','leafFaces'])
        for k,v in [('angle','pitch'),('view','extent'),('lily','lilyY'),('seconds','seconds'),('light','light')]:
            assert abs(float(a[k])-b[v])<1e-5
        f=folder/f'{i:05}.png'
        with Image.open(f) as im:
            assert im.size==(1080,1080)
            page.paste(im.resize((245,245),Image.Resampling.LANCZOS),(i%6*245,i//6*245))
        hashes.append(sha(f))
    if not report.exists():page.save(report,quality=95)
    print(len(set(hashes)),len(rows),report.name,sha(report))
    print(rows[0])


if __name__=='__main__':check_result(*capture())
