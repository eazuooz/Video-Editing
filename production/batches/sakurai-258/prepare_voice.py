"""Validate one selected scene script, then use the channel's existing Qwen and ASR tools."""
from pathlib import Path
import hashlib,json,sys,os,subprocess,shutil,time,msvcrt
from inventory import HERE,load,save
from check_scenes import check, pending_retakes
from datetime import datetime
ROOT=HERE.parents[2]
DIR=Path('D:/YamyamProduction/sakurai-258/quality-20261220')
def digest(file):
    with file.open('rb') as handle:return hashlib.file_digest(handle,'sha256').hexdigest()
def setup():
    state=load(HERE/'state.json')
    code=state['next']
    path,script=check(code)
    base=load(HERE.parent/'design-specifics-18-20261111/teaching-v2/local/DS07/tts-manifest.json')
    settings=base['tts']
    for k in ['reference','referenceText','model']:assert (ROOT/settings[k]).exists()
    name='sakurai-'+script['episode'].lower()
    settings['sceneGapSeconds']=.72
    identity=hashlib.sha256(json.dumps([script['scenes'],settings['model'],digest(ROOT/settings['reference']),
                                          digest(ROOT/settings['referenceText']),settings['sceneGapSeconds']],ensure_ascii=False).encode()).hexdigest()
    work=HERE/'local'/name/identity[:16]
    work.mkdir(exist_ok=True,parents=True)
    settings.update(outputDir=(work/'voice').relative_to(ROOT).as_posix(),filenameStem=name)
    manifest=work/'tts-manifest.json'
    save(manifest,dict(slug=name,paths={'script':path.relative_to(ROOT).as_posix()},editing=base['editing'],tts=settings))
    return code,manifest,identity
def voice(code,manifest,identity,live,retake=False):
    data=load(manifest)
    params=['--project',data['slug'],'--manifest',manifest.relative_to(ROOT).as_posix()]
    home=manifest.parent
    cmd=[sys.executable,'-B','-u','-X','utf8']
    tts=cmd+['qwen3-tts/render_narration.py',*params,'--batch-size','1']
    if retake:
        stage=load(home/'stage.json')
        if stage['identity']!=identity or stage['stage']!='review-asr-differences-and-listen':
            raise RuntimeError('Finish the first recording and read-back before retakes')
        selected=pending_retakes(home,load(ROOT/data['paths']['script']))
        if not selected:
            raise ValueError('No current recording was rejected by ear')
        def fingerprints():
            return {p.name:digest(p) for p in (home/'voice/chunks').glob('*-scene.wav')}
        before=fingerprints()
        tts+=['--force-scenes',','.join(selected),'--keep-other-scenes']
        print('Retaking only',selected,flush=True)
    subprocess.run(tts+['--dry-run','--device','cpu'],check=True,cwd=ROOT)
    if not live:return
    if live!=identity:raise ValueError('Recheck changed script before continuing')
    if shutil.disk_usage(home).free<8*1024**3:raise OSError('Check free space on D before voice work.')
    if len(list((DIR/'output').glob('DS*/checks.json')))!=16:raise RuntimeError('D repairs still pending')
    def record(stage,device=None):
        save(home/'stage.json',dict(code=code,stage=stage,device=device,identity=identity,time=datetime.now().isoformat(timespec='seconds')))
    def device():
        # The least disruptive path during any encoder session is local CPU.
        try:
            response=subprocess.check_output(['nvidia-smi','--query-gpu=encoder.stats.sessionCount,memory.free,utilization.gpu',
                                              '--format=csv,noheader,nounits'],text=True,timeout=10)
            enc,free,busy=map(int,response.strip().split(','))
            if not enc and free>=data['tts']['gpuMinimumFreeMiB'] and busy<25:return 'cuda:0'
        except (ValueError,OSError,subprocess.SubprocessError):pass
        return 'cpu'
    dev=device()
    if dev=='cpu':
        os.environ.update(CUDA_VISIBLE_DEVICES='-1',OMP_NUM_THREADS='4',MKL_NUM_THREADS='4')
    record('synthesis',dev)
    subprocess.run(tts+['--device',dev],check=True,cwd=ROOT,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    if retake:
        after=fingerprints()
        changed={k for k in before if before[k]!=after.get(k)}
        if before.keys()!=after.keys() or changed!={sid+'-scene.wav' for sid in selected}:
            raise RuntimeError('Inspect the changed takes before proceeding')
        save(home/'retake-audit.json',dict(scenes=selected,before=before,after=after))
    record('transcribing','cpu')
    subprocess.run(cmd+['qwen3-tts/review_project_narration.py',*params,'--device','cpu'],check=True,cwd=ROOT,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    record('review-asr-differences-and-listen')
if __name__=='__main__':
    code,manifest,identifier=setup()
    print(code,identifier,manifest,flush=True)
    if len(sys.argv)==1:voice(code,manifest,identifier,None)
    else:
        assert sys.argv[1]=='--after-design' and sys.argv[2]==identifier and sys.argv[3:] in ([],['--retake'])
        with (manifest.parent/'voice.lock').open('a+b') as lock:
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
            while True:
                job=load(DIR/'job.json')
                if job['status']!='rendering':break
                if not __import__('psutil').pid_exists(job['pid']):raise RuntimeError('Check stopped D job')
                time.sleep(30)
            if job['status']!='rendered':raise RuntimeError(job)
            if load(HERE/'state.json')['next']!=code or setup()[2]!=identifier:raise RuntimeError('Recheck changed inputs')
            # Confirm the selected demonstration can be assembled before the long voice pass.
            subprocess.run([sys.executable, '-B', '-X', 'utf8', str(HERE/'probe_scenes.py'), code],
                           check=True, cwd=ROOT, creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
            voice(code,manifest,identifier,sys.argv[2],retake='--retake' in sys.argv)
