"""Prepare DS01's manual source and Unity intervals; never bypass capture QA."""
import copy
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from config import ROOT, HERE, load, save, sha

S=HERE/'DS01'; W=HERE/'local/DS01'; decisions=load(S/'editorial-observation-20261210.json')
draft=load(W/'timeline-draft.json'); bp=load(S/'edit-blueprint.json'); sources=load(S/'source-review.json')
assert decisions['narrationSha256']==sha(S/'narration.json')

# These observations apply to the recovered current bytes, not to an older
# encode at a missing path. ASR is a speech screen, never a claim of listening.
for key, item in sources.items():
    proofs=list((W/'editorial-20261210').glob(key+'-*-audio.json'))
    assert proofs and all(load(p)['sourceSha256']==item['sha256'] for p in proofs)
    item['useNativeAudio']=True
    item['nativeAudioReview']={
        'sourceSha256':item['sha256'],'status':'retain-synchronized-game-sound',
        'decisionBasis':'Preserve game sound from the independently recorded, rights-audited source, synchronized to the exact selected window. Mix below narration.',
        'rightsEvidence':item['recorderAndGameRights'],
        'speechScreening':[{'path':str(p),'sha256':sha(p)}for p in proofs],
        'limitations':'Speech recognition on effects/music can hallucinate. It does not prove absence of commentary or music; final human listening remains pending.',
        'humanListened':False,'finalEncodedListened':False}
save(S/'source-review.json',sources)

# The recovered Fantasy Zone interval contains hazards, not a death. The locked
# paragraph describes a general failure principle, so use the already observed
# Mario launch/fall rather than labelling a successful flight as a failure.
for b in bp['scenes']['06'].get('primaryBeats',bp['scenes']['06'].get('beats',[])):
    b.update(source='smash',window=[330,341],sourceFile=sources['smash']['file'],
        sourceSha256=sources['smash']['sha256'],actionId='DS01-06-mario-fall',
        purpose='Observe Mario being launched off-stage and the match ending; guided replay locates the failed position.',
        sourceRecoveryReviewPending=False,mediaAvailable=True)

if not bp.get('editorialRevision20261210'):
    original=copy.deepcopy(bp['scenes']['03'])
    unity=copy.deepcopy(original.get('primaryBeats',original.get('beats'))[0])
    unity['sentenceIndices']=[1,2]
    reference=copy.deepcopy(bp['scenes']['02'].get('primaryBeats',bp['scenes']['02'].get('beats'))[0])
    reference.update(sentenceIndices=[0],window=[11.5,17.05],rate=1,
        actionId='DS01-03-recall-uncontrolled-attack',
        purpose='Recall a different real attack before isolating one variable in the native Unity comparison.')
    bp['scenes']['03']['primaryBeats']=[reference,unity]
    bp['scenes']['03']['priorEditorialSelection']=original
    for sid in ['09','10','11','12']:
        for b in bp['scenes'][sid].get('primaryBeats',bp['scenes'][sid].get('beats',[])):
            b['purpose']=b['purpose'].replace('All treatments contact on frame90.','Use the actual native collision frame from the capture telemetry.')
            b.pop('recommendedHoldFrame',None)
    bp['editorialRevision20261210']={
        'narrationUnchanged':True,'basis':'Current PCM and inspected current-source frames.',
        'decisions':'editorial-observation-20261210.json',
        'nativeContactFrames':decisions['nativeUnityContactFrames'],
        'openingOverview':'Brief clearly labelled still of the already seen result, with the narrated contact/outcome/failure route.',
        'renderApproved':False}
save(S/'edit-blueprint.json',bp)

# Author the overview as a screenshot plus native text/shape layout. This is a
# planned explanation UI, not a fabricated gameplay frame or borrowed slide.
from PIL import Image,ImageDraw,ImageFont
from io import BytesIO
raw=subprocess.run(['ffmpeg','-v','error','-threads','2','-ss','109','-i',sources['smash']['file'],
    '-frames:v','1','-vf','scale=1920:880:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=1920:1080:(ow-iw)/2:12:color=0x0a110d',
    '-f','image2pipe','-vcodec','png','-threads','2','-'],check=True,capture_output=True).stdout
im=Image.open(BytesIO(raw)).convert('RGB');d=ImageDraw.Draw(im)
bold=lambda n:ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
regular=lambda n:ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',n)
d.rectangle((40,580,1880,900),fill='#0a110d')
d.text((90,600),'이번 영상의 흐름',font=bold(40),fill='#f2d786')
for x,title,detail,color in [(90,'타격','접촉한 순간','#7dcfc4'),(690,'승리','끝난 결과','#f2d786'),(1290,'실패','맞은 위치','#ec9585')]:
    d.line((x,675,x+490,675),fill=color,width=5)
    d.text((x,700),title,font=bold(48),fill=color)
    d.text((x,778),detail,font=regular(38),fill='#f5f4ec')
plate=W/'editorial-20261210/opening-overview.png';im.save(plate)

def play(a,b,purpose):return dict(mode='play',startFrame=a,endFrame=b,frames=b-a,rate=1,purpose=purpose)
def hold(frame,frames,purpose):return dict(mode='hold',startFrame=frame,frames=frames,rate=1,purpose=purpose)
plans={
 '03':[play(0,360,'First intact native swing, identical contact in both lanes.'),
        hold(115,270,'Compare the visibly lowered left blade with the right blade still touching the target; clearly labelled editorial still.'),
       play(0,360,'The narration explicitly requests a second observation of contact duration.')],
 '08':[play(0,360,'Show collision, disappearance and return once.'),
       hold(176,849,'Compare the retained terrain with missing terrain at the same observed explosion state.'),
       play(150,360,'Revisit the connection from the ship position to the explosion and next state.')],
 '14':[play(0,360,'Recap all four treatments in one synchronized native pass.'),
       hold(210,264,'Read the distinct contact/aftermath treatments during the narrated conclusion.')],
}
for sid,freeze in [('09',176),('10',166),('11',166),('12',215)]:
    first,second,last=[b['draftTiming']['frames'] for b in draft['scenes'][sid]['beats']]
    if first>=360:
        first_steps=[play(0,360,'Intact normal-speed comparison.'),hold(freeze,first-360,'Read the difference already observed.')]
        second_steps=[hold(freeze,second,'Labelled state comparison while explaining the contact or aftermath.')]
    else:
        first_steps=[play(0,first,'Begin the normal-speed action while introducing its condition.')]
        # Across the sentence boundary, finish the SAME continuous native pass.
        remaining=360-first
        second_steps=[play(first,360,'Finish the uninterrupted native action before any hold.'),
                      hold(freeze,second-remaining,'Labelled comparison of the already seen contact/aftermath state.')]
    replay_start=156 if sid in ('09','12') else 150
    tail=360-replay_start
    last_steps=[play(replay_start,360,'One targeted re-observation of contact through the return to movement.'),
                hold(215 if sid=='12' else 300,last-tail,'Read the resulting difference while the narrator connects cause and outcome.')]
    plans[sid]=[first_steps,second_steps,last_steps]

labels={'smash':'대난투 스매시브라더스 얼티밋','sf6':'스트리트 파이터 6','fantasy':'판타지 존'}
rows=[]
for sid in draft['sceneOrder']:
    for i,row in enumerate(decisions['scenes'][sid]):
        r=copy.deepcopy(row);r['scene']=sid
        if r['kind']=='game':
            r['label']=labels[r['source']]
            if sid=='06':r['label']='마리오의 추락 · 실패 결과'
            if r['rate']==1:current_action=f'DS01-{sid}-action-{i}'
            r['actionId']=current_action;r['nativeActionId']=current_action
            if r['rate']!=1:r['slowDetail']=r['purpose']
            if r['source']=='smash' and r['rate']!=1:
                r['marks']=[['smash',107.05,107.5,750,245,430,575]] if r['offset']<108 else []
            if r['source']=='sf6' and r['rate']!=1:
                r['marks']=[['sf6',13.4,13.65,500,310,570,510]]
            rows.append(r)
        elif r['kind']=='plate':
            r.update(reviewedPlate=str(plate),plateSha256=sha(plate),classification='observed-game-frame-explanation',
                     observedSource={'source':'smash','sourceFrame':6540,'sourceSha256':sources['smash']['sha256']})
            rows.append(r)
        elif sid in ('09','10','11','12'):
            for bi,steps in enumerate(plans[sid]):
                row2=copy.deepcopy(r);row2.update(blueprintIndex=bi,frames=sum(s['frames']for s in steps),diagramSequence=steps)
                rows.append(row2)
        else:
            r.update(blueprintIndex=1 if sid=='03' else 0,diagramSequence=plans[sid]);rows.append(r)
assert sum(r['frames']for r in rows)==draft['clock']['bodyFrames']
assert sum(r['frames']for r in rows if r['kind']=='game')==draft['ratioReview']['targetGameFrames']
for r in rows:
    if r['kind']=='unity':
        assert sum(s['frames']for s in r['diagramSequence'])==r['frames'],r['scene']
        scene_blueprint=load(S/'edit-blueprint.json')['scenes'][r['scene']]
        beat=scene_blueprint.get('primaryBeats',scene_blueprint['beats'])[r['blueprintIndex']]
        assert beat['kind']=='unity'
        r['sentenceIndices']=beat['sentenceIndices']
        r['actionId']=beat['actionId']
        r['nativeCanvasInset']={'width':1728,'height':972,'x':96,'y':12}
save(W/'assembly-selection.json',dict(episode='DS01',stage='await-native-capture-review',renderAuthorized=False,
    sourceReviewSha256=sha(S/'source-review.json'),editBlueprintSha256=sha(S/'edit-blueprint.json'),
    narrationSha256=sha(S/'narration.json'),bodySegments=rows,
    captureQueue='D:/YamyamProduction/design-specifics-18-teaching-v2/unity-captures/native-render-ds01-20261210/queue.json',
    requiredNativeRanges={sid:[{'startFrame':0,'endFrame':330,'purpose':'Whole native approach, contact, response and return before a still.'}]for sid in plans},
    calloutEvidence=[str(W/'editorial-20261210'/name)for name in ['smash-107.2-fit.png','sf6-13.5-fit.png']],
    pending=['Actual native render motion review','Full final crop/caption and sound check'],humanReviewed=False))
print('Prepared',len(rows),'source-timed segments; native capture review is still required.',flush=True)
