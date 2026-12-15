"""Inspect specific contents at native resolution before describing the turns."""
from series import *
from PIL import Image,ImageDraw
import av


def inspect():
    base=Q/'062'
    source=base/'course-6ab6a0b5a839f2a5/frames.json'
    assert sha(source)=='1398c68813a55a8c2437675768ec6fcf8e194ab37b8d08f220088b7f94e6f396'
    doc=read(source)
    folder=D/'game/Lgtt_f8FsSQ'
    video=folder/read(folder/'evidence.json')['name']
    assert sha(video)==doc['source']
    name='turns-'+sha(Path(__file__))[:16]
    target=base/(name+'.json')
    if target.exists():
        assert all(sha(base/f)==h for f,h in read(target)['sheets'].items())
        print(target);return
    with reserve('turns062'),av.open(str(video))as f:
        stream=f.streams.video[0];stream.thread_count=2
        assert not f.streams.audio and str(stream.time_base)=='1/15360'
        sheets={};times={}
        for key,shot in doc['shots'].items():
            assert shot['viewport']==[320,26,1280,960]
            viewport=(320,26,1600,986)
            stamps=shot['pts']
            times[key]=[stamps[round(j*(len(stamps)-1)/7)]for j in range(8)]
            page=Image.new('RGB',(1408,2224));d=ImageDraw.Draw(page)
            f.seek(stamps[0],stream=stream)
            found=[]
            for frame in f.decode(stream):
                if frame.pts>stamps[-1]:break
                if frame.pts not in times[key]:continue
                index=stamps.index(frame.pts)
                picture=frame.to_image()
                assert hashlib.sha256(picture.tobytes()).hexdigest()==shot['fullFrameHashes'][index]
                assert hashlib.sha256(picture.crop((320,26,1600,986)).tobytes()).hexdigest()==shot['pixels'][index]
                x=len(found)%2*704;y=len(found)//2*556
                page.paste(picture.crop(viewport).resize((704,528),Image.Resampling.LANCZOS),(x,y))
                d.text((x+7,y+530),key+' '+str(frame.pts/15360))
                found.append(frame.pts)
            assert found==times[key]
            out=base/(name+'-'+key+'.jpg')
            with out.open('xb')as fp:page.save(fp,format='JPEG',quality=96)
            sheets[out.name]=sha(out)
        store(target,dict(sheets=sheets,source=sha(source),times=times,method=sha(Path(__file__))))
        print(target,sha(target))
if __name__=='__main__':inspect()
