"""Bring the inspected, silent source into this catalog without changing the archive."""
from pathlib import Path
import hashlib
import sys

import revision_windows117 as obs
from series import D,P,Q,W,read,sha,reserve,guard
from scene_windows import require,digest

NOTES = {117:'b165bec92015462373ab6435706c7b8bc99a56d3e235c3a69b1e847779c20bc1',
         118:'8701133f0af3b781e2e0b1cc0befa3370b255676c61a5003d8847f7e3dea6d0d',
         119:'a273566a4ea517d3996deb945078b08b00ec13884f3f8c9ea70af9d31aadfa54'}


def prepare(n):
    require(__debug__ and n in NOTES,'Expected a reviewed local game')
    info = obs.prepare(n)
    path = P/f'trials/{n}-revision-field-v1.json'
    note = obs.checked(path,NOTES[n])
    history = dict(info,sourcePath=info['archive'])
    log = obs.target(history)/'frames.json'
    observed = obs.checked(log,note['proof'])
    require(all(observed[k]==v for k,v in history.items()) and log==Path(note['log'])
            and observed['sourceRehashed'] and observed['decoded'] and note['clip']==info['clip']
            and note['source']==info['source'] and note['localReviewOnly'] and not note['publicUseConfirmed']
            and not observed['sourceAudio'],'Inspect the original study')
    clip = info['clip']
    folder = D/'game'/clip
    require(folder.resolve()==D.resolve()/'game'/clip and not folder.is_symlink(),'Wrong target')
    src = Path(info['archive'])
    require(src==obs.catalog.ROOT/'game'/clip/'game.mp4' and src.resolve()!=folder.resolve()/'game.mp4',
            'Source and copy must remain separate')
    return dict(n=n,clip=clip,source=src.parent.as_posix(),target=folder.as_posix(),driver=sha(Path(__file__)),
                proof=note['proof'],samples=NOTES[n],localReviewOnly=True,silentVideoOnly=True,
                files={'evidence.json':info['evidence'],'game.mp4':info['source']},bytes=info['sourceBytes'],
                humanApproved=False,publicUseConfirmed=False,uploaded=False)


def verified(folder,record):
    require(set(p.name for p in folder.iterdir())==set(record['files']) and
            (folder/'game.mp4').stat().st_size==record['bytes'],'Unexpected contents')
    for name,pin in record['files'].items():
        path = folder/name
        require(path.is_file() and not path.is_symlink() and path.resolve()==folder.resolve()/name and
                sha(path)==pin,'Inspect local source '+name)


def duplicate(source,target,pin,active):
    require(source.is_file() and not source.is_symlink() and not target.is_symlink(),'Recheck source files')
    if target.exists():
        require(target.is_file() and sha(target)==pin,'Inspect a prior partial copy')
        return
    h = hashlib.sha256()
    with source.open('rb') as f, target.open('xb') as out:
        while data:=f.read(4*1024*1024):
            h.update(data)
            out.write(data)
    require(h.hexdigest()==pin and sha(target)==pin,'Changed during transfer')
    active()


def stage(n,key):
    request = prepare(n)
    require(digest(request)==key,'Preview the same local source')
    dest,src = Path(request['target']),Path(request['source'])
    receipt = Q/str(n)/('local-source-'+key[:16]+'.json')
    tmp = dest.parent/('.'+dest.name+'-'+key[:16])
    require(tmp.resolve()==dest.parent.resolve()/tmp.name and not tmp.is_symlink()
            and receipt.resolve()==D.resolve()/'review'/str(n)/receipt.name,'Recheck paths')
    g=guard()
    require(not g.LEASE.exists() and not any(W.glob('*worker.json')) and not g.busy_reason()
            and not any((obs.catalog.ROOT/'work').glob('*worker.json')),'Busy')
    def active():
        obs.active(g,n)
        require(prepare(n)==request,'Source changed')
    with reserve('verify-local-game-'+str(n)):
        active()
        if not dest.exists():
            require(not receipt.exists(),'Inspect previous copy receipt')
            tmp.mkdir(exist_ok=True)
            for name,pin in request['files'].items():
                duplicate(src/name,tmp/name,pin,active)
            verified(tmp,request)
            active()
            require(not dest.exists(),'New target already present')
            tmp.rename(dest)
        verified(dest,request)
        active()
        require(all(sha(src/name)==pin for name,pin in request['files'].items()),'Archive changed')
        active()
        if not receipt.exists():
            obs.rev.save_new(receipt,request)
        require(read(receipt)==request,'Receipt differs')
        print(n,receipt.name,sha(receipt))


if __name__=='__main__':
    if len(sys.argv)==1:
        for n in NOTES:
            item=prepare(n)
            print(n,item['clip'],digest(item),'exists',Path(item['target']).exists())
    elif len(sys.argv)==4 and sys.argv[1]=='--copy':
        stage(int(sys.argv[2]),sys.argv[3])
    else:
        raise SystemExit('Preview, then --copy N KEY')
