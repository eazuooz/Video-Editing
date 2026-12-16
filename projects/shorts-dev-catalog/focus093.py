"""Choose a same-frame inset and a fixed wide view for each gameplay shot. Local review only."""
from functools import lru_cache
import sys
import hashlib
import av
from PIL import Image, ImageDraw, ImageFont
from series import P,Q,D,sha,read,store,reserve
from select093 import emit

# Relative source frames, then centres in the 1920x1080 source. No time warping.
tracks={93:{
    'G1':[(0,998,704),(27,1154,754),(60,1084,619),(88,986,446),(123,1113,344),(150,948,224),(179,698,304)],
    'G2':[(0,663,661),(30,662,791),(55,941,787),(85,1096,498),(106,1223,306),(138,1339,281),(161,1330,474),(191,1328,732)],
    'G3':[(0,853,319),(25,1046,256),(51,1032,268),(77,1103,380),(112,1207,673),(133,1135,810),(152,1061,824),(179,873,826)],
    'G4':[(0,767,273),(26,573,300),(46,554,420),(77,568,794),(104,664,830),(132,952,810),(152,1013,752),(179,1044,428)],
    'G5':[(0,966,211),(29,1124,230),(59,1289,230),(78,1270,419),(104,1226,751),(135,881,788),(164,825,770),(191,692,769)],
    'G6':[(0,1319,412),(29,917,380),(49,745,373),(79,791,528),(106,889,720),(125,807,814),(144,584,775),(158,489,715),(191,457,360)]
}}
labels={93:['점이 떠난 뒤의 숫자','초록에서 파랑으로','위에서 아래로','줄어드는 원','두 가지 판정 표시','점을 따라가 보세요']}
game={93:'osu!'}
upper={g:(0,0,1920,1080) for g in tracks[93]}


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
    half=10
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
    file=Q/k/'contact-7b1921694cbf0640/frames.json'
    assert n==93 and sha(file)=='99db48d34d9cc9de7032d54c280558e25db41088c9ab4331083acab0229886d0'
    data=read(file)
    info=read(src)['source']
    media=D/'game'/info['id']/info['name']
    assert data['method']==sha(P/'select093.py') and data['survey']==sha(src) and data['source']==sha(media)==info['sha256']
    method=sha(P/'focus093.py')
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
