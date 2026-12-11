"""Independent cached CPU ASR for explicitly identified ambiguous whole scenes."""
import argparse, os
from config import load, save, sha, paths
os.environ['CUDA_VISIBLE_DEVICES']=''
os.environ['OMP_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'


def main(targets):
    import torch
    from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor, pipeline
    torch.set_num_threads(1); torch.set_num_interop_threads(1)
    recognizer=None
    for target in targets:
        ep,sid=target.split(':');source,work,_=paths(ep)
        expected=' '.join(next(row for row in load(source/'narration.json')['scenes'] if row['id']==sid)['lines'])
        audio=work/'voice/chunks'/f'{sid}-scene.wav';digest=sha(audio)
        proof=work/'independent-voice-screen'/f'{sid}-{digest}.json'
        if proof.exists():
            result=load(proof)['asr']
        else:
            if recognizer is None:
                model=AutoModelForSpeechSeq2Seq.from_pretrained('openai/whisper-tiny',local_files_only=True)
                processor=AutoProcessor.from_pretrained('openai/whisper-tiny',local_files_only=True)
                recognizer=pipeline('automatic-speech-recognition',model=model,tokenizer=processor.tokenizer,
                    feature_extractor=processor.feature_extractor,device='cpu',dtype=torch.float32)
            result=recognizer(str(audio),generate_kwargs={'language':'korean','task':'transcribe'},return_timestamps=True)
            assert sha(audio)==digest
            save(proof,dict(episode=ep,scene=sid,sourcePath=str(audio),audioSha256=digest,expected=expected,
                asr=result,method='Independent unprompted local Whisper tiny CPU, complete scene context; source unchanged.',
                humanListened=False,pronunciationApproved=False))
        print(target,result['text'],flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('targets',nargs='+');main(parser.parse_args().targets)
