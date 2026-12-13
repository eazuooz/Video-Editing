"""Guarded Unity footwear study. Unique inputs for rig measurement, pilot and final capture."""
from decisions import *
import rig025

editor = R/unity/'Assets/Editor'
root = Q/'025'
file = 'CatalogFitting025.cs'
atlas = 'Assets/ThirdParty/YamyamAssetLibrary/011-cartoon-city-massive-pack-characters-unity-godot-fbx/Characters Full/Texture/City Atlas Map.png'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inputs(kind, rows, src):
    assert kind in ('probe','pilot','full')
    proof = P/'trials/025-rig.json'
    assert sha(proof)=='980ba48504e9a00c85e2dea8eb447c00d514b7fb36561f17cce8f03a006669ce'
    assert rig025.inspect()==read(proof)
    assert sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    assert sha(P/'trials/025-game.json')=='5314fd6ea9602b18e473b75402010571d0e307f8f789000a183283effadf1222'
    candidate=read(P/'trials/025-game.json')
    clip=candidate['gameCandidate']
    assert sha(D/'game'/clip['id']/clip['name'])==clip['sha256']
    assert sha(root/candidate['windows']['file'])==candidate['windows']['sha256']
    assert sha(root/'reference-survey.json')==read(P/'trials/025-reference-listening.json')['survey']
    plan=read(planpath(25))
    check(25,plan,inventory(),kind=='full')
    if kind=='full':
        assert plan['status']=='locked'
    assert (O/'status.json').is_file()
    assert read(O/'status.json')['remaining'][0]==25 and not (P/'delivery/025.json').exists()
    assert not (root/'pass-1.json').exists()
    assert (P/src).resolve().parent==P.resolve()
    paths=[x['path'].split('unity/VideoEditing/')[1] for x in read(P/'trials/025-contact-model.json')['assets'].values()]
    paths.append(atlas)
    setup=('\n'.join(paths)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),rig=sha(proof),plan=sha(planpath(25)),
             shader=sha(editor/'DevSpatial.shader'),atlas=sha(R/unity/atlas),engine=inventory()['Unity'],
             settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body


def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('fit025-'+key)
    log=folder.with_suffix('.log')
    attempt=root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        assert read(attempt)==cfg and sha(folder.with_suffix('.txt'))==cfg['settings']
        assert sha(folder.with_suffix('.jsonl'))==cfg['score']
        return folder,cfg
    assert not any(p.exists()for p in (folder,log,attempt)), 'Existing start. Read the attempt and log before continuing.'
    target=editor/file
    g=guard()
    ticket=g.SingleWorker(W/'fit025-worker.json')
    ticket.acquire()
    try:
        with reserve('fit025-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('fit025-*-attempt.json'))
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
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogFitting025.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG025_KEY=key,CATALOG025_STAGE=kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
            try:ticket.update(child=g.identity(proc.pid))
            finally:rc=proc.wait()
            assert rc==0,(rc,log)
        assert sha(target)==cfg['source'] and (folder/'done.txt').exists()
    finally:ticket.close()
    return folder,cfg


if __name__=='__main__':
    assert sys.argv[1:]==['probe']
    folder,cfg=capture('probe',[], 'FitProbe025.cs.txt')
    print(sha(folder/'bones.csv'))
