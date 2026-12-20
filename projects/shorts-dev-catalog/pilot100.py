"""Capture a deterministic mail van test in the existing Unity project."""
from decisions import *
from production_scope import excluded
import csv
import math
from PIL import Image, ImageStat

root = Q/'100'
editor = R/unity/'Assets/Editor'
file = 'VanLab100.cs'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def stage_source():
    main = (P/'VanLab100.cs.txt').read_text('utf8')
    rig = (P/'VanRig100.cs.txt').read_text('utf8')
    assert 'public sealed class VanRig100' in rig
    body = rig[rig.index('public sealed class VanRig100'):]
    chunks = [main, 'namespace Yamyam100 {', body, '}']
    for part in ('TyreLab100', 'NodeLab100'):
        code = (P/(part+'.cs.txt')).read_text('utf8')
        assert 'partial class VanLab100' in code
        chunks.append(code if 'namespace Yamyam100' in code else 'namespace Yamyam100 {\n'+code+'\n}')
    return ('\n'.join(chunks)+'\n').encode()


def inputs(kind, rows, src):
    import score100
    assert kind in ('probe','pilot') and src==file+'.txt'
    proof=P/'trials/100-shot-study.json'
    assert sha(proof)=='78d83c24fc9cf235426f91c37b910310c51bb2ac24b871d4488faea4d7fae395'
    draft=P/'drafts/100-pilot.json'
    assert sha(draft)==read(proof)['plan']
    assert sha(root/'contact-11fe706e77afbdbf/frames.json')==read(proof)['fullFrameLog']
    plan=read(draft)
    source=read(P/plan['candidateFile'])
    assert source['source']['id']==plan['clip']=='FPX2qRQAnBo'
    assert sha(P/plan['candidateFile'])==plan['study']
    assert sha(P/'trials/100-reference-listening.json')==source['reference']
    game=D/'game'/plan['clip']
    assert sha(game/'evidence.json')==source['media']
    assert sha(game/'game.mp4')==source['source']['sha256']
    assert read(O/'status.json')['remaining'][0]==100 and 100 not in excluded()
    assert not (P/'delivery/100.json').exists() and not (O/'100/captioned.mp4').exists()
    assert not (D.parents[1]/'shorts-dev-claude/v1/output/100/captioned.mp4').exists()
    checks=check(100,plan,inventory())
    assert len(checks)==40 and all(c['inputsFound'] for c in checks)
    asset=read(P/plan['assetSelection']['choiceEvidence'])
    model=R/asset['path']
    assert sha(model)==asset['sha256'] and sha(Path(str(model)+'.meta'))==asset['meta']
    assert sha(P/'axle100.py')==asset['spring']==source['model']
    assert sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    assert rows==frames(kind)
    ids={l['id'] for l in plan['lines'] if l['shot'].startswith('D')}
    assert {r['id'] for r in rows}==ids and len({(r['id'],r['tick'])for r in rows})==len(rows)
    assert all('D'+str(r['view'])==plan['lines'][r['id']-1]['shot'] for r in rows)
    setup=(asset['path']+'\n').encode()
    code=stage_source()
    body=''.join(json.dumps(row,allow_nan=False,separators=(',',':'))+'\n' for row in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),asset=asset['sha256'],meta=asset['meta'],
        plan=sha(draft),shader=sha(editor/'DevSpatial.shader'),model=sha(P/'axle100.py'),detail=sha(P/'springs100.py'),
        engine=inventory()['Unity'],game=sha(proof),motion=sha(P/'score100.py'),settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body


def frames(kind):
    import score100
    items=list(score100.pilot_rows())
    return [r for r in items if kind=='pilot' or r['tick']==30]


def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('van100-'+key)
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
    ticket=g.SingleWorker(W/'van100-worker.json')
    ticket.acquire()
    try:
        with reserve('van100-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('van100-*-attempt.json'))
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
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','Yamyam100.VanLab100.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,VAN100_KEY=key,VAN100_STAGE='pilot' if kind=='probe' else kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
            try:ticket.update(child=g.identity(proc.pid))
            finally:rc=proc.wait()
            assert rc==0,(rc,log)
        assert sha(target)==cfg['source'] and (folder/'done.txt').exists()
    finally:ticket.close()
    return folder,cfg




def review(folder,cfg,rows):
    with (folder/'trace.csv').open(encoding='utf-8-sig') as f:
        markers=list(csv.DictReader(f))
    assert len(markers)==2*len(rows)
    assert (folder/'done.txt').read_text('utf8').strip()==cfg['engine']['version']+' '+str(len(rows))
    assert len(list(folder.glob('*.png')))==len(rows)
    margin=540
    failures=[]
    images=[]
    sheets={}
    for i,row in enumerate(rows):
        block=i//16
        if i%16==0:
            sheet=Image.new('RGB',(4*312,4*312),'#101b29')
        frame=folder/f'{i:05}.png'
        images.append(sha(frame))
        with Image.open(frame)as pic:
            assert pic.size==(1080,1080)
            for panel in range(2):
                v=markers[i*2+panel]
                assert [int(v[k]) for k in ('frame','id','view','tick','panel')]==[i,row['id'],row['view'],row['tick'],panel]
                sample=pic.crop((0,540*panel,1080,540*(panel+1)))
                if ImageStat.Stat(sample.convert('L')).stddev[0]<5:
                    failures.append([i,panel,'contrast'])
                for key in 'pqr':
                    x,y=float(v[key+'X']),float(v[key+'Y'])-panel*540
                    if not (math.isfinite(x) and math.isfinite(y)):raise ValueError('Invalid projection')
                    edge=min(x,1080-x,y,540-y)
                    if edge<12:failures.append([i,panel,key,edge])
                    margin=min(edge,margin)
            sheet.paste(pic.resize((312,312),Image.Resampling.LANCZOS),(312*(i%4),312*((i%16)//4)))
        if i%16==15 or i+1==len(rows):
            dst=folder/f'overview-{block:02}.jpg'
            if not dst.exists():sheet.save(dst,quality=92,subsampling=0)
            sheets[dst.name]=sha(dst)
    report=dict(config=cfg,images=images,sheets=sheets,trace=sha(folder/'trace.csv'),minEdge=margin,flags=failures,
       keyframes=[(r['id'],r['view'],r['tick'])for r in rows],userApproval=False,finalCapture=False)
    dest=root/(folder.name+'-review.json')
    if not dest.exists():store(dest,report)
    assert read(dest)==json.loads(json.dumps(report))
    print(dest,sha(dest),len(images),'margin',margin,'flags',len(failures),failures[:4])


if __name__=='__main__':
    if sys.argv[1:] not in (['probe'],['pilot']):raise SystemExit('Choose probe or pilot')
    kind=sys.argv[1]
    rows=frames(kind)
    folder,cfg=capture(kind,rows)
    review(folder,cfg,rows)
