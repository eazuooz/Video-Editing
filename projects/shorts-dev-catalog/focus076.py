"""Choose a same-frame inset without hiding the full source image. Local review only."""
from functools import lru_cache
import sys
import hashlib
import av
from PIL import Image, ImageDraw, ImageFont
from series import P,Q,D,sha,read,store,reserve
from select076 import emit

# Relative source frames, then centres in the 1920x1080 source. No time warping.
tracks={76: {'G1': [(0, 860, 554), (96, 909, 559), (204, 959, 543), (359, 1052, 544)], 'G2': [(0, 786, 642), (81, 817, 640), (130, 867, 582), (162, 828, 618), (186, 795, 635), (229, 750, 690), (273, 788, 708), (320, 841, 737), (359, 905, 775)], 'G3': [(0, 924, 548), (85, 865, 518), (140, 890, 532), (198, 948, 616), (257, 990, 660), (289, 962, 740), (319, 941, 786), (342, 928, 767), (359, 940, 728)], 'G4': [(0, 764, 602), (70, 683, 621), (103, 648, 593), (142, 587, 601), (183, 623, 615), (224, 652, 630), (263, 693, 620), (309, 632, 630), (359, 588, 567)], 'G5': [(0, 1074, 713), (61, 1048, 661), (105, 1172, 604), (143, 1240, 615), (176, 1293, 553), (209, 1280, 527), (257, 1195, 588), (297, 1054, 651), (331, 936, 675), (359, 867, 703)], 'G6': [(0, 787, 544), (46, 805, 531), (109, 769, 523), (169, 788, 530), (231, 774, 517), (281, 776, 535), (341, 761, 537), (359, 747, 524)]}}
labels={76: ['흰 문에서 나오는 사람들', '앞줄이 먼저 꺾여요', '방향을 바꾸는 표식', '앞사람과 뒷사람', '위층까지 이어진 줄', '빛을 향해 걷는 사람들']}
game={76:'휴머니티'}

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
    w,h=(574,210) if shot in ("G3","G5") else (451,165)
    box=x-w,y-h,x+w,y+h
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
    im.paste(pic.crop(box).resize((902,330),Image.Resampling.LANCZOS),(41,654))
    return im


def preview(n):
    assert n in tracks
    k=f'{n:03}'
    src=P/f'trials/{k}-game-study.json'
    file=Q/k/'contact-09d36a076c495370/frames.json'
    assert n==76 and sha(file)=='7f180f7fd421dfbe37347f746a4dcc1d66eab7d34350c83b34278876b7d367d3'
    data=read(file)
    info=read(src)['source']
    media=D/'game'/info['id']/info['name']
    assert data['method']==sha(P/'select076.py') and data['survey']==sha(src) and data['source']==sha(media)==info['sha256']
    method=sha(P/'focus076.py')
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
