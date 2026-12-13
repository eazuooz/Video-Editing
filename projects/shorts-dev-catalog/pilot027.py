"""Run one signed-off configuration of the original smoke teaching experiment."""
from volume027 import *
from PIL import Image, ImageDraw
import csv
editor=R/unity/'Assets/Editor'
root=Q/'027'
file='CatalogPlume027.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def inputs(kind,rows,src):
    assert kind in ('pilot','full')
    game=P/'trials/027-game.json'
    proof=P/'trials/027-volume-test.json'
    assert sha(game)=='2f1ddfe81ba8990b04cdd1ef92daa54feebcdbb02ca2f10cedae6a544af22fb8'
    assert sha(proof)=='0a67b2e6e0e0be3db166f9aff3f35de8cf8f03d3c9bec7370b991f18d2005e59'
    info=read(game);model=read(proof)
    assert model['test']==test()
    assert sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    clip=info['clip']
    assert sha(D/'game'/clip['id']/clip['name'])==clip['sha256']
    assert all(sha(root/r['path'])==r['sha256']for r in info['passes'])
    assert sha(root/'fire-events-v1.json')=='626035ce4be83d3b05e471de02404070374b483a7bf430a539a48704579bdfe3'
    a=read(P/'trials/027-input.json')
    assert sha(root/'reference-survey.json')==read(P/'trials/027-reference-listening.json')['survey']
    p=read(planpath(27));assert check(27,p,inventory(),kind=='full')==a['checks']
    if kind=='pilot':assert sha(planpath(27))==info['planSha']
    else:assert sha(P/'drafts/027-preflight.json')==info['planSha']
    assert read(O/'status.json')['remaining'][0]==27 and not (P/'delivery/027.json').exists()
    assert not (root/'pass-1.json').exists()
    assert (P/src).resolve().parent==P.resolve()
    paths=[];assets={}
    full=model['asset'];assert sha(R/full)==model['assetSha']
    paths.append(full.split('unity/VideoEditing/')[1])
    for name in (full,full+'.meta'):assets[name]=sha(R/name)
    setup=('\n'.join(paths)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(27)),
             shader=sha(editor/'DevSpatial.shader'),model=sha(proof),engine=inventory()['Unity'],
             settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('plume027-'+key)
    log=folder.with_suffix('.log')
    attempt=root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        assert read(attempt)==cfg and sha(folder.with_suffix('.txt'))==cfg['settings']
        assert sha(folder.with_suffix('.jsonl'))==cfg['score']
        return folder,cfg
    assert not any(p.exists()for p in (folder,log,attempt)), 'Existing start. Read the attempt and log before continuing.'
    target=editor/file
    g=guard()
    ticket=g.SingleWorker(W/'plume027-worker.json')
    ticket.acquire()
    try:
        with reserve('plume027-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('plume027-*-attempt.json'))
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
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogPlume027.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG027_KEY=key,CATALOG027_STAGE=kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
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
        for field in ('yaw','gap','depth','light','t'):
            assert abs(float(r[field])-s[field])<.0001
        if s['view']==0:
            expected=1 if s['id']>=7 else abs(cos(radians(s['yaw'])))
            assert abs(float(r['width'])-expected)<.0001
        if s['view']==2:
            assert int(r['rightCells'])==0 or s['id']>=17
        if s['view']==3:
            assert abs(float(r['window'])-sample([.35*s['depth']],.45*s['light']))<.0001
    return hashes

def trial():
    import score027
    rows=score027.samples()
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
                       geometry=sha(folder/'geometry.txt'),sheet=sha(sheet),scoreSource=sha(P/'score027.py'),humanApproved=False))
    assert read(out)['frames']==hashes and read(out)['sheet']==sha(sheet)
    print(out.name,sha(out),len(hashes))

if __name__=='__main__':trial()
