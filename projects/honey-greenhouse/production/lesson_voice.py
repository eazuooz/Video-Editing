"""Insert new lesson lines between the selected takes of the previous edition."""
from pathlib import Path
import os, sys, json, time, hashlib
src = Path(__file__).resolve().parent
root = src.parents[2]
work = src / 'local/lesson-v2'
original = src / 'local/tutorial'
parts = (src/'story.txt').read_text(encoding='utf8').splitlines()
def script():
    for key in (src/'lesson.txt').read_text(encoding='utf8').splitlines():
        if key.isdigit():
            scene,ko,en = parts[int(key)-1].split('|')
            yield key,ko,en
        else:
            yield key.split('|')
def spoken(ko):
    return ko.replace('AI','에이아이').replace('HTML','에이치 티 엠 엘').replace('영 점 삼이 초','영점 삼이 초')
def voicefile(key,text=None):
    if key.isdigit(): return original/'voice'/f'{key}.wav'
    if text is None: text = spoken(dict((k,v) for k,v,_ in script())[key])
    return work/'voice'/f'{key}-{hashlib.sha256(text.encode()).hexdigest()[:8]}.wav'
if __name__=='__main__':
    (work/'voice').mkdir(parents=True,exist_ok=True)
    os.chdir(root)
    sys.path.insert(0,str(root/'voxcpm-tts'))
    import channel_voice as ch
    import soundfile as sf
    cpu='gpu' not in sys.argv
    if cpu:
        os.environ.update(CUDA_VISIBLE_DEVICES='-1',OMP_NUM_THREADS='3',MKL_NUM_THREADS='3',OMP_WAIT_POLICY='PASSIVE',KMP_BLOCKTIME='0')
        import torch
        torch.set_num_threads(3)
        assert not torch.cuda.is_available()
        from voxcpm import VoxCPM
        load_model=VoxCPM.from_pretrained
        VoxCPM.from_pretrained=staticmethod(lambda *a,**kw:load_model(*a,device='cpu',**kw))
    jobs = [(k,spoken(ko)) for k,ko,en in script() if not k.isdigit() and not voicefile(k).exists()]
    if 'reverse' in sys.argv: jobs.reverse()
    if not jobs: sys.exit(0)
    if not cpu:
        import subprocess
        queue = work/'gpu.json'
        queue.write_text(json.dumps([dict(id=voicefile(k).stem,text=t) for k,t in jobs],ensure_ascii=False),encoding='utf8')
        subprocess.run([sys.executable,'voxcpm-tts/channel_voice.py',str(queue),str(work/'voice'),'--project','honey-greenhouse'],check=True)
        sys.exit(0)
    voice=ch.Voice()
    seed=int(os.environ.get('LESSON_SEED',1))
    for key,text in jobs:
        if (work/'cpu.stop').exists(): break
        f=voicefile(key,text)
        if f.exists(): continue
        start=time.monotonic()
        snd=voice.say(text,seed=seed)
        temp=f.with_suffix('.partial.wav')
        sf.write(temp,snd,voice.sr)
        if not f.exists(): temp.replace(f)
        print(key,len(snd)/voice.sr,round(time.monotonic()-start,2),flush=True)
