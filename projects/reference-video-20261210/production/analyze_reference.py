"""CPU-only source analysis; the user's uploaded reference stays read-only."""
from pathlib import Path
import json, os, hashlib
os.environ['CUDA_VISIBLE_DEVICES']=''
os.environ['OMP_NUM_THREADS']='3'
os.environ['MKL_NUM_THREADS']='3'
import torch
from transformers import pipeline
torch.set_num_threads(3)
ROOT=Path('D:/YamyamProduction/reference-video-20261210/analysis-v1')
AUDIO=ROOT/'audio.wav'
transcriber=pipeline('automatic-speech-recognition',model='openai/whisper-tiny',device='cpu',torch_dtype=torch.float32)
result=transcriber(str(AUDIO),chunk_length_s=30,stride_length_s=5,return_timestamps=True,generate_kwargs={'language':'korean','task':'transcribe'})
result['evidence']={'audio_sha256':hashlib.sha256(AUDIO.read_bytes()).hexdigest(),'device':'cpu','model':'openai/whisper-tiny','status':'machine-transcript-requires-reference-frame-review'}
(ROOT/'asr.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'asr.txt').write_text(result['text'],encoding='utf-8')
print(result['text'],flush=True)
