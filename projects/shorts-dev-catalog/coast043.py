"""Scan independent, attributed 043 play footage for sea-surface changes."""
from series import *
import av
from fractions import Fraction
from PIL import Image, ImageDraw

clip='oj1rc8tbUxc'
root=D/'game'/clip
out=Q/'043'/('coast-'+clip)
starts={'near':45,'foam':383,'glint':234,'rock':425,'dark':839,'bow':365,'wake':375,'sun':223}

def examine():
    info=read(root/'evidence.json')
    lead=read(Q/'leads/043'/(clip+'.json'))
    assert all(info[k]==lead[k] for k in ('id','title','url','license','author'))
    assert 'Creative Commons Attribution' in info['license']
    movie=root/info['name']
    assert sha(movie)==info['sha256']=='678a3a56ff6d0b56174ac008d840590e8d3ba1ba4f4776bf4fd7a11e75898949'
    out.mkdir(exist_ok=True,parents=True)
    identity=dict(source=info['sha256'],method=sha(Path(__file__)),evidence=sha(root/'evidence.json'))
    path=out/'scan.json'
    if path.exists():
        saved=read(path)
        assert saved['input']==identity and all(sha(out/(k+'.jpg'))==v['sheet'] for k,v in saved['candidates'].items())
        return saved
    cuts={}
    with av.open(str(movie)) as file:
        stream=file.streams.video[0]
        assert (stream.width,stream.height,stream.time_base,stream.average_rate)==(1920,1080,Fraction(1,15360),60)
        assert not file.streams.audio
        stream.thread_count=1
        for name,seconds in starts.items():
            first=seconds*15360
            file.seek(first,stream=stream)
            sheet=Image.new('RGB',(4*320,5*202))
            draw=ImageDraw.Draw(sheet)
            points=[]
            checks=[]
            for frame in file.decode(stream):
                if frame.pts<first:
                    continue
                k=len(points)
                assert frame.pts==first+k*256
                points.append(frame.pts)
                thumb=frame.reformat(width=320,height=180,format='rgb24').to_image()
                checks.append(hashlib.sha256(thumb.tobytes()).hexdigest())
                if k%10==0 or k==179:
                    index=(k+9)//10
                    x,y=index%4*320,index//4*202
                    sheet.paste(thumb,(x,y))
                    draw.text((x+5,y+182),f'{name}   {float(frame.time):.3f} s   +{k}')
                if k==179:
                    break
            assert len(points)==180
            dest=out/(name+'.jpg')
            assert not dest.exists()
            sheet.save(dest,quality=94)
            cuts[name]=dict(pts=points,sampled=points[::10]+points[-1:],rgb320=checks,sheet=sha(dest))
    report=dict(input=identity,scale='1/15360',candidates=cuts,publicUseConfirmed=False,locked=False)
    store(path,report)
    return report

if __name__=='__main__':
    report=examine()
    print([(k,len(x['pts']),len(set(x['rgb320'])))for k,x in report['candidates'].items()])
