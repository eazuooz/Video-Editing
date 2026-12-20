"""Bring in a single attributed gameplay candidate. No audio or publishing."""
from series import P,Q,D,O,read,sha,reserve
from production_scope import excluded
from cc_sources import inspect,fetch


def current():
    assert 106 not in excluded() and 106 in read(O/'status.json')['remaining']
    assert not (P.parent/'shorts-dev-claude/records/106.json').exists()
    assert not (D.parents[1]/'shorts-dev-claude/v1/output/106').exists()
    assert not (P/'delivery/106.json').exists() and not (O/'106/captioned.mp4').exists()
    path=P/'trials/106-game-candidates.json'
    assert sha(path)=='eeaccf327a269d923d1eec6b888d2a94f110297aae4ed8007c1f9380f0efcb28'
    task=read(path)
    assert task['sources']==sha(P/'trials/106-lead.json')
    assert task['reference']==sha(P/'trials/106-reference-listening.json')
    assert all(sha(P/name)==h for name,h in task['consumer'].items())
    assert all(sha(D/'game'/name)==h for name,h in task['queries'].items())
    first=task['candidates'][0]
    key=task['preferred']
    assert key==first['id']=='uTkS3WUUzvs'
    assert sha(Q/'leads/106'/(key+'.json'))==first['metadata']
    info=inspect('106',key)
    assert all(info[k]==v for k,v in first.items() if k!='metadata')
    assert info['license']=='Creative Commons Attribution license (reuse allowed)'
    assert info['duration']==265 and any(f['fps']==60 and f['ext']=='mp4' for f in info['formats'])
    assert not any(read(f).get('clip')==key for f in (P/'plans').glob('*.json'))
    return info


def acquire():
    info=current()
    dest=D/'game'/info['id']
    record=dest/'evidence.json'
    if not record.exists():
        with reserve('game-candidate-106'):
            assert not list(dest.glob('*')) and current()==info
            fetch('106',info['id'])
    item=read(record)
    assert all(item[k]==info[k] for k in ('id','title','author','url','license'))
    assert sha(dest/item['name'])==item['sha256'] and not item['publicUseConfirmed']
    stream,=item['probe']['streams']
    assert (stream['width'],stream['height'],stream['codec_type'])==(1920,1080,'video')
    print('Local observation candidate',sha(record),stream['avg_frame_rate'])


if __name__=='__main__':
    acquire()
