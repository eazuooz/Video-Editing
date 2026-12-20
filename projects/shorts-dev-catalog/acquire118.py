"""Bring in a single attributed gameplay candidate. No audio or publishing."""
from series import P,Q,D,O,read,sha,reserve
from production_scope import excluded
from cc_sources import inspect,fetch


def current():
    assert 118 not in excluded() and 118 in read(O/'status.json')['remaining']
    assert not (P.parent/'shorts-dev-claude/records/118.json').exists()
    assert not (D.parents[1]/'shorts-dev-claude/v1/output/118').exists()
    assert not (P/'delivery/118.json').exists() and not (O/'118/captioned.mp4').exists()
    path=P/'trials/118-lead.json'
    assert sha(path)=='3f5ce1577902dad32ac3b7a5d8a816da68f014a6ba248885c62ceb48f3e0d52b'
    task=read(path)
    assert task['referenceStudy']['survey']==sha(Q/'118/reference-survey.json')
    assert task['queue']==sha(P/'queue.json')
    assert read(P/'drafts/118-pilot.json')['study']==sha(path)
    assert all(sha(P/name)==h for name,h in task['consumer'].items())
    assert all(sha(D/'game'/name)==h for name,h in task['queries'].items())
    first=task['candidates'][0]
    key=task['preferred']
    assert key==first['id']=='XYCm3En92_E'
    assert sha(Q/'leads/118'/(key+'.json'))==first['metadata']
    info=inspect('118',key)
    assert all(info[k]==v for k,v in first.items() if k!='metadata')
    assert info['license']=='Creative Commons Attribution license (reuse allowed)'
    assert info['duration']==360 and any(f['fps']==25 and f['ext']=='mp4' for f in info['formats'])
    assert not any(read(f).get('clip')==key for f in (P/'plans').glob('*.json'))
    return info


def acquire():
    info=current()
    dest=D/'game'/info['id']
    record=dest/'evidence.json'
    if not record.exists():
        with reserve('game-candidate-118'):
            assert not list(dest.glob('*')) and current()==info
            fetch('118',info['id'])
    item=read(record)
    assert all(item[k]==info[k] for k in ('id','title','author','url','license'))
    assert sha(dest/item['name'])==item['sha256'] and not item['publicUseConfirmed']
    stream,=item['probe']['streams']
    assert (stream['width'],stream['height'],stream['codec_type'])==(1920,1080,'video')
    assert stream['avg_frame_rate']=='25/1'
    print('Local observation candidate',sha(record),stream['avg_frame_rate'])


if __name__=='__main__':
    import sys
    if not __debug__:raise RuntimeError('Checks required')
    if sys.argv[1:]==['--acquire']:acquire()
    elif not sys.argv[1:]:print(current()['title'])
    else:raise ValueError('Expected --acquire or no arguments')
