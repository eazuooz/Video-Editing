"""One separate34 take: explain the documented buff without an ambiguous term."""
from pathlib import Path
import json, hashlib, copy
N=Path(__file__).resolve().parent
R=N/'source-clarity-v3'
W=Path('D:/YamyamProduction/elden-ring-development-36-causal-v11/voice')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text('utf8'))
def pin(p):return dict(path=str(p),sha256=sha(p))
def main():
    old=N/'source-clarity-v2/lock-34.json';q=copy.deepcopy(read(old));root=W/'34'/sha(old)[:12]
    context=root/'independent-context/b75213d090a3/review.json'
    assert read(context)['sourceSha256']==sha(root/'approved-voice/34-2.wav')
    q['version']='causal-v11-saved-notes-source-clarity-v3'
    q['narrationKo'][2]=q['narrationKo'][2].replace('그림자 나무의 가호는','확장팩의 강화 효과는',1)
    q['narrationEn'][2]='A real update adjusted the expansion’s enhancement benefits. Attack and defense benefits increased in the first half of the enhancement levels. The latter half progresses more gradually, with a slight increase at the final level. This was a balance adjustment for the expansion.'
    q['reuseUnchangedVoice']=[dict(take=i,lock=str(old),lockSha256=sha(old),wav=str(root/'approved-voice'/f'34-{i}.wav'),sha256=sha(root/'approved-voice'/f'34-{i}.wav')) for i in [0,1,3]]
    q['inputs'] += [pin(old),pin(context),pin(Path(__file__))]
    q['sourceClarityRepair']=dict(priorLock=str(old),changedTakes=[2],reason='The new whole-take and independent sentence both transcribed 가호 as 가오. This is unresolved recognition, not proof of a synthesis defect. Explain the same documented enhancement effect in plain words; retain the precise source identity in evidence and all other PCM.',previousAudioPreserved=True)
    R.mkdir(exist_ok=True);p=R/'lock-34.json';assert not p.exists();p.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n','utf8');print(json.dumps(pin(p)))
if __name__=='__main__':main()
