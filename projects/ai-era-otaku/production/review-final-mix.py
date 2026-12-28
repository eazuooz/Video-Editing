"""One ASR pass over the audio of the encoded captioned master (narration + music),
compared with the whole narration script. Evidence only; human listening stays separate.
Runs in the TTS venv. Takes the shared GPU lease for the duration of the pass, or with --cpu [scenes ...] runs on the processor when the
card is another job's turn. A scene whose decoded sound is unchanged keeps its result (qa/mix-asr/NN.json)."""
from pathlib import Path
import json, re, difflib, subprocess, sys, hashlib, uuid
R = Path(__file__).resolve().parents[3]; P = R / 'projects/ai-era-otaku'; O = P / 'production/local/edit'; Q = O / 'qa'
LEASE = R / 'shared/output/GPU_HANDOFF.json'
def read(p): return json.loads(p.read_text(encoding='utf8'))
def normalize(text): return re.sub(r'[^a-z0-9가-힣]', '', text.lower().replace('ai', '에이아이').replace('api', '에이피아이'))
video = O / 'ai-era-otaku-captioned.mp4'; digest = hashlib.sha256(video.read_bytes()).hexdigest()
wav = Q / 'encoded-mono.wav'; assert read(Q / 'encoded-mono-source.json')['sourceSha256'] == digest, 'run verify-output.py on the current master first'
out = Q / 'final-mix-asr.json'
if out.exists() and read(out).get('videoSha256') == digest: print(json.dumps({k: v for k, v in read(out).items() if k in ('similarity', 'videoSha256')})); sys.exit(0)
import time
def free(): return int(subprocess.check_output(['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'], text=True).splitlines()[0])
CPU = '--cpu' in sys.argv; want = [a for a in sys.argv[1:] if a != '--cpu']; K = Q / 'mix-asr'; K.mkdir(exist_ok=True)
while not CPU and (LEASE.exists() or free() < 5000): time.sleep(4)   # another job's turn: wait, never remove its lease
import psutil
me = psutil.Process(); token = str(uuid.uuid4())
if not CPU:
  with LEASE.open('x', encoding='utf8') as f: json.dump({'token': token, 'project': P.name, 'state': 'asr_running', 'coordinator': {'pid': me.pid, 'createTime': me.create_time()}, 'foreignProcessesPaused': []}, f)
try:
    import torch, soundfile as sf
    from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor, pipeline
    local = R / 'qwen3-tts/models/whisper-large-v3-turbo'; model_id = str(local) if (local / 'model.safetensors').exists() else 'openai/whisper-large-v3-turbo'
    kind, device = (torch.float32, 'cpu') if CPU else (torch.float16, 'cuda:0'); torch.set_num_threads(4) if CPU else None
    model = AutoModelForSpeechSeq2Seq.from_pretrained(model_id, dtype=kind, low_cpu_mem_usage=True, use_safetensors=True, attn_implementation='eager').to(device)
    processor = AutoProcessor.from_pretrained(model_id)
    transcriber = pipeline('automatic-speech-recognition', model=model, tokenizer=processor.tokenizer, feature_extractor=processor.feature_extractor, dtype=kind, device=device)
    audio, sr = sf.read(wav, dtype='float32'); plan = read(O / 'edit-plan.json'); lead = plan['leadSeconds']; scenes = []
    script = {s['id']: ' '.join(l for l in s['lines']) for s in read(P / 'script/narration.ko.json')['scenes']}
    for s in plan['scenes']:
        a = s['startFrame'] / 60 - 0.15; b = s['endFrame'] / 60 + 0.15; part = audio[max(0, round(a * sr)):round(b * sr)]; key = hashlib.sha256(part.tobytes() + script[s['id']].encode()).hexdigest(); keep = K / f"{s['id']}.json"
        if keep.exists() and read(keep)['key'] == key: scenes.append({**read(keep)['result'], 'from': round(a, 2), 'to': round(b, 2)}); print(s['id'], scenes[-1]['similarity'], 'kept', flush=True); continue
        if want and s['id'] not in want: continue
        piece = Q / f"final-mix-{s['id']}.wav"; sf.write(piece, part, sr)
        raw = transcriber(str(piece), generate_kwargs={'language': 'korean', 'task': 'transcribe'}, return_timestamps=True); piece.unlink()
        x, y = normalize(script[s['id']]), normalize(raw['text']); m = difflib.SequenceMatcher(None, x, y, autojunk=False)
        scenes.append({'scene': s['id'], 'from': round(a, 2), 'to': round(b, 2), 'similarity': round(m.ratio(), 4), 'differences': [{'kind': t, 'expected': x[i:j], 'recognized': y[k:l]} for t, i, j, k, l in m.get_opcodes() if t != 'equal'], 'recognized': raw['text']})
        keep.write_text(json.dumps({'key': key, 'device': device, 'result': scenes[-1]}, ensure_ascii=False, indent=2) + '\n', encoding='utf8'); print(s['id'], scenes[-1]['similarity'], flush=True)
finally:
    if LEASE.exists() and read(LEASE).get('token') == token: LEASE.unlink()
if len(scenes) < len(plan['scenes']): print('some scenes are still to be checked'); sys.exit(0)
report = {'kind': 'ASR of the encoded final mix (narration under music); evidence only, human listening separate', 'videoSha256': digest, 'model': 'openai/whisper-large-v3-turbo', 'similarity': min(s['similarity'] for s in scenes), 'scenes': scenes}
out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf8'); print(json.dumps({'minimumSimilarity': report['similarity']}))
