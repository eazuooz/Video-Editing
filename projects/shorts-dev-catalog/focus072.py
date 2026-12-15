"""Choose a same-frame inset without hiding the full source image. Local review only."""
from functools import lru_cache
import sys
import hashlib
import av
from PIL import Image, ImageDraw, ImageFont
from series import P,Q,D,sha,read,store,reserve
from select072 import emit

# Relative source frames, then centres in the 1920x1080 source. No time warping.
tracks={72: {'G1': [(0, 945, 905), (47, 945, 905), (67, 1350, 512), (81, 1010, 514), (96, 1000, 805), (109, 1000, 724), (125, 1012, 526), (137, 1053, 575), (159, 1068, 856), (174, 988, 521), (179, 988, 521)], 'G2': [(0, 931, 611), (55, 931, 646), (143, 931, 706), (179, 931, 706)], 'G3': [(0, 913, 521), (179, 913, 521)], 'G4': [(0, 944, 881), (20, 944, 881), (37, 1080, 533), (52, 967, 493), (66, 885, 801), (83, 949, 486), (96, 927, 459), (115, 735, 335), (120, 735, 335), (143, 963, 878), (155, 1048, 833), (179, 998, 827)], 'G5': [(0, 982, 914), (24, 982, 914), (38, 957, 547), (50, 1093, 480), (67, 960, 514), (84, 963, 498), (95, 950, 560), (110, 1002, 836), (114, 1002, 819), (127, 995, 499), (142, 969, 884), (154, 969, 592), (167, 987, 505), (179, 987, 502)], 'G6': [(0, 791, 533), (30, 790, 544), (85, 993, 575), (123, 979, 617), (152, 1090, 554), (179, 1090, 554)]}}
labels={72:['차례가 오면 들어오는 패', '점선을 따라 갈라지는 길', '목록에 반복되는 카드', '손패에서 화면 가운데로', '연달아 줄어드는 손패', '한 판의 결과가 쌓인다']}
game={72:'슬레이 더 스파이어'}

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
    file=Q/k/'contact-35d89331ebe95ffc/frames.json'
    assert n==72 and sha(file)=='9fc0392f89cc7e048c751afaa4711739a186ef25d68169f48209960c34018d97'
    data=read(file)
    info=read(src)['source']
    media=D/'game'/info['id']/info['name']
    assert data['method']==sha(P/'select072.py') and data['survey']==sha(src) and data['source']==sha(media)==info['sha256']
    method=sha(P/'focus072.py')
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
