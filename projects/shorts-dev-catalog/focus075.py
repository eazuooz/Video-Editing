"""Choose a same-frame inset without hiding the full source image. Local review only."""
from functools import lru_cache
import sys
import hashlib
import av
from PIL import Image, ImageDraw, ImageFont
from series import P,Q,D,sha,read,store,reserve
from select075 import emit

# Relative source frames, then centres in the 1920x1080 source. No time warping.
tracks={75:{'G1': [(0, 1324, 776), (25, 1327, 795), (45, 1344, 754), (74, 1344, 720), (109, 1346, 616), (146, 1306, 504), (179, 1090, 427)], 'G2': [(0, 860, 475), (36, 887, 541), (61, 945, 514), (86, 976, 472), (111, 1030, 474), (128, 1127, 456), (164, 1132, 505), (179, 1125, 545)], 'G3': [(0, 945, 601), (32, 944, 560), (55, 984, 517), (75, 1000, 542), (103, 965, 543), (126, 966, 496), (148, 970, 468), (179, 966, 419)], 'G4': [(0, 1005, 600), (38, 1103, 546), (68, 1152, 487), (97, 1103, 351), (111, 1010, 330), (142, 971, 305), (171, 977, 321), (179, 979, 321)], 'G5': [(0, 915, 649), (25, 926, 596), (57, 947, 585), (86, 935, 589), (115, 949, 577), (147, 947, 593), (179, 967, 591)], 'G6': [(0, 951, 613), (34, 961, 641), (68, 965, 670), (103, 963, 643), (129, 934, 621), (155, 993, 577), (179, 1045, 546)]}}
labels={75:['집 밖으로 이어진 두 길', '짐을 기다리는 트럭', '모서리부터 돌려서', '보도를 따라 옮겨요', '방과 복도 사이의 폭', '짐을 다르게 옮긴다면?']}
game={75:'무빙 아웃'}

def box_for(n,shot,frame):
    if not 0<=frame<180:
        raise ValueError('Frame outside inspected range')
    keys=tracks[n][shot]
    x,y=keys[-1][1:]
    for (a,ax,ay),(b,bx,by) in zip(keys,keys[1:]):
        if a<=frame<=b:
            t=(frame-a)/(b-a)
            x,y=round(ax+t*(bx-ax)),round(ay+t*(by-ay))
            break
    box=x-574,y-210,x+574,y+210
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
    file=Q/k/'contact-d65006fd3b2a525a/frames.json'
    assert n==75 and sha(file)=='2eadb2a4cb4760393fafe7d98634c3eb1783b2ddc027bb7bed66127d241b7117'
    data=read(file)
    info=read(src)['source']
    media=D/'game'/info['id']/info['name']
    assert data['method']==sha(P/'select075.py') and data['survey']==sha(src) and data['source']==sha(media)==info['sha256']
    method=sha(P/'focus075.py')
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
                if count==180:break
            assert count==180 and len(js)==12
            sheets[g]=emit(grid,root/(g+'.jpg'))
            print(g,sheets[g][:12])
    assert set(sheets)==set(tracks[n])
    store(result,dict(method=method,contact=sha(file),sheets=sheets,images=72,full=info['sha256'],
                      previewOnly=True,selected=False,publicApproval=False))
    print(result,sha(result))


if __name__=='__main__':
    preview(int(sys.argv[1]))
