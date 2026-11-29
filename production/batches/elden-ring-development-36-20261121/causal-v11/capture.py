"""Finite v11 native-Unity capture, with exact source identity and shared lease."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from make_approved_voice_v2 import read, save, sha, resource_guard
import make_library_unity_revision_v4 as library
from make_unity_revision_v3 import EDITOR

WORK = Path('D:/YamyamProduction/elden-ring-development-36-causal-v11')
READY = tuple(range(1, 37))

def inputs():
    plan = read(HERE / 'plan.json')
    assert plan['authorized'] and len(plan['scope']) == 36
    library.use_main_project()
    sources = {p.relative_to(library.PROJECT).as_posix(): sha(p)
               for p in library.SCENE_ROOT.rglob('*') if p.suffix in ('.cs', '.shader')}
    return dict(sources=sources, assetPlanSha256=sha(library.ASSET_PLAN),
                planSha256=sha(HERE / 'plan.json'), launcherSha256=sha(Path(__file__)))

def run(execute, selected, timing_path=None, full=False, scene_revision=None):
    assert selected and all(i in READY for i in selected)
    if scene_revision:
        assert scene_revision == 'saved-review-20261129'
    cuts = [dict(id=f'{i:02}-{shot}', episode=i, shot=shot, frames=600,
                 speechStartFrame=5, speechEndFrame=590, pilotFrames=[90, 330, 550])
            for i in selected for shot in (1, 3)]
    pins=inputs()
    if timing_path:
        timing=read(timing_path)
        assert timing['version']=='causal-v11' and timing['voiceBoundariesVerified']
        assert sorted(set(c['episode'] for c in timing['cuts']))==sorted(selected)
        for source in timing['inputs']:
            assert sha(Path(source['path']))==source['sha256'],source['path']
        cuts=timing['cuts']
        assert len(cuts)==2*len(selected)
        for c in cuts:
            assert c['id']==f"{c['episode']:02}-{c['shot']}" and c['shot'] in (1,3)
            assert 150<=c['frames']<=3600 and 0<=c['speechStartFrame']<c['speechEndFrame']<c['frames']
        pins['timingSha256']=sha(timing_path)
    elif full:
        raise ValueError('Full capture requires verified narration timing.')
    pilot=not full
    stage='voice-timed-native-capture' if full else ('voice-timed-pilot' if timing_path else 'design-pilot-before-voice-timing')
    identity = dict(inputs=pins, cuts=cuts, pilot=pilot, stage=stage)
    if scene_revision:
        identity['sceneRevision'] = scene_revision
    fp = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
    dest = WORK / fp[:12]
    guard = resource_guard()
    guard.OWNER = 'elden-ring-causal-v11'
    guard.PROTOCOL = 'elden-ring-causal-v11-native-capture'
    reason = guard.busy_reason()
    print(json.dumps(dict(fingerprint=fp, cuts=len(cuts), guard=reason, output=str(dest)), ensure_ascii=False), flush=True)
    if not execute or reason:
        return
    complete=dest/('capture-complete.json' if full else 'pilot-complete.json')
    if complete.exists():
        proof = read(complete)
        assert proof['fingerprint'] == fp
        for row in proof['captures']:
            assert sha(Path(row['receipt'])) == row['sha256']
            if full: assert sha(Path(row['video']))==row['videoSha256']
        print('Exact completed capture preserved; no rerun.', flush=True)
        return
    dest.mkdir(parents=True, exist_ok=True)
    save(dest / 'inputs.json', identity)
    worker = guard.SingleWorker(path=WORK / 'worker.json')
    worker.acquire()
    token = uuid.uuid4().hex
    lease = False
    child = None
    try:
        if reason := guard.busy_reason():
            raise RuntimeError(reason)
        guard.LEASE.parent.mkdir(parents=True, exist_ok=True)
        record = dict(protocol=guard.PROTOCOL, owner=guard.OWNER, token=token,
                      **guard.identity(), phase='reserved', child=None, fingerprint=fp, output=str(dest))
        with guard.LEASE.open('x', encoding='utf-8') as handle:
            json.dump(record, handle)
        lease = True
        worker.update(leaseToken=token)
        media=dest/('capture' if full else 'pilot')
        job = dict(output=str(media), ffmpeg=shutil.which('ffmpeg'), fingerprint=fp,
                   project=str(library.PROJECT), pilot=pilot, cuts=cuts,
                   assets=list(library.selected_assets().values()))
        if scene_revision:
            job['sceneRevision'] = scene_revision
        save(dest / 'job.json', job)
        if reason := guard.busy_reason(own_token=token):
            raise RuntimeError(reason)
        record.update(phase='launching')
        save(guard.LEASE, record)
        log = dest / 'unity.log'
        cmd = [str(EDITOR), '-batchmode', '-force-d3d11', '-job-worker-count', '2',
               '-projectPath', str(library.PROJECT), '-executeMethod',
               'Yamyam.EldenRingLibraryLessons.CausalCaptureV11.Run', '-eldenFingerprint', fp,
               '-eldenOutput', str(dest), '-logFile', str(log)]
        child = subprocess.Popen(cmd, creationflags=guard.CREATE | getattr(subprocess, 'BELOW_NORMAL_PRIORITY_CLASS', 0),
                                 env={**os.environ, 'YAMYAM_ELDEN_CAUSAL_V11_JOB': str(dest / 'job.json')})
        record.update(phase='running', child=guard.identity(child.pid))
        worker.update(child=record['child'])
        save(guard.LEASE, record)
        save(dest / 'launch.json', dict(fingerprint=fp, child=record['child'], log=str(log)))
        if child.wait():
            raise RuntimeError(f'Unity design pilot failed; inspect {log}')
        rows=[]
        for cut in cuts:
            receipt=media/cut['id']/'capture.json'
            r=read(receipt)
            assert r['fingerprint']==fp and r['pilot']==pilot and r['frames']==cut['frames']
            assert r['scene'].startswith('Assets/VideoScenes/EldenRingDevelopment36/AssetLibraryV4/ScenesCausalV11/')
            row=dict(id=cut['id'],receipt=str(receipt),sha256=sha(receipt))
            if full:
                video=receipt.parent/'unity.mp4'
                probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(video)]))
                stream=probe['streams'][0]
                assert len(probe['streams'])==1 and stream['codec_type']=='video'
                assert (stream['width'],stream['height'],stream['r_frame_rate'],int(stream['nb_read_frames']))==(950,650,'60/1',cut['frames'])
                row.update(video=str(video),videoSha256=sha(video),decodedFrames=int(stream['nb_read_frames']))
            else:
                images=sorted(receipt.parent.glob('frame-*.png'));assert len(images)==3
                row['images']=[dict(path=str(p),sha256=sha(p)) for p in images]
            rows.append(row)
        save(complete, dict(fingerprint=fp,captures=rows,stage=stage,
                            finalTimedCapture=full,visualReview='pending',finalEpisodeComplete=False))
        print(f'Native capture completed: {dest}',flush=True)
    finally:
        if child is None or child.poll() is not None:
            worker.update(child=None)
            if lease and guard.LEASE.exists():
                current=read(guard.LEASE)
                if guard.ours(current) and current['token']==token:
                    guard.LEASE.unlink()
        worker.close()

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--execute',action='store_true')
    p.add_argument('--episodes',nargs='+',type=int,default=list(READY))
    p.add_argument('--timing',type=Path)
    p.add_argument('--full',action='store_true')
    p.add_argument('--scene-revision',choices=['saved-review-20261129'])
    a=p.parse_args()
    run(a.execute,a.episodes,a.timing,a.full,a.scene_revision)
