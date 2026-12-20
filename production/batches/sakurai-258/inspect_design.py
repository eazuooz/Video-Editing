"""Check the current 18 review deliveries in place. No media writes."""
from pathlib import Path
import hashlib, json, re, subprocess, sys
import numpy as np
from scipy.signal import correlate
ROOT=Path(__file__).resolve().parents[3]
TEACH=ROOT/'production/batches/design-specifics-18-20261111/teaching-v2'
LOCAL=TEACH/'local'
V3=LOCAL/'evidence-v3'
OLD=LOCAL/'cohort-20261212'
OUT=ROOT/'production/planning/sakurai-progress/quality-20261220'
RECEIPTS=json.loads((TEACH/'evidence_v3/review-20261212.json').read_text('utf8'))['episodes']
def sha(file):
    with file.open('rb') as h: return hashlib.file_digest(h,'sha256').hexdigest()
def folder(e):
    return (V3 if RECEIPTS[int(e[2:])-1]['interval'] else OLD)/'output'/e
def stem(e):
    if folder(e).parent.parent==V3:
        return Path(json.loads((V3/e/'speech.json').read_text('utf8'))['stem'])
    if e=='DS05': return LOCAL/e/'assembly/narration-balanced.wav'
    return OLD/e/'audio/narration-balanced.wav'
def readcues(f):
    def sec(s):
        h,m,s,ms=map(int,re.split('[:,]',s))
        return 3600*h+60*m+s+ms/1000
    for num,block in enumerate(re.split(r'\n\s*\n',f.read_text('utf-8-sig').strip()),1):
        n,stamp,*lines=block.splitlines()
        assert num==int(n) and lines
        a,b=map(sec,stamp.split(' --> '))
        yield a,b,''.join(lines)
def run(*args):
    return subprocess.check_output(list(map(str,args)),creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
def pcm(f):
    return np.frombuffer(run('ffmpeg','-nostdin','-v','error','-xerror','-threads',2,'-i',f,'-vn','-ac',1,'-ar',12000,'-f','f32le','-'),dtype='float32')
def audio_hash(f):
    return run('ffmpeg','-v','error','-xerror','-i',f,'-map','0:a:0','-c','copy','-f','hash','-').decode().strip()
def check(receipt,folder_override=None,voice_override=None):
    e=receipt['episode']
    o=folder_override or folder(e)
    for name,expect in receipt['hashes'].items():
        assert sha(o/name)==expect, name
    clocks=[];sound=[]
    for suffix in ('clean','captioned'):
        movie=o/f'{e}.{suffix}.mp4'
        tracks=json.loads(run('ffprobe','-v','error','-show_entries','stream=width,height,nb_frames,avg_frame_rate,codec_type,duration','-of','json',movie))['streams']
        v,a=tracks
        assert (v['width'],v['height'],v['avg_frame_rate'])==(1920,1080,'60/1')
        assert abs(float(a['duration'])-receipt['duration'])<.06
        clocks.append(int(v['nb_frames']))
        sound.append(audio_hash(movie))
    assert clocks==[round(receipt['duration']*60)]*2 and sound[0]==sound[1]
    ko,en=[list(readcues(o/f'{e}.{l}.srt')) for l in ['ko','en']]
    assert [k[:2] for k in ko]==[k[:2] for k in en] and len(ko)==receipt['cues']
    assert all(0<=a<b<=receipt['duration'] and (i==0 or a>=ko[i-1][1]) for i,(a,b,_) in enumerate(ko))
    ref=pcm(voice_override or stem(e));mix=pcm(movie)
    scores=[];levels=[];deltas=[];suspects=[];offsets=[]
    for i,(a,b,s) in enumerate(ko,1):
        x,y=round(12000*a),round(12000*b)
        src=ref[x-24000:y-24000]
        refwin=mix[x-1440:y+1440]
        shift=int(correlate(refwin,src,mode='valid',method='fft').argmax())
        offsets.append(round(abs(shift-1440)/12,2))
        tgt=refwin[shift:shift+len(src)]
        score=float(np.sum(src*tgt)/np.sqrt(np.sum(src*src)*np.sum(tgt*tgt)))
        levels.append(round(float(10*np.log10(np.mean(tgt*tgt))),2))
        scores.append(round(score,4))
        # Compare 300 ms active voice windows to the matching PCM, not silence.
        l=len(src)//3600*3600
        r=src[:l].reshape(-1,3600);t=tgt[:l].reshape(-1,3600)
        energy=np.mean(r*r,axis=1)
        ratio=np.mean(r*t,axis=1)[energy>0.001]/energy[energy>0.001]
        local=20*np.log10(np.maximum(ratio,.0001))
        if len(local):deltas.extend(local.tolist())
        if score<.75 or offsets[-1]>40 or levels[-1]<-26 or (len(local) and local.min()<-5):
            suspects.append([i,a,round(score,3),offsets[-1],levels[-1],round(float(local.min()),2) if len(local) else None])
    return dict(id=e,frames=clocks[0],cues=len(ko),hashesVerified=len(receipt['hashes']),identicalAudio=True,
                minimumCorrelation=min(scores),maxOffsetMs=max(offsets),cueRmsRange=[min(levels),max(levels)],
                voiceGainDbP01P50P99=[round(float(k),2) for k in np.percentile(deltas,[1,50,99])],inspect=suspects)
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    result=[]
    for rec in RECEIPTS:
        try:
            item=check(rec)
            print(item['id'],item['cues'],item['minimumCorrelation'],item['maxOffsetMs'],len(item['inspect']),flush=True)
        except Exception as ex:
            import traceback
            traceback.print_exc()
            item=dict(id=rec['episode'],error=repr(ex))
        result.append(item)
    (OUT/'delivery-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n','utf8')
    assert len(result)==18 and not any('error' in i for i in result)
