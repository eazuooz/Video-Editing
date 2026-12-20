"""Inspect sample transitions, both camera panels and all game insets before encoding."""
from series import P,Q,read,reserve,sha,store
from pathlib import Path
import edit100_v2 as edit
import score100
from PIL import Image,ImageDraw

def reference(name,digest):
    path,=[f for f in edit.root.glob(name) if sha(f)==digest]
    return dict(path=path.name,sha256=digest)

def inspect():
    edit.configure(build=True)
    job=edit.timeline
    gate=read(edit.GATE)
    shots=edit.cues
    sample=[]
    for c in shots:
        i=c['id']
        end=c['count']-1
        points={0,end,end//2}
        for edge in ('start','end','release'):
            at=c['edges'][edge]
            points.update((max(0,at-1),min(end,at)))
        if 'views' in c:
            poses=c['clockFrames']
            for tick in set(score100.EXTRA.get(i,()))|{0,15,30,45,60}:
                if tick in poses: points.add(poses.index(tick))
        else:
            points.update(f['frame']-c['start'] for f in edit.game['previews'] if f['id']==i)
        sample.extend((i, t+c['start']) for t in sorted(points))
    path=edit.qa/'inspection.json'
    if path.exists():
        doc=read(path)
        assert doc['driver']==sha(Path(__file__)) and doc['inputs']==sha(edit.qa/'inputs.json')
        assert all(sha(edit.qa/k)==v for k,v in doc['sheets'].items())
    else:
        pages={}
        for start in range(0,len(sample),24):
            group=sample[start:start+24]
            out=Image.new('RGB',(4*268,287*((len(group)+3)//4)),'#101d32')
            draw=ImageDraw.Draw(out)
            for pos,(i,frame) in enumerate(group):
                cue=shots[i-1]
                scene=edit.material(cue,frame)
                assert scene.size==(984,984)
                x,y=(pos%4)*268,(pos//4)*287
                out.paste(scene.resize((268,268),Image.Resampling.LANCZOS),(x,y))
                draw.text((x+4,y+268),f"{i:02} {cue['shot']}  +{frame-cue['start']}  frame {frame}")
            file=edit.qa/f"sequence-{start//24:02}.jpg"
            with file.open('xb') as stream: out.save(stream,format='JPEG',quality=96)
            pages[file.name]=sha(file)
        store(path,dict(driver=sha(Path(__file__)),inputs=sha(edit.qa/'inputs.json'),sheets=pages,
                        samples=sample,fullPlayback=False,humanApproved=False))
    data={k:job[k] for k in ('plan','voice','frames','engineFrames','nativeImages','gameFrames','uniqueGameFrames')}
    data.update(n=100,rawSamples=gate['samples'],sampleRate=24000,blindSha=job['audit'],
        voiceGate=sha(edit.GATE),reviewed=gate['reviewed'],timing=reference(gate['timingPath'],gate['timing']),
        capture=reference('capture-film100-*.json',edit.pins['capture']),
        panels=reference('rush100-*.json',edit.pins['panels']),
        grid=dict(path=path.relative_to(edit.root).as_posix(),sha256=sha(path)),
        simulation=sha(P/'score100.py'),layout=sha(P/'layout100.py'),gridSource=sha(P/'teach100.py'),cropSource=sha(P/'framing100.py'),patch=edit.pins['patch'],original=sha(P/'trials/100-assembly-source-v1.json'),
        remaining='음량과 최종 영상, 자막 및 재생 확인',humanApproved=False,fullFilm=False,
        captioned=False,clean=False,platform=False)
    target=P/'trials/100-assembly-source-v2.json'
    if not target.exists():store(target,data)
    assert read(target)==data
    segs=edit.captions()
    assert sha(edit.qa/'subtitles.json')==sha(edit.prior/'subtitles.json')
    edit.pilot(segs)
    images={f.name:sha(f) for f in edit.qa.glob('*.png')}
    assert len(images)==140
    store(edit.qa/'preview.json',dict(images=images,sheet=sha(edit.qa/'proof.jpg'),
          inputs=sha(edit.qa/'inputs.json'),grid=sha(path),patch=edit.pins['patch']))
    print(path,len(sample),sha(target),sha(edit.qa/'preview.json'))

if __name__=='__main__':
    with reserve('review-100-framing-v2'):inspect()
