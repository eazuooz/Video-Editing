"""Choose a same-frame inset and a fixed wide view for each gameplay shot. Local review only."""
from functools import lru_cache
import sys
import hashlib
import av
from PIL import Image, ImageDraw, ImageFont
from series import P,Q,D,sha,read,store,reserve
from isorevise097 import emit

# Relative source frames, then centres in the 1920x1080 source. No time warping.
tracks={97:{
    'G1':[(0,1042,335),(22,1012,331),(45,964,308),(139,968,310),(154,1178,307),(166,1194,302),(179,1194,302)],
    'G2':[(0,800,571),(60,802,560),(110,808,562),(179,812,561)],
    'G3':[(0,1004,309),(60,1014,303),(120,1012,332),(179,1026,335)],
    'G4':[(0,880,180),(22,910,220),(52,928,323),(78,938,422),(110,949,565),(134,950,604),(179,956,605)],
    'G5':[(0,942,606),(22,960,540),(43,957,445),(66,955,431),(100,1064,484),(145,1198,567),(179,1228,636)],
    'G6':[(0,740,252),(46,724,323),(76,658,359),(110,590,424),(145,508,493),(179,435,564)]
}}
labels={97:['공사장에 모인 사람들','나란히 선 자리','벽 사이에 남은 틈','네 명이 한 줄로','가로에서 대각선으로','방향을 바꾼 네 명']}
game={97:'0 A.D. · Delenda Est'}
upper={'G1':(354,54,1634,774),'G2':(242,62,1586,818),'G3':(350,59,1694,815),
       'G4':(256,49,1600,805),'G5':(342,62,1718,836),'G6':(47,55,1391,811)}


def box_for(n,shot,frame):
    keys=tracks[n][shot]
    if not 0<=frame<=keys[-1][0]:
        raise ValueError('Frame outside inspected range')
    x,y=keys[-1][1:]
    for (a,ax,ay),(b,bx,by) in zip(keys,keys[1:]):
        if a<=frame<=b:
            t=(frame-a)/(b-a)
            x,y=round(ax+t*(bx-ax)),round(ay+t*(by-ay))
            break
    # The lower view has exactly the 41:22 aspect ratio of the screen aperture.
    half={'G1':5,'G2':8,'G3':8,'G4':11,'G5':11,'G6':11}[shot]
    w,h=41*half,22*half
    left,top,right,bottom=upper[shot]
    x=max(left+w,min(x,right-w))
    y=max(top+h,min(y,bottom-h))
    box=x-w,y-h,x+w,y+h
    assert 0<=box[0] and 0<=box[1] and box[2]<=1920 and box[3]<=1080
    return box


@lru_cache(None)
def plate(n,shot):
    im=Image.new('RGB',(984,984),'#101d32')
    d=ImageDraw.Draw(im)
    words=labels[n][int(shot[1])-1]
    for x,y,s,size,width,color in [(235,28,game[n],34,410,'#79e3ce'),(698,28,words,35,492,'#edce83'),
                                   (492,518,'같은 순간  ·  부분 확대',33,862,'#f5f5f5')]:
        face=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',size)
        l,t,r,b=d.textbbox((0,0),s,font=face)
        assert r-l<width and b-t<60
        d.text((round(x-(r+l)/2),round(y-(t+b)/2)),s,color,font=face)
    d.rectangle((442,9,445,48),fill='#486178')
    return im


def panel(pic,n,shot,index):
    assert pic.size==(1920,1080)
    im=plate(n,shot).copy()
    view=upper.get(shot,(0,0,1920,1080))
    im.paste(pic.crop(view).resize((768,432),Image.Resampling.LANCZOS),(108,58))
    box=box_for(n,shot,index)
    draw=ImageDraw.Draw(im)
    x0,y0,x1,y1=view
    assert x0<=box[0]<box[2]<=x1 and y0<=box[1]<box[3]<=y1
    l,t,r,b=[round((v-pos)*scale) for v,pos,scale in zip(box,(x0,y0)*2,(768/(x1-x0),432/(y1-y0))*2,strict=True)]
    for x,s in ((l+108,1),(r+108,-1)):
        for y,u in ((t+58,1),(b+58,-1)):
            path=[(x+s*28,y),(x,y),(x,y+u*23)]
            draw.line(path,'#172a44',8)
            draw.line(path,'#ffe589',5)
    im.paste(pic.crop(box).resize((820,440),Image.Resampling.LANCZOS),(82,544))
    return im


def preview(n):
    assert n in tracks
    k=f'{n:03}'
    src=P/f'trials/{k}-game-study-c.json'
    file=Q/k/'contact-d9be67bacaa97bc9/frames.json'
    assert n==97 and sha(file)=='e8fa69c53f22622a929c3add249dfa26827666890d4755c9980bafcea18dbf5e'
    data=read(file)
    info=read(src)['source']
    media=D/'game'/info['id']/info['name']
    assert data['method']==sha(P/'isorevise097.py') and data['survey']==sha(src) and data['source']==sha(media)==info['sha256']
    method=sha(P/'isofollow097.py')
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
                if count==len(pts):break
            assert count==len(pts) and len(js)==12
            sheets[g]=emit(grid,root/(g+'.jpg'))
            print(g,sheets[g][:12])
    assert set(sheets)==set(tracks[n])
    store(result,dict(method=method,contact=sha(file),sheets=sheets,images=72,full=info['sha256'],
                      previewOnly=True,selected=False,publicApproval=False))
    print(result,sha(result))


if __name__=='__main__':
    preview(int(sys.argv[1]))
