"""Independent-context ASR of single line takes (ambiguous passages only), plus the
energy envelope at the head of each take to see whether a first word is clipped."""
from pathlib import Path
import sys, json, numpy as np, soundfile as sf, torch
R = Path(__file__).resolve().parents[3]; N = R / 'shared/output/narration/gpt-ada-game-dev-claims/qwen3-1.7b-line-level-v1/chunks'
from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor, pipeline
local = R / 'qwen3-tts/models/whisper-large-v3-turbo'; mid = str(local) if (local / 'model.safetensors').exists() else 'openai/whisper-large-v3-turbo'
model = AutoModelForSpeechSeq2Seq.from_pretrained(mid, torch_dtype=torch.float16).to('cuda'); proc = AutoProcessor.from_pretrained(mid)
asr = pipeline('automatic-speech-recognition', model=model, tokenizer=proc.tokenizer, feature_extractor=proc.feature_extractor, torch_dtype=torch.float16, device='cuda')
out = {}
for take in sys.argv[1:]:
    wav = N / f'{take}-scene.wav'; a, sr = sf.read(wav, dtype='float32')
    env = [round(float(20 * np.log10(max(np.sqrt(np.mean(a[i:i + sr // 20] ** 2)), 1e-6))), 1) for i in range(0, min(len(a), sr), sr // 20)]
    r = asr({'raw': a, 'sampling_rate': sr}, generate_kwargs={'language': 'korean', 'task': 'transcribe'}, return_timestamps='word')
    out[take] = {'text': r['text'], 'first': [(c['text'], c['timestamp']) for c in r['chunks'][:4]], 'head50msDb': env}
    print(take, r['text']); print('   first words', out[take]['first']); print('   first second (50 ms dBFS)', env, flush=True)
(R / 'projects/gpt-ada-game-dev-claims/production/local/take-check.json').write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf8')
