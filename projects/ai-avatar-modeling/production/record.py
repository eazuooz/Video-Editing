"""Channel voice, CPU only. Reuse the channel ident without re-recording it."""
from pathlib import Path
import os, sys, hashlib, time
src=Path(__file__).resolve().parent
root=src.parents[2]
work=src/'local/studio'
hh=src.parents[1]/'honey-greenhouse/production'
def script():
    for line in (src/'lesson.txt').read_text(encoding='utf8').splitlines():
        if line.strip(): yield line.split('|')
def spoken(ko):
    return ko.replace('AI','에이아이').replace('3D','쓰리디').replace('8픽셀','팔 픽셀').replace('4픽셀','사 픽셀').replace('2픽셀','이 픽셀').replace('35도','삼십오 도')
def voicefile(key):
    if key.isdigit(): return hh/'local/tutorial/voice'/f'{key}.wav'
    ko=next(k for i,k,_ in script() if i==key)
    return work/'voice'/f'{key}-{hashlib.sha256(spoken(ko).encode()).hexdigest()[:8]}.wav'
if __name__=='__main__':
    (work/'voice').mkdir(exist_ok=True,parents=True)
    os.chdir(root)
    sys.path.insert(0,str(root/'voxcpm-tts'))
    os.environ.update(CUDA_VISIBLE_DEVICES='-1',OMP_NUM_THREADS='4',MKL_NUM_THREADS='4',OMP_WAIT_POLICY='PASSIVE',KMP_BLOCKTIME='0')
    import channel_voice as ch
    import soundfile as sf
    import torch
    torch.set_num_threads(4)
    assert not torch.cuda.is_available()
    from voxcpm import VoxCPM
    load_model=VoxCPM.from_pretrained
    VoxCPM.from_pretrained=staticmethod(lambda *a,**kw:load_model(*a,device='cpu',**kw))
    voice=ch.Voice()
    seed=int(os.environ.get('LESSON_SEED',1))
    while not (work/'cpu.stop').exists():
        jobs=[(k,spoken(ko)) for k,ko,_ in script() if not voicefile(k).exists() and (len(sys.argv)==1 or k in sys.argv[1:])]
        if not jobs:break
        key,text=jobs[0]
        f=voicefile(key)
        start=time.monotonic()
        snd=voice.say(text,seed=seed)
        temp=f.with_suffix('.partial.wav')
        sf.write(temp,snd,voice.sr)
        if not f.exists(): temp.replace(f)
        print(key,len(snd)/voice.sr,round(time.monotonic()-start,2),flush=True)
