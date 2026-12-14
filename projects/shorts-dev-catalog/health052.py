"""Inspect the lower left in each Hades excerpt on the same frames as the centre crop."""
import av
import hashlib
from fractions import Fraction
from PIL import Image, ImageDraw
from series import D,P,Q,Path,read,reserve,sha,store

def main():
    base=Q/'052'
    report=base/'hades-974d0fd41e65d35f/frames.json'
    assert sha(report)=='59cf7914d759a6352b47569303fd5242de1c45a9d98e2c83f8d8838f39a32e69'
    shots=read(report)
    ev=read(P/'trials/052-hades-study.json')['source']
    file=D/'game'/ev['id']/ev['name']
    assert sha(file)==ev['sha256']==shots['source']
    key=sha(Path(__file__))
    target=base/f'health-{key[:16]}.png'
    proof=target.with_suffix('.json')
    if proof.exists():
        assert sha(target)==read(proof)['sheet'] and read(proof)['code']==key
        return
    with reserve('052-health'), av.open(str(file)) as f:
        stream=f.streams.video[0]
        assert stream.time_base==Fraction(1,15360)
        stream.thread_count=2
        im=Image.new('RGB',(4*454,len(shots['shots'])*3*88))
        d=ImageDraw.Draw(im)
        labels=[]
        for tag,s in shots['shots'].items():
            f.seek(s['pts'][0],stream=stream)
            start=len(labels)
            for frame in f.decode(stream):
                if frame.pts>s['pts'][-1]:break
                if frame.pts not in s['detailPts']:continue
                assert not frame.is_corrupt
                picture=frame.to_image()
                assert hashlib.sha256(picture.tobytes()).hexdigest()==s['pixels'][s['pts'].index(frame.pts)]
                x,y=len(labels)%4*454,len(labels)//4*88
                im.paste(picture.crop((0,942,660,1044)).resize((450,69),Image.Resampling.LANCZOS),(x,y))
                labels.append([tag,frame.pts])
                d.text((x+2,y+68),f'{tag}  {frame.pts/15360:.3f}')
            assert [pts for _,pts in labels[start:]]==s['detailPts']
        assert len(labels)==108 and not target.exists()
        im.save(target)
        store(proof,dict(code=key,report=sha(report),sheet=sha(target),times=labels,activationKnown=False))
        print(target,sha(proof))

if __name__=='__main__':
    main()
