"""Bind DS02 only after actual native capture and motion inspection exist."""
import argparse
import copy
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from config import ROOT,HERE,load,save,sha
from render_episode import checked_inputs
from sequence import validate

def bind(promote=False):
    source=HERE/'DS02';work=HERE/'local/DS02';selection=load(work/'assembly-selection.json')
    for key,name in [('sourceReview','source-review.json'),('editBlueprint','edit-blueprint.json'),('narration','narration.json')]:
        assert selection[key+'Sha256']==sha(source/name)
    assert selection['timelineDraftSha256']==sha(work/'timeline-draft.json'), 'Timing changed; rerun DS02 prepare_assembly.'
    queue_path=Path(selection['captureQueue']);queue=load(queue_path)
    jobs={j['cutId']:j for j in queue['jobs'] if j['slug']=='DS02'}
    rows=copy.deepcopy(selection['bodySegments'])
    for row in rows:
        if row['kind']!='unity':continue
        sid=row['unitySceneId'];folder=Path(jobs[sid]['output'])
        receipt_path=folder/'render-success.json';review_path=folder/'review.json'
        receipt=load(receipt_path);review=load(review_path)
        assert receipt['status']=='complete' and receipt['command']=='render'
        assert review['motionInspected'] and review['comprehensionCheckPassed']
        assert review['captureReceiptSha256']==sha(receipt_path)
        assert review['requiredNativeRanges']==selection['requiredNativeRanges'][sid]
        movie=folder/'unity.mp4';digest=sha(movie)
        assert review['assetSha256s']==[digest]
        scene=ROOT/'unity/VideoEditing'/receipt['scene']
        row['unityCapture']={}
        for key,path in [('receipt',receipt_path),('review',review_path),('scene',scene),('queue',queue_path)]:
            row['unityCapture'][key+'Path']=str(path);row['unityCapture'][key+'Sha256']=sha(path)
        for step in row['diagramSequence']:step.update(asset=str(movie),assetSha256=digest)
    branding=load(work/'branding-inputs.json');manifest=load(work/'tts-manifest.json')
    voice=work/'voice'/(manifest['tts']['filenameStem']+'.wav')
    plan=dict(episode='DS02',stage='speech-and-evidence-timeline-reviewed',humanReviewed=False,
        narrationSha256=sha(source/'narration.json'),teachingPlanSha256=sha(source/'teaching-plan.json'),
        editBlueprintSha256=sha(source/'edit-blueprint.json'),unityScenePlanSha256=sha(source/'unity-scene-plan.json'),
        voiceSha256=sha(voice),captionAssSha256=sha(work/'captions/captions.ko.ass'),branding=branding,
        segments=[dict(scene='branding',kind='brand',frames=120,purpose='Approved two-second branding'),*rows,
                  dict(scene='membership',kind='member',frames=600,purpose='Approved silent membership ending')],
        editorialSelectionSha256=sha(work/'assembly-selection.json'),
        framing='Native whole input/action/result before labelled editorial comparison; actual-game application never claims recorded controller telemetry.',
        youtubeAuthorized=False)
    cache={};_,inputs,alignment=checked_inputs(source,work,plan,cache);validate(plan['segments'],load(source/'source-review.json'),cache)
    assert sum(r['frames']for r in rows if r['kind']=='game')==round(sum(r['frames']for r in rows)*.6)
    save(work/'editorial-binding-validation.json',dict(passed=True,inputs=inputs,alignment=alignment,promoted=promote,humanReviewed=False))
    if promote:save(work/'render-plan.json',plan)
    print('DS02 current-media binding checks passed; promoted:',promote,flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--promote',action='store_true');args=parser.parse_args();bind(args.promote)
