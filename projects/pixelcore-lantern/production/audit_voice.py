"""CPU-only ASR of both complete tracks. Split at the *same* sentence pauses."""
from core import *
import torch,soundfile as sf,difflib,re,sys
torch.set_num_threads(6)
from transformers import pipeline
M=Path(os.environ.get('PIXELCORE_ASR_ROOT', Path.home()/'.cache/huggingface/hub'))/'models--openai--whisper-large-v3-turbo/snapshots/41f01f3fe87f28c78e2fbf8b568835947dd65ed9'
def norm(s):return re.sub('[^가-힣a-zA-Z0-9]','',s).lower()
if __name__=='__main__':
    reader=pipeline('automatic-speech-recognition',model=str(M),device=-1,dtype=torch.float32)
    pieces=load(H/'timeline.json')['cues']
    focus=sys.argv[1] if len(sys.argv)>1 else None
    assert focus is None or any(c['key']==focus for c in pieces)
    results=[]
    for tag,src in [('narration',A/'narration.wav'),('mix',A/'sound.m4a')]:
        ff('-i',src,'-ac','1','-ar','16000','-c:a','pcm_f32le',W/(tag+'16.wav'))
        x,sr=sf.read(W/(tag+'16.wav'),dtype='float32')
        assert sr==16000
        groups=[];ix=0
        for j,c in enumerate(pieces):
            if c['stop']-pieces[ix]['first']>1560:
                groups.append((ix,j));ix=j
        groups.append((ix,len(pieces)))
        for a,b in groups:
            if focus and all(c['key']!=focus for c in pieces[a:b]):continue
            first,last=pieces[a]['first'],pieces[b-1]['stop']
            samples=x[round(sr*first/60):round(sr*last/60)]
            assert len(samples)<sr*30
            got=reader(samples,generate_kwargs={'language':'korean','task':'transcribe'})['text'].strip()
            target=' '.join(c['ko'] for c in pieces[a:b])
            ratio=difflib.SequenceMatcher(a=norm(target),b=norm(got),autojunk=False).ratio()
            print(tag,a+1,b,round(ratio,3),got,flush=True)
            results.append(dict(track=tag,sha256=sha(src),first=a+1,last=b,actual=got,expected=target,similarity=round(ratio,4)))
            save(Q/('asr-'+(focus or 'full')+'.json'),results)
