"""Check each seek separately and retain the initial aggregate counter."""
from package096 import D, O, P, qa, read, reserve, sha, subprocess


def audit():
    assert sha(O/'review.html')=='667b734dabdbdab83ac7e3e86e029050a6b24bf3e20b191070355116dc29961c'
    before=qa/'board-667b734dabdbdab8-playback.json'
    assert sha(before)=='c3aeb781e3696b3332f7efc5d19cb5f82492ed6ca51b4a3901bbcb57fe27e637'
    old=read(before)
    assert old['dropped']==1 and old['decoded']==3643
    path=qa/'board-667b734dabdbdab8-seek-audit.json'
    method=P/'seek096.cjs'
    if not path.exists():
        with reserve('seek-audit-096'):
            subprocess.run(['node',str(method),str(D),'board'],check=True,timeout=100)
    data=read(path)
    assert data['method']==sha(method)
    for name in ('sha','source','dimensions','mode','rate','callbacks','outputMuted'):
        assert data[name]==old[name]
    assert data['sha']==sha(O/'096/captioned.mp4') and data['audioBytes']>0
    assert [a[0] for a in data['quality']]==[a[0] for a in old['seen']]
    assert len(data['quality'])==126
    assert all(b[1]>a[1] for a,b in zip(data['quality'],data['quality'][1:]))
    print(sha(path),data['decoded'],data['dropped'])
    assert data['dropped']==0 and all(x[2]==0 for x in data['quality'])


if __name__=='__main__':
    audit()
