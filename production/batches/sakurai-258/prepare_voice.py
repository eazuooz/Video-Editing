"""Validate one selected scene script, then use the channel's VoxCPM2 and ASR tools."""
from pathlib import Path
import hashlib,json,sys,os,subprocess,shutil,time,msvcrt
from inventory import HERE,load,save
from check_scenes import check, pending_retakes
from datetime import datetime
ROOT=HERE.parents[2]
DIR=Path('D:/YamyamProduction/sakurai-258/quality-20261220')
# The renderer and the read-back tool refuse paths that resolve outside the repository. Since the
# 2026-12-21 move the take folders are on E, so voice is made here and mirrored into the take.
BENCH=ROOT/'shared/output/narration'
def digest(file):
    with file.open('rb') as handle:return hashlib.file_digest(handle,'sha256').hexdigest()
def setup(ahead=None):
    state=load(HERE/'state.json')
    code=state['next']
    if ahead and ahead!=code:
        # The voice of the following episode may be recorded while the current one is assembled and reviewed.
        order=[row['id'] for row in load(HERE/'queue.json')]
        if order.index(ahead)!=order.index(code)+1:raise ValueError('Only the episode right after the current one can be recorded ahead')
        code=ahead
    path,script=check(code)
    profile=ROOT/'voxcpm-tts/voice.json'
    channel=load(profile)
    for k in ['reference','referenceText','model','python']:
        if not (ROOT/channel[k]).exists():raise FileNotFoundError(channel[k])
    # The shared manifest reader takes a repo-relative model descriptor. The
    # renderer resolves the external weights and interpreter from that profile.
    settings=dict(engine='voxcpm2',model=profile.parent.relative_to(ROOT).as_posix(),
                  voiceProfile=profile.relative_to(ROOT).as_posix(),channelId=channel['id'],
                  language='Korean',reference=channel['reference'],referenceText=channel['referenceText'],
                  renderMode='scene',gpuProfileReason='Approved VoxCPM2 profile, one scene at a time under the shared GPU handoff guard.',
                  tailRatioThreshold=.07,tailDecayMsThreshold=70,
                  gpuMinimumFreeMiB=channel['gpuMinimumFreeMiB'],edgeFadeSeconds=.006)
    name='sakurai-'+script['episode'].lower()
    settings['sceneGapSeconds']=.72
    identity=hashlib.sha256(json.dumps([script['scenes'],digest(profile),digest(profile.with_name('say_as.json')),digest(ROOT/settings['reference']),
                                          digest(ROOT/settings['referenceText']),settings['sceneGapSeconds']],ensure_ascii=False).encode()).hexdigest()
    work=HERE/'local'/name/identity[:16]
    work.mkdir(exist_ok=True,parents=True)
    bench=BENCH/name/identity[:16]
    bench.mkdir(exist_ok=True,parents=True)
    assert bench.resolve().is_relative_to(ROOT.resolve())
    settings.update(outputDir=(bench/'voice').relative_to(ROOT).as_posix(),filenameStem=name)
    manifest=bench/'tts-manifest.json'
    for target in (manifest,work/'tts-manifest.json'):
        save(target,dict(slug=name,paths={'script':path.relative_to(ROOT).as_posix()},editing={'narrationPlacement':'continuous-across-example-and-explanation'},tts=settings))
    if (work/'voice').is_dir() and not (bench/'voice').exists():
        shutil.copytree(work/'voice',bench/'voice')
    return code,manifest,identity,work
def mirror(manifest,home):
    """Copy the finished voice files from the bench on D into the take."""
    shutil.copytree(manifest.parent/'voice',home/'voice',dirs_exist_ok=True)
def voice(code,manifest,identity,live,home,retake=False):
    data=load(manifest)
    params=['--project',data['slug'],'--manifest',manifest.relative_to(ROOT).as_posix()]
    cmd=[sys.executable,'-B','-u','-X','utf8']
    channel=load(ROOT/data['tts']['voiceProfile'])
    tts=[channel['python'],*cmd[1:],'voxcpm-tts/render_project.py',*params,'--batch-size','1']
    if retake:
        stage=load(home/'stage.json')
        if stage['identity']!=identity or stage['stage']!='review-asr-differences-and-listen':
            raise RuntimeError('Finish the first recording and read-back before retakes')
        selected=pending_retakes(home,load(ROOT/data['paths']['script']))
        if not selected:
            raise ValueError('No current recording was rejected by ear')
        def fingerprints():
            return {p.name:digest(p) for p in (manifest.parent/'voice/chunks').glob('*-scene.wav')}
        before=fingerprints()
        tts+=['--force-scenes',','.join(selected),'--keep-other-scenes']
        print('Retaking only',selected,flush=True)
    subprocess.run(tts+['--dry-run','--device','cuda:0'],check=True,cwd=ROOT)
    if not live:return
    if live!=identity:raise ValueError('Recheck changed script before continuing')
    if shutil.disk_usage(home).free<8*1024**3:raise OSError('Check free space on D before voice work.')
    if len(list((DIR/'output').glob('DS*/checks.json')))!=16:raise RuntimeError('D repairs still pending')
    def record(stage,device=None):
        save(home/'stage.json',dict(code=code,stage=stage,device=device,identity=identity,time=datetime.now().isoformat(timespec='seconds')))
    def gpu():
        try:
            raw=subprocess.check_output(['nvidia-smi','--query-gpu=memory.free,utilization.gpu','--format=csv,noheader,nounits'],
                                        text=True,timeout=10)
            return tuple(map(int,raw.strip().split(',')))
        except (ValueError,OSError,subprocess.SubprocessError):return 0,100
    # The approved channel renderer waits for a safe GPU lease. Never fall
    # back to a different voice when the card is busy.
    record('synthesis','cuda:0')
    env = os.environ.copy()
    env.setdefault('YAM_VOX_REPLAY', '1')
    receipt = Path('D:/YamyamProduction/sakurai-voice-cache/quality-20261220/cache/verified.json')
    if receipt.is_file():
        env['YAM_VOICE_CACHE_RECEIPT'] = str(receipt)
    subprocess.run(tts+['--device','cuda:0'],check=True,cwd=ROOT,env=env,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    mirror(manifest,home)
    if retake:
        after=fingerprints()
        changed={k for k in before if before[k]!=after.get(k)}
        if before.keys()!=after.keys() or changed!={sid+'-scene.wav' for sid in selected}:
            raise RuntimeError('Inspect the changed takes before proceeding')
        save(home/'retake-audit.json',dict(scenes=selected,before=before,after=after))
    ear='cuda' if gpu()[0]>=6000 else 'cpu'
    record('transcribing',ear)
    subprocess.run(cmd+['qwen3-tts/review_project_narration.py',*params,'--device',ear],check=True,cwd=ROOT,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    mirror(manifest,home)
    record('review-asr-differences-and-listen')
if __name__=='__main__':
    argv=sys.argv[1:]
    ahead=None
    if argv[:1]==['--ahead']:ahead,argv=argv[1],argv[2:]
    code,manifest,identifier,home=setup(ahead)
    print(code,identifier,manifest,flush=True)
    if not argv:voice(code,manifest,identifier,None,home)
    else:
        assert argv[0]=='--after-design' and argv[1]==identifier and argv[2:] in ([],['--retake'])
        with (home/'voice.lock').open('a+b') as lock:
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
            while True:
                job=load(DIR/'job.json')
                if job['status']!='rendering':break
                if not __import__('psutil').pid_exists(job['pid']):raise RuntimeError('Check stopped D job')
                time.sleep(30)
            if job['status']!='rendered':raise RuntimeError(job)
            if setup(ahead)[0]!=code or setup(ahead)[2]!=identifier:raise RuntimeError('Recheck changed inputs')
            # Confirm the selected demonstration can be assembled before the long voice pass.
            subprocess.run([sys.executable, '-B', '-X', 'utf8', str(HERE/'probe_scenes.py'), code],
                           check=True, cwd=ROOT, creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
            voice(code,manifest,identifier,argv[1],home,retake='--retake' in argv)
