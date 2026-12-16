"""Check a documented silent source for the rooms and doorways study. Local only."""
from cc_sources import G,P,Q,inspect,sha,read,fetch,reserve


def acquire():
    pin=P/'trials/098-lead.json'
    assert sha(pin)=='8edbad1642f5b5e7e008bde65d0a04216776145df1561e4a93a1c6314ddeedbd'
    spec=read(pin)
    key=spec['id']
    lead=Q/'leads/098'/f'{key}.json'
    assert sha(lead)==spec['metadata'] and sha(P/'trials/098-reference-listening.json')==spec['reference']
    assert all(sha(G/name)==v for name,v in spec['query'].items())
    r=inspect('098',key)
    assert r['license']=='Creative Commons Attribution license (reuse allowed)'
    assert r['formats'] and r['duration']==948 and 'The Sims 4 Walkthrough' in r['title']
    assert not any(key in p.read_text('utf8') for p in (P/'plans').glob('*.json'))
    dest=G/key
    rec=dest/'evidence.json'
    if not rec.exists():
        with reserve('acquire-098'):
            assert not list(dest.glob('*')) and sha(lead)==spec['metadata']
            fetch('098',key)
    ev=read(rec)
    assert all(r[k]==spec[k]==ev[k] for k in ('id','url','title','author','license'))
    assert sha(dest/ev['name'])==ev['sha256'] and not ev['publicUseConfirmed']
    stream,=ev['probe']['streams']
    assert (stream['width'],stream['height'],stream['codec_type'])==(1920,1080,'video')
    print('Local silent source',sha(rec),stream['avg_frame_rate'])


if __name__=='__main__':
    acquire()
