"""Choose a same-frame inset and a fixed wide view for each gameplay shot. Local review only."""
from functools import lru_cache
import sys
import hashlib
import av
from PIL import Image, ImageDraw, ImageFont
from series import P,Q,D,sha,read,store,reserve
from select100 import emit

# Relative source frames, then centres in the 1920x1080 source. No time warping.
tracks={100:{
 'G1':[(0,940,658),(20,1029,645),(33,1016,612),(47,1010,651),(69,966,589),(101,942,627)],
 'G2':[(0,1290,625),(20,1290,606),(42,1152,658),(64,1094,699),(82,1045,682),(101,1006,652)],
 'G3':[(0,1044,670),(27,998,668),(58,978,649),(76,998,704),(101,1120,756)],
 'G4':[(0,922,631),(30,916,631),(72,945,621),(101,961,609)],
 'G5':[(0,931,641),(33,951,613),(52,972,605),(80,961,591),(101,940,620)],
 'G6':[(0,989,495),(28,922,536),(52,922,546),(80,962,547),(101,937,541)],
 'G7':[(0,570,641),(23,609,634),(54,647,666),(80,674,650),(101,725,709)],
 'G8':[(0,658,595),(16,707,606),(33,766,573),(52,859,553),(77,973,526),(101,1121,502)]}}
labels={100:['오른쪽 턱을 밟을 때','트럭이 착지하는 순간','앞바퀴와 노면','코너에서 밀리는 방향','차체가 넘어지는 순간','차체를 잇는 선','바퀴 둘레의 선','트럭 앞의 청록색 차']}
game={100:'빔엔지 드라이브'}
upper={g:(0,0,1920,1080)for g in tracks[100]}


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
    half={'G1':10,'G2':10,'G3':7,'G4':13,'G5':14,'G6':12,'G7':7,'G8':11}[shot]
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
    src=P/f'trials/{k}-game-study.json'
    file=Q/k/'contact-11fe706e77afbdbf/frames.json'
    assert n==100 and sha(file)=='6f2b9e947dd267782854af5bcd3eca6ad8a220168fec38aea5b45ed2eaf8a98f'
    data=read(file)
    info=read(src)['source']
    media=D/'game'/info['id']/info['name']
    assert data['method']==sha(P/'select100.py') and data['survey']==sha(src) and data['source']==sha(media)==info['sha256']
    check=read(P/'trials/100-shot-study.json')
    assert check['fullFrameLog']==sha(file) and check['plan']==sha(P/'drafts/100-pilot.json')
    for shot in data['shots'].values():
        assert all(sha(file.parent/shot[k])==shot[h] for k,h in (('review','sheet'),('wide','wideSha'),('detail','detailSha')))
    method=sha(P/'vanfocus100.py')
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
    store(result,dict(method=method,contact=sha(file),sheets=sheets,images=96,full=info['sha256'],
                      prior=sha(P/'trials/100-shot-study.json'),previewOnly=True,selected=False,publicApproval=False))
    print(result,sha(result))


if __name__=='__main__':
    preview(int(sys.argv[1]))
