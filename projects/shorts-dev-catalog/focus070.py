"""Choose a same-frame inset without hiding the full source image. Local review only."""
from functools import lru_cache
import sys
import hashlib
import av
from PIL import Image, ImageDraw, ImageFont
from series import P,Q,D,sha,read,store,reserve
from selection070 import emit

# Relative source frames, then centres in the 1920x1080 source. No time warping.
tracks={70: {'G1': [(0, 1100, 500), (120, 1070, 515), (222, 924, 505), (359, 900, 500)], 'G2': [(0, 1000, 503), (93, 1010, 526), (158, 913, 571), (203, 965, 530), (269, 1020, 540), (320, 1030, 470), (359, 1140, 425)], 'G3': [(0, 1300, 395), (118, 1170, 435), (231, 930, 482), (359, 840, 520)], 'G4': [(0, 600, 335), (93, 920, 490), (212, 750, 430), (359, 1050, 480)], 'G5': [(0, 600, 665), (92, 920, 670), (216, 1000, 740), (359, 1130, 515)], 'G6': [(0, 1100, 455), (145, 930, 535), (254, 900, 500), (359, 889, 489)]}}
labels={70: ['화면을 채우는 무리', '가까운 쪽과 먼 쪽', '제각각 다른 크기', '어디서 반응했을까?', '달라지는 간격', '한곳에 모인 무리']}
game={70:'브로타토'}

def box_for(n,shot,frame):
    if not 0<=frame<360:
        raise ValueError('Frame outside inspected range')
    keys=tracks[n][shot]
    x,y=keys[-1][1:]
    for (a,ax,ay),(b,bx,by) in zip(keys,keys[1:]):
        if a<=frame<=b:
            t=(frame-a)/(b-a)
            x,y=round(ax+t*(bx-ax)),round(ay+t*(by-ay))
            break
    box=x-451,y-165,x+451,y+165
    assert 0<=box[0] and 0<=box[1] and box[2]<=1920 and box[3]<=1080
    return box


@lru_cache(None)
def plate(n,shot):
    im=Image.new('RGB',(984,984),'#101d32')
    d=ImageDraw.Draw(im)
    words=labels[n][int(shot[1])-1]
    for x,y,s,size,width,color in [(235,41,game[n],34,410,'#79e3ce'),(698,41,words,35,492,'#edce83'),
                                   (492,621,'같은 순간  ·  부분 확대',33,862,'#f5f5f5')]:
        face=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',size)
        l,t,r,b=d.textbbox((0,0),s,font=face)
        assert r-l<width and b-t<60
        d.text((round(x-(r+l)/2),round(y-(t+b)/2)),s,color,font=face)
    d.rectangle((442,19,445,63),fill='#486178')
    return im


def panel(pic,n,shot,index):
    assert pic.size==(1920,1080)
    im=plate(n,shot).copy()
    im.paste(pic.resize((902,507),Image.Resampling.LANCZOS),(41,82))
    box=box_for(n,shot,index)
    draw=ImageDraw.Draw(im)
    l,t,r,b=[round(v*scale) for v,scale in zip(box,(902/1920,507/1080)*2,strict=True)]
    for x,s in ((l+41,1),(r+41,-1)):
        for y,u in ((t+82,1),(b+82,-1)):
            path=[(x+s*28,y),(x,y),(x,y+u*23)]
            draw.line(path,'#172a44',8)
            draw.line(path,'#ffe589',5)
    im.paste(pic.crop(box),(41,654))
    return im


def preview(n):
    assert n in tracks
    k=f'{n:03}'
    src=P/f'trials/{k}-game-study.json'
    file=Q/k/'contact-44075986e2845fd6/frames.json'
    assert n==70 and sha(file)=='409891e54b4405ada85e509bf2f2529aec4f0de484bf5fc2dafab8b7267d46ac'
    data=read(file)
    info=read(src)['source']
    media=D/'game'/info['id']/info['name']
    assert data['method']==sha(P/'selection070.py') and data['survey']==sha(src) and data['source']==sha(media)==info['sha256']
    method=sha(P/'focus070.py')
    root=Q/k/('focus-'+method[:16])
    result=root/'report.json'
    if result.is_file():
        doc=read(result)
        assert doc['method']==method and doc['contact']==sha(file)
        assert all(sha(root/(g+'.jpg'))==h for g,h in doc['sheets'].items())
        return
    sheets={}
    with reserve('game-focus-'+k),av.open(str(media)) as srcvid:
        stream,=srcvid.streams
        stream.thread_count=2
        root.mkdir(exist_ok=True)
        for g,cut in data['shots'].items():
            pts=cut['pts']
            srcvid.seek(pts[0],stream=stream,backward=True)
            grid=Image.new('RGB',(328*3,328*4))
            js=cut['detailIndices']
            count=0
            for frame in srcvid.decode(stream):
                if frame.pts<pts[0]:continue
                assert frame.pts==pts[count]
                if count in js:
                    i=js.index(count)
                    pic=frame.to_image()
                    assert hashlib.sha256(pic.tobytes()).hexdigest()==cut['fullFrameHashes'][count]
                    tile=panel(pic,n,g,count)
                    grid.paste(tile.resize((328,328),Image.Resampling.LANCZOS),((i%3)*328,(i//3)*328))
                count+=1
                if count==360:break
            assert count==360 and len(js)==12
            sheets[g]=emit(grid,root/(g+'.jpg'))
            print(g,sheets[g][:12])
    assert set(sheets)==set(tracks[n])
    store(result,dict(method=method,contact=sha(file),sheets=sheets,images=72,full=info['sha256'],
                      previewOnly=True,selected=False,publicApproval=False))
    print(result,sha(result))


if __name__=='__main__':
    preview(int(sys.argv[1]))
