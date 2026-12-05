"""Record saved native scenes without mistaking samples for final-video approval."""
import argparse
import hashlib
from pathlib import Path
from PIL import Image
from config import ROOT, HERE, EPISODES, load, save, sha
from unity_jobs import PROJECT, CAPTURES, source_hash

def collect(versions):
    current = {}
    stale = []
    for version in versions:
        queue_path = CAPTURES/version/'queue.json'
        queue=load(queue_path)
        source_files=[PROJECT/path for path in queue['sourceFiles']]
        if queue['sourceHash'] != source_hash(source_files):
            stale.append(dict(version=version,reason='implementation changed since this capture'))
            continue
        for job in queue['jobs']:
            receipt_path=Path(job['output'])/(job['command']+'-success.json')
            if not receipt_path.is_file(): continue
            receipt=load(receipt_path)
            assert receipt['status']=='complete' and receipt['sourceHash']==queue['sourceHash']
            assert (receipt['width'],receipt['height'],receipt['fps'])==(1920,1080,60)
            scene_file=PROJECT/receipt['scene']
            assert scene_file.is_file()
            assert receipt['sceneSha256']==sha(scene_file), 'Saved scene changed after the recorded capture'
            images=[]
            if job['command']=='preflight':
                assert receipt['completed']==len(job['sampleFrames'])
                for frame in job['sampleFrames']:
                    path=Path(job['output'])/f'frame-{frame:05}.png'
                    with Image.open(path) as im:
                        assert im.size==(1920,1080);im.verify()
                    images.append(dict(frame=frame,path=str(path),sha256=sha(path)))
            key=(job['slug'],job['cutId'])
            current[key]=dict(episode=key[0],scene=key[1],command=job['command'],
                receiptPath=str(receipt_path),receiptSha256=sha(receipt_path),
                scenePath=receipt['scene'],sceneSha256=sha(scene_file),
                sourceHash=queue['sourceHash'],images=images,
                visualInspectionPassed=False,motionInspected=False,humanReviewed=False)
    expected = {(ep, sid) for ep in EPISODES
        for sid, scene in load(HERE/ep/'unity-scene-plan.json')['scenes'].items()
        if scene.get('buildRequired', scene.get('renderer')=='Unity')}
    all_captured = expected.issubset(current)
    result=dict(stage=('all-native-scenes-sampled-motion-and-final-sync-pending' if all_captured
        else 'native-scene-capture-in-progress-not-final-video'),
        expectedSceneCount=len(expected), allSelectedScenesCaptured=all_captured,
        currentCaptures=list(current.values()),staleVersions=stale,
        capturedEpisodes=sorted({key[0] for key in current}),
        humanReview=False,integratedFinalReviewReady=False)
    save(HERE/'unity-capture-progress.json',result)
    for ep in EPISODES:
        plan_path=HERE/ep/'unity-scene-plan.json';plan=load(plan_path)
        for sid, scene in plan['scenes'].items():
            if (ep,sid) not in current and scene.get('nativeCaptureEvidence'):
                scene.pop('nativeCaptureEvidence')
                scene['captureStatus']='current-capture-evidence-pending'
        for key,entry in current.items():
            if key[0]!=ep or key[1] not in plan['scenes']: continue
            scene=plan['scenes'][key[1]]
            scene['sceneSaveStatus']='saved-in-Unity-Editor'
            scene['scenePath']=entry['scenePath']
            scene['captureStatus']='native-preflight-captured-not-motion-reviewed'
            scene['nativeCaptureEvidence']=dict(receiptPath=entry['receiptPath'],receiptSha256=entry['receiptSha256'],sceneSha256=entry['sceneSha256'],sourceHash=entry['sourceHash'])
        required=[sid for sid,scene in plan['scenes'].items()
                  if scene.get('buildRequired',scene.get('renderer')=='Unity')]
        captured=sum((ep,sid) in current for sid in required)
        plan['status']=('native-scenes-captured-motion-review-pending' if captured==len(required)
            else 'native-scenes-partially-captured-visual-review-pending' if captured
            else 'native-scene-current-capture-pending')
        save(plan_path,plan)
    print(f'{len(current)} current scene captures / {len(result["capturedEpisodes"])} episodes; stale versions {len(stale)}; no final approval')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('versions',nargs='+');collect(p.parse_args().versions)
