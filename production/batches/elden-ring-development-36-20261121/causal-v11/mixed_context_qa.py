"""One independent complete paragraph for an ambiguous encoded mix; no whole rerun."""
import argparse,json,sys,uuid,wave
from pathlib import Path
import numpy as np
import local_audio_review as levels
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import review_approved_voice_v2 as qa
from make_approved_voice_v2 import read,save,sha,resource_guard,headroom

def main():
    p=argparse.ArgumentParser();p.add_argument('request',type=Path);p.add_argument('--execute',action='store_true');a=p.parse_args()
    r=read(a.request);source=Path(r['source']);plan=read(Path(r['edit']));lock=read(Path(plan['lock']))
    assert sha(source)==r['sourceSha256'] and sha(Path(r['edit']))==r['editSha256']
    proof=read(source.parent/'render-proof.json');assert proof['captioned']['sha256']==sha(source)
    assert proof['voiceLockSha256']==sha(Path(plan['lock']))
    take=r['take'];lengths=plan['voiceFrames'];first=sum(lengths[:take])*800;last=first+lengths[take]*800
    assert r['sampleRange']==[first,last] and r['expected']==lock['narrationKo'][take]
    out=source.parent/'independent-mixed-context'/sha(a.request)[:12];target=out/'review.json'
    if target.exists():assert read(target)['requestSha256']==sha(a.request);print('Exact independent context preserved');return
    guard=resource_guard();guard.OWNER='elden-ring-causal-v11';guard.PROTOCOL='elden-ring-causal-v11-mixed-context'
    def busy(token=None):
        reason=guard.busy_reason(own_token=token)
        if reason:return reason
        free,use=headroom()
        return f'ASR requires9GiB/<=25%; current{free}MiB/{use}%' if free<9216 or use>25 else None
    reason=busy();print(dict(episode=plan['episode'],take=take,guard=reason),flush=True)
    if reason or not a.execute:return
    worker=guard.SingleWorker(path=source.parent/'mixed-context-worker.json');worker.acquire();token=uuid.uuid4().hex;owned=False
    try:
        if reason:=busy():raise RuntimeError(reason)
        with guard.LEASE.open('x',encoding='utf8') as f:json.dump(dict(protocol=guard.PROTOCOL,owner=guard.OWNER,token=token,**guard.identity(),phase='independent-complete-paragraph'),f)
        owned=True
        if reason:=busy(token):raise RuntimeError(reason)
        samples=levels.decode(source)[first:last];assert len(samples)==last-first and np.max(abs(samples))<1
        out.mkdir(parents=True,exist_ok=True);crop=out/'context.wav'
        with wave.open(str(crop),'wb') as f:
            f.setnchannels(1);f.setsampwidth(2);f.setframerate(48000);f.writeframes(np.round(samples*32767).astype('<i2').tobytes())
        model=qa.load_transcriber('cuda:0');result=qa.listen_to(model,crop,r['expected'],'source')
        result.update(requestSha256=sha(a.request),sourceEncodedSha256=sha(source),sampleRange=[first,last],sampleRate=48000,
          channelMix='arithmetic mean, no gain/fade/time change',wholeMixRerun=False,actualHumanListening=False)
        save(target,result);print(json.dumps(dict(review=str(target),similarity=result['similarity'],recognized=result['recognized'],differences=result['differences']),ensure_ascii=False),flush=True)
    finally:
        if owned and guard.LEASE.exists():
            lease=read(guard.LEASE)
            if guard.ours(lease) and lease.get('token')==token:guard.LEASE.unlink()
        worker.close()
if __name__=='__main__':main()
