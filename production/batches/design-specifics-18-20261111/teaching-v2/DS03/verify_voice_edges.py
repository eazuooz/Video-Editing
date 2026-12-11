"""Independent CPU screening of a disputed first phrase; never edits the voice."""
import argparse,os,sys
from pathlib import Path
os.environ['CUDA_VISIBLE_DEVICES']='';os.environ['OMP_NUM_THREADS']='1';os.environ['MKL_NUM_THREADS']='1'
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from config import HERE,save,sha
import numpy as np,soundfile as sf
import torch
from transformers import AutoModelForSpeechSeq2Seq,AutoProcessor,pipeline

parser=argparse.ArgumentParser();parser.add_argument('--version',required=True);args=parser.parse_args()
assert args.version.replace('-','').isalnum()
p=HERE/'local/DS03/voice/chunks/06-scene.wav';out=HERE/'local/DS03/voice-edge-review'/args.version;out.mkdir(parents=True,exist_ok=True)
x,sr=sf.read(p,dtype='float32');x=x.mean(axis=1)if x.ndim>1 else x
torch.set_num_threads(1);torch.set_num_interop_threads(1)
model=AutoModelForSpeechSeq2Seq.from_pretrained('openai/whisper-tiny',local_files_only=True)
processor=AutoProcessor.from_pretrained('openai/whisper-tiny',local_files_only=True)
asr=pipeline('automatic-speech-recognition',model=model,tokenizer=processor.tokenizer,
 feature_extractor=processor.feature_extractor,device='cpu',dtype=torch.float32)
rows=[]
for leading in [0,1]:
 audio=np.concatenate([np.zeros(sr*leading,dtype=np.float32),x[:sr*9],np.zeros(sr//2,dtype=np.float32)])
 file=out/f'06-first9-plus{leading}s.wav';sf.write(file,audio,sr,subtype='PCM_16')
 result=asr(str(file),generate_kwargs={'language':'korean','task':'transcribe'},return_timestamps=True)
 rows.append(dict(leadingSilenceSeconds=leading,file=str(file),sha256=sha(file),asr=result))
 print(leading,result['text'],flush=True)
save(out/'06-independent-screen.json',dict(sourceFile=str(p),sourceSha256=sha(p),expectedOpening='지금까지의 계산은',
 actualFirst100msRms=float(np.sqrt(np.mean(x[:sr//10]**2))),actualFirst100msPeak=float(np.max(np.abs(x[:sr//10]))),
 method='Whisper tiny CPU, identical first9 seconds with0 or1 second prepended silence. Screening only; the final source WAV was not changed.',results=rows,humanListened=False))
