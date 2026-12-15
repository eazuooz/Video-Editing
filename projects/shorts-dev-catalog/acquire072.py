"""Acquire a credited gameplay source for local picture review only."""
from footage import setup, store, disk
import subprocess, json
from cc_sources import G, Q, P, inspect, reserve, read, sha


def run(n):
    k, key, candidate_sha = {
        72: ('072', 'cHKJCAOHFuo', 'd793d1f447509987721df5c13517e640bcf78a29c8503d80932cd22bcd28354e'),
    }[n]
    f = P / f'trials/{k}-source-clean.json'
    assert sha(f) == candidate_sha
    spec = read(f)
    assert key == spec['id'] and spec['n'] == n
    assert sha(P/f'trials/{k}-reference-listening.json') == spec['reference']
    assert all(sha(G/k) == pin for k, pin in spec['query'].items())
    meta = Q / 'leads' / k / (key + '.json')
    assert sha(meta) == spec['metadata']
    lead = inspect(k, key)
    assert lead['license'] == 'Creative Commons Attribution license (reuse allowed)'
    assert any(t['fps'] == 30 for t in lead['formats'])
    assert not any(key in p.read_text('utf8') for p in (P/'plans').glob('*.json'))
    target = G/key
    receipt = target/'evidence.json'
    if not receipt.exists():
        with reserve('acquire-'+k):
            assert not receipt.exists() and sha(meta) == spec['metadata']
            disk()
            output = target/'game-fhd.mp4'
            part = target/'game.mp4.part'
            assert sha(part) == "ba4cb9e72dd85abb8aedc0c3d67803bf0114b588e3313e9263aa0821f00cccd5"
            assert not output.exists()
            fmt, = [t for t in lead['formats'] if t['format_id']=='137']
            with setup(format='137',http_chunk_size=1048576,outtmpl=str(output)) as y:
                y.params['retries']=4
                info = y.extract_info(spec['url'], download=False)
                assert info['id']==key and info['duration']==lead['duration'] and info['acodec']=='none'
                assert (info['width'],info['height'],info['fps'])==(1920,1080,30)
                assert info['license']==lead['license'] and info['uploader']==lead['author']
                assert info['filesize']==fmt['filesize']==50026918
                y.process_info(info)
            assert output.stat().st_size==fmt['filesize']
            probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
                       'format=duration:stream=codec_type,width,height,avg_frame_rate','-of','json',str(output)]))
            s,=probe['streams']
            assert s['codec_type']=='video' and s['avg_frame_rate']=='30/1'
            record={name:spec[name] for name in ['url','id','title','author','license']}
            record.update(probe=probe,name=output.name,sha256=sha(output),format=137,publicUseConfirmed=False)
            store(receipt,record)
    evidence = read(receipt)
    assert not evidence['publicUseConfirmed']
    for name in ('id','author','license','url','title'):
        assert evidence[name] == spec[name]
    assert sha(target/evidence['name']) == evidence['sha256']
    stream, = evidence['probe']['streams']
    assert stream['codec_type'] == 'video' and (stream['width'],stream['height']) == (1920,1080)
    print('Local silent source', sha(receipt), stream['avg_frame_rate'])


if __name__ == '__main__':
    import sys
    run(int(sys.argv[1]))
