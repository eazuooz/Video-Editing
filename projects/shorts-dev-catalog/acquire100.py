"""Verify a BeamNG developer video linked by its own vehicle handling article."""
from cc_sources import G,P,Q,inspect,sha,read,fetch,reserve


def acquire():
    pin=P/'trials/100-lead.json'
    assert sha(pin)=='c4f256528cad8b4bdb3942050314d7ea0cdb0b6f5881f07f22cbc10fe1bb2901'
    spec=read(pin)
    key=spec['id']
    lead=Q/'leads/100'/f'{key}.json'
    assert sha(lead)==spec['metadata'] and sha(P/'trials/100-reference-listening.json')==spec['reference']
    assert all(sha(G/name)==v for name,v in spec['query'].items())
    r=inspect('100',key)
    assert r['id']=='FPX2qRQAnBo' and r['channel']==spec['channel']=='https://www.youtube.com/channel/UCTX0E9xUdeXLfc8n9f7xR7A'
    assert r['author']=='BeamNG' and r['duration']==285 and r['title']=='Vehicle Handling in BeamNG.drive'
    assert spec['publisher']=='https://www.beamng.com/game/news/announce/vehicle-handling-overview/'
    item,=[item for item in read(G/'100-cc-publisher-links.json')['items'] if item['id']==key]
    assert item['source']==spec['publisher'] and spec['terms']=='https://www.beamng.com/game/about/faq/'
    assert r['formats'] and r['license'] is None  # Permission is from the developer's FAQ.
    assert not any(key in p.read_text('utf8') for p in (P/'plans').glob('*.json'))
    dest=G/key
    rec=dest/'evidence.json'
    if not rec.exists():
        with reserve('acquire-handling100'):
            assert not list(dest.glob('*')) and sha(lead)==spec['metadata']
            fetch('100',key)
    ev=read(rec)
    assert all(r[k]==spec[k]==ev[k] for k in ('id','url','title','author','license'))
    assert sha(dest/ev['name'])==ev['sha256'] and not ev['publicUseConfirmed']
    stream,=ev['probe']['streams']
    assert (stream['width'],stream['height'],stream['codec_type'])==(1920,1080,'video')
    print('Local silent source',sha(rec),stream['avg_frame_rate'])


if __name__=='__main__':
    acquire()
