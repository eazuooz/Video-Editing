"""CPU-only level screens and picture samples for completed immutable renders."""
import argparse, subprocess, sys
from pathlib import Path
from prepare_reference_edit import HERE, WORK, read, save, sha

def main():
    p=argparse.ArgumentParser();p.add_argument('queue',type=Path);a=p.parse_args()
    queue=read(a.queue);rows=[]
    for row in queue['rows']:
        if not row.get('output'):continue
        n=row['episode'];out=Path(row['output']);edit=HERE/f'edit-{n}-reference.json'
        if not (out/'local-audio-review-v2.json').exists():
            subprocess.run([sys.executable,'-u','-X','utf8',str(HERE/'local_audio_review.py'),'--edit',str(edit),'--render',str(out)],check=True)
        if not (out/'story-review-375.jpg').exists():
            subprocess.run([sys.executable,'-u','-X','utf8',str(HERE/'inspect_picture_beats.py'),'--edit',str(edit),'--movie',str(out/'captioned.mp4')],check=True)
        q=read(out/'voice-qa-mix'/f'{n}.json');lev=read(out/'local-audio-review-v2.json')
        summary=dict(episode=n,output=str(out),similarity=q['similarity'],differences=q['differences'],sourceStemGainPreserved=lev['sourceStemGainPreserved'],dropFlags=lev['unresolvedDropCount'],joinFlags=lev['unresolvedJoinCount'],actualListeningPerformed=False,finalEpisodeComplete=False)
        rows.append(summary);print(summary,flush=True)
    save(a.queue.parent/'cpu-review-screen.json',dict(queueSha256=sha(a.queue),rows=rows,numericalAndSamplePreparationOnly=True))

if __name__=='__main__':main()
