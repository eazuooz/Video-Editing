"""Check a documented silent source for the fishing rewards study. Local only."""
from cc_sources import G,P,Q,inspect,sha,read,fetch,reserve


def acquire():
    pin=P/'trials/099-lead-b.json'
    assert sha(pin)=='9736f9ff54c281323d3351e17da73d806a5efea8a6cc2fb90303e3722aaa6d7b'
    spec=read(pin)
    key=spec['id']
    lead=Q/'leads/099'/f'{key}.json'
    assert sha(lead)==spec['metadata'] and sha(P/'trials/099-reference-listening.json')==spec['reference']
    assert all(sha(G/name)==v for name,v in spec['query'].items())
    r=inspect('099',key)
    assert r['license']=='Creative Commons Attribution license (reuse allowed)'
    assert r['formats'] and r['duration']==1151 and 'Fishin' in r['title']
    assert not any(key in p.read_text('utf8') for p in (P/'plans').glob('*.json'))
    dest=G/key
    rec=dest/'evidence.json'
    if not rec.exists():
        with reserve('acquire-lake099'):
            assert not list(dest.glob('*')) and sha(lead)==spec['metadata']
            fetch('099',key)
    ev=read(rec)
    assert all(r[k]==spec[k]==ev[k] for k in ('id','url','title','author','license'))
    assert sha(dest/ev['name'])==ev['sha256'] and not ev['publicUseConfirmed']
    stream,=ev['probe']['streams']
    assert (stream['width'],stream['height'],stream['codec_type'])==(1920,1080,'video')
    print('Local silent source',sha(rec),stream['avg_frame_rate'])


if __name__=='__main__':
    acquire()
