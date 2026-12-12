"""Author DS02's measured edit; do not launch GPU work or approve a capture.

Run again after the short conclusion retake and its caption/timing rebuild.
All scene boundaries are read from the current PCM/ASR draft. Only the opening
overview's already planned reveal may move within its narrated overview phrase.
"""
import argparse
import copy
import io
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from config import HERE, ROOT, FPS, load, save, sha
from detail_plates_01_06 import board, txt, arrow, actor, GOLD, TEAL, CORAL, LINE, PANEL, MUTED
from PIL import Image, ImageDraw

S=HERE/'DS02'; W=HERE/'local/DS02'
LABELS={'sonic':'소닉 오리진스', 'celeste':'셀레스트', 'smash':'대난투 스매시브라더스 얼티밋'}

def prepare(queue):
    draft=load(W/'timeline-draft.json'); bp=load(S/'edit-blueprint.json'); registry=load(S/'source-review.json')
    narration=load(S/'narration.json'); observed=load(S/'editorial-observation-20261211.json')
    inputs={str(p):sha(p) for p in [S/'narration.json',W/'captions/captions.json',W/'captions/caption-alignment.json']}
    # Refuse stale timing after a retake, without regenerating or touching PCM.
    for entry in draft['inputs']:
        if entry['path'] in inputs: assert inputs[entry['path']]==entry['sha256'], 'Rebuild timing_draft after the conclusion retake.'
    assert draft['voiceSha256']==sha(W/'voice'/(load(W/'tts-manifest.json')['tts']['filenameStem']+'.wav'))
    assert bp['narrationSha256']==sha(S/'narration.json')
    for key,item in registry.items():
        assert observed['sources'][key]['sha256']==item['sha256']
        proofs=list((W/'source-audio').glob(key+'-*.json'))
        assert proofs and all(load(p)['sourceSha256']==item['sha256'] for p in proofs)
        item['useNativeAudio']=True
        item['nativeAudioReview']={
            'sourceSha256':item['sha256'],'status':'retain-synchronized-game-sound',
            'decisionBasis':'Retain synchronized original game audio from the rights-audited recording below narration, including narrated game effects. No isolated music reuse.',
            'rightsEvidence':item.get('recorderAndGameRights',{'recorder':item['recorderCredit'],'references':item['rights']}),
            'speechScreening':[{'path':str(p),'sha256':sha(p)}for p in proofs],
            'limitations':'ASR on music/effects may hallucinate speech. This is not proof of absent commentary or a claim of human listening. Review the final mix separately.',
            'humanListened':False,'finalEncodedListened':False}
    save(S/'source-review.json',registry)

    scenes=draft['scenes']
    def length(sid):a,b=scenes[sid]['frameRange'];return b-a
    def start(sid, sentence):return scenes[sid]['sentences'][sentence]['startFrame']
    def relative(sid,sentence):return start(sid,sentence)-scenes[sid]['frameRange'][0]
    def game(sid,key,offset,frames,rate,purpose,action=None):
        assert isinstance(frames,int) and frames>0
        end=offset+frames/FPS*rate
        assert any(a<=offset and end<=b+.001 for a,b,*_ in registry[key]['verifiedWindows']), (sid,key,offset,end)
        action=action or f'DS02-{sid}-{key}'
        row=dict(scene=sid,kind='game',source=key,offset=offset,frames=frames,rate=rate,purpose=purpose,
                 sourceSha256=registry[key]['sha256'],label=LABELS[key],actionId=action,nativeActionId=action)
        if rate!=1:row['slowDetail']=purpose
        return row
    def play(a,b,purpose):return dict(mode='play',startFrame=a,endFrame=b,frames=b-a,rate=1,purpose=purpose)
    def hold(frame,n,purpose):return dict(mode='hold',startFrame=frame,frames=n,rate=1,purpose=purpose)
    def native(sid,bi,frames,steps):
        assert all(s['frames']>0 for s in steps) and sum(s['frames']for s in steps)==frames
        beat=bp['scenes'][sid].get('primaryBeats',bp['scenes'][sid]['beats'])[bi]
        assert beat['kind']=='unity'
        return dict(scene=sid,kind='unity',unitySceneId=sid,blueprintIndex=bi,
                    sentenceIndices=beat['sentenceIndices'],actionId=beat['actionId'],frames=frames,
                    purpose=beat['purpose'],diagramSequence=steps,
                    nativeCanvasInset={'width':1728,'height':972,'x':96,'y':12})
    def replace(sid,beats):
        spec=bp['scenes'][sid]
        if 'preEditorial20261211' not in spec:spec['preEditorial20261211']=copy.deepcopy(spec.get('primaryBeats',spec['beats']))
        spec['primaryBeats']=beats
    def old(sid,index=0):
        spec=bp['scenes'][sid]
        return copy.deepcopy(spec.get('preEditorial20261211',spec.get('primaryBeats',spec['beats']))[index])
    def gamebeat(sid,key,indices,window,purpose,action=None):
        return dict(kind='game',source=key,sentenceIndices=indices,window=window,rate=1,
                    sourceFile=registry[key]['file'],sourceSha256=registry[key]['sha256'],
                    actionId=action or f'DS02-{sid}-{key}',purpose=purpose,sourceRole='context',
                    sourceRecoveryReviewPending=False,retailMeasurement=False)

    # Hardware force is a separate first-use concept, not an input-delay demo.
    plate_dir=W/'editorial-20261211';plate_dir.mkdir(exist_ok=True)
    im,d=board('버튼 자체의 저항과 화면의 반응', '힘의 방향을 단순화한 개념도')
    txt(d,'적응형 트리거 · L2 / R2',480,255,46,GOLD,'mm')
    txt(d,'화면 속 움직임',1435,255,46,TEAL,'mm')
    d.rounded_rectangle((130,320,845,725),28,fill=PANEL,outline=LINE,width=4)
    d.rounded_rectangle((1100,320,1815,725),28,fill=PANEL,outline=TEAL,width=4)
    # Symbolic trigger lever and opposing forces, not an invented cutaway.
    d.line((300,590,670,590),fill=LINE,width=15)
    d.ellipse((310,565,360,615),fill=GOLD)
    d.line((337,590,650,450),fill=GOLD,width=24)
    arrow(d,(615,350),(615,450),CORAL,12)
    arrow(d,(535,650),(535,515),GOLD,12)
    txt(d,'누르는 힘',750,390,32,CORAL,'mm');txt(d,'되미는 저항',660,662,32,GOLD,'mm')
    actor(d,1290,555,TEAL);arrow(d,(1375,520),(1660,520),TEAL)
    txt(d,'손가락에 전달되는 물리적 힘',480,790,38,GOLD,'mm')
    txt(d,'누른 뒤 화면에서 확인하는 변화',1435,790,38,TEAL,'mm')
    trigger=plate_dir/'trigger-force.png';im.save(trigger)
    trigger_beat=dict(kind='plate',sentenceIndices=[0],actionId='DS02-02-physical-trigger',
       purpose='Distinguish physical trigger resistance from visible response; self-authored simplified force diagram.',
       classification='original-principle-diagram',assetPath=str(trigger),sha256=sha(trigger),
       evidence='https://www.playstation.com/en-us/accessories/dualsense-wireless-controller/')
    b=old('02',1);b['sentenceIndices']=[1]
    replace('02',[trigger_beat,b,gamebeat('02','smash',[2],[193.5,218.5],
        'Recall actual differences in visible motion, not a measured hardware/input experiment.')])
    b=old('05');b['sentenceIndices']=[1,2]
    replace('05',[gamebeat('05','sonic',[0],[19.5,33],
        'Bridge from the already observed continuous travel into acceleration/deceleration; no internal input measurements.'),b])
    b=old('09');b['sentenceIndices']=[0,1]
    replace('09',[b,gamebeat('09','celeste',[2],[80.2,103],
        'Apply the feedback principle to already observed landings and the following movement; do not infer recorded button timing.')])
    replace('13',[gamebeat('13','smash',[0,1],[200,218.5],
        'Narrated recap over the earlier game exchange, with movement/response/input criteria recalled as design concepts.')])

    # The actual spoken game-name onset determines the Sonic/Celeste handoff.
    alignment=load(W/'captions/caption-alignment.json')
    p=next(p for p in alignment['paragraphs'] if str(p['scene'])=='01')
    asr_path=ROOT/p['asrFile'];asr=load(asr_path)
    assert sha(asr_path)==p['asrSha256']
    anchors=[(i,w)for i,w in enumerate(asr['words']) if '셀레스트의' in w['text']]
    assert len(anchors)==1
    wi,anchor=anchors[0];switch=round((p['originSeconds']+anchor['timestamp'][0])*FPS)
    assert start('01',1)<switch<scenes['01']['sentences'][1]['endFrameExclusive']
    game_added=(length('02')-relative('02',2))+relative('05',1)+(length('09')-relative('09',2))+length('13')
    # Existing game-only scene durations remain intact. The independent opening
    # still becomes the narrated overview after a complete first platform action.
    base_game=sum(length(s)for s in ['01','04','06','10'])+length('12')-relative('12',2)
    overview_frames=385  # Reviewed DS02 plate after the platform landing
    target=base_game+game_added-overview_frames
    overview_start=scenes['01']['frameRange'][1]-overview_frames
    assert 300<=overview_frames<=510, 'Changed voice requires an editorial revisit, never automatic padding.'
    assert start('01',2)<=overview_start<=start('01',2)+90, 'Overview reveal must stay inside its introduction.'
    celeste_frames=overview_start-switch
    assert celeste_frames>=240, 'Keep the actual first platform action visible before overview.'
    source_frame=240  # Observed 4.0s platform arrival, already shown in the native opening.
    raw=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-ss',str(source_frame/FPS),'-i',registry['celeste']['file'],
       '-frames:v','1','-vf','scale=1244:700:force_original_aspect_ratio=decrease','-f','image2pipe','-vcodec','png','-threads','1','-'],
       creationflags=subprocess.CREATE_NO_WINDOW)
    im,d=board('입력 → 화면의 반응 → 다음 입력', '이번 영상의 흐름 · 방금 본 장면')
    still=Image.open(io.BytesIO(raw)).convert('RGB');im.paste(still,(70,200))
    d=ImageDraw.Draw(im)
    for y,title,detail,color in [(250,'이동과 멈춤','얼마나 가고 어디서 멈추나',TEAL),(445,'응답 시점','누른 뒤 언제 보이나',GOLD),(640,'입력 기준','어느 입력부터 움직이나',CORAL)]:
        txt(d,title,1390,y,42,color);txt(d,detail,1390,y+64,27,MUTED)
    overview=plate_dir/'opening-overview.png';im.save(overview)
    replace('01',[gamebeat('01','sonic',[0,1],[5.2,16], 'Keep Sonic visible through his spoken name before the measured Celeste handoff.'),
                  gamebeat('01','celeste',[2],[2.5,17.8], 'Observe departure and the next platform before the named overview.')])
    # The opening has a within-sentence game transition; primary sentence roles
    # remain conceptual, while the exact reviewed ASR handoff is recorded below.
    bp['scenes']['01']['withinSentenceHandoff']={'sentenceIndex':1,'phrase':'셀레스트의','asrFile':str(asr_path),
        'asrSha256':sha(asr_path),'asrWordIndex':wi,'absoluteFrame':switch,'from':'sonic','to':'celeste'}
    bp['editorialRevision20261211']={'narrationUnchanged':True,'renderApproved':False,
        'reason':'Separate hardware force, preserve whole native input tests, add guided actual-game application and an illustrated opening.',
        'sourceObservation':'editorial-observation-20261211.json','knownNativeCautions':{
            '08':'Current code shows motion at15Hz versus60Hz; the later6Hz setting occurs after motion stops. Do not claim a moving6Hz or irregular-cadence demonstration.',
            '09':'Must include both passes through8seconds; right input releases at7.25 vs left7.8.'}}
    save(S/'edit-blueprint.json',bp)

    rows=[]
    def add(*items):rows.extend(items)
    add(game('01','sonic',5.2,switch-120,1,'Observe slopes while Sonic is named.'),
        game('01','celeste',2.5,celeste_frames,1,'Observe Madeline leaving the floor and reaching the next platform.'),
        dict(scene='01',kind='plate',frames=overview_frames,reviewedPlate=str(overview),plateSha256=sha(overview),
             classification='observed-game-frame-explanation',source='celeste',sourceFrame=source_frame,
             observedSource={'source':'celeste','sourceFrame':source_frame,'sourceSha256':registry['celeste']['sha256']},
             purpose='Read the input/response/next-input overview on the just-observed frame, counted as explanation.'))
    p0=relative('02',1);p1=relative('02',2)-p0
    add(dict(scene='02',kind='plate',frames=p0,reviewedPlate=str(trigger),plateSha256=sha(trigger),
             classification='original-principle-diagram',purpose=trigger_beat['purpose']),
        native('02',1,p1,[play(0,240,'One complete input-on, delayed response, input-off and stop.'),
            hold(210,p1-240,'Compare the input strip with the right actor still completing its response.')]),
        game('02','smash',193.5,length('02')-relative('02',2),1,'Visible movement and poses illustrate when/how far/how a game responds; no controller log is inferred.'))
    n=length('03');a=relative('03',2)
    add(native('03',0,n,[play(0,240,'Both lanes complete the same input interval at native speed.'),
        hold(197,a-240,'Read the two distances immediately before simultaneous release.'),
        play(60,240,'Re-observe the matched start/input strip while the narration names the controlled comparison.'),
        hold(220,n-a-180,'Read the final distances produced by that same input interval.')]))
    # Native whole traversal precedes detailed replay. No change of source rate
    # is made simply to fill a paragraph, and all replay ranges are seen first.
    first=relative('04',3);remaining=length('04')-first
    add(game('04','sonic',19.5,first,1,'Continuous slopes, loop and return to ground before detailed observation.'),
        game('04','sonic',19.5,remaining,.5,'Follow the passing terrain and changing travel rhythm in the already-seen traversal.'))
    first=relative('05',1);remaining=length('05')-first
    add(game('05','sonic',19.5,first,1,'Recall continuous travel before isolating the deceleration rule.'),
        native('05',1,remaining,[play(0,300,'Same release at3.3 seconds; retain both full stops by4.3seconds.'),
            hold(258,remaining-420,'Read the different final positions before revisiting release.'),
            play(180,300,'Re-observe the release and complete deceleration once.')]))
    first=relative('06',3);native_frames=min(first,1368)
    add(game('06','celeste',80.2,native_frames,1,'Full first-chapter sequence through successive platforms, walls and room transitions.'))
    # The small remainder introduces a guided re-observation, not a frozen game.
    if first>native_frames:add(game('06','celeste',80.2,first-native_frames,1,'Begin the same departure again as the paragraph closes.'))
    remaining=length('06')-first
    add(game('06','celeste',80.2,remaining,.5,'Follow one landing into the next movement; native room changes remain visible.'))
    n=length('07');a=relative('07',2)
    add(native('07',0,n,[play(0,240,'Same speed; input strip and response differ only in start/end delay.'),
        hold(102,a-240,'At the same input time, one actor has begun while the delayed actor waits.'),
        play(75,240,'Re-observe activation and release with the same movement speed.'),
        hold(210,n-a-165,'Read pending input-release response separately from movement speed.')]))
    n0=relative('08',1);n1=relative('08',2)-n0;n2=length('08')-n0-n1
    add(native('08',0,n0,[play(0,240,'Observe the full moving interval at60Hz versus15Hz display, with identical simulation.'),hold(103,n0-240,'Read the displayed timestamp difference.')]),
        native('08',1,n1,[hold(103,n1-150,'Compare each lane’s displayed timestamp and position, an explicitly labelled still.'),play(90,240,'Re-observe the discrete15Hz display steps during native motion.')]),
        native('08',2,n2,[hold(103,n2,'Read the display-clock difference; do not imply this measures total input latency.')]))
    n=relative('09',2)
    add(native('09',0,n,[play(0,510,'First approach, reset at6s, then the result-guided earlier release through both final stops.'),
                        hold(480,n-510,'Read the changed second stop before applying the feedback idea to the game.')]),
        game('09','celeste',80.2,length('09')-n,1,'Observe the landing and following departure as the feedback principle is summarized.'))
    first=relative('10',3);remaining=length('10')-first
    add(game('10','smash',193.5,first,1,'Complete exchange before following individual characters.'),
        game('10','smash',196,remaining,.5,'Follow Mario and Bowser across the already observed approach, attack and return; no measured input/weight claim.'))
    n=length('11')
    add(native('11',0,n,[play(0,390,'Neutral jitter, slow stick ramp, full tilt and release are all shown.'),
                        hold(90,n-600,'Read the deadzone rejecting the neutral signal already observed.'),
                        play(120,330,'Re-observe the gradual tilt passing each threshold.')]))
    first=relative('12',2);bridge_start=relative('12',3)
    add(native('12',0,first,[play(0,390,'Compare small/large deadzones over neutral, slow tilt and full tilt.'),
                           hold(210,first-390,'Read the threshold difference after the full test.')]),
        game('12','sonic',5.2,bridge_start-first,1,'Recall continuous travel and the next action.'))
    remaining=length('12')-bridge_start;normal=798
    assert remaining>normal+120
    r=game('12','celeste',52,normal,1,'Retain bridge collapse, the game’s own DASH tutorial pause, dash and safe landing.')
    r['label']='셀레스트 · 중간 DASH 안내는 게임 내 연출'
    add(r,game('12','celeste',52,remaining-normal,.25,'Follow the falling floor blocks and the remaining bridge before the last gap; the native tutorial-pause window is excluded from this replay.'))
    assert 52+(remaining-normal)/FPS*.25<=55.5, 'A longer conclusion needs a newly reviewed continuation, not a slow tutorial hold.'
    r=game('13','smash',200,length('13'),1,'Recap movement, visible response and input criteria over the already introduced game.');r['label']='핵심 정리 · 이동과 멈춤 / 응답 / 입력 기준';add(r)
    # The fixed box encloses the first pillar's landing surface in a stable
    # room; it is removed before the subsequent camera transition.
    for row in rows:
        if row['scene']=='06' and row['kind']=='game' and row['rate']==.5:
            row['marks']=[['celeste',81.7,82.2,810,280,280,180]]
    for sid in draft['sceneOrder']:assert sum(r['frames']for r in rows if r['scene']==sid)==length(sid),sid
    assert sum(r['frames']for r in rows if r['kind']=='game')==target
    required={'02':240,'03':240,'05':300,'07':240,'08':240,'09':510,'11':390,'12':390}
    save(W/'assembly-selection.json',dict(episode='DS02',stage='await-native-capture-and-conclusion-retake-review',renderAuthorized=False,
        sourceReviewSha256=sha(S/'source-review.json'),editBlueprintSha256=sha(S/'edit-blueprint.json'),
        narrationSha256=sha(S/'narration.json'),timelineDraftSha256=sha(W/'timeline-draft.json'),bodySegments=rows,
        captureQueue=str(queue),requiredNativeRanges={sid:[{'startFrame':0,'endFrame':end,'purpose':'Retain complete input/action/result before an editorial hold.'}]for sid,end in required.items()},
        ratio={'bodyFrames':draft['clock']['bodyFrames'],'gameFrames':target,'explanationFrames':draft['clock']['bodyFrames']-target,'overviewFrames':overview_frames},
        openingHandoff=bp['scenes']['01']['withinSentenceHandoff'],
        calloutEvidence=[str(plate_dir/f'celeste-{t}-fit.png')for t in [81.7,82,82.2]],
        calloutMeaning='Editorial attention guide around the observed arrival surface; no collision bounds or controller telemetry claim.',
        pending=['Root conclusion retake if still required, then captions/timing and rerun this preparation.',
                 'Native full capture and sampled motion/telemetry review; proposed hold frames require visible verification.',
                 'Final caption/crop/audio review.'],humanReviewed=False))
    for path,digest in inputs.items():assert sha(path)==digest, 'Voice/captions changed while preparing edit.'
    print('DS02 prepared',len(rows),'segments; ratio',target,'/',draft['clock']['bodyFrames'],'overview',overview_frames,'frames; no render approval')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--queue',required=True);a=p.parse_args();prepare(Path(a.queue))
