"""Prepare complete-paragraph checks for actual missing/ambiguous mixed ASR."""
from pathlib import Path
from prepare_reference_edit import HERE,WORK,read,save,sha

def main():
    chosen={'06':('80435e0740c5',[1,2,3]),'13':('a47e2919f309',[1]),'19':('79ed3e8aaf3c',[2]),'23':('aff8dcf118b7',[2,3]),'24':('418943dd6143',[1]),'25':('53c0d5d3f5c6',[3]),'31':('f7430f5fa03b',[1,2,3])}
    for n,(fp,takes) in chosen.items():
        edit=HERE/f'edit-{n}-reference.json';e=read(edit);lock=read(Path(e['lock']))
        source=WORK/'render-reference'/n/fp/'captioned.mp4';s=sha(source)
        assert s==read(source.parent/'render-proof.json')['captioned']['sha256']
        for t in takes:
            dest=HERE/f'mixed-context-{n}-reference-take{t}-v1.json'
            result=dict(source=str(source),sourceSha256=s,edit=str(edit),editSha256=sha(edit),take=t,sampleRange=[sum(e['voiceFrames'][:t])*800,sum(e['voiceFrames'][:t+1])*800],expected=lock['narrationKo'][t],reason='Resolve omitted complete content or lexical ambiguity in original whole-mix readback. No repeating the whole-mix recognition; original source and PCM remain preserved.')
            if dest.exists():assert read(dest)==result
            else:save(dest,result)
            print(dest.name,flush=True)
if __name__=='__main__':main()
