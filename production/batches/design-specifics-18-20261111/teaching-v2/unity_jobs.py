"""Prepare a finite Unity capture job on D; never start voice or other batches."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from config import ROOT, HERE, EPISODES, load, save

PROJECT = ROOT / 'unity/VideoEditing'
CODE = PROJECT / 'Assets/VideoScenes/design-specifics-teaching-v2'
CAPTURES = Path('D:/YamyamProduction/design-specifics-18-teaching-v2/unity-captures')

def source_hash(files):
    files = sorted(files, key=lambda p: p.relative_to(PROJECT).as_posix())
    text = '\n'.join(p.relative_to(PROJECT).as_posix() + '\n' + p.read_text(encoding='utf-8-sig') for p in files)
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('episodes', nargs='*')
    parser.add_argument('--version', required=True)
    parser.add_argument('--command', choices=['preflight', 'render'], default='preflight')
    parser.add_argument('--probe', action='store_true')
    parser.add_argument('--representative', action='store_true')
    parser.add_argument('--cuts', nargs='*', default=[])
    args = parser.parse_args()
    assert all(episode in EPISODES for episode in args.episodes)
    assert args.version.replace('-', '').replace('_', '').isalnum()
    destination = CAPTURES / args.version
    subprocess.run(['node', str(ROOT/'scripts/production-storage.cjs'), str(destination)], check=True, capture_output=True)
    jobs = []
    if args.probe:
        jobs.append(dict(command=args.command, slug='DS01', cutId='native-probe', stageClass='DsProbeStage', output=destination.as_posix(), frames=300, sampleFrames=[0,15,30,45,60,90,180,299]))
    else:
        assert args.episodes, 'Select a finite episode list.'
        for episode in args.episodes:
            plan = load(HERE/episode/'unity-scene-plan.json')
            scenes = plan['scenes']
            entries = list(scenes.items()) if isinstance(scenes, dict) else [(s['id'],s) for s in scenes]
            selected = [(sid, scene) for sid, scene in entries if scene.get('buildRequired', scene.get('renderer')=='Unity')]
            if args.cuts: selected=[(sid,scene) for sid,scene in selected if episode+':'+sid in args.cuts]
            if args.representative: selected=selected[:1]
            assert selected, (episode, 'No selected Unity explanation scenes.')
            for sid, scene in selected:
                frames=round(float(scene['durationSeconds'])*60)
                assert frames>=120
                samples=sorted(set([0,frames//6,frames//3,frames//2,frames*2//3,frames*5//6,frames-1]
                    +[int(frame) for frame in scene.get('sampleFrames', [])]
                    +[round(float(t)*60) for t in scene.get('sampleTimes', [])]))
                assert all(0 <= frame < frames for frame in samples), (episode,sid,'Probe outside the actual scene duration')
                stage_class=scene.get('stageClass') or Path(plan['stageImplementation']).stem
                jobs.append(dict(command=args.command, slug=episode, cutId=sid, stageClass=stage_class, output=(destination/episode/sid).as_posix(), frames=frames, sampleFrames=samples))
    queue = destination/'queue.json'
    assert not queue.exists(), 'Version already prepared. Preserve prior jobs.'
    source_files=[CODE/'DsLessonStage.cs',CODE/'Editor/DsCapture.cs']
    source_files += [CODE/(name+'.cs') for name in sorted({job['stageClass'].split('.')[-1] for job in jobs})]
    if any(job['stageClass'].split('.')[-1]=='Ds1318Stage' for job in jobs):
        source_files.append(CODE/'Ds1318KeyholeMask.cs')
    save(queue, dict(sourceHash=source_hash(source_files),sourceFiles=[p.relative_to(PROJECT).as_posix() for p in source_files], jobs=jobs))
    print(json.dumps(dict(queue=str(queue), jobs=len(jobs), command=args.command),ensure_ascii=False))

if __name__=='__main__':main()
