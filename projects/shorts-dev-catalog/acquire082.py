"""Check a documented silent source for the bridge study. Local only."""
from cc_sources import G,P,Q,inspect,sha,read,fetch,reserve


def acquire():
    pin=P/'trials/082-lead.json'
    assert sha(pin)=='89b1aa37327299f5981919a63e12c65a984adcce677a21a22c424247b3689781'
    spec=read(pin)
    key=spec['id']
    lead=Q/'leads/082'/f'{key}.json'
    assert sha(lead)==spec['metadata'] and sha(P/'trials/082-reference-listening.json')==spec['reference']
    assert all(sha(G/name)==v for name,v in spec['query'].items())
    r=inspect('082',key)
    assert r['license']=='Creative Commons Attribution license (reuse allowed)'
    assert r['formats'] and r['duration']==935 and 'available for content creators' in r['description']
    assert not any(key in p.read_text('utf8') for p in (P/'plans').glob('*.json'))
    dest=G/key
    rec=dest/'evidence.json'
    if not rec.exists():
        with reserve('acquire-082'):
            assert not list(dest.glob('*')) and sha(lead)==spec['metadata']
            fetch('082',key)
    ev=read(rec)
    assert all(r[k]==spec[k]==ev[k] for k in ('id','url','title','author','license'))
    assert sha(dest/ev['name'])==ev['sha256'] and not ev['publicUseConfirmed']
    stream,=ev['probe']['streams']
    assert (stream['width'],stream['height'],stream['codec_type'])==(1920,1080,'video')
    print('Local silent source',sha(rec),stream['avg_frame_rate'])


if __name__=='__main__':
    acquire()
