"""Recheck alternative openings. The first framing briefly loses the four walkers."""
from series import D,P,Q,read,sha,store,reserve
from isotiming097 import stamp
from PIL import Image,ImageDraw
import av


def inspect():
    base=Q/'097'
    contact=base/'contact-0fc6b75fa8b5af07/frames.json'
    assert sha(contact)=='5793e6a7887399920814f27cfae291314bdba108f7b9f3026d238cd38d6016d3'
    file=D/'game/cwQ7rPFvGYk/game.mp4'
    assert sha(file)==read(contact)['source']
    root=base/('openings-'+sha(P/'opening097.py')[:16])
    assert not root.exists()
    root.mkdir()
    src=read(P/'trials/097-scout-b.json')
    choices=[.25,3.75,13.5,33,45.25,48.5,81.75,103.25,179.25,275.25,
             333,347.75,413.5,440.75,445.5,448.5,561.25,616,760,812.5]
    rows={}
    with av.open(str(file))as c:
        st,=c.streams
        st.thread_count=2
        for start in choices:
            assert any(a<=start and start+3<=b for a,b in src['observe'])
            pos=int(start*60)
            stamps=[stamp(pos+i) for i in [0,55,120,179]]
            c.seek(stamps[0],stream=st)
            frames=c.decode(st)
            img=Image.new('RGB',(768,432))
            for k,t in enumerate(stamps):
                p=next(f for f in frames if f.pts>=t)
                assert p.pts==t
                img.paste(p.to_image().resize((384,216),Image.Resampling.LANCZOS),(384*(k%2),216*(k//2)))
            ImageDraw.Draw(img).text((4,4),str(start),fill='white',stroke_width=2,stroke_fill='black')
            target=root/f'{pos}.jpg'
            img.save(target,quality=95)
            rows[target.name]=dict(pts=stamps,sha256=sha(target))
    store(root/'samples.json',dict(sha256=sha(file),method=sha(P/'opening097.py'),contact=sha(contact),samples=rows))
    print(root,sha(root/'samples.json'))


if __name__=='__main__':
    with reserve('opening-097'):
        inspect()
