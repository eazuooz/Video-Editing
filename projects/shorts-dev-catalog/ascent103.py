"""Reuse the verified silent recording without touching the other production."""
from pathlib import Path
from series import P, D, O, Q, read, sha, reserve, store, disk
from production_scope import excluded
import sys

episode = 103
lead = P/'trials/103-lead.json'
sibling = D.parents[1]/'shorts-dev-claude/v1'
key = 'P6AXKrVGwjM'
destination = D/'game'/key
source = sibling/'game'/key


def check_source():
    assert sha(lead)=='e886a37278361c63659ce07bba70323398765a720e46509a6bfcac870407a2f3'
    assert sha(P/'trials/103-reference-listening.json')=='4a1ee4fd4bdb35a534f6e412d73d60da4f1d1e55ffb3ee28de019439f0b4a05c'
    assert episode in read(O/'status.json')['remaining'] and episode not in excluded()
    assert not (sibling/'output/103').exists()
    assert not (P.parent/'shorts-dev-claude/records/103.json').exists()
    assert not any(read(p).get('clip')==key for p in (P/'plans').glob('*.json') if p.stem!='103')
    spec=read(lead)
    evidence=read(source/'evidence.json')
    for path in [source/'evidence.json',source/'game.mp4']:
        assert sha(path)==spec['sha256ByPath'][path.as_posix()]
    assert evidence['id']==key and evidence['sha256']==spec['sha256ByPath'][(source/'game.mp4').as_posix()]
    assert evidence['silentVideoOnly'] and not evidence['publicUseConfirmed'] and evidence['localReviewOnly']
    assert evidence['name']=='game.mp4' and evidence['license']==spec['license']
    return evidence


def stage():
    evidence=check_source()
    disk()
    destination.mkdir(exist_ok=True)
    assert destination.resolve().parent==(D/'game').resolve() and destination.resolve()!=source.resolve()
    for name in ('game.mp4','evidence.json'):
        path=destination/name
        original=source/name
        expected=read(lead)['sha256ByPath'][original.as_posix()]
        if not path.exists():
            data=original.read_bytes()
            import hashlib
            assert hashlib.sha256(data).hexdigest()==expected
            with path.open('xb') as out:
                out.write(data)
        assert sha(path)==expected and not path.samefile(original)
    print(key,evidence['sha256'],destination)


def survey():
    import av
    from fractions import Fraction
    from PIL import Image
    from io import BytesIO
    import hashlib
    proof=check_source()
    assert sha(destination/'game.mp4')==proof['sha256'] and sha(destination/'evidence.json')==sha(source/'evidence.json')
    code=sha(Path(__file__))
    base=Q/'103'/('ascent-'+code[:16])
    record=base/'contacts.json'
    assert not record.exists()
    cuts=[(151,163),(174,186),(201,213),(224,236),(238,250),(264,276)]
    with reserve('game-observation'), av.open(str(destination/'game.mp4')) as media:
        base.mkdir(exist_ok=True)
        video,=media.streams
        assert video.type=='video' and (video.width,video.height)==(1920,1080)
        assert video.time_base==Fraction(1,90000) and video.average_rate==30 and video.start_time==0
        video.thread_count=2
        pages=[]
        for start,end in cuts:
            media.seek(start*90000,stream=video,backward=True)
            page=Image.new('RGB',(4*416,6*234))
            pics=[]
            count=0
            for frame in media.decode(video):
                if frame.pts<start*90000:continue
                assert frame.pts==start*90000+count*3000
                if count%15==0:
                    i=len(pics)
                    rgb=frame.to_image()
                    page.paste(rgb.resize((416,234),Image.Resampling.LANCZOS),(416*(i%4),234*(i//4)))
                    pics.append([frame.pts,hashlib.sha256(rgb.tobytes()).hexdigest()])
                count+=1
                if count==30*(end-start):break
            assert len(pics)==24 and count==360
            binary=BytesIO()
            page.save(binary,format='JPEG',quality=93,subsampling=0)
            dest=base/f'{start}.jpg'
            if not dest.exists():
                with dest.open('xb') as out:out.write(binary.getvalue())
            assert sha(dest)==hashlib.sha256(binary.getvalue()).hexdigest()
            pages.append(dict(path=dest.name,sha256=sha(dest),start=start,stop=end,ptsRgb=pics,decoded=count))
        store(record,dict(source=proof['sha256'],lead=sha(lead),method=code,scale=90000,pages=pages,
            publicUseConfirmed=False,selected=False,continuousPlayback=False,videoComplete=False))
    print(record,sha(record))


if __name__=='__main__':
    if sys.argv[1:]==['stage']:stage()
    elif sys.argv[1:]==['survey']:survey()
    else:raise SystemExit('Choose stage or survey')
