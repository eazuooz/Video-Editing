"""Inspect specific contents at native resolution before describing the offers."""
from series import *
from PIL import Image,ImageDraw
import av


def inspect():
    base=Q/'060'
    source=base/'streams-58063e3cc39e7756/frames.json'
    assert sha(source)=='388fe0041a4c857559d1f05505489112e2ef209df7f3c439f8310ab68e640142'
    doc=read(source)
    folder=D/'game/QA1nTTxS46w'
    video=folder/read(folder/'evidence.json')['name']
    assert sha(video)==doc['source']
    name='drawing-'+sha(Path(__file__))[:16]
    target=base/(name+'.json')
    if target.exists():
        assert all(sha(base/f)==h for f,h in read(target)['sheets'].items())
        print(target);return
    with reserve('drawing060'),av.open(str(video))as f:
        stream=f.streams.video[0];stream.thread_count=2
        assert not f.streams.audio and str(stream.time_base)=='1/15360'
        sheets={};times={}
        for key,shot in doc['shots'].items():
            # Centre the controls or newly dealt row. Separate the win summary from its surrounding effects.
            viewport={'G2':(492,300,1572,990),'G6':(435,226,1515,916)}.get(key,(420,324,1500,1014))
            stamps=shot['pts']
            times[key]=[stamps[round(j*(len(stamps)-1)/5)]for j in range(6)]
            page=Image.new('RGB',(1408,1428));d=ImageDraw.Draw(page)
            f.seek(stamps[0],stream=stream)
            found=[]
            for frame in f.decode(stream):
                if frame.pts>stamps[-1]:break
                if frame.pts not in times[key]:continue
                index=stamps.index(frame.pts)
                picture=frame.to_image()
                assert hashlib.sha256(picture.tobytes()).hexdigest()==shot['pixels'][index]
                x=len(found)%2*704;y=len(found)//2*476
                page.paste(picture.crop(viewport).resize((704,450),Image.Resampling.LANCZOS),(x,y))
                d.text((x+7,y+455),key+' '+str(frame.pts/15360))
                found.append(frame.pts)
            assert found==times[key]
            out=base/(name+'-'+key+'.jpg')
            with out.open('xb')as fp:page.save(fp,format='JPEG',quality=96)
            sheets[out.name]=sha(out)
        store(target,dict(sheets=sheets,source=sha(source),times=times,method=sha(Path(__file__))))
        print(target,sha(target))
if __name__=='__main__':inspect()
