"""Finite resumable review render. No upload or human approval.
Uses original native Unity video, scene-specific editorial decisions and
the existing speech/caption/mix validators; all artifacts isolated on D:.
"""
from collection_sound import *
from concurrent.futures import ThreadPoolExecutor
import time, shutil
import render_episode, sequence
from sequence import verify_media,shared
CACHE={}
VENC=['-c:v','h264_nvenc','-preset','p4','-rc','vbr','-cq','17','-b:v','0','-bf','0','-g','120','-pix_fmt','yuv420p','-r','60','-video_track_timescale','60000','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709']
def ff(*args):
    p=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-y','-v','error','-xerror',*map(str,args)],capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW)
    if p.returncode:raise RuntimeError(p.returncode,p.stderr.decode('utf8','replace')[:750],str(args[-1]))
def marks(ep,rows,reg):
    if ep not in ('DS03','DS04','DS06'):return
    sys.path.insert(0,str(HERE/'DS03'))
    import reviewed_game_marks as gm
    for m in load(HERE/ep/'game-mark-review-20261211.json')['records']:
        key=m['source'];a,b=m['range']
        if not m['reviewPassed'] or m['sourceSha256']!=reg[key]['sha256']:continue
        for r in rows:
            if r['kind']!='game' or key!=r['source'] or r['scene'] not in gm.SCENES[ep].get(key,[]):continue
            if ep!='DS06' and r['rate']==1:continue
            if r['offset']<=a and b<=r['offset']+r['frames']*r['rate']/60+.00001 and (b-a)/r['rate']>=.5:
                r.setdefault('marks',[]).append([key,a,b,*m['box']])
def stamp(text):
    return shared.game_badge(text.replace("'","").replace(':',' · ').replace('%','퍼센트'))
def picture(row,reg,parts,ix):
    k=row['kind'];n=row['frames']
    if k=='game':
        path=Path(reg[row['source']]['file']);start=row['offset'];rate=row['rate']
        graph=f'setpts=(PTS-STARTPTS)/{rate},fps=60,scale=1920:880:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=1920:1080:(ow-iw)/2:12:color=0x0a110d'
        graph+=stamp(row['label']+('  ·  1.0×' if rate==1 else f'  ·  느린 관찰 {rate:g}×'))
        graph+=shared.gameplay_marks(row,[(key,start+(a-start)/rate,start+(b-start)/rate,x,y,w,h)for key,a,b,x,y,w,h in row.get('marks',[])])
        if rate<1:
            graph+=",drawbox=x=0:y=891:w=iw:h=5:color=0x28483e:t=fill,drawbox=x=0:y=891:w=iw:h=5:color=0x7dd5c1:t=fill:enable='lt(t,0.22)'"
    else:
        path=Path(row['asset']);start=row['startFrame']/60
        graph='setpts=PTS-STARTPTS,fps=60'
        if row.get('hold') or path.suffix=='.png':
            graph+=f',trim=end_frame=1,tpad=stop_mode=clone:stop={n}'
        if k in ('unity','plate','diagram'):
            graph+=',scale=1728:972:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=1920:1080:(ow-iw)/2:12:color=0x0a110d'
            if row.get('note'):
                graph+=",drawtext=fontfile='C\\:/Windows/Fonts/malgunbd.ttf':text='"+row['note']+"':fontsize=28:fontcolor=white:box=1:boxborderw=8:boxcolor=0x0a110d@0.94:x=w-tw-44:y=148"
        else:graph+=',scale=1920:1080'
    args=['-threads',2,'-filter_threads',2]
    if path.suffix=='.png':args+=['-framerate','60']
    elif start:args+=['-ss',f'{start:.8f}']
    graph+=',setsar=1'
    key=fingerprint([row,graph,VENC])[:16];target=parts/f'{ix:03}-{key}.mp4'
    if not target.exists():
        temp=target.with_suffix('.writing.mp4')
        ff(*args,'-i',path,'-an','-vf',graph,'-frames:v',n,*VENC,temp)
        shared.check_picture(temp,n);temp.replace(target)
    return target
def run_episode(ep):
    s,w,o=route(ep);o.mkdir(exist_ok=True,parents=True);parts=w/'parts';parts.mkdir(exist_ok=True)
    assert shutil.disk_usage(w).free>12*1024**3
    p=plan(ep);reg=load(s/'source-review.json');rows=p['segments']
    v,key=facts(ep,p,reg);marks(ep,rows,reg)
    brand=load(paths('DS01')[1]/'branding-inputs.json')
    digests={}
    for r in rows:
        asset=reg[r['source']]['file'] if r['kind']=='game' else r['asset']
        if asset not in digests:
            h=r.get('sourceSha256',brand['sha256'] if asset==brand['path'] else None) or sha(asset)
            verify_media(asset,h,CACHE);digests[asset]=h
        r['assetSha256']=digests[asset]
    p['mixKey']=key;p['voiceSha256']=sha(v);p['captionHash']=sha(w/'captions/captions.ko.ass')
    p['renderer']=sha(Path(__file__))
    save(w/'edit.json',p)
    if (o/'render.json').exists() and load(o/'render.json')['editHash']==sha(w/'edit.json') and (o/f'{ep}.captioned.mp4').exists():return
    print(ep,'start',len(rows),'shots',flush=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        pending=[pool.submit(picture,r,reg,parts,ix)for ix,r in enumerate(rows)]
        files=[]
        for i,f in enumerate(pending):
            files.append(f.result())
            save(w/'progress.json',dict(episode=ep,phase='shots',completed=i+1,total=len(rows)))
    mix=w/'audio/final.m4a'
    if not (mix.parent/'mix.json').exists() or load(mix.parent/'mix.json')['key']!=key:raise RuntimeError('Rebuild mix first')
    assert sha(mix)==load(mix.parent/'mix.json')['sha256']
    print(ep,'joining',flush=True)
    save(w/'progress.json',dict(episode=ep,phase='mux',completed=len(files),total=len(rows)))
    listing=parts/'picture.txt';listing.write_text(''.join(f"file '{f.as_posix()}'\n"for f in files),encoding='utf8')
    clean=o/f'{ep}.clean.mp4';sub=o/f'{ep}.captioned.mp4';total=p['bodyFrames']+720
    ff('-threads',2,'-f','concat','-safe',0,'-i',listing,'-i',mix,'-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',clean)
    shared.check_picture(clean,total)
    ass=(w/'captions/captions.ko.ass').as_posix().replace(':','\\:')
    ff('-threads',4,'-filter_threads',3,'-i',clean,'-vf',f"ass='{ass}'",*VENC,'-c:a','copy','-movflags','+faststart',sub)
    shared.check_picture(sub,total)
    for lang in ('ko','en'):shutil.copyfile(w/f'captions/captions.{lang}.srt',o/f'{ep}.{lang}.srt')
    save(o/'render.json',dict(episode=ep,bodyFrames=p['bodyFrames'],gameFrames=p['gameFrames'],editHash=sha(w/'edit.json'),hashes={x.name:sha(x)for x in o.glob(ep+'.*')},humanReviewed=False,qaPending=True))
    print(ep,'rendered',flush=True)
if __name__=='__main__':
    todo=sys.argv[1:] or ['DS07','DS09','DS10','DS11','DS12','DS13','DS14','DS15','DS16','DS17','DS18','DS08','DS06','DS04','DS03']
    for ep in todo:
        try:run_episode(ep)
        except Exception:
            save(route(ep)[1]/'progress.json',dict(episode=ep,phase='error',detail=traceback.format_exc()))
            print(ep,traceback.format_exc()[-530:],flush=True)
