"""Read every spoken sample from the encoded MP4, using exact contiguous PCM slices."""
from pathlib import Path
import argparse,os,json,hashlib,difflib
os.environ['OMP_NUM_THREADS']='2';os.environ['MKL_NUM_THREADS']='2'
from edit import P,W,E,V,read,save,sha,ALIASES,cp
import soundfile as sf

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--device',choices=['cpu','cuda'],default='cuda');a=ap.parse_args()
 timing=read(E/'timing.json');script=read(P/'production/narration.spoken-ko.json')['scenes'];pcm=E/'encoded-audio-readback.wav';audio,sr=sf.read(pcm,dtype='float32');assert sr==24000 and audio.ndim==1
 Q=W/'final-qa';chunks=Q/'audio-chunks';chunks.mkdir(exist_ok=True);body_start=round(2*sr);body_end=round((timing['seconds']-10)*sr);cursor=body_start;pieces=[]
 for i,s in enumerate(timing['scenes']):
  begin=round(s['start']*sr);end=round(timing['scenes'][i+1]['start']*sr) if i+1<len(timing['scenes']) else body_end
  assert begin==cursor and end>begin;cursor=end;dest=chunks/(s['id']+'.wav');sf.write(dest,audio[begin:end],sr,subtype='FLOAT')
  pieces.append({'scene':s['id'],'sampleStart':begin,'sampleEnd':end,'samples':end-begin,'file':str(dest),'sha256':sha(dest)})
 assert cursor==body_end and sum(x['samples']for x in pieces)==body_end-body_start
 save(Q/'final-audio-coverage.json',{'encodedSourceSha256':sha(W/'delivery/shader-journey.captioned.mp4'),'decodedPCMSha256':sha(pcm),'sampleRate':sr,'bodyStartSample':body_start,'bodyEndSample':body_end,'missingSamples':0,'duplicatedSamples':0,'pieces':pieces})
 import torch
 from transformers import AutoModelForSpeechSeq2Seq,AutoProcessor,pipeline
 from huggingface_hub import snapshot_download
 torch.set_num_threads(2);torch.set_num_interop_threads(1);dtype=torch.float16 if a.device=='cuda'else torch.float32
 modelpath=Path(snapshot_download('openai/whisper-large-v3-turbo',local_files_only=True));model=AutoModelForSpeechSeq2Seq.from_pretrained(str(modelpath),dtype=dtype,low_cpu_mem_usage=True,use_safetensors=True,attn_implementation='eager',local_files_only=True).to(a.device);proc=AutoProcessor.from_pretrained(str(modelpath),local_files_only=True)
 recognize=pipeline('automatic-speech-recognition',model=model,tokenizer=proc.tokenizer,feature_extractor=proc.feature_extractor,dtype=dtype,device=a.device);results=[]
 for piece,s in zip(pieces,script,strict=True):
  out=Q/'asr'/(piece['scene']+'.json')
  if out.exists() and read(out)['audioSha256']==piece['sha256']:row=read(out)
  else:
   r=recognize(piece['file'],generate_kwargs={'language':'korean','task':'transcribe'},return_timestamps='word',batch_size=1);expected=s['lines'][0];x=cp.normalized(expected,ALIASES);y=cp.normalized(r['text'],ALIASES);ratio=difflib.SequenceMatcher(None,x,y,autojunk=False).ratio()
   row={'scene':piece['scene'],'audioSha256':piece['sha256'],'sampleStart':piece['sampleStart'],'sampleEnd':piece['sampleEnd'],'expected':expected,'recognized':r['text'].strip(),'matchRatio':ratio,'words':r.get('chunks',[]),'model':'openai/whisper-large-v3-turbo','device':a.device,'humanListened':False};save(out,row)
  results.append(row);print(row['scene'],round(row['matchRatio'],3),row['recognized'],flush=True)
 report={'fullEncodedNarrationReadback':True,'missingSamples':0,'duplicatedSamples':0,'paragraphs':results,'minimumRatio':min(x['matchRatio']for x in results),'allAbove90Percent':all(x['matchRatio']>=.90 for x in results),'humanListening':False}
 save(Q/'final-speech-audit.json',report);save(P/'planning/final-speech-audit.json',report);assert report['allAbove90Percent'],[(r['scene'],r['matchRatio'])for r in results if r['matchRatio']<.90]
 for path in [Q/'report.json',P/'planning/final-qa.json']:
  if path.exists():q=read(path);q['finalMixASRPending']=False;q['finalSpeechCoverage']='33 contiguous sample-exact slices; no missing or repeated body samples';q['minimumFinalASRSimilarity']=report['minimumRatio'];save(path,q)
 print('All final spoken samples checked',len(results),flush=True)
if __name__=='__main__':main()
