"""Inspect the exact delivery encodes and leave timestamped review sheets on D."""
from assemble import *
import re
def timeline(p):
    v,a=probe(p)
    assert (int(v['nb_frames']),v['width'],v['height'],v['r_frame_rate'],v['pix_fmt'])==(TOTAL,1920,1080,'60/1','yuv420p')
    assert abs(float(a['duration'])-TOTAL/60)<.05
    def packets(name,stream):
        return sp.check_output(['ffprobe','-v','error','-select_streams',stream,'-show_entries','packet=pts_time','-of','csv=p=0',str(name)]).splitlines()
    times=[float(x) for x in packets(p,'v:0') if x]
    assert len(times)==TOTAL and max(abs(t-i/60) for i,t in enumerate(times))<.00002
    assert packets(p,'a:0')==packets(OLD/'delivery'/p.name,'a:0')
    au=sp.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-'],text=True).strip()
    assert au==read(OLD/'delivery/qa.json')['outputs'][0]['audioPayloadSha256']
    print('timestamps and audio verified',p.name,flush=True)
    return dict(name=p.name,frames=TOTAL,bytes=p.stat().st_size,sha256=sha(p),aacHash=au,ptsPassed=True)
def audit(p):
    res=timeline(p)
    folder=OUT/'checks';folder.mkdir(exist_ok=True)
    mids=read(OLD/'delivery/qa.json')['sampleFrames']
    assert len(mids)==137
    # Decode all streams, including frames outside sample sheets.
    args=['ffmpeg','-xerror','-v','error','-threads','4','-filter_threads','2','-i',str(p)]
    if p==SUB:
        expr='+'.join('('+'+'.join(f'eq(n,{x})' for x in mids[i:i+12])+')' for i in range(0,len(mids),12))
        args+=['-map','0:v','-vf',f"select='{expr}',scale=480:270:flags=area,tile=3x5:padding=2",'-fps_mode','vfr','-q:v','2','-y',str(folder/'review-%02d.jpg'),'-map','0:a','-f','null','-']
    else:
        args+=['-map','0:v','-vf','fps=2,scale=160:90:flags=fast_bilinear,format=gray','-f','rawvideo','-','-map','0:a','-f','null',os.devnull]
    r=sp.run(args,capture_output=True);assert not r.returncode and not r.stderr,r.stderr[-500:]
    if p==CLEAN:
        imgs=np.frombuffer(r.stdout,np.uint8).reshape(-1,90,160)
        assert len(imgs)>1200
        flags=[];start=0
        for i in range(1,len(imgs)+1):
            if i==len(imgs) or np.mean(np.abs(imgs[i].astype(float)-imgs[start]))>.22:
                if i-start>=12:flags.append((start/2,i/2))
                start=i
        res.update(staticReviewSeconds=flags,blankSamplesSeconds=[i/2 for i,q in enumerate(imgs) if q.max()<15])
    else:assert len(list(folder.glob('review-*.jpg')))==10
    res.update(fullDecode=True);save(OUT/(p.name+'.json'),res)
    print(res,flush=True)
if __name__=='__main__':audit(SUB if sys.argv[1]=='sub' else CLEAN)
