"""Sample the licensed play footage at a coarse interval before choosing contiguous takes."""
from series import *
from fractions import Fraction
from PIL import Image, ImageDraw
import av

clip='oj1rc8tbUxc'
sourceRoot=D/'game'/clip
out=Q/'043'/('scout-'+clip)
def examine():
    evidence=sourceRoot/'evidence.json'
    lead=Q/'leads/043'/(clip+'.json')
    info=read(evidence)
    assert all(info[k]==read(lead)[k] for k in ('id','title','url','license','author'))
    assert 'Creative Commons Attribution' in info['license']
    movie=sourceRoot/info['name']
    assert sha(movie)==info['sha256']=='678a3a56ff6d0b56174ac008d840590e8d3ba1ba4f4776bf4fd7a11e75898949'
    out.mkdir(exist_ok=True,parents=True)
    pins=dict(source=info['sha256'],driver=sha(Path(__file__)),lead=sha(lead),facts=sha(evidence))
    proof=out/'report.json'
    if proof.exists():
        report=read(proof)
        assert report['pins']==pins and all(sha(out/n)==v for n,v in report['sheets'].items())
        return report
    points=[]
    page=Image.new('RGB',(5*288,6*182))
    draw=ImageDraw.Draw(page)
    sheets={}
    with av.open(str(movie)) as file:
        stream=file.streams.video[0]
        assert not file.streams.audio
        assert (stream.width,stream.height,stream.time_base,stream.average_rate)==(1920,1080,Fraction(1,15360),60)
        stream.thread_count=1
        stream.codec_context.skip_frame='NONKEY'
        for frame in file.decode(stream):
            k=len(points)
            if frame.pts<k*15*15360:continue
            loc=k%30
            if loc==0:
                page.paste((8,10,15),(0,0,page.width,page.height))
            x,y=loc%5*288,loc//5*182
            image=frame.reformat(width=288,height=162,format='rgb24').to_image()
            page.paste(image,(x,y))
            points.append(dict(index=k,pts=frame.pts,sec=float(frame.time),rgb=hashlib.sha256(image.tobytes()).hexdigest()))
            draw.text((x+6,y+163),f'{k:02}    {float(frame.time):.2f}s')
            if loc==29 or k==89:
                target=out/f'part-{k//30}.jpg'
                page.save(target,quality=94)
                sheets[target.name]=sha(target)
            if k==89:break
    assert len(points)==90 and len(sheets)==3
    report=dict(pins=pins,scale='1/15360',points=points,sheets=sheets,continuous=False,publicUseConfirmed=False,locked=False)
    store(proof,report)
    return report

if __name__=='__main__':
    print(examine()['sheets'])
