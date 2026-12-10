"""Inspect the independent game source audio without GPU or invented ambience."""
from pathlib import Path
import os,json,hashlib,subprocess
os.environ['CUDA_VISIBLE_DEVICES']='';os.environ['OMP_NUM_THREADS']='2';os.environ['MKL_NUM_THREADS']='2'
W=Path('D:/YamyamProduction/reference-video-20261210/analysis-v1');P=Path(__file__).resolve().parents[1];source=W/'tlou-compile-audio-20-80.webm';wave=W/'tlou-source-audio.wav'
subprocess.run(['ffmpeg','-v','error','-y','-i',str(source),'-ar','48000','-ac','2','-c:a','pcm_f32le',str(wave)],check=True)
q=subprocess.run(['ffmpeg','-hide_banner','-i',str(wave),'-af','loudnorm=I=-23:TP=-2:LRA=11:print_format=json','-f','null','-'],capture_output=True);text=q.stderr.decode('utf8','replace');levels=json.loads(text[text.rfind('{'):text.rfind('}')+1])
import torch
from transformers import pipeline
torch.set_num_threads(2);torch.set_num_interop_threads(1)
transcriber=pipeline('automatic-speech-recognition',model='openai/whisper-tiny',device='cpu',dtype=torch.float32)
result=transcriber(str(wave),chunk_length_s=30,stride_length_s=5,return_timestamps=True,generate_kwargs={'language':'english','task':'transcribe'})
evidence={'sourceUrl':'https://www.youtube.com/watch?v=VJwc2hDdOkA','sourceRange':[20,80],'wave':str(wave),'sha256':hashlib.sha256(wave.read_bytes()).hexdigest(),'originalSourceAudio':True,'levels':levels,'ASR':result,'humanListening':False,'noSpeechAssertion':'Inspect recognized text; ASR cannot certify rights or absence of all speech.'}
(P/'research/source-audio-inspection.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps(evidence,ensure_ascii=False),flush=True)
