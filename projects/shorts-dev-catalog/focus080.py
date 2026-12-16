"""Choose a same-frame inset and a fixed wide view for each gameplay shot. Local review only."""
from functools import lru_cache
import sys
import hashlib
import av
from PIL import Image, ImageDraw, ImageFont
from series import P,Q,D,sha,read,store,reserve
from reviewclips080 import emit

# Relative source frames, then centres in the 1920x1080 source. No time warping.
tracks={80:{
    'G1': [(0,979,620),(92,964,495),(111,959,420),(112,968,666),(135,955,679),(165,997,645),(195,1006,574),(225,980,633),(255,1030,555),(279,952,490),(289,970,472),(316,958,540),(359,991,536)],
    'G2': [(0,960,495),(45,960,436),(120,960,446),(210,960,410),(276,960,490),(359,960,454)],
    'G3': [(0,691,636),(45,1004,419),(76,1159,449),(135,1164,527),(165,1097,431),(195,1101,344),(240,1039,300),(272,1020,293),(273,840,540),(359,841,540)],
    'G4': [(0,961,536),(73,949,396),(74,775,791),(90,834,663),(105,958,404),(128,1032,265),(189,1119,239),(258,1142,241),(300,1178,249),(301,844,574),(359,855,531)],
    'G5': [(0,959,684),(19,944,628),(20,1110,927),(45,1110,927),(75,1061,927),(105,1094,904),(135,1086,879),(165,1034,788),(195,1051,697),(225,1045,654),(255,1015,644),(310,988,632),(359,972,628)],
    'G6': [(0,961,516),(106,989,435),(149,931,668),(168,932,802),(184,960,766),(205,940,642),(234,895,559),(266,824,603),(318,1011,542),(359,1004,615)]
}}
labels={80:['불빛 고리를 지날 때','출발하는 순간','계단과 층 사이','관 밖에서 본 높이','수영장 가장자리 조명','물에 닿는 순간']}
game={80:'플래닛 코스터 2'}
upper={k:(0,0,1920,1080) for k in tracks[80]}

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
    w,h={'G1':(656,240),'G2':(492,180),'G3':(533,195),'G4':(451,165),'G5':(410,150)}.get(shot,(574,210))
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
    src=P/f'trials/{k}-game-study-v2.json'
    file=Q/k/'contact-69ac1a756ba25a46/frames.json'
    assert n==80 and sha(file)=='7c863762521db7da71f6c367829d5870fae4113f14a41d95a77011fbc014884a'
    data=read(file)
    info=read(src)['source']
    media=D/'game'/info['id']/info['name']
    assert data['method']==sha(P/'reviewclips080.py') and data['survey']==sha(src) and data['source']==sha(media)==info['sha256']
    method=sha(P/'focus080.py')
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
