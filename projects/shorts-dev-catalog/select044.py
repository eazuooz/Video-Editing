"""Record every source frame and continuity of the five reserved campaign runs."""
from decisions import *
import av
from PIL import Image,ImageDraw

def examine():
    base=Q/'044'
    dest=base/'runs.json'
    survey=P/'trials/044-game-survey.json'
    a=read(survey)
    src=a['source']
    root=D/'game'/src['id']
    file=root/src['name']
    assert sha(root/'evidence.json')==a['metadata']
    assert sha(file)==src['sha256'] and 'Creative Commons Attribution' in src['license']
    assert sha(Q/a['analysis']['file'])==a['analysis']['sha256']
    assert all(sha(Q/'023'/k)==v for k,v in a['analysis']['sheets'].items())
    identity=dict(source=sha(file),survey=sha(survey),method=sha(Path(__file__)))
    if dest.exists():
        old=read(dest)
        assert all(old[k]==v for k,v in identity.items())
        assert all(sha(base/v['review'])==v['sheet'] for v in old['shots'].values())
        return old
    results={}
    with reserve('runs-044'),av.open(str(file)) as movie:
        s=movie.streams.video[0]
        assert not movie.streams.audio and (s.width,s.height,str(s.time_base))==(1920,1080,'1/1000')
        s.thread_count=2
        for i,(start,stop,note) in enumerate(a['candidatesMs'],1):
            assert all(start>=y or stop<=x for item in a['prior'].values() for x,y in item['ranges'])
            sheet=Image.new('RGB',(12*160,19*90))
            movie.seek(start,stream=s)
            stamps=[];pixels=[]
            for f in movie.decode(s):
                if f.pts<start:continue
                if f.pts>=stop:break
                j=len(stamps)
                stamps.append(f.pts)
                image=f.to_image()
                pixels.append(hashlib.sha256(image.tobytes()).hexdigest())
                sheet.paste(image.resize((160,90),Image.Resampling.BILINEAR),(j%12*160,j//12*90))
            assert 175<=len(stamps)<=226 and all(b-a in (16,17)for a,b in zip(stamps,stamps[1:]))
            stem='run'+str(i)
            path=base/(stem+'.jpg')
            assert not path.exists()
            sheet.crop((0,0,1920,90*((len(stamps)+11)//12))).save(path,quality=95)
            results[stem]=dict(pts=stamps,pixels=pixels,review=path.name,sheet=sha(path),viewport=[0,0,1920,1080],notes=note)
            print(stem,len(stamps),len(set(pixels)),stamps[0],stamps[-1])
    store(dest,dict(**identity,shots=results,scale=1000,publicApproval=False))
    return read(dest)

if __name__=='__main__':examine()
