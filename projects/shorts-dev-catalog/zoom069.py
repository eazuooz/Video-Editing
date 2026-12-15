"""Choose a same-frame inset without hiding the full source image. Local review only."""
from functools import lru_cache
import sys
import hashlib
import av
from PIL import Image, ImageDraw, ImageFont
from series import P,Q,D,sha,read,store,reserve
from select069 import emit

# Relative source frames, then centres in the 1920x1080 source. No time warping.
tracks={69:{
    'G1': [(0,455,488),(32,490,510),(75,824,543),(139,837,531),(172,723,615),
           (210,500,714),(231,710,521),(251,655,585),(287,591,568),(312,515,560),(359,705,470)],
    'G2': [(0,476,514),(45,539,512),(91,473,568),(133,597,653),(165,1145,586),
           (185,985,528),(216,539,478),(246,490,521),(288,572,511),(324,1011,494),(359,1375,485)],
    'G3': [(0,845,508),(72,515,498),(110,650,547),(155,837,548),(219,831,805),
           (252,953,537),(278,537,534),(314,557,732),(359,1132,564)],
    'G4': [(0,894,453),(41,928,692),(83,784,506),(124,796,537),(157,943,450),
           (196,1115,547),(239,1074,478),(268,890,479),(314,1311,513),(359,995,544)],
    'G5': [(0,1004,557),(52,932,314),(73,1317,615),(107,1001,588),(139,1000,505),
           (173,832,515),(204,790,519),(226,920,522),(257,1283,514),(290,825,558),(359,1136,512)],
    'G6': [(0,1405,485),(48,1381,564),(87,1460,632),(109,1466,488),(136,1454,520),
           (170,1446,477),(195,1421,475),(230,1021,501),(255,1171,534),(273,962,628),(314,942,572),(359,1106,573)]
}}
labels={69:['빛나는 순간','버튼을 누른 순간은?','가까워지는 두 사람','이어지는 동작','거리와 자세 변화','빛과 자세를 함께']}
game={69:'스트리트 파이터 6'}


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
    file=Q/k/'contact-ab1523a007a37c61/frames.json'
    assert n==69 and sha(file)=='473e148ff2cd2125179c4bb6351fe811da58a7a84bb92a9a4c20607a171a851f'
    data=read(file)
    info=read(src)['source']
    media=D/'game'/info['id']/info['name']
    assert data['method']==sha(P/'select069.py') and data['survey']==sha(src) and data['source']==sha(media)==info['sha256']
    method=sha(P/'zoom069.py')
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
