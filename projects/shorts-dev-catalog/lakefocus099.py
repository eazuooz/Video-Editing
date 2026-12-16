"""Choose a same-frame inset and a fixed wide view for each gameplay shot. Local review only."""
from functools import lru_cache
import sys
import hashlib
import av
from PIL import Image, ImageDraw, ImageFont
from series import P,Q,D,sha,read,store,reserve
from select099 import emit

# Relative source frames, then centres in the 1920x1080 source. No time warping.
tracks={99:{
 'G1':[(0,1500,620),(31,1500,620),(41,1440,655),(51,1240,652),(55,990,590),(64,903,641),(78,804,616),(87,659,574),(105,763,511),(107,811,499)],
 'G2':[(0,695,871),(7,695,868),(14,695,817),(23,695,803),(24,732,764),(25,854,675),(26,1011,568),(27,1120,468),(32,1113,450),(40,1090,507),(46,949,561),(56,893,502),(69,908,477),(77,934,581),(80,986,732),(90,1360,740),(107,1495,649)],
 'G3':[(0,1500,624),(23,1500,624),(32,1198,732),(40,1464,632),(48,1481,600),(51,1203,577),(56,1040,613),(65,982,633),(78,945,661),(87,706,604),(107,835,548)],
 'G4':[(0,985,511),(46,985,511),(57,943,502),(62,902,700),(71,1075,756),(85,1482,648),(107,1463,621)],
 'G5':[(0,1460,538),(19,1472,681),(31,1430,585),(36,1067,286),(41,1009,233),(57,996,311),(107,1001,323)]}}
labels={99:['수면으로 찌를 던지면','찌를 거두는 순간','낚싯대를 다시 던지면','낚아 올린 뒤 물가로','수면에 뜬 찌']}
game={99:'마인크래프트'}
upper={g:(176,25,1840,961)for g in tracks[99]}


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
    half={'G1':8,'G2':6,'G3':8,'G4':6,'G5':6}[shot]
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
    file=Q/k/'contact-20128eab651f009d/frames.json'
    assert n==99 and sha(file)=='5b6b530331723647b6fce8ce514b0b654a1a24a2920c012c71f9261b5d5c0ecb'
    data=read(file)
    info=read(src)['source']
    media=D/'game'/info['id']/info['name']
    assert data['method']==sha(P/'select099.py') and data['survey']==sha(src) and data['source']==sha(media)==info['sha256']
    first=Q/'099/focus-f0ef6c712eac8f57/report.json'
    assert sha(first)=='5ce698eb18c62e83b4ab2f0770e0196c9f4f953d2c52fe8dfd413dc7e7b2776b'
    assert read(first)['method']==sha(P/'focus099.py')
    method=sha(P/'lakefocus099.py')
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
            if g=='G2':
                js=[0,4,13,22,24,25,26,27,31,40,50,57,62,67,73,76,80,89]
                grid=Image.new('RGB',(328*3,328*6))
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
            assert count==len(pts) and len(js)==(18 if g=='G2' else 12)
            sheets[g]=emit(grid,root/(g+'.jpg'))
            print(g,sheets[g][:12])
    assert set(sheets)==set(tracks[n])
    store(result,dict(method=method,contact=sha(file),sheets=sheets,images=66,full=info['sha256'],
                      prior=sha(first),previewOnly=True,selected=False,publicApproval=False))
    print(result,sha(result))


if __name__=='__main__':
    preview(int(sys.argv[1]))
