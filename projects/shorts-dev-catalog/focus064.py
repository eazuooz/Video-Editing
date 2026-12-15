"""Choose a same-frame inset without hiding the full source image. Local review only."""
from functools import lru_cache
import sys
import hashlib
import av
from PIL import Image, ImageDraw, ImageFont
from series import P,Q,D,sha,read,store,reserve
from select064 import emit

# Relative source frames, then centres in the 1920x1080 source. No time warping.
tracks={
    64:{
        'G1':[(0,1085,301),(48,1085,484),(93,879,586),(111,850,567),(189,898,585),(270,921,599)],
        'G2':[(0,991,593),(57,966,616),(60,908,647),(200,920,635),(313,920,639),(359,935,580)],
        'G3':[(0,762,676),(121,836,629),(199,866,640),(265,866,759),(359,866,727)],
        'G4':[(0,1130,436),(104,1090,521),(199,1010,504),(264,912,529),(359,862,577)],
        'G5':[(0,846,724),(209,846,720),(300,862,697),(359,866,675)],
        'G6':[(0,887,625),(128,988,625),(241,939,609),(359,1088,579)],
    },
    65:{
        'G1':[(0,854,511),(45,872,521),(108,826,523),(166,796,507),(217,826,515),(298,806,458),(335,859,340),(359,886,278)],
        'G2':[(0,909,591),(89,906,531),(142,849,520),(207,844,500),(278,850,496),(359,811,506)],
        'G3':[(0,941,535),(98,904,540),(173,921,526),(276,931,552),(359,962,519)],
        'G4':[(0,951,556),(60,861,533),(167,888,558),(233,913,544),(302,849,555),(359,832,555)],
        'G5':[(0,804,537),(115,793,515),(206,803,526),(269,826,519),(359,802,535)],
        'G6':[(0,843,514),(67,871,504),(144,927,529),(227,946,516),(273,960,472),(309,967,423),(359,1003,498)],
    }
}
labels={
    64:['번개가 비치는 순간','물에 비친 모습을 보세요','절벽 아래 풀밭','솟아오르는 모래','초원을 달리는 동안','그늘로 들어가는 순간'],
    65:['손이 바뀌는 순간','부두에서 사다리로','배 옆의 사다리','나무집의 가로대','손이 닿기 직전','마지막 한 칸']
}
game={64:'몬스터 헌터 와일즈',65:'GTA 산 안드레아스 모드'}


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
    file=Q/k/'contact-58e77ef5830a0ca7/frames.json'
    assert sha(file)=={64:'bca3592bdd971304211a236c8ee32ed86c41eba5e03dd697e6ba36b539074130',
                       65:'c12df183256563cd0f33c3320f9b88fbc0075824fa39f0c093dd5a248d8c2fc4'}[n]
    data=read(file)
    info=read(src)['source']
    media=D/'game'/info['id']/info['name']
    assert data['method']==sha(P/'select064.py') and data['survey']==sha(src) and data['source']==sha(media)==info['sha256']
    method=sha(P/'focus064.py')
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
