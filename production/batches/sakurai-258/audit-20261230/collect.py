"""Read-only inspection of the approved file locations. Audit cache stays on D:."""
from pathlib import Path
import hashlib, sys, time, traceback
from concurrent.futures import ThreadPoolExecutor
from queue import Queue
import subprocess as sp

batch = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(batch))
from inventory import BOARD, load, save
from review_local import route, cards
from inspect_design import RECEIPTS

base = Path("D:/YamyamProduction/sakurai-audit-20261230")
state = load(batch/"state.json")
proxy = base/"samples"
for name in ("samples", "copied", "decoded", "errors", "analysis"):
    (base/name).mkdir(exist_ok=True,parents=True)

def roster():
    rows=[]
    for code, row in state['delivered'].items():
        draft=batch/state["draftRoot"][code[0]]/code
        ep=row["episode"]
        out=batch/row["folder"]/"output"/ep
        files=load(draft/"delivery.json")['files']
        rows.append(dict(code=code,title=load(draft/"narration.json")["title"],
                file=str(out/(ep+'.captioned.mp4')),ko=str(out/(ep+'.ko.srt')),en=str(out/(ep+'.en.srt')),
                sha256=files[ep+'.captioned.mp4'],hashes=files,frames=row["frames"],url=row["review"],draft=str(draft)))
    updated={t['episode']:t for t in load(BOARD/'quality-20261220/revisions.json')['checks']}
    for c,orig in zip(cards(),RECEIPTS,strict=True):
        ep=c['id'];out=route(ep)[2];code=ep.replace("DS","D")
        hashes=updated.get(ep,orig)['hashes']
        rows.append(dict(code=code,title=c['title'],file=str(out/(ep+'.captioned.mp4')),
                ko=str(out/(ep+'.ko.srt')),en=str(out/(ep+'.en.srt')),
                sha256=hashes[ep+'.captioned.mp4'],hashes=hashes,frames=round(c['duration']*60),
                url='http://127.0.0.1:9357/'+ep+'/captioned.mp4',chapters=c["chapters"]))
    assert len(rows)==210
    return rows

def copy(row):
    c=row['code']
    path=Path(row["file"])
    dest=base/"copied"/(c+'.mp4')
    tag=dest.with_suffix('.json')
    if tag.exists() and dest.exists() and load(tag)["sha256"]==row.get("sha256") and row.get('sha256'):
        return dest
    hash=hashlib.sha256()
    with path.open('rb') as f,dest.open('wb') as out:
        while data:=f.read(4<<20):
            hash.update(data)
            out.write(data)
    actual=hash.hexdigest()
    if row.get('sha256') and row["sha256"].lower()!=actual:
        raise ValueError('file mismatch '+c+' '+actual)
    save(tag,dict(sha256=actual,size=dest.stat().st_size))
    return dest

def decode(row,path,hardware):
    code=row["code"]
    log=base/'decoded'/(code+'.json')
    output=proxy/(code+'.nv12')
    signature=load(path.with_suffix(".json"))['sha256']
    if (log.exists() and output.exists() and load(log).get('sha')==signature and
        output.stat().st_size==load(log)['samples']*384*324):
        return
    start=time.monotonic()
    args=['ffmpeg','-y','-nostdin','-hide_banner','-v','error','-xerror','-threads','3','-filter_threads','1']
    vf='fps=6,scale=384:216:flags=fast_bilinear,format=nv12'
    if hardware:
        args+=['-c:v','h264_cuvid','-resize','384x216']
        vf='fps=6,format=nv12'
    result=sp.run(args+['-i',str(path),'-map','0:v:0','-an','-vf',vf,'-f','rawvideo',str(output)],
               creationflags=sp.BELOW_NORMAL_PRIORITY_CLASS,stderr=sp.PIPE)
    if result.returncode:
        if hardware:return decode(row,path,False)
        raise IOError(result.stderr.decode(errors='replace')[-550:])
    size=output.stat().st_size
    assert size%(384*216*3//2)==0 and size>0
    samples=size//(384*216*3//2)
    save(log,dict(code=code,sha=signature,samples=samples,hw=hardware,seconds=round(time.monotonic()-start,1)))
    print('decoded',code,samples,'gpu' if hardware else 'cpu', round(time.monotonic()-start,1),flush=True)

def failed(row):
    log=traceback.format_exc()
    (base/'errors'/(row['code']+'.txt')).write_text(log,encoding='utf8')
    print(row['code'],log,flush=True)

def collect(rows,workers):
    failed_before=[]
    for row in rows:
        old=base/'errors'/(row['code']+'.txt')
        if old.is_file():failed_before.append(old)
    for error in failed_before:error.rename(error.with_suffix(f'.{time.time_ns()}.prior'))
    todo=Queue(maxsize=7)
    def consume(hardware):
        while True:
            task=todo.get()
            if task is None:return
            row,path=task
            try:decode(row,path,hardware)
            except Exception:failed(row)
    with ThreadPoolExecutor(len(workers)) as pool:
        jobs=[pool.submit(consume,hw) for hw in workers]
        try:
            for row in rows:
                try:todo.put((row,copy(row)))
                except Exception:failed(row)
        finally:
            for j in jobs:todo.put(None)
            for j in jobs:j.result()

if __name__=='__main__':
    if len(sys.argv)==1:
        rows=roster()
        save(base/'core.json',rows)
    else:
        rows=load(base/sys.argv[1])
    collect(rows,[True,False,False,False])
    if any((base/'errors'/(r['code']+'.txt')).exists() for r in rows):
        raise SystemExit('Read errors in audit cache')
