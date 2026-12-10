"""Bind DS01's planned edit to inspected native captures, then validate it."""
import argparse
import copy
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from config import ROOT,HERE,load,save,sha
from render_episode import checked_inputs
from sequence import validate

parser=argparse.ArgumentParser();parser.add_argument('--promote',action='store_true');args=parser.parse_args()
S=HERE/'DS01';W=HERE/'local/DS01';selection=load(W/'assembly-selection.json')
assert selection['sourceReviewSha256']==sha(S/'source-review.json')
assert selection['editBlueprintSha256']==sha(S/'edit-blueprint.json')
assert selection['narrationSha256']==sha(S/'narration.json')
queue_path=Path(selection['captureQueue']);queue=load(queue_path)
jobs={j['cutId']:j for j in queue['jobs'] if j['slug']=='DS01'}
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
        row['unityCapture'][key+'Path']=str(path)
        row['unityCapture'][key+'Sha256']=sha(path)
    for step in row['diagramSequence']:
        step.update(asset=str(movie),assetSha256=digest)
    row.pop('sourceSha256',None)

branding=load(W/'branding-inputs.json');manifest=load(W/'tts-manifest.json')
voice=W/'voice'/(manifest['tts']['filenameStem']+'.wav')
plan=dict(episode='DS01',stage='speech-and-evidence-timeline-reviewed',humanReviewed=False,
    narrationSha256=sha(S/'narration.json'),teachingPlanSha256=sha(S/'teaching-plan.json'),
    editBlueprintSha256=sha(S/'edit-blueprint.json'),unityScenePlanSha256=sha(S/'unity-scene-plan.json'),
    voiceSha256=sha(voice),captionAssSha256=sha(W/'captions/captions.ko.ass'),branding=branding,
    segments=[dict(scene='branding',kind='brand',frames=120,purpose='Approved two-second branding'),*rows,
              dict(scene='membership',kind='member',frames=600,purpose='Approved silent membership ending')],
    editorialSelectionSha256=sha(W/'assembly-selection.json'),
    framing='Native full action first; labelled editorial replay or still only after the event has been seen.',
    youtubeAuthorized=False)
cache={};_,inputs,alignment=checked_inputs(S,W,plan,cache);validate(plan['segments'],load(S/'source-review.json'),cache)
assert sum(r['frames']for r in rows if r['kind']=='game')==round(sum(r['frames']for r in rows)*.6)
save(W/'editorial-binding-validation.json',dict(passed=True,inputs=inputs,alignment=alignment,
    promoted=args.promote,humanReviewed=False))
if args.promote:save(W/'render-plan.json',plan)
print('Current-media native/caption/speech checks passed; promoted:',args.promote,flush=True)
