"""Check a documented silent source for the fishing rewards study. Local only."""
from cc_sources import G,P,Q,inspect,sha,read,fetch,reserve


def acquire():
    pin=P/'trials/099-lead.json'
    assert sha(pin)=='b9da7232a933b863402fac37129d501b3e3fc9647fc9d9829926d506bc588f77'
    spec=read(pin)
    key=spec['id']
    lead=Q/'leads/099'/f'{key}.json'
    assert sha(lead)==spec['metadata'] and sha(P/'trials/099-reference-listening.json')==spec['reference']
    assert all(sha(G/name)==v for name,v in spec['query'].items())
    r=inspect('099',key)
    assert r['license']=='Creative Commons Attribution license (reuse allowed)'
    assert r['formats'] and r['duration']==536 and 'ASMR Minecraft Fishing' in r['title']
    assert not any(key in p.read_text('utf8') for p in (P/'plans').glob('*.json'))
    dest=G/key
    rec=dest/'evidence.json'
    if not rec.exists():
        with reserve('resume-099'):
            part=dest/'game.mp4.part'
            assert list(dest.iterdir())==[part] and sha(lead)==spec['metadata']
            note=P/'trials/099-partial.json'
            assert sha(note)=='4ec465edee58dc80232d0192f408b27ccbf90ea27170f5486ac4a479a9f74c8c'
            m=read(note)
            assert sha(Q/'099'/m['partial'])==sha(part)==m['sha256'] and not m['usable']
            fetch('099',key)
    ev=read(rec)
    assert all(r[k]==spec[k]==ev[k] for k in ('id','url','title','author','license'))
    assert sha(dest/ev['name'])==ev['sha256'] and not ev['publicUseConfirmed']
    stream,=ev['probe']['streams']
    assert (stream['width'],stream['height'],stream['codec_type'])==(1920,1080,'video')
    print('Local silent source',sha(rec),stream['avg_frame_rate'])


if __name__=='__main__':
    acquire()
