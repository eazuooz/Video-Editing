"""Choose a same-frame inset and a fixed wide view for each gameplay shot. Local review only."""
from functools import lru_cache
import sys
import hashlib
import av
from PIL import Image, ImageDraw, ImageFont
from series import P,Q,D,sha,read,store,reserve
from select081 import emit

# Relative source frames, then centres in the 1920x1080 source. No time warping.
tracks={81:{
    'G1': [(0,896,484),(73,896,484),(106,1340,334),(142,1340,334),(179,746,290)],
    'G2': [(0,806,890),(20,806,890),(36,950,575),(51,950,575),(68,1290,692),(87,1290,460),(110,950,242),(127,950,607),(142,907,889),(159,841,889),(179,579,705)],
    'G3': [(0,892,835),(21,777,846),(39,777,615),(54,755,555),(78,1080,251),(88,783,334),(94,779,351),(101,779,351),(111,777,505),(123,777,650),(137,756,848),(151,1055,861),(169,1139,692),(179,1108,672)],
    'G4': [(0,1267,750),(49,1028,746),(70,950,202),(86,950,202),(98,770,573),(108,770,599),(116,988,599),(128,1230,599),(138,1230,599),(161,951,881),(179,1020,689)],
    'G5': [(0,772,728),(24,812,785),(38,1071,816),(53,1274,828),(65,1285,632),(85,964,539),(107,1194,489),(124,959,445),(143,725,314),(163,649,491),(179,830,703)],
    'G6': [(0,1174,760),(21,942,842),(37,755,722),(49,755,700),(59,755,469),(69,755,555),(81,906,743),(95,1233,668),(110,1402,545),(128,1259,313),(146,1067,395),(161,1198,509),(179,984,596)]
}}
labels={81:['줄어드는 바깥 원','아래 1번에서 위 2번으로','먼저 나오는 다음 원','위로 향하는 커서','짧은 길과 다음 원','빨간 길에서 노란 길로']}
game={81:'오스!  ·  osu!'}
upper={k:(0,0,1920,1080) for k in tracks[81]}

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
    # The lower view has exactly the 41:15 aspect ratio of the screen aperture.
    half=13 if shot in ('G1','G4') else 12
    if shot=='G3':half=14
    w,h=41*half,15*half
    x=max(w,min(x,1920-w))
    y=max(h,min(y,1080-h))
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
    view=upper.get(shot,(0,0,1920,1080))
    im.paste(pic.crop(view).resize((902,507),Image.Resampling.LANCZOS),(41,82))
    box=box_for(n,shot,index)
    draw=ImageDraw.Draw(im)
    x0,y0,x1,y1=view
    assert x0<=box[0]<box[2]<=x1 and y0<=box[1]<box[3]<=y1
    l,t,r,b=[round((v-pos)*scale) for v,pos,scale in zip(box,(x0,y0)*2,(902/(x1-x0),507/(y1-y0))*2,strict=True)]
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
    file=Q/k/'contact-6723212e1a330af1/frames.json'
    assert n==81 and sha(file)=='c79a20ddc53d87a95572cd83cbf410af28713f52088bc5866a0b13c3402a3e1f'
    data=read(file)
    info=read(src)['source']
    media=D/'game'/info['id']/info['name']
    assert data['method']==sha(P/'select081.py') and data['survey']==sha(src) and data['source']==sha(media)==info['sha256']
    method=sha(P/'focus081.py')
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
