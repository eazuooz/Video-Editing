"""Choose a same-frame inset and a fixed wide view for each gameplay shot. Local review only."""
from functools import lru_cache
import sys
import hashlib
import av
from PIL import Image, ImageDraw, ImageFont
from series import P,Q,D,sha,read,store,reserve
from select090 import emit

# Relative source frames, then centres in the 1920x1080 source. No time warping.
tracks={90:{
    'G1':[(0,1325,590),(44,1280,620),(99,1300,630),(179,1300,630)],
    'G2':[(0,1275,284),(26,1290,250),(68,1250,238),(100,980,216),(132,863,236),(179,970,214)],
    'G3':[(0,523,610),(167,523,610)],
    'G4':[(0,566,296),(65,545,246),(143,553,250)],
    'G5':[(0,534,383),(56,444,411),(105,381,444),(155,310,496)],
    'G6':[(0,510,581),(85,563,567),(155,563,567)]
}}
labels={90:['멈춰 선 뒤의 풀','하늘에 겹친 잎','들판의 밝은 결','강가에 기운 나무','집 모퉁이와 강가','말 왼쪽의 이삭']}
game={90:'위쳐 3'}
upper={name:(138,100,1418,740) for name in tracks[90]}
upper['G5']=(0,83,1400,783)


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
    half={'G1':6,'G2':7,'G3':7,'G4':6,'G5':7,'G6':6}[shot]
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
    src=P/f'trials/{k}-game-study-v2.json'
    file=Q/k/'contact-eabdafa84d11ff4d/frames.json'
    assert n==90 and sha(file)=='9dee7a2e83de5c8f92b4cbeb84a95316f090296ceec120938a9ba797c3070f42'
    data=read(file)
    info=read(src)['source']
    media=D/'game'/info['id']/info['name']
    assert data['method']==sha(P/'river090.py') and data['survey']==sha(src) and data['source']==sha(media)==info['sha256']
    method=sha(P/'focus090.py')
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
