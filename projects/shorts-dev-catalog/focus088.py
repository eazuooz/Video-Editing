"""Choose a same-frame inset and a fixed wide view for each gameplay shot. Local review only."""
from functools import lru_cache
import sys
import hashlib
import av
from PIL import Image, ImageDraw, ImageFont
from series import P,Q,D,sha,read,store,reserve
from select088 import emit

# Relative source frames, then centres in the 1920x1080 source. No time warping.
tracks={88:{
    'G1':[(0,955,552),(12,952,405),(22,956,270),(37,974,454),(68,1000,540),(85,1004,832),(96,1326,681),(112,1164,582),(139,956,507),(155,806,463),(169,1182,518),(179,1328,494)],
    'G2':[(0,893,475),(43,978,382),(82,966,529),(98,773,855),(113,1420,675),(127,1272,823),(141,1136,652),(179,980,453)],
    'G3':[(0,520,509),(10,702,515),(20,1420,319),(38,1464,538),(59,1242,672),(77,807,661),(92,750,783),(105,754,798),(118,1294,695),(133,1276,267),(150,993,568),(167,994,579)],
    'G4':[(0,879,644),(19,960,411),(44,970,638),(61,951,456),(71,729,480),(78,573,755),(87,576,808),(108,968,508),(143,971,449)],
    'G5':[(0,859,568),(44,1020,564),(60,957,632),(83,1190,859),(105,683,724),(123,884,640),(146,1115,624),(155,1188,571)],
    'G6':[(0,987,395),(28,1010,404),(55,1136,414),(85,1100,497),(105,972,503),(125,926,596),(155,973,472)]
}}
labels={88:['달리면서 문을 통과','손과 벽 위 모서리','왼손이 닿는 곳','난간을 짚고 전진','손이 닿아도 관은 고정','이미 열린 문을 통과']}
game={88:'미러스 엣지 카탈리스트'}
upper={'G1':(58,86,1862,988),'G2':(80,121,1840,1001),'G3':(86,85,1834,959),
       'G4':(40,128,1800,1008),'G5':(72,126,1848,1014),'G6':(126,106,1794,940)}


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
    half={'G1':8,'G2':8,'G3':10,'G4':10,'G5':8,'G6':8}[shot]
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
    file=Q/k/'contact-0bd831b100d7b3a2/frames.json'
    assert n==88 and sha(file)=='310e84a0ca47e3ea6c79a54ae02c325e42037440051b7e8ac28c6f83326292cf'
    data=read(file)
    info=read(src)['source']
    media=D/'game'/info['id']/info['name']
    assert data['method']==sha(P/'refine088.py') and data['survey']==sha(src) and data['source']==sha(media)==info['sha256']
    method=sha(P/'focus088.py')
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
