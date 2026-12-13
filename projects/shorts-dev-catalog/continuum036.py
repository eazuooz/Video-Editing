"""Contact strips for each complete 30 Hz take and measurements for HUD-safe crops."""
from series import *
from PIL import Image, ImageDraw
import av, numpy as np

def run():
    base=Q/'036'
    path=base/'windows-4f6ded092f369f9a.json'
    assert sha(path)=='cdc77019084d5692fec4432fa3d59952be2251068677cad9bccca25285aca55d'
    windows=read(path)
    video=D/'game/vSjirHAvNPQ/game.mp4'
    assert sha(video)==windows['header']['video']
    meta=dict(windows=sha(path),method=sha(Path(__file__)))
    dest=base/('strip-'+meta['method'][:12])
    if (dest/'proof.json').exists():
        report=read(dest/'proof.json')
        assert report['inputs']==meta and all(sha(dest/f)==h for f,h in report['files'].items())
        print(dest);return
    with reserve('screen-036'):
        dest.mkdir()
        data=[]
        with av.open(str(video)) as media:
            track=media.streams.video[0];track.thread_count=2
            for cut in windows['items']:
                media.seek(cut['pts'][0],stream=track)
                count=0
                for frame in media.decode(track):
                    if frame.pts<cut['pts'][0]:continue
                    assert frame.pts==cut['pts'][count]
                    if count%60==0:
                        strip=Image.new('RGB',(6*216,10*138),'#18202B')
                        draw=ImageDraw.Draw(strip)
                    pic=frame.reformat(216,122,'rgb24').to_image()
                    x=count%6*216;y=(count%60//6)*138
                    strip.paste(pic,(x,y))
                    draw.text((x+4,y+122),f"{cut['shot']} {frame.time:.3f}",fill='white')
                    rgb=np.asarray(pic).astype('float32')[5:]
                    red=(rgb[:,:,0]>151)&(rgb[:,:,1]<77)&(rgb[:,:,2]<77)
                    data.append([frame.pts,int(red.sum()),round(float(rgb.mean()),2)])
                    count+=1
                    if count%60==0 or count==len(cut['pts']):
                        strip.save(dest/f"{cut['shot']}-{(count-1)//60}.jpg",quality=94)
                    if count==len(cut['pts']):break
                assert count==len(cut['pts'])
        assert len(data)==942
        store(dest/'proof.json',dict(inputs=meta,files={f.name:sha(f)for f in dest.glob('*.jpg')},ptsRedPixelsMeanRGB=data,realtime=False))
        print(dest)
if __name__=='__main__':run()
