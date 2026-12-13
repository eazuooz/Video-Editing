"""Change the level of line 26 only. Reuse the checked encoded video streams."""
from edit041 import *
import av

def packets(path):
    with av.open(str(path)) as m:
        track=m.streams.video[0]
        return [(x.pts*track.time_base,hashlib.sha256(bytes(x)).hexdigest())
                for x in m.demux(track) if x.pts is not None]

def replace_mix():
    check_inputs()
    prior=b/'edition-eb444c91c2ef8b5d'
    old=W/'edition041-eb444c91c2ef8b5d'
    assert sha(prior/'encoded.json')=='cf0beba2e23c405c8fe268acc56558e7936b75371e43ecbeb82d2e63e96064a5'
    assert sha(prior/'validation.json')=='3f525c6274cd2dfc4df8888c2c17ef0247c668f4c192b7c9bbddc0df97b50a51'
    assert sha(prior/'continuity.json')=='57ff34f9f8e8d10e0650c7af64ec0d3908e38d42892ca9b0c7eb5bc93a8c8aa3'
    check=read(prior/'validation.json')
    assert all(sha(old/name)==pin for name,pin in check['files'].items())
    assert read(prior/'encoded.json')['annotation']==sha(P/'grid041.py')
    assert sha(prior/'proof.jpg')==sha(qa/'proof.jpg')
    a,z=[read(x/'levels.json') for x in (prior,qa)]
    assert all(a[k]==z[k]for k in ['music','plan','frames'])
    # Float WAV headers can contain a creation timestamp. Verify both files and every sample.
    import soundfile as sf
    paths=[media.parent/'eb444c91c2ef8b5d'/'fx.wav',media/'fx.wav']
    assert [sha(f)for f in paths]==[a['effect'],z['effect']]
    (before,rate),(after,rate2)=[sf.read(f,dtype='float32') for f in paths]
    assert rate==rate2==48000 and before.shape==after.shape and before.tobytes()==after.tobytes()
    assert a['frames']==timeline['frames']*800
    delta=[(x['id'],round(y['gain']-x['gain'],3))for x,y in zip(a['items'],z['items'],strict=True)if x!=y]
    assert delta==[(26,-2.2)]
    sound=media/'master.m4a'
    assert sha(sound)==z['aac']
    for lang in ('ko','en'):
        assert sha(dest/(lang+'.srt'))==sha(old/(lang+'.srt'))
    assert not (qa/'encoded.json').exists()
    results={}
    for stem in ['clean.mp4','captioned.mp4']:
        target=dest/stem
        assert not target.exists()
        ff('-i',old/stem,'-i',sound,'-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',target)
        video=packets(target)
        assert video==packets(old/stem) and len(video)==timeline['frames']
        results[stem]=len(video)
    store(qa/'encoded.json',dict(plan=h,source=sha(P/'edit041.py'),annotation=sha(P/'grid041.py'),
        dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},
        remux=sha(Path(__file__)),previous=sha(prior/'encoded.json'),deltaDb=delta,sameVideo=results,approved=False))
    print(key,results)
if __name__=='__main__':
    with reserve('remix-041'):replace_mix()
