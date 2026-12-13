"""Run one signed-off configuration of the original two-door teaching experiment."""
from doors026 import *
from PIL import Image, ImageDraw
import csv
editor=R/unity/'Assets/Editor'
root=Q/'026'
file='CatalogChoice026.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def inputs(kind,rows,src):
    assert kind in ('pilot','full')
    game=P/'trials/026-game.json'
    proof=P/'trials/026-doors.json'
    assert sha(game)=='21ed51814a42795e2d5d01386ebcd33741656fd776b97c23091e85a6addaf0f4'
    assert sha(proof)=='b9ef1cc03f53e36bf61a57850fe11c65ed4918d9f76e5de6b920fb6b11c01295'
    info=read(game);model=read(proof)
    assert model['outcomes']==test_rules()
    assert sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    clip=info['gameCandidate']
    assert sha(D/'game'/clip['id']/clip['name'])==clip['sha256']
    assert sha(root/'windows-36612c8e432adbfd.json')==info['windows'] and sha(root/'hands-v1.json')==info['hands']
    assert sha(root/'reference-survey.json')==read(P/'trials/026-reference-listening.json')['survey']
    p=read(planpath(26));assert check(26,p,inventory(),kind=='full')==info['checks']
    if kind=='pilot':assert sha(planpath(26))==info['planSha']
    else:assert sha(P/'drafts/026-preflight.json')==info['planSha']
    assert read(O/'status.json')['remaining'][0]==26 and not (P/'delivery/026.json').exists()
    assert not (root/'pass-1.json').exists()
    assert (P/src).resolve().parent==P.resolve()
    paths=[];assets={}
    for spec in [door,treasure,coin]:
        item=model['inputs']['assets'][spec]
        full=item['path']
        assert sha(R/full)==item['sha256']
        paths.append(full.split('unity/VideoEditing/')[1])
        for name in (full,full+'.meta'):assets[name]=sha(R/name)
    setup=('\n'.join(paths)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(26)),
             shader=sha(editor/'DevSpatial.shader'),model=sha(proof),engine=inventory()['Unity'],
             settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('choice026-'+key)
    log=folder.with_suffix('.log')
    attempt=root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        assert read(attempt)==cfg and sha(folder.with_suffix('.txt'))==cfg['settings']
        assert sha(folder.with_suffix('.jsonl'))==cfg['score']
        return folder,cfg
    assert not any(p.exists()for p in (folder,log,attempt)), 'Existing start. Read the attempt and log before continuing.'
    target=editor/file
    g=guard()
    ticket=g.SingleWorker(W/'choice026-worker.json')
    ticket.acquire()
    try:
        with reserve('choice026-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('choice026-*-attempt.json'))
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
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogChoice026.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG026_KEY=key,CATALOG026_STAGE=kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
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
        for field in ('key','roll','opening','choose','t'):
            assert abs(float(r[field])-s[field])<.0001
        if s['view']==1:
            assert not s['opening'] or s['roll']==1
            assert not (s['id']<10 and s['key']<0)
            assert not (s['id']>=10 and s['key']>0)
            if s['key']!=0 and s['id']<10:assert s['roll']==1
            if s['roll']>0 and s['id']>=10:assert s['key']==-1
    return hashes

def trial():
    import score026
    rows=score026.samples()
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
                       geometry=sha(folder/'geometry.txt'),sheet=sha(sheet),scoreSource=sha(P/'score026.py'),humanApproved=False))
    assert read(out)['frames']==hashes and read(out)['sheet']==sha(sheet)
    print(out.name,sha(out),len(hashes))

if __name__=='__main__':trial()
