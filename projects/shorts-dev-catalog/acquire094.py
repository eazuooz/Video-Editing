"""Check a documented silent source for the furniture interaction study. Local only."""
from cc_sources import G,P,Q,inspect,sha,read,fetch,reserve


def acquire():
    pin=P/'trials/094-lead.json'
    assert sha(pin)=='1ca252411f625a7cb9eb5ec4cd77c1b1c4c3ad3a2cef19b98e06e61b04f336cc'
    spec=read(pin)
    key=spec['id']
    lead=Q/'leads/094'/f'{key}.json'
    assert sha(lead)==spec['metadata'] and sha(P/'trials/094-reference-listening.json')==spec['reference']
    assert all(sha(G/name)==v for name,v in spec['query'].items())
    r=inspect('094',key)
    assert r['license']=='Creative Commons Attribution license (reuse allowed)'
    assert r['formats'] and r['duration']==41 and 'The Sims 2' in r['title']
    assert not any(key in p.read_text('utf8') for p in (P/'plans').glob('*.json'))
    dest=G/key
    rec=dest/'evidence.json'
    if not rec.exists():
        with reserve('acquire-094'):
            assert not list(dest.glob('*')) and sha(lead)==spec['metadata']
            fetch('094',key)
    ev=read(rec)
    assert all(r[k]==spec[k]==ev[k] for k in ('id','url','title','author','license'))
    assert sha(dest/ev['name'])==ev['sha256'] and not ev['publicUseConfirmed']
    stream,=ev['probe']['streams']
    assert (stream['width'],stream['height'],stream['codec_type'])==(1920,1080,'video')
    print('Local silent source',sha(rec),stream['avg_frame_rate'])


if __name__=='__main__':
    acquire()
