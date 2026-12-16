"""Choose a same-frame inset and a fixed wide view for each gameplay shot. Local review only."""
from functools import lru_cache
import sys
import hashlib
import av
from PIL import Image, ImageDraw, ImageFont
from series import P,Q,D,sha,read,store,reserve
from roomselect098 import emit

# Relative source frames, then centres in the 1920x1080 source. No time warping.
tracks={98:{
    'G1':[(0,921,484),(24,921,484),(36,912,454),(63,937,464),(95,962,488)],
    'G2':[(0,878,479),(36,975,460),(48,914,401),(60,751,349),(78,982,374),(95,1097,426)],
    'G3':[(0,1606,427),(12,1412,455),(20,985,490),(28,704,471),(40,728,469),(76,691,461),(95,557,384)],
    'G4':[(0,1006,481),(28,1034,459),(41,1001,428),(61,1004,424),(76,828,422),(95,824,385)],
    'G5':[(0,1221,471),(24,1168,446),(41,1336,447),(57,1254,468),(76,1110,485),(81,1063,394),(86,1089,301),(95,1195,294)],
    'G6':[(0,987,655),(28,985,653),(44,1134,632),(60,1163,581),(68,1130,540),(76,1110,549),(95,1200,616)]
}}
labels={98:['지붕 아래 여러 방','두 방 사이의 벽','모서리를 돌아보면','창 사이에 있는 문','안쪽 방으로 돌아서','피아노를 돌아본 시점']}
game={98:'심즈 4'}
upper={'G1':(280,75,1624,831),'G2':(284,77,1564,797),'G3':(272,57,1616,813),
       'G4':(300,51,1644,807),'G5':(382,45,1726,801),'G6':(295,220,1511,904)}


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
    half={'G1':10,'G2':10,'G3':9,'G4':11,'G5':10,'G6':11}[shot]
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
    src=P/f'trials/{k}-game-study-b.json'
    file=Q/k/'contact-1b954cd42c3b2e29/frames.json'
    assert n==98 and sha(file)=='94bda77f7ae4d766b88c378b81acea6f28d495cfec8c5e67c11bf58bc91c8acb'
    data=read(file)
    info=read(src)['source']
    media=D/'game'/info['id']/info['name']
    assert data['method']==sha(P/'roomselect098.py') and data['survey']==sha(src) and data['source']==sha(media)==info['sha256']
    assert sha(Q/'098/focus-a90c79c031567d3d/report.json')=='21b7eecbfedb3452823f2ed146ed6358c55fb23cd56957803acdeab691d14a44'
    method=sha(P/'roomfocus098.py')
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
