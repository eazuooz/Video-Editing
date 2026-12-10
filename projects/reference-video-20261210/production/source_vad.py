"""Distinguish repeated ASR hallucinations from detectable speech in quiet game ambience."""
from pathlib import Path
import os,sys,json
os.environ['CUDA_VISIBLE_DEVICES']='';os.environ['OMP_NUM_THREADS']='1';os.environ['MKL_NUM_THREADS']='1'
W=Path('D:/YamyamProduction/reference-video-20261210/analysis-v1');P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(W/'vendor'))
import numpy as np,soundfile as sf,torch
from scipy.signal import resample_poly
from silero_vad import load_silero_vad,get_speech_timestamps
torch.set_num_threads(1);model=load_silero_vad(onnx=True)
audio,sr=sf.read(W/'tlou-source-audio.wav',dtype='float32');mono=resample_poly(audio.mean(axis=1),1,3);assert sr==48000
rows=[]
for gain in [1.,7.6]:
 for threshold in [.5,.35]:
  wave=torch.from_numpy(np.clip(mono*gain,-1,1));spans=get_speech_timestamps(wave,model,sampling_rate=16000,threshold=threshold,min_speech_duration_ms=200,return_seconds=True)
  rows.append({'gainDb':float(20*np.log10(gain)),'threshold':threshold,'speechSpans':spans})
doc=json.loads((P/'research/source-audio-inspection.json').read_text('utf8'));doc['vad']={'model':'silero-vad 6.3 ONNX CPU','reference':'https://github.com/snakers4/silero-vad','tests':rows,'humanListening':False}
doc['largeASR']=json.loads((W/'voice/asr/source-game.json').read_text('utf8'))
cuts=[x for x in json.loads((W/'edit/cut-ledger.json').read_text('utf8')) if x['kind']=='game'];selected=[]
for cut in cuts:
 start=cut['sourceIn'];end=start+cut['frames']/60;overlaps=[span for test in rows for span in test['speechSpans'] if span['start']<end and span['end']>start]
 selected.append({'cut':cut['key'],'sourceStart':start,'sourceEnd':end,'VADOverlaps':overlaps})
assert all(not x['VADOverlaps'] for x in selected),'Selected source speech needs inspection before retaining game audio'
doc['selectedCuts']=selected
doc['inspectionConclusion']='The source is non-silent. None of the three selected excerpts overlaps any speech detected in four independent VAD settings. ASR phrases with implausible word durations are retained as unreliable evidence rather than accepted as commentary. Preserve synchronized source ambience only.'
(P/'research/source-audio-inspection.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps(rows),flush=True)
