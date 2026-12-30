"""Checkpoint sibling inventory only. A successful inventory never releases footage."""
from pathlib import Path
import hashlib, json, sys
import psutil
import sibling_manifest as packages
from series import P,Q,read,sha,store,disk

def files(key):
    yield packages.SIBLING/f'plans/{key}.json'
    yield packages.SIBLING/f'records/{key}.json'
    yield packages.ROOT/f'work/{key}/edit.json'
    for name in packages.FILES:
        yield packages.ROOT/'output'/key/name
    review=packages.ROOT/'review'/key
    for name in ('checks.json','final-mix-asr.json','mobile-375.jpg'):
        yield review/name
    yield from sorted(review.glob('sheet-*.jpg'))

def signature(key):
    facts=[]
    for path in files(key):
        try:
            s=path.stat()
            facts.append((str(path.resolve()),s.st_size,s.st_mtime_ns,s.st_ino,
                          None if path.suffix=='.mp4' else sha(path)))
        except FileNotFoundError:
            facts.append((str(path),None))
    return hashlib.sha256(json.dumps(facts).encode()).hexdigest()

def pins():
    return {p.name:sha(p) for p in (Path(__file__),P/'sibling_manifest.py',P/'queue.json',
            packages.SIBLING/'claims.json',packages.STATUS,P/'external-completions.json')}

def inventory():
    disk()
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    before=pins()
    _,old,claims,records,pending=packages.scope()
    keys=sorted(set(old)|set(claims)|records)
    root=Q/('siblings-'+hashlib.sha256(json.dumps(before).encode()).hexdigest()[:20])
    root.mkdir(exist_ok=True)
    rows={}
    print(root, len(keys),flush=True)
    for n in keys:
        key=f'{n:03}'
        status=signature(key)
        checkpoint=root/(key+'-'+status+'.json')
        if checkpoint.exists():
            saved=read(checkpoint)
            packages.require(saved['signature']==status and saved['sources']==before and
                             saved['row']['n']==n, 'check inventory '+key)
            item=saved['row']
        else:
            item=packages.scan([n])['rows'][key]
            packages.require(signature(key)==status and before==pins(),'inputs changed '+key)
            store(checkpoint,dict(signature=status,sources=before,row=item))
        rows[key]=item
        if item['holds'] or len(rows)%10==0:
            print(len(rows),key,item['holds'],flush=True)
    packages.require(before==pins(),'catalog updated during inventory')
    packages.finalize(rows)
    summary=dict(scanned=len(keys),historical=sorted(old),pendingWithoutRecord=sorted(set(pending)-records),
                 verified=[r['n'] for r in rows.values() if r['verified']],
                 holds={k:r['holds'] for k,r in rows.items() if r['holds']},reviewComplete=False)
    report=dict(sources=before,summary=summary,rows=rows)
    dest=root/'file-audit.json'
    packages.require(not dest.exists() or read(dest)==report,'inventory already exists with different content')
    store(dest,report)
    print(dest,sha(dest),summary,flush=True)

if __name__=='__main__' and sys.argv[1:]==['--inventory']:
    inventory()
