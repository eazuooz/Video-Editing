"""Run one signed-off configuration of the mirror experiment."""
from decisions import *
import depth030, mirror030, lights030
from PIL import Image, ImageDraw
import csv
editor=R/unity/'Assets/Editor'
root=Q/'030'
file='CatalogMirror030.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def inputs(kind,rows,src):
    assert kind in ('pilot','full')
    game=P/'trials/030-game.json'
    proof=P/'trials/030-mirror.json'
    assert sha(game)=='fb4002d039e46e877981ae15fb67fc5b46cffcf3ec78573decbf0a98f0dcb02c'
    assert sha(proof)=='4dade9772d4b26297408db281d756a52c3d62fded658b834a9579605a7b121e2'
    assert sha(P/'trials/030-depth.json')=='c1c1529076138f7399da4724c98b3e77438cec95cb03cba38ee8c71f6ed6eb45'
    assert sha(P/'trials/030-lights.json')=='48c822acf984a32e6e34582f477b350c16bda91178807482b719064ff0dfc7a1'
    for part,model,field in [('mirror',mirror030,'checks'),('lights',lights030,'views'),('depth',depth030,'cases')]:
        record=read(P/f'trials/030-{part}.json')
        assert sha(P/f'{part}030.py') in (record.get('driver'),record.get('source'),record.get('script'))
        assert record[field]==json.loads(json.dumps(model.test()))
    info=read(game)
    clip=info['clip']
    assert sha(D/'game'/clip['id']/clip['name'])==clip['sha256']
    assert all(sha(root/r['path'])==r['sha256']for r in info['passes'])
    assert sha(P/'trials/030-input.json')=='c7ba396fbeb299c6328706e454203579af239c418efc368a277b3935bb166968'
    a=read(P/'trials/030-input.json')
    assert sha(root/'reference-survey.json')==read(P/'trials/030-reference-listening.json')['survey']
    p=read(planpath(30));assert check(30,p,inventory(),kind=='full')==a['checks']
    if kind=='pilot':assert sha(planpath(30))==info['planSha']
    else:assert sha(P/'drafts/030-crops.json')==info['planSha']
    assert read(O/'status.json')['remaining'][0]==30 and not (P/'delivery/030.json').exists()
    assert not (root/'pass-1.json').exists()
    assert (P/src).resolve().parent==P.resolve()
    paths=[];assets={}
    for asset,fingerprint in a['assets'].items():
        assert sha(R/asset)==fingerprint
        paths.append(asset.split('unity/VideoEditing/')[1])
        for name in (asset,asset+'.meta'):assets[name]=sha(R/name)
    paths=[next(x for x in paths if x.endswith(k+'.fbx'))for k in ('Character_1_1_1','Walk_A')]
    setup=('\n'.join(paths)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(30)),
             shader=sha(P/"Mirror030.shader.txt"),model=sha(proof),engine=inventory()['Unity'],
             settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('mirror030-'+key)
    log=folder.with_suffix('.log')
    attempt=root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        assert read(attempt)==cfg and sha(folder.with_suffix('.txt'))==cfg['settings']
        assert sha(folder.with_suffix('.jsonl'))==cfg['score']
        return folder,cfg
    assert not any(p.exists()for p in (folder,log,attempt)), 'Existing start. Read the attempt and log before continuing.'
    target=editor/file
    g=guard()
    ticket=g.SingleWorker(W/'mirror030-worker.json')
    ticket.acquire()
    try:
        with reserve('mirror030-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('mirror030-*-attempt.json'))
                archive=W/(prev+'.txt')
                if not archive.exists():
                    with archive.open('xb') as f:f.write(target.read_bytes())
                assert sha(archive)==prev==sha(target)
                target.write_bytes(code)
            if not target.exists():
                with target.open('xb') as f:f.write(code)
            assert sha(target)==cfg['source']
            material=editor/'Mirror030.shader'
            if material.exists() and sha(material)!=cfg['shader']:
                prev=sha(material)
                assert any(read(p)['shader']==prev for p in root.glob('mirror030-*-attempt.json'))
                archive=W/(prev+'.txt')
                if not archive.exists():
                    with archive.open('xb') as f:f.write(material.read_bytes())
                assert sha(archive)==prev==sha(material)
                material.write_bytes((P/'Mirror030.shader.txt').read_bytes())
            if not material.exists():
                with material.open('xb')as fp:fp.write((P/'Mirror030.shader.txt').read_bytes())
            assert sha(material)==cfg['shader']
            store(attempt,cfg)
            for ext,content in [('.txt',settings),('.jsonl',score)]:
                with folder.with_suffix(ext).open('xb') as f:f.write(content)
            cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            print(folder,flush=True)
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogMirror030.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG030_KEY=key,CATALOG030_STAGE=kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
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
        for field in ('t','mode','x','z','step','prev','oldStep','eye','alpha','turn'):
            assert abs(float(r[field])-s[field])<.0001
    return hashes

def trial():
    import score030
    rows=score030.samples()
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
                       geometry=sha(folder/'geometry.txt'),sheet=sha(sheet),scoreSource=sha(P/'score030.py'),humanApproved=False))
    assert read(out)['frames']==hashes and read(out)['sheet']==sha(sheet)
    print(out.name,sha(out),len(hashes))

if __name__=='__main__':trial()
