"""Use the existing v2 takes in sequence and render only the new Korean lines."""
import hashlib,os,time,sys
from pathlib import Path
import lesson_voice as prev
P=Path(__file__).resolve().parent
R=P.parents[2]
W=P/'local/model-v3'
old=prev.work
def inserts():
    for line in (P/'modeling.txt').read_text(encoding='utf8').splitlines():
        if line.strip():
            after,key,ko,en=line.split('|')
            yield after,key,ko,en
def spoken(s):
    return prev.spoken(s)
def takefile(k,t):
    return W/'voice'/f'{k}-{hashlib.sha256(spoken(t).encode()).hexdigest()[:10]}.wav'
def all_lines():
    keys=set()
    entries=list(inserts())
    parents=list(prev.script())
    assert set(t[0] for t in entries)<=set(r[0] for r in parents)
    for k,s,t in parents:
        assert k not in keys
        keys.add(k)
        yield k,s,t,prev.voicefile(k)
        for target,name,ko,en in entries:
            if target!=k:continue
            assert name not in keys
            keys.add(name)
            yield name,ko,en,takefile(name,ko)
def record():
    (W/'voice').mkdir(parents=True,exist_ok=True)
    os.chdir(R)
    sys.path.insert(0,str(R/'voxcpm-tts'))
    os.environ.update(CUDA_VISIBLE_DEVICES='-1',OMP_NUM_THREADS='4',MKL_NUM_THREADS='4',OMP_WAIT_POLICY='PASSIVE',KMP_BLOCKTIME='0')
    import channel_voice as ch,soundfile as sf,torch
    torch.set_num_threads(4)
    assert not torch.cuda.is_available()
    from voxcpm import VoxCPM
    load_model=VoxCPM.from_pretrained
    VoxCPM.from_pretrained=staticmethod(lambda *a,**kw:load_model(*a,device='cpu',**kw))
    actor=ch.Voice()
    while True:
        jobs=[(k,s)for _,k,s,_ in inserts() if not takefile(k,s).exists()]
        if not jobs:
            if 'wait' in sys.argv and not (W/'record.ready').exists():time.sleep(3);continue
            break
        k,s=jobs[0]
        f=takefile(k,s)
        start=time.monotonic()
        sound=actor.say(spoken(s),seed=int(os.environ.get('LESSON_SEED',1)))
        part=f.with_suffix('.partial.wav')
        sf.write(part,sound,actor.sr)
        if not f.exists():part.replace(f)
        print(k,len(sound)/actor.sr,round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':record()
