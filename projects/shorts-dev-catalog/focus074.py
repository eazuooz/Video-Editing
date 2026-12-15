"""Choose a same-frame inset without hiding the full source image. Local review only."""
from functools import lru_cache
import sys
import hashlib
import av
from PIL import Image, ImageDraw, ImageFont
from series import P,Q,D,sha,read,store,reserve
from select074 import emit

# Relative source frames, then centres in the 1920x1080 source. No time warping.
tracks={74:{'G1': [(0, 950, 445), (48, 852, 464), (83, 976, 456), (112, 1005, 489), (130, 957, 416), (165, 925, 306), (198, 884, 325), (242, 912, 397), (270, 1004, 344), (308, 1095, 303), (359, 1141, 326)], 'G2': [(0, 737, 375), (27, 614, 337), (56, 477, 277), (84, 490, 289), (112, 517, 343), (140, 614, 351), (170, 772, 444), (200, 839, 486), (238, 981, 575), (289, 1036, 612), (322, 908, 564), (359, 862, 543)], 'G3': [(0, 737, 492), (32, 509, 438), (56, 451, 418), (83, 471, 415), (115, 674, 371), (150, 788, 415), (184, 917, 462), (210, 1032, 469), (253, 1210, 468), (274, 1127, 481), (302, 886, 472), (359, 888, 434)], 'G4': [(0, 1110, 449), (78, 1180, 466), (131, 1259, 414), (158, 1325, 474), (185, 1386, 561), (215, 1290, 574), (239, 1281, 373), (273, 1163, 381), (320, 1093, 357), (359, 1029, 366)], 'G5': [(0, 798, 461), (82, 795, 403), (124, 895, 371), (158, 836, 366), (192, 729, 327), (228, 628, 332), (264, 597, 427), (301, 520, 443), (359, 456, 420)], 'G6': [(0, 944, 458), (35, 914, 479), (64, 1072, 407), (99, 957, 386), (134, 908, 386), (165, 854, 411), (192, 960, 549), (230, 802, 711), (261, 809, 742), (293, 868, 564), (321, 916, 531), (359, 938, 506)]}}
labels={74:['돌이 벌어지면 보이는 면', '선을 긋는 위치를 골라요', '돌 위에 경계가 생겨요', '떨어져 나가는 돌', '밝은 면 위의 줄무늬', '갈라진 틈과 단면']}
game={74:'타이니 앤 빅'}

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
    box=x-451,y-165,x+451,y+165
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
    im.paste(pic.resize((902,507),Image.Resampling.LANCZOS),(41,82))
    box=box_for(n,shot,index)
    draw=ImageDraw.Draw(im)
    l,t,r,b=[round(v*scale) for v,scale in zip(box,(902/1920,507/1080)*2,strict=True)]
    for x,s in ((l+41,1),(r+41,-1)):
        for y,u in ((t+82,1),(b+82,-1)):
            path=[(x+s*28,y),(x,y),(x,y+u*23)]
            draw.line(path,'#172a44',8)
            draw.line(path,'#ffe589',5)
    im.paste(pic.crop(box),(41,654))
    return im


def preview(n):
    assert n in tracks
    k=f'{n:03}'
    src=P/f'trials/{k}-game-study.json'
    file=Q/k/'contact-f55e29259a7a8f04/frames.json'
    assert n==74 and sha(file)=='2d2db896cdd211b2f6890d4f3b616f389bce584d01319cb95723d64f207fa0f6'
    data=read(file)
    info=read(src)['source']
    media=D/'game'/info['id']/info['name']
    assert data['method']==sha(P/'select074.py') and data['survey']==sha(src) and data['source']==sha(media)==info['sha256']
    method=sha(P/'focus074.py')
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
