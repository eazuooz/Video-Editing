"""Check a documented silent source for the group arrival study. Local only."""
from cc_sources import G,P,Q,inspect,sha,read,fetch,reserve


def acquire():
    pin=P/'trials/097-lead-c.json'
    assert sha(pin)=='3a2e66e74b6acf0793bcda4437105a84a0173b7c1b2774f51bfc55a04c298bd3'
    spec=read(pin)
    key=spec['id']
    lead=Q/'leads/097'/f'{key}.json'
    assert sha(lead)==spec['metadata'] and sha(P/'trials/097-reference-listening.json')==spec['reference']
    assert all(sha(G/name)==v for name,v in spec['query'].items())
    r=inspect('097',key)
    assert r['license']=='Creative Commons Attribution license (reuse allowed)'
    assert r['formats'] and r['duration']==547 and '0 A.D. - Alpha 14' in r['title']
    assert not any(key in p.read_text('utf8') for p in (P/'plans').glob('*.json'))
    dest=G/key
    rec=dest/'evidence.json'
    if not rec.exists():
        with reserve('acquire-097'):
            assert not list(dest.glob('*')) and sha(lead)==spec['metadata']
            fetch('097',key)
    ev=read(rec)
    assert all(r[k]==spec[k]==ev[k] for k in ('id','url','title','author','license'))
    assert sha(dest/ev['name'])==ev['sha256'] and not ev['publicUseConfirmed']
    stream,=ev['probe']['streams']
    assert (stream['width'],stream['height'],stream['codec_type'])==(1920,1080,'video')
    print('Local silent source',sha(rec),stream['avg_frame_rate'])


if __name__=='__main__':
    acquire()
