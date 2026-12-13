"""Use the wider-band AAC for both variants, preserving every encoded video packet."""
import edit034 as first
from edit034 import *
import av

original=first.qa/'codec-comparison.json'
key=hashlib.sha256((first.key+sha(Path(__file__))+sha(original)).encode()).hexdigest()[:16]
dest=W/('edition034-'+key)
media=A/'034'/key
qa=b/('edition-'+key)
def check_inputs():
    first.check_inputs()
    v=read(first.qa/'validation.json')
    assert sha(first.qa/'validation.json')=='67e91160f938fd723b02ae8c9dc9d24436bbe15894eaff133b4fac206fe1c717'
    assert all(sha(first.dest/f)==h for f,h in v['files'].items())
    c=read(original)
    assert c['driver']==sha(P/'codec034.py') and c['levels']==sha(first.qa/'levels.json')
    assert min(c['correlations']['mix'])>.99999 and min(c['correlations']['320k'])>.99
    assert c['wide']==sha(first.media/'wide-320.m4a')=='a7487dada9eea3b5317819e13249067694b5ce81946db2323855a0d4ae35ef30'
def preserve(source,target):
    if not target.exists():
        with source.open('rb') as r,target.open('xb') as w:shutil.copyfileobj(r,w)
    assert sha(source)==sha(target)
def packets(file):
    h=hashlib.sha256();count=0
    with av.open(str(file)) as f:
        for packet in f.demux(video=0):
            if not packet.size:continue
            assert packet.pts*packet.time_base*60==count
            h.update(bytes(packet));count+=1
    assert count==timeline['frames']
    return h.hexdigest()
def upgrade():
    check_inputs()
    assert not (qa/'encoded.json').exists()
    for f in (dest,qa,media):f.mkdir(parents=True,exist_ok=True)
    for name in ('voice.wav','music-gaps.wav','mix.wav','fx.wav'):preserve(first.media/name,media/name)
    for name in ('proof.jpg','subtitles.json'):preserve(first.qa/name,qa/name)
    for name in ('ko.srt','en.srt'):preserve(first.dest/name,dest/name)
    audio=media/'master.m4a'
    preserve(first.media/'wide-320.m4a',audio)
    data=read(first.qa/'levels.json')
    data.update(aac=sha(audio),codecComparison=sha(original),final=measure(audio))
    assert float(data['final']['input_tp'])<=-1.5
    store(qa/'levels.json',data)
    images={}
    for k in ['clean','captioned']:
        name=k+'.mp4';src=first.dest/name;out=dest/name
        if not out.exists():ff('-i',src,'-i',audio,'-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',out)
        images[k]=packets(out)
        assert images[k]==packets(src)
    store(qa/'encoded.json',dict(plan=h,source=sha(P/'edit034.py'),remux=sha(Path(__file__)),parent=sha(first.qa/'validation.json'),codecTest=sha(original),identicalVideoPayloads=images,annotation=sha(P/'grid034.py'),dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},approved=False))
    print(key,images,data['final'])
if __name__=='__main__':
    with reserve('master-034'):upgrade()
