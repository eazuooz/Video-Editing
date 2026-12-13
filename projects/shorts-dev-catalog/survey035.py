"""Sample alternate Mirror Temple runs without reusing 014's lighting shots."""
from series import Q,P,D,reserve,read,sha,store
import av
from PIL import Image,ImageDraw

def survey():
    origin=P/'trials/035-lookahead.json'
    assert sha(origin)=='4dc3f018f7ca2f194a5788409d20352a5e6b3f239f79de55b506d17f5b5b2492'
    evidence=read(origin)
    clip=evidence['source']
    src=D/'game'/clip['id']/clip['name']
    assert sha(src)==clip['sha256'] and sha(src.parent/'evidence.json')==evidence['metadata']
    assert sha(P/'plans/014.json')==evidence['otherPlanSha']
    method=sha(P/'survey035.py')
    folder=Q/'035'
    with reserve('check-camera-035'):
        with av.open(str(src)) as video:
            track=video.streams.video[0]
            track.thread_count=2
            assert not video.streams.audio and (track.width,track.height)==(1920,1080)
            for a,b,step in [(29,54,1),(67,155,2),(155,305,3),(429,470,1)]:
                times=list(range(a,b,step))
                assert all(b<=u or a>=v for u,v in evidence['excludeSeconds'])
                out=folder/f'camera-{method[:12]}-{a}.json'
                grid=out.with_suffix('.jpg')
                if out.exists():
                    old=read(out)
                    assert sha(grid)==old['sheet'] and old['method']==method and old['source']==sha(origin)
                    continue
                assert not grid.exists()
                sheet=Image.new('RGB',(1200,190*((len(times)+4)//5)))
                draw=ImageDraw.Draw(sheet)
                rows=[]
                video.seek(int(a/track.time_base),stream=track)
                for frame in video.decode(track):
                    i=len(rows)
                    if frame.time<times[i]:continue
                    assert frame.time-times[i]<.018
                    x=i%5*240;y=i//5*190
                    sheet.paste(frame.reformat(240,135,'rgb24').to_image(),(x,y))
                    draw.text((x+4,y+143),f'{frame.time:.3f}s   {frame.pts}')
                    rows.append([frame.pts,frame.time])
                    if len(rows)==len(times):break
                assert len(rows)==len(times)
                sheet.save(grid,quality=95,subsampling=0)
                store(out,dict(source=sha(origin),method=method,scale=str(track.time_base),sheet=sha(grid),rows=rows,continuous=False))
                print(grid.name,len(rows))
if __name__=='__main__':survey()
