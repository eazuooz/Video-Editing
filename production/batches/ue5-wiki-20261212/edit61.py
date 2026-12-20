"""Create local review media for one lesson. Native UE 60 Hz receipt required for video.
For paper tests only, --layouts uses stills from the wiki and never exports a lecture.
"""
from pathlib import Path
from contextlib import contextmanager
from functools import lru_cache
import json, sys, os, subprocess as sp, argparse, re, hashlib, shutil, time
import numpy as np
from PIL import Image
from visual61 import SCENES, CUES, BASE, HERE, screen, subtitle, snap, card, mint, ivory, muted, yellow, tx, ln, box, circle, font
from opening import cuts,header
from voice import plan
from timeline61 import build, DEST

REVIEW=BASE/'review'
NATIVE=BASE/'work/ue-native-v1/clips/6.1-24.mp4'
WORK=DEST/'edit'
CREATE=sp.CREATE_NO_WINDOW
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*512), b''):h.update(b)
    return h.hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf8'))
def run(args):
    return sp.check_output(args,creationflags=CREATE)
def layouts():
    dest=REVIEW/'6.1-frames'
    dest.mkdir(exist_ok=True)
    for n in range(2,31):
        if n==24:continue
        cues=[[i*120,k,e] for i,(k,e) in enumerate(CUES[str(n)])]
        if n<=4:cues=[[round(t*60),ko,''] for t,ko,_ in cuts[n-1]]
        k={2:2,3:3,4:4,11:3,13:1,17:3,19:2,21:3,22:2,23:2,25:3,26:2,27:3,28:3,30:3}.get(n,len(cues)-1)
        t=cues[k][0]/60+1.16
        im=subtitle(screen(n,k,t,cues),cues[k][1])
        f=dest/(str(n)+'.jpg')
        im.save(f,quality=94,subsampling=0)
        with Image.open(f) as check:
            assert check.size==(1920,1080)
            check.verify()
    print('28 chapter composition previews checked, 2 moving clips retained')
def check_clip():
    proof=read(NATIVE.with_suffix('.json'))
    assert proof['sourceFrames']==360 and proof['encoded']['fullPtsVerified']
    assert proof['sha256']==digest(NATIVE) and proof['nativeSize']==[1920,1080]
    assert proof['requestedFPS']==60 and proof['clip']=='c61'
    return proof
def frames(path):
    process=sp.Popen(['ffmpeg','-v','error','-nostdin','-threads','2','-i',path,'-vf',
          'scale=1280:720:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE,creationflags=CREATE)
    try:
        while True:
            buf=process.stdout.read(1280*720*3)
            if not buf:break
            yield Image.frombytes('RGB',(1280,720),buf)
    finally:
        process.communicate()
        if process.returncode:raise RuntimeError('Cannot decode UE footage')
def locate():
    # Find the debug text by its colour and duration, never assume the position
    # of a 720p watermark carries over to a 1080p UE viewport.
    samples=[]
    for im in frames(NATIVE):
        a=np.asarray(im)[:230,:486].astype(np.int16)
        r,g,b=a.transpose(2,0,1)
        samples.append((g-r>42)&(b-r>72)&(b>112))
    masks=np.stack(samples)
    ref=(np.mean(masks[8:92],axis=0)>.78)&(np.mean(masks[155:],axis=0)<.05)
    y,x=np.where(ref)
    if len(x)<14:raise ValueError('Check native message colour and position')
    hits=(masks[:,ref].mean(axis=1)>.5)
    show=np.where(hits)[0]
    if not 108<=len(show)<=133 or show[0]>4 or show[-1]>136:
        raise ValueError('Unexpected message timing '+str([len(show),show[:3],show[-3:]]))
    bounds=[max(0,int(x.min())-9),max(0,int(y.min())-9),int(x.max())+10,int(y.max())+10]
    assert bounds[2]-bounds[0]<400 and bounds[3]-bounds[1]<56,bounds
    return dict(rect=bounds,until=int(show[-1])+1,starts=int(show[0]))
def live(n,src,idx,params):
    # The crop is an enlarged region of the *same* frame.
    im=header(n,'문구가 사라지면 게임도 멈출까?' if n==1 else '표시는 끝났지만 구는 계속 움직입니다','실습 비교   /   UE 5.8  ·  C++ 재현')
    im.paste(src,(64,182))
    box(im,(1378,182,1856,902),card,15)
    tx(im,(1410,240),'왼쪽 위 확대',31,yellow)
    x,y,r,b=params['rect']
    crop=src.crop((x,y,r,b));h=round(430*crop.height/crop.width)
    im.paste(crop.resize((430,h),Image.Resampling.LANCZOS),(1402,344-h//2))
    box(im,(64+x,182+y,64+r,182+b),None,4,yellow,3)
    tx(im,(1410,464),'문구 표시 시간',26,muted)
    ln(im,[(1410,534),(1820,534)],'#364654',9)
    xx=1412+round(405*min(1,idx/params['until']))
    ln(im,[(1410,534),(xx,534)],yellow,9);circle(im,xx,534,11,yellow)
    tx(im,(1410,579),'0초',25,muted);tx(im,(1820,579),'2초',25,yellow,'rm')
    tx(im,(1410,684),'표시 중' if idx<params['until'] else '표시 종료',43,yellow)
    tx(im,(1410,753),'구는 계속 이동' if idx>=params['until'] else '구의 움직임도 보세요',32,mint)
    tx(im,(1410,850),'6.2 이동 실습과 비교',24,muted)
    return im

def encoder(output,audio,offset):
    return sp.Popen(['ffmpeg','-v','error','-nostdin','-n','-f','rawvideo','-pix_fmt','rgb24',
        '-video_size','1920x1080','-framerate','60','-i','-','-ss',str(offset/60),'-i',audio,
        '-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_trc','bt709',
        '-color_primaries','bt709','-threads','3','-c:v','libx264','-preset','veryfast','-crf','16',
        '-g','120','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',output],stdin=sp.PIPE,creationflags=CREATE)
def inspect(path,count):
    data=json.loads(run(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,width,height,avg_frame_rate,nb_frames,duration,sample_rate','-of','json',path]))
    v,a=data['streams']
    assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1920,1080,'60/1',count)
    assert a['codec_name']=='aac' and a['sample_rate']=='48000' and abs(float(a['duration'])-count/60)<.05
    run(['ffmpeg','-v','error','-xerror','-threads','3','-i',path,'-f','null','-'])
    return dict(streams=data['streams'],sha256=digest(path),fullDecode=True)
def render(rows,work,dest,params,clean=True,piece=False,reference=False):
    assert not dest.exists()
    where=work/('export-'+str(time.time_ns()))
    where.mkdir(parents=True)
    total=sum(r['frames'] for r in rows)
    videos=['captioned','clean'] if clean else ['captioned']
    files=[where/('6.1.'+name+'.mp4') for name in videos]
    writers=[encoder(path,work/'mix.wav',rows[0]['start']) for path in files]
    sheet=Image.new('RGB',(4*480,((len(rows)+3)//4)*270))
    try:
        for idx,row in enumerate(rows):
            n=row['scene']; cues=row['cues']
            print('Scene',n,'frames',row['frames'],flush=True)
            def reference_frames():
                for frame in frames(BASE/'captures/6.1-24.mp4'):
                    yield frame
                    yield frame
            video=(reference_frames() if reference else frames(NATIVE)) if n in (1,24) else None
            if video:
                assert row['frames']<=360, 'New shot required instead of repeating the last frame'
                offset=0 if n==1 else min(360-row['frames'],max(0,params['until']-26))
                for _ in range(offset):next(video)
                # The cold-start UE capture has one pre-shader frame. Repeat
                # the first valid sample under the lead-in, before any motion.
                first_good=None
                if n==1 and not reference and params.get('starts')==1:
                    next(video)
                    first_good=next(video)
            previous=None
            for j in range(row['frames']):
                k=max(i for i,c in enumerate(cues) if c[0]<=j)
                t=max(0.,j/60-(.1 if n==1 else 0))
                # Pause only the static diagram once the indicated animation has
                # reached its endpoint. Moving footage is always decoded 1:1.
                tick=(k,j if n<=4 or video else min(j-cues[k][0],195))
                if previous!=tick:
                    if video:
                        src=first_good if first_good is not None and j<2 else next(video)
                        im=live(n,src,offset+j,params)
                    else:im=screen(n,k,t,cues)
                    if reference and video:
                        box(im,(1020,19,1920,91),'#0D1318',0)
                        tx(im,(1856,56),'검수용   /   위키 원본 720p  ·  UE 5.8 C++ 재현',26,yellow,'rm')
                    if clean:plain=im.tobytes()
                    stamped=subtitle(im,cues[k][1])
                    baked=stamped.tobytes()
                    previous=tick
                if j==int(row['frames']*.67):
                    sheet.paste(stamped.resize((480,270)),(idx%4*480,idx//4*270))
                writers[0].stdin.write(baked)
                if clean:writers[1].stdin.write(plain)
            if video:video.close()
    finally:
        for proc in writers:
            if proc.stdin and not proc.stdin.closed:proc.stdin.close()
        for proc in writers:proc.wait()
    assert all(p.returncode==0 for p in writers)
    result={path.name:inspect(path,total) for path in files}
    sheet.save(where/'sample.jpg',quality=94)
    if clean and not piece:
        for lang in ('ko','en'):
            path=where/('6.1.'+lang+'.srt')
            shutil.copyfile(work/(lang+'.srt'),path)
            assert path.read_text(encoding='utf8').count('-->')==150
            result[path.name]=dict(sha256=digest(path))
        for name in ('timeline.json','audio-qa.json'):shutil.copyfile(work/name,where/name)
    report=dict(frames=total,shots=len(rows),files=result,nativeRegion=params,
                status='technical preview pending human eye and ear checks',published=False)
    (where/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    where.rename(dest)
    print('Local preview',dest,flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['layouts','excerpt','render','native-test'])
    args=parser.parse_args()
    if args.action=='layouts':
        layouts()
    elif args.action=='excerpt':
        rows=build(14)
        render(rows[6:10],DEST/'test',REVIEW/'6.1-placement',None,False)
    else:
        clip=check_clip()
        region=locate()
        print(region)
        if args.action=='render':
            assert shutil.disk_usage(BASE).free>8*2**30
            log=(BASE/'work/qwen6.1.log').read_text(encoding='utf-8')
            assert all('Rendered '+f.stem+' ' in log for _,f in plan('6.1'))
            rows=build()
            render(rows,DEST,REVIEW/'6.1-assembly',region)
