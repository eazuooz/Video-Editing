"""Find clean intervals. Do not pass isolated glimpses or reaction cutaways into a game shot."""
from series import *
from PIL import Image, ImageDraw
import av
from fractions import Fraction


def stamp(i):
    if type(i) is not int or not 0 <= i < 1500:
        raise ValueError('Invalid source index')
    return i * 256


def cadence(video):
    with av.open(str(video)) as mov:
        st,=mov.streams
        assert st.type=='video' and st.width==1920 and st.height==1080
        assert st.time_base==Fraction(1,15360) and st.base_rate==st.average_rate==60
        pts=sorted(p.pts for p in mov.demux(st) if p.pts is not None)
    assert pts==[stamp(i) for i in range(1500)]
    return dict(rate='60/1',frames=len(pts),scale=15360,last=pts[-1])


def unused(meta):
    assert not any(meta['id'] in p.read_text('utf8') for p in (P/'plans').glob('*.json')
                   if p.stem.isdigit() and int(p.stem)<86)
    ids=[j for a,b in meta['ranges'] for j in range(a,b)]
    assert len(ids)==len(set(ids)) and all(0<=k<1500 for k in ids)


def observe():
    root=Q/'086'
    draft=P/'trials/086-lead-b.json'
    assert sha(draft)=='4f412f3786686ca8863f93f76678d9819b5df736e587510b26c6e1e2f5192ebf'
    meta=read(draft)
    meta['ranges']=[[65,288],[305,504],[545,760],[809,1127],[1331,1500]]
    unused(meta)
    overview=root/'fragments-O47PZbrgnTk-1ca7b8e3519e/survey.json'
    assert sha(overview)=='6491ad372c7f5ea0451ce1dacc27d0fd4001718633fda5f835f5f9ffb5ea6855'
    report=read(overview)
    assert all(sha(overview.parent/name)==h for name,h in report['survey']['sheets'].items())
    assert sha(P/'excerpt086.py')==report['method'] and report['picturePayloadsIdentical']
    assert not report['fullSource'] and not report['offset'] and report['lead']==sha(draft)
    folder=D/'game'/meta['id']
    assert sha(folder/'game.mp4.part')==report['partialSha']
    assert meta['license']=='Creative Commons Attribution license (reuse allowed)'
    video=overview.parent/report['name']
    assert sha(video)==report['sha256']
    ev={k:meta[k] for k in ('id','url','author','license','title','channel')}
    ev.update(name='excerpt-first-25s.mp4',sha256=report['sha256'],probe=report['probe'],
              firstFrame=0,stopFrame=1500,fullSource=False,partialSha=report['partialSha'],
              excerptProof=sha(overview),publicUseConfirmed=False)
    clock=cadence(video)
    WINDOWS=[(i,min(i+60,b)) for a,b in meta['ranges'] for i in range(a,b,60)]
    key=sha(Path(__file__))
    dst=root/('motion-'+key[:16])
    assert not dst.exists()
    with reserve('motion-086'),av.open(str(video))as mov:
        copy=folder/ev['name']
        if not copy.exists():
            with copy.open('xb') as dstfile:dstfile.write(video.read_bytes())
        assert sha(copy)==ev['sha256']
        info=folder/'evidence.json'
        if not info.exists():store(info,ev)
        assert read(info)==ev
        stream,=mov.streams
        assert stream.time_base==Fraction(1,15360) and stream.base_rate==60
        stream.thread_count=2
        dst.mkdir()
        pages={}
        for j,(a,b) in enumerate(WINDOWS):
            sheet=Image.new('RGB',(6*202,134*(((b-a)+5)//6)),'#12243a')
            draw=ImageDraw.Draw(sheet)
            start=stamp(a)
            if j==0 or a!=WINDOWS[j-1][1]:
                mov.seek(start,stream=stream)
                cursor=mov.decode(stream)
            samples=[]
            for pos in range(b-a):
                timestamp=stamp(a+pos)
                frame=next(f for f in cursor if f.pts>=timestamp)
                assert timestamp==frame.pts
                samples.append(frame.pts)
                x,y=pos%6*202,pos//6*134
                sheet.paste(frame.reformat(width=202,height=114,format='rgb24').to_image(),(x,y))
                draw.text((x+3,y+115),str(a+pos))
            f=dst/f'{j:02}.jpg'
            sheet.save(f,quality=94)
            pages[f.name]=dict(rangeFrames=[a,b],pts=samples,sha256=sha(f))
        store(dst/'study.json',dict(source=ev['sha256'],draft=sha(draft),ranges=meta['ranges'],survey=sha(overview),rate=60,clock=clock,driver=key,pages=pages,selected=False))
        print(dst,sha(dst/'study.json'),sum(len(p['pts'])for p in pages.values()))
if __name__=='__main__':observe()
