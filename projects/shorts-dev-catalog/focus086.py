"""Choose a same-frame inset and a fixed wide view for each gameplay shot. Local review only."""
from functools import lru_cache
import sys
import hashlib
import av
from PIL import Image, ImageDraw, ImageFont
from series import P,Q,D,sha,read,store,reserve
from select086 import emit

# Relative source frames, then centres in the 1920x1080 source. No time warping.
tracks={86:{
    'G1':[(0,870,358),(55,941,315),(108,990,305),(179,1001,310)],
    'G2':[(0,819,359),(50,914,389),(89,994,426),(146,1104,475),(179,1120,495)],
    'G3':[(0,972,655),(61,950,656),(115,932,645),(167,949,645)],
    'G4':[(0,1080,549),(49,984,500),(84,864,399),(143,831,294)],
    'G5':[(0,936,253),(66,1086,222),(108,1204,188),(155,1335,192)],
    'G6':[(0,812,329),(80,784,321),(155,751,315)]
}}
labels={86:['한곳으로 향하는 무리','건물을 지나는 일꾼들','여러 줄로 선 무리','갈라지는 두 방향','나무 옆으로 난 길','여럿 중 한 명이라면']}
game={86:'에이지 오브 엠파이어 IV'}
upper={'G1':(258,140,1598,810),'G2':(246,149,1526,789),'G3':(756,365,1516,745),
       'G4':(191,140,1531,810),'G5':(390,124,1570,714),'G6':(161,139,1441,779)}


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
    half={'G1':7,'G2':9,'G3':5,'G4':9,'G5':6,'G6':7}[shot]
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
    im.paste(pic.crop(view).resize((876,438),Image.Resampling.LANCZOS),(54,54))
    box=box_for(n,shot,index)
    draw=ImageDraw.Draw(im)
    x0,y0,x1,y1=view
    assert x0<=box[0]<box[2]<=x1 and y0<=box[1]<box[3]<=y1
    l,t,r,b=[round((v-pos)*scale) for v,pos,scale in zip(box,(x0,y0)*2,(876/(x1-x0),438/(y1-y0))*2,strict=True)]
    for x,s in ((l+54,1),(r+54,-1)):
        for y,u in ((t+54,1),(b+54,-1)):
            path=[(x+s*28,y),(x,y),(x,y+u*23)]
            draw.line(path,'#172a44',8)
            draw.line(path,'#ffe589',5)
    im.paste(pic.crop(box).resize((820,440),Image.Resampling.LANCZOS),(82,544))
    return im


def preview(n):
    assert n in tracks
    k=f'{n:03}'
    src=P/f'trials/{k}-game-study.json'
    file=Q/k/'contact-5cb35ceb3ef9f114/frames.json'
    assert n==86 and sha(file)=='77fbaa61cdc80c8adbca22e0e86b3316a20ef7e89326e262acfa88c6919f7a57'
    data=read(file)
    info=read(src)['source']
    media=D/'game'/info['id']/info['name']
    assert data['method']==sha(P/'select086.py') and data['survey']==sha(src) and data['source']==sha(media)==info['sha256']
    method=sha(P/'focus086.py')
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
