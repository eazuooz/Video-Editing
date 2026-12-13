"""Run one signed-off configuration of the trail experiment."""
from decisions import *
from check_ridge028 import check as check_model
from math import hypot
from PIL import Image, ImageDraw
import csv
editor=R/unity/'Assets/Editor'
root=Q/'028'
file='CatalogTrail028.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def inputs(kind,rows,src):
    assert kind in ('pilot','full')
    game=P/'trials/028-game.json'
    proof=P/'trials/028-crossings.json'
    assert sha(game)=='5a8a3c4ea2d055d5f3b0df683f2a849037b0a2cd53d5680860fbce2b2683979a'
    assert sha(proof)=='d607056430ce6a666d33dcfe9228afce96033a9973b1c6f69a3433c7294dc7a2'
    info=read(game)
    assert read(proof)==check_model()
    assert sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    clip=info['clip']
    assert sha(D/'game'/clip['id']/clip['name'])==clip['sha256']
    assert all(sha(root/r['path'])==r['sha256']for r in info['passes'])
    assert sha(P/'trials/028-input.json')=='3d712b110046fa7fa25e7e16edc38e29c5698bb93689de8ea083c41c8363b381'
    a=read(P/'trials/028-input.json')
    assert sha(root/'reference-survey.json')==read(P/'trials/028-reference-listening.json')['survey']
    p=read(planpath(28));assert check(28,p,inventory(),kind=='full')==a['checks']
    if kind=='pilot':assert sha(planpath(28))==a['plan']
    else:assert sha(P/'drafts/028-framing.json')==a['plan']
    assert read(O/'status.json')['remaining'][0]==28 and not (P/'delivery/028.json').exists()
    assert not (root/'pass-1.json').exists()
    assert (P/src).resolve().parent==P.resolve()
    paths=[];assets={}
    for asset,fingerprint in a['assets'].items():
        assert sha(R/asset)==fingerprint
        paths.append(asset.split('unity/VideoEditing/')[1])
        for name in (asset,asset+'.meta'):assets[name]=sha(R/name)
    setup=('\n'.join(paths)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(28)),
             shader=sha(editor/'DevSpatial.shader'),model=sha(proof),engine=inventory()['Unity'],
             settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('trail028-'+key)
    log=folder.with_suffix('.log')
    attempt=root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        assert read(attempt)==cfg and sha(folder.with_suffix('.txt'))==cfg['settings']
        assert sha(folder.with_suffix('.jsonl'))==cfg['score']
        return folder,cfg
    assert not any(p.exists()for p in (folder,log,attempt)), 'Existing start. Read the attempt and log before continuing.'
    target=editor/file
    g=guard()
    ticket=g.SingleWorker(W/'trail028-worker.json')
    ticket.acquire()
    try:
        with reserve('trail028-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('trail028-*-attempt.json'))
                archive=W/(prev+'.txt')
                if not archive.exists():
                    with archive.open('xb') as f:f.write(target.read_bytes())
                assert sha(archive)==prev==sha(target)
                target.write_bytes(code)
            if not target.exists():
                with target.open('xb') as f:f.write(code)
            assert sha(target)==cfg['source']
            store(attempt,cfg)
            for ext,content in [('.txt',settings),('.jsonl',score)]:
                with folder.with_suffix(ext).open('xb') as f:f.write(content)
            cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            print(folder,flush=True)
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogTrail028.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG028_KEY=key,CATALOG028_STAGE=kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
            try:ticket.update(child=g.identity(proc.pid))
            finally:rc=proc.wait()
            assert rc==0,(rc,log)
        assert sha(target)==cfg['source'] and (folder/'done.txt').exists()
    finally:ticket.close()
    return folder,cfg



def inspect_capture(folder,cfg,rows):
    assert sha(folder.with_suffix('.jsonl'))==cfg['score']
    ver,size=(folder/'done.txt').read_text('utf-8-sig').split()
    assert ver==cfg['engine']['version'] and int(size)==len(rows)==len(list(folder.glob('*.png')))
    record=list(csv.DictReader((folder/'trace.csv').read_text('utf-8-sig').splitlines()))
    hashes={}
    for i,(s,r) in enumerate(zip(rows,record,strict=True)):
        f=folder/f'{i:05}.png'
        with Image.open(f) as im:
            assert im.size==(1080,1080) and im.format=='PNG'
            im.verify()
        hashes[f.name]=sha(f)
        assert (int(r['frame']),int(r['id']),int(r['view']))==(i,s['id'],s['view'])
        for field in ('sec','bend','shift','t','stretch'):
            assert abs(float(r[field])-s[field])<.0001
        if s['view']==1:
            for k,rad in [('top',10),('bottom',10+8*s['narrow'])]:
                a=float(r[k])
                if s['sec'] <= 12.5:
                    t=s['sec']
                    clear=150*t/hypot(100-4*t,3*t)-rad
                    assert abs(a-clear)<.0002
                else:assert a>0
                if cfg['kind']=='pilot':
                    with Image.open(f) as img:
                        x,y=map(lambda key:round(float(r[k+key])),('X','Y'))
                        red,green,blue=img.getpixel((x,y))
                        assert (green>red)==(a>0),(i,k,a,red,green,blue)
        if s['view']==2:
            assert abs(float(r['marker'])-(60-30*s['shift']))<.0001
    return hashes

def trial():
    import score028
    rows=score028.samples()
    folder,cfg=capture('pilot',rows)
    hashes=inspect_capture(folder,cfg,rows)
    out=root/(folder.name+'.json');sheet=out.with_suffix('.jpg')
    if not out.exists():
        page=Image.new('RGB',(5*238,260*((len(rows)+4)//5)),'#132137')
        pen=ImageDraw.Draw(page)
        for i,(f,s) in enumerate(zip(hashes,rows,strict=True)):
            x=i%5*238;y=i//5*260
            with Image.open(folder/f)as z:page.paste(z.resize((236,236),Image.Resampling.LANCZOS),(x,y))
            pen.text((x+4,y+237),f"{i:02}    cue {s['id']}     t={s['t']}")
        page.save(sheet,quality=97)
        store(out,dict(inputs=cfg,frames=hashes,capture=folder.as_posix(),trace=sha(folder/'trace.csv'),
                       geometry=sha(folder/'geometry.txt'),sheet=sha(sheet),scoreSource=sha(P/'score028.py'),humanApproved=False))
    assert read(out)['frames']==hashes and read(out)['sheet']==sha(sheet)
    print(out.name,sha(out),len(hashes))

if __name__=='__main__':trial()
