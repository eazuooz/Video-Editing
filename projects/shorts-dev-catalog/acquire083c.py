"""Request the uploader's separate 1080p AVC presentation for local review.
A partial AV1 transfer is not an accepted source. Neither its bytes nor its file name are reused.
"""
from cc_sources import D, P, Q, G, read, sha, inspect, setup, disk, reserve, store
import json
import subprocess


def acquire():
    record = P/'trials/083-avc.json'
    assert sha(record)=='487d6215390f438bf5f1c3904a2ee4d38be11b6b3815fe156f334b8ff0bbc872'
    spec = read(record)
    key = spec['id']
    src = Q/'leads/083'/(key+'.json')
    assert sha(src)==spec['metadata']
    lead = inspect('083',key)
    assert lead['license']=='Creative Commons Attribution license (reuse allowed)'
    assert all(sha(G/name)==pin for name,pin in spec['query'].items())
    assert sha(P/'trials/083-reference-listening.json')==spec['reference']
    assert not any(key in path.read_text('utf8') for path in (P/'plans').glob('*.json'))
    folder = G/key
    receipt = folder/'evidence.json'
    destination = folder/'game-avc.mp4'
    assert sha(folder/'game.mp4.part')==spec['incomplete']
    assert not receipt.exists() and not list(folder.glob('game-avc*'))
    disk()
    with reserve('acquire-083-avc'):
        with setup(format='299',outtmpl=str(destination)) as y:
            info = y.extract_info(lead['url'],download=False)
            assert info['id']==key and info['duration']==lead['duration']<=2400
            assert info['license']==lead['license'] and info['title']==lead['title']
            assert info['uploader']==lead['author'] and info['acodec']=='none'
            assert info['vcodec'].startswith('avc1.') and info['filesize']==spec['bytes']
            assert (info['width'],info['height'])==(1920,1080)
            y.process_info(info)
        assert destination.stat().st_size==spec['bytes']
        probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
            'format=duration:stream=codec_type,codec_name,width,height,avg_frame_rate','-of','json',str(destination)]))
        stream,=probe['streams']
        assert (stream['codec_type'],stream['codec_name'],stream['width'],stream['height'])==('video','h264',1920,1080)
        assert abs(float(probe['format']['duration'])-lead['duration'])<1
        ev={k:lead[k] for k in ('url','id','title','author','license')}
        ev.update(sha256=sha(destination),probe=probe,name=destination.name,publicUseConfirmed=False)
        assert not receipt.exists()
        store(receipt,ev)
        print(sha(receipt),ev['sha256'],stream['avg_frame_rate'])


if __name__=='__main__':
    acquire()
