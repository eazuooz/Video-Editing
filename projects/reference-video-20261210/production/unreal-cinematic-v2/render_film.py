"""Serialize owned offscreen MRQ captures and retain exact frame receipts."""
from pathlib import Path
import argparse, atexit, hashlib, json, os, subprocess, time, uuid
import psutil
from prepare import ROOT, WORK, UE, PROJECT, save

def lease():
    path=ROOT/'shared/output/GPU_HANDOFF.json'
    if path.exists():
        state=json.loads(path.read_text('utf-8-sig'));owner=state.get('coordinator',{})
        try:alive=abs(psutil.Process(owner['pid']).create_time()-owner['createTime'])<.01
        except (psutil.NoSuchProcess,KeyError):alive=False
        if alive:raise RuntimeError('Another production owns GPU; preserve active work.')
        # This exact exited DS08 lease had no suspended research queue. Archive
        # the evidence instead of silently removing an unknown reservation.
        assert state.get('project')=='design-specifics-08-teaching-v2' and state.get('queueDir') is None,state
        assert not any('design-specifics-08' in ' '.join(p.info.get('cmdline') or []) for p in psutil.process_iter(['cmdline']))
        dest=WORK/'logs'/('recovered-exited-ds08-lease-'+state['token']+'.json')
        assert path.resolve().is_relative_to(ROOT.resolve()) and dest.resolve().is_relative_to(WORK.resolve())
        path.replace(dest)
    free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).strip())
    assert free>6500,free
    token=uuid.uuid4().hex;me=psutil.Process()
    with path.open('x',encoding='utf8')as f:json.dump({'project':'reference-video-20261210-unreal-cinematic-v2','state':'native-unreal-capture','token':token,'coordinator':{'pid':me.pid,'createTime':me.create_time()},'queueDir':None,'minimumFreeMiB':6500},f)
    def release():
        if path.exists() and json.loads(path.read_text('utf8')).get('token')==token:path.unlink()
    atexit.register(release)
    return release

def main(mode):
    row=json.loads((WORK/(mode+'-build.json')).read_text('utf8'));release=lease()
    args=[str(UE),str(PROJECT),row['level'],'-game','-LevelSequence='+row['sequence'],'-MoviePipelineConfig='+row['config'],'-RenderOffscreen','-unattended','-nosound','-nosplash','-NoLiveCoding','-NoScreenMessages','-NoLoadingScreen','-notexturestreaming','-resx=1920','-resy=1080','-abslog='+str(WORK/'logs'/(mode+'-render-engine.log'))]
    env=os.environ.copy();env.update(TEMP=str(WORK/'temp'),TMP=str(WORK/'temp'))
    try:
        with (WORK/'logs'/(mode+'-render.log')).open('wb')as log:
            process=subprocess.Popen(args,stdout=log,stderr=log,env=env,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
            save(WORK/(mode+'-render-job.json'),{'pid':process.pid,'args':args,'createdAt':time.time()})
            deadline=time.monotonic()+600
            engine_log=WORK/'logs'/(mode+'-render-engine.log')
            while process.poll() is None:
                time.sleep(2)
                tail=engine_log.read_text('utf8',errors='ignore')[-50000:] if engine_log.exists() else ''
                if ('error X3000' in tail or 'Fatal error:' in tail or time.monotonic()>deadline):
                    process.terminate();process.wait(timeout=30)
                    raise RuntimeError('Owned capture failed shader compilation or exceeded ten minutes: '+mode)
            code=process.returncode
        frames=sorted((WORK/'captures'/mode).glob('*.png'))
        assert code==0 and len(frames)==row['frames'],(code,len(frames),row['frames'])
        dest=WORK/'captures'/(mode+'.mp4')
        subprocess.run(['ffmpeg','-v','error','-y','-framerate','60','-start_number',str(int(frames[0].stem)),'-i',str(WORK/'captures'/mode/'%06d.png'),'-c:v','libx264','-threads','3','-preset','fast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(dest)],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
        save(WORK/(mode+'-capture.json'),{**row,'stage':'rendered-visual-review-pending','movie':str(dest),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'actualFrames':len(frames)})
        print('CAPTURE_READY',mode,len(frames),flush=True)
    finally:release()

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('mode');main(ap.parse_args().mode)
