"""Word times of the assembled scenes on the CPU, for when the graphics card is another job's turn. Same model, language and cache format as
qwen3-tts/review_project_narration.py, which then finds the caches and only writes its report. usage: transcribe-cpu.py [threads] [scene ids ...]"""
from pathlib import Path
import json, hashlib, sys, time
import torch, soundfile as sf
from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor, pipeline
R = Path(__file__).resolve().parents[3]; P = R / 'projects/ai-era-otaku'; OUT = R / json.loads((P / 'project.json').read_text(encoding='utf8'))['tts']['outputDir']; QA = OUT / 'asr'; QA.mkdir(exist_ok=True)
torch.set_num_threads(int(sys.argv[1]) if len(sys.argv) > 1 else 8); want = sys.argv[2:]
M = R / 'qwen3-tts/models/whisper-large-v3-turbo'; M = str(M) if (M / 'model.safetensors').exists() else 'openai/whisper-large-v3-turbo'; asr = None
for f in sorted((OUT / 'chunks').glob('??-scene.wav')):
    sid = f.name[:2]; digest = hashlib.sha256(f.read_bytes()).hexdigest(); q = QA / f'{sid}.json'
    if (want and sid not in want) or (q.exists() and json.loads(q.read_text(encoding='utf8')).get('audio_sha256') == digest): continue
    if asr is None:
        model = AutoModelForSpeechSeq2Seq.from_pretrained(M, dtype=torch.float32, low_cpu_mem_usage=True, use_safetensors=True, attn_implementation='eager'); pr = AutoProcessor.from_pretrained(M); asr = pipeline('automatic-speech-recognition', model=model, tokenizer=pr.tokenizer, feature_extractor=pr.feature_extractor, dtype=torch.float32, device='cpu')
    t = time.time(); raw = asr(str(f), generate_kwargs={'language': 'korean', 'task': 'transcribe'}, return_timestamps='word'); q.write_text(json.dumps({'scene': sid, 'audio_sha256': digest, 'text': raw['text'], 'words': raw['chunks']}, ensure_ascii=False, indent=2) + '\n', encoding='utf8'); print(sid, round(sf.info(f).duration, 1), 's of speech in', round(time.time() - t), 's', flush=True)
