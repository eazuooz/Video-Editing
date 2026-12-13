"""Run one signed-off configuration of the hair experiment."""
from decisions import *
from section029 import check as check_model
from math import hypot
from PIL import Image, ImageDraw
import csv
editor=R/unity/'Assets/Editor'
root=Q/'029'
file='CatalogHair029.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def inputs(kind,rows,src):
    assert kind in ('pilot','full')
    game=P/'trials/029-game.json'
    proof=P/'trials/029-section.json'
    patterns=P/'trials/029-cards.json'
    assert sha(game)=='05faa3d365232db78504db237d6e98aeaf9807ca738f8899c0bc6101bb03a720'
    assert sha(proof)=='1d9b693b5a4bb8f264345d3b7169ae5a4bfda71aaa4bd69e53fd784a43b60561'
    assert sha(patterns)=='833ffdfcc5eacd6a49752f8d834c6f6ed0c49d9b34b1ae4cdaa45d104949d410'
    info=read(game)
    assert read(proof)['poses']==check_model()
    assert read(proof)['driver']==sha(P/'section029.py')
    assert sha(P/'contact029.py')=='a2345e277a0f233b5af93aaf79d230a21b10bbc8df8d88f83d97ffb456828daa'
    assert sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    clip=info['clip']
    assert sha(D/'game'/clip['id']/clip['name'])==clip['sha256']
    assert all(sha(root/r['path'])==r['sha256']for r in info['passes'])
    assert sha(P/'trials/029-input.json')=='1c7f303bd2fe09ac7d1f3702f1237a8c21b529b411f7c8ea07e3e3ca72e81a09'
    a=read(P/'trials/029-input.json')
    assert sha(root/'reference-survey.json')==read(P/'trials/029-reference-listening.json')['survey']
    p=read(planpath(29));assert check(29,p,inventory(),kind=='full')==a['checks']
    if kind=='pilot':assert sha(planpath(29))==info['planSha']
    else:assert sha(P/'drafts/029-crops.json')==info['planSha']
    assert read(O/'status.json')['remaining'][0]==29 and not (P/'delivery/029.json').exists()
    assert not (root/'pass-1.json').exists()
    assert (P/src).resolve().parent==P.resolve()
    paths=[];assets={}
    for asset,fingerprint in a['assets'].items():
        assert sha(R/asset)==fingerprint
        paths.append(asset.split('unity/VideoEditing/')[1])
        for name in (asset,asset+'.meta'):assets[name]=sha(R/name)
    paths=[next(x for x in paths if x.endswith(k+'.fbx'))for k in ('Character_1_1_1','Idle_A')]
    generated=read(patterns)
    for i in range(3):
        f=Path(generated['folder'])/f'card-{i}.rgba'
        assert f.resolve().is_relative_to(W.resolve()) and sha(f)==generated['textures'][f.name]
        paths.append(f.as_posix())
    setup=('\n'.join(paths)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(29)),
             alpha=sha(P/"HairCard029.shader.txt"),texture=sha(patterns),shader=sha(editor/'DevSpatial.shader'),model=sha(proof),engine=inventory()['Unity'],
             settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('hair029-'+key)
    log=folder.with_suffix('.log')
    attempt=root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        assert read(attempt)==cfg and sha(folder.with_suffix('.txt'))==cfg['settings']
        assert sha(folder.with_suffix('.jsonl'))==cfg['score']
        return folder,cfg
    assert not any(p.exists()for p in (folder,log,attempt)), 'Existing start. Read the attempt and log before continuing.'
    target=editor/file
    g=guard()
    ticket=g.SingleWorker(W/'hair029-worker.json')
    ticket.acquire()
    try:
        with reserve('hair029-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('hair029-*-attempt.json'))
                archive=W/(prev+'.txt')
                if not archive.exists():
                    with archive.open('xb') as f:f.write(target.read_bytes())
                assert sha(archive)==prev==sha(target)
                target.write_bytes(code)
            if not target.exists():
                with target.open('xb') as f:f.write(code)
            assert sha(target)==cfg['source']
            material=editor/'HairCard029.shader'
            if not material.exists():
                with material.open('xb')as fp:fp.write((P/'HairCard029.shader.txt').read_bytes())
            assert sha(material)==cfg['alpha']
            store(attempt,cfg)
            for ext,content in [('.txt',settings),('.jsonl',score)]:
                with folder.with_suffix(ext).open('xb') as f:f.write(content)
            cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            print(folder,flush=True)
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogHair029.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG029_KEY=key,CATALOG029_STAGE=kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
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
        for field in ('t','tip','nearest','exitX','exitY'):
            assert abs(float(r[field])-s.get(field,0.))<.0001
        assert int(r['inside'])==sum(part['occluded']for part in s.get('segments',[]))
        assert int(r['points'])==len(s.get('points',[]))
    return hashes

def trial():
    import score029
    rows=score029.samples()
    folder,cfg=capture('pilot',rows)
    hashes=inspect_capture(folder,cfg,rows)
    out=root/(folder.name+'.json');sheet=out.with_suffix('.jpg')
    if not out.exists():
        page=Image.new('RGB',(6*196,218*((len(rows)+5)//6)),'#132137')
        pen=ImageDraw.Draw(page)
        for i,(f,s) in enumerate(zip(hashes,rows,strict=True)):
            x=i%6*196;y=i//6*218
            with Image.open(folder/f)as z:page.paste(z.resize((194,194),Image.Resampling.LANCZOS),(x,y))
            pen.text((x+4,y+195),f"{i:02}    cue {s['id']}     t={s['t']}")
        page.save(sheet,quality=97)
        store(out,dict(inputs=cfg,frames=hashes,capture=folder.as_posix(),trace=sha(folder/'trace.csv'),
                       geometry=sha(folder/'geometry.txt'),sheet=sha(sheet),scoreSource=sha(P/'score029.py'),humanApproved=False))
    assert read(out)['frames']==hashes and read(out)['sheet']==sha(sheet)
    print(out.name,sha(out),len(hashes))

if __name__=='__main__':trial()
