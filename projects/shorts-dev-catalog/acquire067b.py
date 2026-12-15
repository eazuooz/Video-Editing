"""Acquire a credited gameplay source for local picture review only."""
from cc_sources import G, Q, P, fetch, inspect, reserve, read, sha


def run(n):
    k, key, candidate_sha = {
        67: ('067', 'wvEufS_bIz0', '026d63f5d1721655e7cb8653026b76e36128b4de988b0559538fa9c5f2cbf5e2'),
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
    assert any(t['fps'] == 60 for t in lead['formats'])
    assert not any(key in p.read_text('utf8') for p in (P/'plans').glob('*.json'))
    target = G/key
    receipt = target/'evidence.json'
    if not receipt.exists():
        with reserve('acquire-'+k):
            assert not receipt.exists() and sha(meta) == spec['metadata']
            assert not target.exists() or not any(target.iterdir())
            fetch(k, key)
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
