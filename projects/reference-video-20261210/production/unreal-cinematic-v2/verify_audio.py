"""Check the exact AAC stream subsequently copied into both final MP4 masters."""
from pathlib import Path
import json, os, sys, hashlib, subprocess, difflib, math
os.environ['OMP_NUM_THREADS']='2';os.environ['MKL_NUM_THREADS']='2'
import soundfile as sf
from prepare import ROOT,WORK,save
from render_film import lease
BASE=Path('D:/YamyamProduction/reference-video-20261210/analysis-v1')
sys.path.insert(0,str(ROOT/'projects/reference-video-20261210/production'))
from edit import ALIASES,cp

def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def run(args):subprocess.run(args,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
def main():
    A=WORK/'audio';Q=WORK/'audio-qa';Q.mkdir(exist_ok=True);(Q/'chunks').mkdir(exist_ok=True);(Q/'asr').mkdir(exist_ok=True)
    encoded=A/'final-audio.m4a';decoded=A/'encoded-readback.wav'
    run(['ffmpeg','-v','error','-y','-i',str(A/'final-mix.wav'),'-c:a','aac','-b:a','256k','-ar','48000','-ac','2',str(encoded)])
    run(['ffmpeg','-v','error','-y','-i',str(encoded),'-ar','24000','-ac','1','-c:a','pcm_f32le',str(decoded)])
    audio,sr=sf.read(decoded,dtype='float32');timing=json.loads((BASE/'edit/timing.json').read_text());script=json.loads((ROOT/'projects/reference-video-20261210/production/narration.spoken-ko.json').read_text())['scenes']
    release=lease()
    try:
        import torch
        from transformers import AutoModelForSpeechSeq2Seq,AutoProcessor,pipeline
        from huggingface_hub import snapshot_download
        torch.set_num_threads(2);torch.set_num_interop_threads(1)
        path=snapshot_download('openai/whisper-large-v3-turbo',local_files_only=True)
        model=AutoModelForSpeechSeq2Seq.from_pretrained(path,dtype=torch.float16,local_files_only=True,attn_implementation='eager').to('cuda');proc=AutoProcessor.from_pretrained(path,local_files_only=True)
        asr=pipeline('automatic-speech-recognition',model=model,tokenizer=proc.tokenizer,feature_extractor=proc.feature_extractor,dtype=torch.float16,device='cuda')
        results=[];cursor=round(2*sr)
        for i,(scene,words) in enumerate(zip(timing['scenes'],script,strict=True)):
            start=round(scene['start']*sr);end=round((timing['scenes'][i+1]['start'] if i+1<len(script) else timing['seconds']-10)*sr)
            assert start==cursor;cursor=end
            chunk=Q/'chunks'/(scene['id']+'.wav');sf.write(chunk,audio[start:end],sr,subtype='FLOAT');digest=sha(chunk);receipt=Q/'asr'/(scene['id']+'.json')
            existing=json.loads(receipt.read_text()) if receipt.exists() else {}
            if existing.get('audioSha256')==digest:row=existing
            else:
                r=asr(str(chunk),generate_kwargs={'language':'korean','task':'transcribe'},return_timestamps='word',batch_size=1);expected=words['lines'][0]
                ratio=difflib.SequenceMatcher(None,cp.normalized(expected,ALIASES),cp.normalized(r['text'],ALIASES),autojunk=False).ratio()
                row={'scene':scene['id'],'startSample':start,'endSample':end,'expected':expected,'recognized':r['text'],'matchRatio':ratio,'audioSha256':digest,'humanListened':False};save(receipt,row)
            results.append(row);print(scene['id'],round(row['matchRatio'],3),flush=True)
        report={'aacSha256':sha(encoded),'decodedSha256':sha(decoded),'paragraphs':results,'wholeNarrationCovered':True,'minimumMatchRatio':min(r['matchRatio'] for r in results),'humanListening':False,'userReview':'pending','missingSamples':0}
        save(Q/'speech-report.json',report);assert report['minimumMatchRatio']>=.90
    finally:release()
    print('ENCODED_AUDIO_QA_COMPLETE',flush=True)
if __name__=='__main__':main()
