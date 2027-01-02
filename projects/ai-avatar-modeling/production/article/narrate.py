"""Korean takes keyed by article paragraph and pronunciation; resuming preserves good lines."""
from assets import *
import os
root=project.parents[1]
def lines():
    for p in sorted(here.glob('part-*.txt')):
        for line in p.read_text(encoding='utf8').splitlines():
            if not line.strip():continue
            key,ko,en=line.split('|')
            assert len(ko.split('/'))==len(en.split('/')),key
            yield key,ko,en
def speak(s):
    s=s.replace('/',' ')
    for a,b in [('Opus 5.6','오퍼스 오 점 육'),('Fable 5.2','페이블 오 점 이'),('Claude','클로드'),('GPT-6.3 Astra','지피티 육 점 삼 아스트라'),('Astra','아스트라'),('Opus','오퍼스'),('Fable','페이블'),('Charakuru','캐러쿠루'),('Tripo','트리포'),('VRM','브이알엠'),('MMD','엠엠디'),('CC0','씨씨 제로'),('Blender','블렌더'),('OpenCV','오픈 씨브이'),('Python','파이썬'),('three-vrm','쓰리 브이알엠'),('Three.js','쓰리 제이에스'),('MToon','엠툰'),('AI','에이아이'),('3D','쓰리디'),('2D','투디'),('11개','열한 개'),('188개','백여든여덟 개'),('426개','사백스물여섯 개'),('510픽셀','오백십 픽셀'),('192개','백아흔두 개'),('95%','구십오 퍼센트'),('2.37픽셀','이 점 삼칠 픽셀'),('0.14픽셀','영 점 일사 픽셀'),('3미터','삼 미터'),('1미터','일 미터'),('45센티미터','사십오 센티미터'),('35도','삼십오 도'),('20시간','스무 시간'),('82%','팔십이 퍼센트'),('40밀리미터','사십 밀리미터'),('20밀리미터','이십 밀리미터'),('3에서 4밀리미터','삼에서 사 밀리미터'),('37개','서른일곱 개'),('80%','팔십 퍼센트'),('30도','삼십 도'),('32도','삼십이 도'),('1.9배','일 점 구 배'),('1.6배','일 점 육 배')]:
        s=s.replace(a,b)
    return s
def synthesis_text(s):
    # The channel voice misreads 잴 as 잘. Retain the original spelling for captions and ASR.
    return speak(s).replace('픽셀로 잴 수','픽셀로 젤 수')
def file(key,s):
    digest=hashlib.sha256(synthesis_text(s).encode()).hexdigest()[:10]
    return w/'voice'/f'{key}-{digest}.wav'
def take(key):
    s=next(s for k,s,_ in lines() if k==key)
    return file(key,s)
def record():
    (w/'voice').mkdir(parents=True,exist_ok=True)
    os.chdir(root);sys.path.insert(0,str(root/'voxcpm-tts'))
    cpu='gpu' not in sys.argv
    if cpu:os.environ.update(CUDA_VISIBLE_DEVICES='-1')
    os.environ.update(OMP_NUM_THREADS='4',MKL_NUM_THREADS='4',OMP_WAIT_POLICY='PASSIVE',KMP_BLOCKTIME='0')
    import channel_voice as ch, soundfile as sf, torch
    torch.set_num_threads(4)
    if cpu:
        assert not torch.cuda.is_available()
        from voxcpm import VoxCPM
        load=VoxCPM.from_pretrained
        VoxCPM.from_pretrained=staticmethod(lambda *a,**kw:load(*a,device='cpu',**kw))
    else:
        assert torch.cuda.is_available()
        ch.reserve('ai-avatar-modeling')
    voice=ch.Voice()
    while not (w/'yield.voice').exists():
        jobs=[(k,t) for k,t,_ in lines() if not file(k,t).exists()]
        if not jobs:
            if 'wait' in sys.argv and not (w/'script.ready').exists():time.sleep(2);continue
            break
        k,t=jobs[0];f=file(k,t)
        start=time.monotonic()
        default_seed=3 if k in ('124a','219e') else 1
        arr=voice.say(synthesis_text(t),seed=int(os.environ.get('LESSON_SEED',default_seed)))
        temp=f.with_suffix('.partial.wav')
        sf.write(temp,arr,voice.sr)
        if not f.exists():temp.replace(f)
        print(k,round(len(arr)/voice.sr,2),round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':record()
