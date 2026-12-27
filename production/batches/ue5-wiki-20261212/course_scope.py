"""Finite UE5 local course selection. Never publish or change scheduled work."""
import os, sys, msvcrt, contextlib, time, json, re, hashlib, ctypes, subprocess, shutil, datetime
from voice import HERE, ROOT, BASE, plan, new_voice, take_rate
from pathlib import Path

NEW=('6.2','6.3','6.4','7.1','7.2','7.3','7.4','5.4','2.3')
# Sections the first uploads covered, made again as one lesson each (REBUILD.md, early_pass.py).
EARLY=('1.1','1.2','2.1','2.2','3.1','3.2','3.3','3.4','4.1','4.2','4.3','5.1','5.2','5.3')
ALL=('6.1',)+NEW+EARLY
WORK=BASE/'work/course'
REVIEW=BASE/'review'
CLIPS=BASE/'work/ue-native-v1/clips'
TAKES={'6.2':['6.2-47'],'6.3':['6.3-21'],'6.4':['6.4-21'],'7.1':['7.1-07'],'7.2':['7.2-18'],'7.3':['7.3-17'],'7.4':['7.4-38','7.4-48']}
CREATE=subprocess.CREATE_NO_WINDOW
def rootcheck():
    assert Path(os.environ['TEMP']).resolve().is_relative_to(BASE.resolve()), 'Invoke-ProductionJob required'
    assert Path.cwd().resolve()==ROOT.resolve()
    WORK.mkdir(exist_ok=True,parents=True)
def dest(key):
    assert key in ALL
    return REVIEW/(key+'-assembly')
def read(f):return json.loads(f.read_text(encoding='utf-8-sig'))
def lesson(key):
    assert key in ALL
    obj=read(HERE/'episodes'/(key+'.json'))
    assert obj['key']==key and len(obj['scenes'])>10
    return obj
def sha(f):
    h=hashlib.sha256()
    with f.open('rb') as fd:
        for chunk in iter(lambda:fd.read(1048576),b''):h.update(chunk)
    return h.hexdigest()
def save(f,raw):
    f.parent.mkdir(exist_ok=True,parents=True)
    temp=f.with_name(f.name+'.'+str(os.getpid())+'.tmp')
    temp.write_text(raw if type(raw) is str else json.dumps(raw,ensure_ascii=False,indent=2),encoding='utf-8')
    for i in range(16):
        try:temp.replace(f);return
        except PermissionError:time.sleep(.3)
    temp.replace(f)
def now():return datetime.datetime.now().astimezone().isoformat(timespec='seconds')
def note(key,part,state,message,**kw):
    assert key in ALL or key=='batch'
    save(WORK/(key+'-'+part+'.json'),dict(key=key,part=part,updated=now(),state=state,message=message,**kw))
@contextlib.contextmanager
def hold(name):
    rootcheck()
    with (WORK/(name+'.lock')).open('a+b') as f:
        f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        try:yield
        finally:f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
def room():
    buf=(ctypes.c_size_t*18)()
    if not ctypes.windll.psapi.GetPerformanceInfo(ctypes.byref(buf),ctypes.sizeof(buf)):raise OSError('memory query')
    return (buf[2]-buf[1])*buf[10]/2**30
def storage():return shutil.disk_usage(BASE).free/2**30
def invoke(script,args,log,extra=None):
    exe=HERE/script
    assert exe.resolve().is_relative_to(HERE) and exe.suffix=='.py'
    with log.open('ab',buffering=0) as out:
        out.write(('\n'+now()+'  '+script+' '+' '.join(args)+'\n').encode())
        return subprocess.call([sys.executable,'-B','-u','-X','utf8',str(exe),*args],cwd=ROOT,stdout=out,stderr=subprocess.STDOUT,
           creationflags=CREATE|subprocess.BELOW_NORMAL_PRIORITY_CLASS,env={**os.environ,**(extra or {})})
def rendered(key):
    path=WORK/(key+'-voice.log')
    if not path.is_file():return set()
    return set(re.findall(r'^Rendered (\d+-[0-9a-f]{12}) ',path.read_text(encoding='utf8',errors='replace'),re.M))
def wav_ok(f):
    import wave
    try:
        with wave.open(str(f),'rb') as w:
            return w.getframerate()==(48000 if 'audio-voxcpm2' in f.parts else 24000) and w.getnchannels()==1 and w.getnframes()>20000 and f.stat().st_size>=w.getnframes()*w.getsampwidth()
    except Exception:return False
def done_takes(key):
    if key=='6.1':return 30
    known=rendered(key)
    return sum(f.stem in known and wav_ok(f) for _,f in plan(key))
def ready_audio(key):
    proof=WORK/(key+'-voice-ready.json')
    if not proof.is_file():return False
    info=read(proof)['wav']
    return len(info)==len(plan(key)) and all(f.name in info and f.is_file() and sha(f)==info[f.name] for _,f in plan(key))
