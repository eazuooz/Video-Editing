"""035. Retain the entire original horizontal field of view and record all presentation times."""
from series import *
import av
from PIL import Image,ImageDraw
import numpy as np

def check(f,v,tag,start,end,board,row):
    assert start<end
    f.seek(start,stream=v,backward=True)
    times=[];delta=[];prev=None;ids=[]
    targets=[round(start+j*(end-start-35)/7) for j in range(8)]
    for frame in f.decode(v):
        pts=frame.pts
        if pts<start:continue
        if pts>=end:break
        if times:assert pts-times[-1] in (16,17)
        times.append(pts)
        # Measure motion on the whole frame. Camera and player tracking require a separate review.
        light=np.frombuffer(frame.planes[0],dtype=np.uint8).reshape(-1,frame.planes[0].line_size)[:1080:5,:1920:5].astype(np.int16)
        if prev is not None:delta.append(round(float(np.abs(light-prev).mean()),4))
        prev=light
        if targets and pts>=targets[0]:
            j=len(ids)
            x=(j%4)*384;y=(row*2+j//4)*238
            board.paste(frame.to_image().resize((382,215),Image.Resampling.LANCZOS),(x,y))
            ImageDraw.Draw(board).text((x+6,y+217),f'{tag}   {pts/1000:.3f} s')
            ids.append(pts);targets.pop(0)
    assert len(ids)==8 and 0<=times[0]-start<17 and 0<end-times[-1]<=17
    return dict(shot=tag,rangeMs=[start,end],pts=times,lumaDelta=delta,samples=ids,viewport=[0,0,1920,1080])

def probe():
    src=P/'trials/035-camera-survey.json'
    assert sha(src)=='ce4496f06d0118fa4026c062447d1d346218336fe84a55c1c817533fafed5793'
    records=read(src);meta=records['source']
    assert sha(P/'survey035.py')==records['method']
    base=Q/'035';g=D/'game'/meta['id']
    assert sha(g/'evidence.json')==records['metadata'] and sha(g/meta['name'])==meta['sha256']
    for survey in records['sheets']:
        f=base/survey['file']
        assert sha(f)==survey['sha256'] and sha(f.with_suffix('.jpg'))==survey['sheet']==read(f)['sheet']
    header=dict(survey=sha(src),draft=sha(P/'drafts/035-preflight.json'),driver=sha(Path(__file__)),video=meta['sha256'])
    key=hashlib.sha256(json.dumps(header,sort_keys=True).encode()).hexdigest()[:16]
    path=base/f'windows-{key}.json';sheet=path.with_suffix('.jpg')
    if path.exists():
        assert read(path)['header']==header and read(path)['photo']==sha(sheet)
        print(path,sha(path));return
    with reserve('camera-035'):
        assert not sheet.exists()
        board=Image.new('RGB',(1536,1904),'#121d2b')
        data=[]
        with av.open(str(g/meta['name'])) as f:
            v=f.streams.video[0];v.thread_count=2
            assert (v.width,v.height,v.guessed_rate)==(1920,1080,60) and str(v.time_base)=='1/1000' and not f.streams.audio
            for i,(tag,start,end) in enumerate([('G1',38200,45000),('G2',457000,463000),('G3',431000,438000),('G4',130000,138000)]):
                assert all(end<=a*1000 or start>=z*1000 for a,z in records['excluded'])
                data.append(check(f,v,tag,start,end,board,i))
        pts=[t for item in data for t in item['pts']]
        assert len(data)==4 and len(set(pts))==len(pts)
        board.save(sheet,quality=96)
        store(path,dict(header=header,items=data,photo=sha(sheet),scale='1/1000',locked=False,fullPlayback=False,publicApproval=False))
        print(path,sha(path),[(r['shot'],len(r['pts']),r['lumaDelta'].count(0.)) for r in data])
if __name__=='__main__':probe()
