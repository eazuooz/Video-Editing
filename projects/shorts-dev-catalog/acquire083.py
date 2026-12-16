"""Check a documented silent source for the gem study. Local only."""
from cc_sources import G,P,Q,inspect,sha,read,fetch,reserve


def acquire():
    pin=P/'trials/083-lead.json'
    assert sha(pin)=='b31a091883e0f49f39c2ad45ab2840f777c464d042630829860e35918c1e50b6'
    spec=read(pin)
    key=spec['id']
    lead=Q/'leads/083'/f'{key}.json'
    assert sha(lead)==spec['metadata'] and sha(P/'trials/083-reference-listening.json')==spec['reference']
    assert all(sha(G/name)==v for name,v in spec['query'].items())
    r=inspect('083',key)
    assert r['license']=='Creative Commons Attribution license (reuse allowed)'
    assert r['formats'] and r['duration']==455 and 'Gems in the Rough' in r['description']
    assert not any(key in p.read_text('utf8') for p in (P/'plans').glob('*.json'))
    dest=G/key
    rec=dest/'evidence.json'
    if not rec.exists():
        with reserve('acquire-083'):
            assert not list(dest.glob('*')) and sha(lead)==spec['metadata']
            fetch('083',key)
    ev=read(rec)
    assert all(r[k]==spec[k]==ev[k] for k in ('id','url','title','author','license'))
    assert sha(dest/ev['name'])==ev['sha256'] and not ev['publicUseConfirmed']
    stream,=ev['probe']['streams']
    assert (stream['width'],stream['height'],stream['codec_type'])==(1920,1080,'video')
    print('Local silent source',sha(rec),stream['avg_frame_rate'])


if __name__=='__main__':
    acquire()
