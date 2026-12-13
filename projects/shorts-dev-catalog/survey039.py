"""Decode the silent source at actual timestamps. Keep the full frame visible during shot selection."""
from series import *
from PIL import Image, ImageDraw
import av

def study():
    key='L2seK0XZOUg'
    folder=D/'game'/key
    f=folder/'evidence.json'
    info=read(f)
    lead=read(Q/'leads/039'/(key+'.json'))
    assert all(lead[k]==info[k] for k in ['url','license','id','author','title'])
    assert 'Creative Commons Attribution' in info['license'] and info['id']==key
    clip=folder/info['name']
    assert sha(clip)==info['sha256']=='26c70530947a75710033d6c031d8ab2cd4b01de8d8a4e2d6bc1da0939873dea7'
    output=Q/'039'/('game-'+sha(Path(__file__))[:14])
    note=output/'study.json'
    if note.exists():
        r=read(note)
        assert sha(f)==r['evidence'] and sha(output/'shots.jpg')==r['sheet']
        print(note,sha(note));return
    assert not output.exists()
    sheet=Image.new('RGB',(6*304,11*193),'#11273c')
    d=ImageDraw.Draw(sheet)
    pts=[];samples=[]
    with av.open(str(clip))as source:
        assert len(source.streams.video)==1 and not source.streams.audio
        stream=source.streams.video[0]
        stream.thread_count=2
        assert (stream.width,stream.height,stream.average_rate)==(1920,1080,60)
        tb=stream.time_base
        for i,image in enumerate(source.decode(stream)):
            assert abs(i/60-image.time)<.00001
            pts.append(image.pts)
            if i%30:continue
            x=len(samples)%6*304;y=len(samples)//6*193
            samples.append(i)
            sheet.paste(image.to_image().resize((304,171),Image.Resampling.LANCZOS),(x,y))
            d.text((x+6,y+173),f'{i:04d}  {image.time:.2f} s',fill='white')
    assert len(pts)==1801 and len(samples)==61
    output.mkdir()
    sheet.save(output/'shots.jpg',quality=96)
    result=dict(n=39,evidence=sha(f),sha256=sha(clip),scale=str(tb),timestamps=pts,frames=samples,
                sheet=sha(output/'shots.jpg'),program=sha(Path(__file__)),locked=False,publicUseConfirmed=False)
    store(note,result)
    print(note,sha(note))

if __name__=='__main__':study()
