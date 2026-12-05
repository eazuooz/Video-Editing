"""Sentence-matched editing draft; does not mutate narration or invent timing."""
import re
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from config import HERE, ROOT, paths, load, save, sha


def sentences(scene):
    return re.split(r'(?<=[.!?])\s+',' '.join(scene['lines']))


def native(ep,sid,indices,source=None,window=None,purpose=None,focus=None,rate=1,reobserve=False,ref_index=0):
    row=PLANS[ep]['scenes'][sid]
    if source is None:
        ref=row['sourceWindowRefs'][ref_index];source=ref['source'];window=window or [ref['start'],ref['end']]
    else:
        ref=next((r for r in row['sourceWindowRefs'] if r['source']==source),{})
    source_row=load(HERE/ep/'source-review.json')[source]
    verified=source_row.get('verifiedWindows',[])
    assert any(float(w[0])<=window[0]+.001 and float(w[1])>=window[1]-.001 for w in verified),(ep,sid,source,window)
    return {'sentenceIndices':indices,'kind':'game','source':source,'window':window,'rate':rate,
      'actionId':f'{ep}-{source}-{window[0]}-{window[1]}',
      'purpose':purpose or row['diagramConcept']['title'],
      'annotationFocus':focus or row['visualIntent'],
      'sourceRole':ref.get('role','matched'),'sourceFile':source_row['file'],'sourceSha256':source_row['sha256'],
      'sourceEvidence':'source-review.json verifiedWindows; original lesson footage excluded.',
      'presentation':'guided-reobservation' if reobserve else 'native-complete-action',
      'visiblePlaybackLabel':('재관찰 · 0.5배' if rate==.5 else '재관찰') if reobserve else None,
      'annotationCoordinates':'Set only after inspecting this exact final crop; no guessed tracking coordinates.',
      'trimPolicy':'Retain start/action/result of one relevant action; cue its spoken observation. No loop or whole-clip speed stretch.'}


def diagram(ep,sid,indices,purpose=None,hold=None,asset=None):
    row=PLANS[ep]['scenes'][sid];a=asset or row.get('diagramAsset')
    assert a,(ep,sid,'missing diagram asset')
    b={'sentenceIndices':indices,'kind':'diagram','rate':1,
       'actionId':f'{ep}-{sid}-principle','purpose':purpose or row['diagramConcept']['title'],
       'annotationFocus':row['diagramConcept'],'holdPurpose':hold or 'Pause the specific labelled relationship after the single native demonstration; do not blindly hold a blank final frame.',
       'nativeFirst':True,'automaticRepeat':False,'retailMeasurement':False}
    if 'path' in a:
        p=Path(a['path']);p=p if p.is_absolute() else ROOT/p
        assert p.exists(),str(p)
        b.update(assetPath=str(p),assetFrame=a.get('startFrame',0),assetEndFrame=a.get('endFrame'),
                 recommendedHoldFrame=a.get('holdFrame'),holdImagePath=a.get('holdImagePath'))
    else:
        b.update(assetPath=str(ROOT/a['module']),proceduralKey=a['proceduralKey'],
          assetFrame=0,implementation='Render the existing procedural module; select a complete native pass before any purposeful hold.')
    return b


def plate(ep,sid,indices,stage=0,purpose=None,summary=False):
    _,work,_=paths(ep)
    p=work/'summary/recap.png' if summary else work/'details'/f'{sid}-{stage}.png'
    assert p.exists(),str(p)
    return {'sentenceIndices':indices,'kind':'plate','assetPath':str(p),'assetFrame':0,
      'actionId':f'{ep}-{sid}-'+('recap' if summary else f'state-{stage}'),
      'purpose':purpose or PLANS[ep]['scenes'][sid]['diagramConcept']['title'],
      'holdPurpose':'Keep the illustrated relationship visible as the matching sentence is spoken; highlight only the named objects.',
      'retailMeasurement':False,'sha256':sha(p)}


PLANS={f'DS{i:02d}':load(HERE/f'DS{i:02d}'/'teaching-plan.json') for i in range(1,7)}
NARR={ep:load(HERE/ep/'narration.json') for ep in PLANS}
ROWS={ep:{s['id']:s for s in narr['scenes']} for ep,narr in NARR.items()}
EDITS={}


def setbeats(ep,sid,*beats,constraints=()):
    EDITS[(ep,sid)]={'beats':list(beats),'constraints':list(constraints)}


def defaults():
    for ep,narr in NARR.items():
        _,work,_=paths(ep)
        detail=load(work/'details/manifest.json')['scenes'] if (work/'details/manifest.json').exists() else {}
        for s in narr['scenes']:
            sid=s['id'];row=PLANS[ep]['scenes'][sid];count=len(sentences(s));ids=list(range(count))
            if row.get('summary') or sid==narr['scenes'][-1]['id']:
                setbeats(ep,sid,plate(ep,sid,ids,summary=True),constraints=['Preserve the narrated ten-second conclusion; actual duration follows the locked voice. Do not add silent padding.'])
            elif sid in detail and row.get('preferredPresentation')!='gameplay':
                assets=detail[sid]['assets'];beats=[]
                for j,a in enumerate(assets):
                    start=j if len(assets)==count else min(j,count-1)
                    end=start+1 if j<len(assets)-1 else count
                    beats.append(plate(ep,sid,list(range(start,end)),j))
                setbeats(ep,sid,*beats)
            elif row.get('sourceWindowRefs'):
                if count>4:
                    setbeats(ep,sid,native(ep,sid,[0,1,2],purpose='First observe the complete native action under its introductory explanation.'),
                      native(ep,sid,list(range(3,count)),purpose='Guided re-observation of the specifically named relationship; preserve causal continuation.',reobserve=True),
                      constraints=['Use each pass once with a different narrated observation target. If TTS exceeds both purposeful passes, record the shortfall; no fill loop.'])
                else:
                    setbeats(ep,sid,native(ep,sid,ids),constraints=['One complete native action first. Extend only within the verified window; no game frame manipulation presented as original mechanics.'])
            else:
                setbeats(ep,sid,diagram(ep,sid,ids))


def overrides():
    e='DS01'
    setbeats(e,'02',native(e,'02',[0],window=[11.5,17],purpose='Juri receives JP’s purple counter near source13 seconds; preserve the lead-in and return.',focus='Juri receiving the counter, then separating'),
       native(e,'02',[1,2],window=[11.5,17],rate=.5,reobserve=True,purpose='Read the contact pose, reaction and resumed movement; explicitly mark the editorial slow replay.'),
       constraints=['Source8–11 shows Juri attacking, not receiving a hit. First spoken observation must cue the verified counter near13s. Exact contact frame awaits the final crop/voice review.'])
    setbeats(e,'05',native(e,'05',[0,1],purpose='Follow the boss through its disappearance near105 seconds and the resulting coins.'),
       native(e,'05',[2],purpose='Use the same native disappearance/result as context for a design option, not as proof of added freeze or brightness processing.',reobserve=True),
       constraints=['Do not fabricate a native screen flash/hit-stop in Fantasy Zone; the sentence describes a possible design treatment.'])
    setbeats(e,'06',native(e,'06',[0,1,2],purpose='Context of hazards and continuing navigation; the general failure explanation is not a claim that this clip contains a verified death.'),
       constraints=['No exact player-death moment is verified in this context window. Do not label an ordinary enemy hit as the player dying. Use scene08 explanatory location model if an explicit failure freeze is needed.'])
    setbeats(e,'07',native(e,'07',[0,1],purpose='Follow the ship’s full native navigation first.'),
       native(e,'07',[2],purpose='Re-observe incoming hazards ahead of the same ship; retain the terrain as reference.',reobserve=True))
    for sid in ['09','10','11','12']:
        a=PLANS[e]['scenes'][sid]['diagramAsset']
        hold=Path(a['holdImagePath']);hold=hold if hold.is_absolute() else ROOT/hold
        setbeats(e,sid,diagram(e,sid,[0],purpose='Play the synchronized comparison once, native6s. All treatments contact on frame90.'),
          {'sentenceIndices':[1],'kind':'plate','assetPath':str(hold),'assetFrame':0,'actionId':f'{e}-{sid}-contact-explanation',
           'purpose':'Read the visible contact/explosion difference in the labelled static comparison.', 'holdPurpose':'Hold the verified explanatory frame; it is explicitly labelled 정지 화면.'},
          diagram(e,sid,[2],purpose='One targeted re-observation of the continued explosion and return; skip the approach already established.',
                  asset={**a,'startFrame':90,'endFrame':360}),
          constraints=['The six-second native pass must precede the static comparison. After the explanation, resume from the contact/explosion region once, not a repeated six-second loop.',
                       'Actual voice timing may distribute the native pass across the start of sentence1; keep the semantic observation together.'])
    setbeats(e,'13b',native(e,'13b',[0,1,2],source='sf6',window=[8,21],purpose='Read contact→spacing→next attack in an ordinary exchange.'),
        native(e,'13b',[3,4,5],source='smash',window=[330,346.3],purpose='Compare launch→off-stage result→GAME with the return to combat just observed.'),
        constraints=['Do not assert equal input, damage or timing between different games; compare each event’s narrative role.'])

    e='DS02'
    setbeats(e,'01',native(e,'01',[0],source='sonic',window=[5.2,16],purpose='Show Sonic’s speed changing through terrain.'),
        native(e,'01',[1,2],source='celeste',window=[0,17.8],purpose='Transition on the named Madeline example, showing departure and arrival on platforms.'),
        constraints=['Sentence1 names both games: begin that sentence over the tail of Sonic, then change at the spoken Celeste name. No sentence-wide automatic split.'])
    setbeats(e,'12',diagram(e,'12',[0,1],purpose='The deadzone control model shows a large versus small threshold; no recorded controller input is inferred.'),
        native(e,'12',[2],source='sonic',window=[5.2,16],purpose='Recall continuous travel and its relation to the next action.'),
        native(e,'12',[3,4,5,6],source='celeste',window=[52,65.3],purpose='Watch the collapsing bridge and the next edge; guide attention to available floor and destination.'),
        constraints=['This short verified bridge clip cannot fill all four sentences by looping. Use a purposeful held arrival frame or obtain a longer verified continuation if the measured voice is longer.'])

    e='DS03'
    setbeats(e,'03',*(plate(e,'03',[i],i,purpose=['Start the model with upward speed5.','Read5→4→3→2→1 and shrinking displacement.','At speed0, retain downward acceleration for the next step.'][i]) for i in range(3)))
    setbeats(e,'08',native(e,'08',[0,1],purpose='Read Mario’s full native ascent, apex and landing.'),
        plate(e,'08',[2,3],purpose='Compare equal-height curves over the same time axis: symmetric gravity versus stronger downward gravity.'),
        constraints=['The curve is our explanatory model. Do not claim that its numeric acceleration is measured from Mario.'])
    setbeats(e,'09',native(e,'09',[0,1],purpose='Observe visible jump heights and destination platforms only.'),
        plate(e,'09',[2],purpose='Show short/long button-hold bars and their different-height illustrative paths.'),
        constraints=['Footage has no verified button input trace. Input duration belongs to the separate labelled model.'])
    setbeats(e,'11',native(e,'11',[0,1],purpose='Context: modern Ghosts’n Goblins takeoff/landing; retain its version distinction.'),
        diagram(e,'11',[2],purpose='The model specifically compares limited airborne steering; the modern recording is not proof of the classic input rule.'),
        constraints=['Use the source version label. Do not imply modern footage has identical classic jump controls.'])
    setbeats(e,'12',plate(e,'12',[0],0,purpose='Separate leftward travel from the right-facing attack direction.'),
        plate(e,'12',[1,2],1,purpose='Read retreat and forward fire in the same spatial frame; keep target and landing reference visible.'))
    setbeats(e,'13',native(e,'13',[0,1],purpose='Play the modern Zangief grab→rise→slam once, complete.'),
        diagram(e,'13',[2],purpose='Same-height model changes only descent time; the historic SFII-to-Turbo claim is illustrated, not visually measured from this modern clip.'),
        constraints=['The transition to the model occurs on “같은 높이의 모형”; allocate the end of sentence1 there, before sentence2.'])
    setbeats(e,'14',native(e,'14',[0],purpose='Contextual ground takeoff in Smash; complete movement first.'),
        diagram(e,'14',[1,2,3],purpose='Show grounded state, jump preparation and input sequence, rather than reading precise squat frames from gameplay.'),
        constraints=['Do not assert frame counts beyond sourced narration. The chart is an illustrative input ordering.'])
    setbeats(e,'17',diagram(e,'17',[0,1,2],purpose='Use the equal-apex InitialLift comparison for the explicit “two models” wording; highlight initial clearance and preserve the separate hitbox condition.'),
        constraints=['The original plan’s gameplay preference conflicts with the spoken “two models”; this beat uses the existing model. Do not present clearance as invulnerability.'])

    e='DS04'
    setbeats(e,'06',diagram(e,'06',[0,1],purpose='Show stationary versus moving hurtbox while the visible model moves.'),
        native(e,'06',[2],purpose='ARMS contact and visible body only, following the separate illustrative collision model.'),
        constraints=['Never overlay the model box as if it were measured ARMS collision data.'])
    setbeats(e,'08',native(e,'08',[0],purpose='Complete native Ribbon Girl ground→air motion.'),
        native(e,'08',[1,2,3,4],purpose='Re-observe feet relative to the same ground and the contact while airborne.',reobserve=True),
        native(e,'08',[5],rate=.5,reobserve=True,purpose='Slow only the meaningful contact and ground-clearance region after the complete motion.'),
        constraints=['Final cutter must restrict the slow pass to the inspected contact region within this window; do not stretch the full14s clip to fit voice.'])
    setbeats(e,'10',native(e,'10',[0],purpose='Native attack followed by resumed action, ending before the black transition.'),
        diagram(e,'10',[1,2],purpose='Compare sustained-amplitude shake with decay at its final return to the pose.'))
    setbeats(e,'12',diagram(e,'12',[0,1,2],purpose='The same-path original model changes hold duration to explain character rhythm; the named Ryu/Kazuya comparison remains an independently explained principle.'),
        constraints=['No verified Ryu/Kazuya shot exists in this selected source registry. Do not use Final Fight as if it showed those named characters; use the schematic, with no invented character-specific numeric measurements.',
                     'The sentence recalling a native attack refers to the immediately preceding verified game exchange; do not reorder the teaching sequence to insert an unrelated new example.'])
    setbeats(e,'14',diagram(e,'14',[0,1,2],purpose='The four posture stages and immediate/interpolated transition must remain simultaneously readable.'),
        constraints=['Native ARMS clips do not provide verified interpolation frames; use the original four-state model for the exact claim.'])
    setbeats(e,'16',native(e,'16',[0],source='iceborne',window=[.2,6.6],purpose='One complete visible longsword path at native speed.'),
        native(e,'16',[1],source='iceborne',window=[.2,6.6],rate=.5,reobserve=True,purpose='Read the visible blade tip’s path; no inferred internal clocks.'),
        diagram(e,'16',[2],purpose='Original model distinguishes visual progression from one-hit collision bookkeeping.'),
        native(e,'16',[3,4,5],source='iceborne',window=[23.2,34.8],purpose='Follow a second unobstructed swing through recovery and the next pose.'),
        constraints=['Source7–15.8 has obstructed blade visibility and is excluded. Never imply actual Monster Hunter independently freezes attacker/victim from these pictures.'])
    setbeats(e,'19',native(e,'19',[0],source='armsHelix',window=[19.6,29.6],purpose='Read relative on-screen size in a native exchange.'),
        native(e,'19',[1,2,3,4,5],source='finalFight',window=[77.3,96],purpose='Follow the victim’s movement, attacker’s new position and the next enemy in one exchange.'),
        constraints=['If the second five-sentence narration exceeds the verified exchange, hold a meaningful final spacing frame with a spoken target, not a repeated combat loop.'])

    e='DS05'
    setbeats(e,'10',native(e,'10',[0,1],source='trackmania',window=[5,15.5],purpose='Read stable car position and precise track boundaries.'),
        native(e,'10',[2],source='kirby',window=[124,149],purpose='Compare drifting craft versus walls and available space.'),
        constraints=['Compare the information visible to the player, not identical physics or measured camera parameters.'])
    setbeats(e,'11',native(e,'11',[0,1],purpose='Read character position and the visible next platform ahead.'),
        diagram(e,'11',[2],purpose='Same view size, change only the camera look-ahead target.'),
        native(e,'11',[3,4,5],purpose='Return to the complete native approach→crossing→continuation, with attention to forward visible space.',reobserve=True),
        constraints=['Brief native prompt near71.8 seconds is acknowledged; preserve continuity and do not count it as an unrelated example.'])

    e='DS06'
    setbeats(e,'02',native(e,'02',[0,1,2],window=[52,87.5],purpose='Continuous exploration→door→new-room context under the general discussion of different player preferences.'),
        constraints=['Use the verified continuation rather than repeating the original4.4-second corridor window; this context does not demonstrate a measured preference.'])
    setbeats(e,'03',native(e,'03',[0,1],purpose='Walk→door transition shows different visible activity in one native sequence.'),
        plate(e,'11',[2],purpose='Put direct control, new information and unchanged waiting on separate coloured portions of one illustrative timeline.'))
    setbeats(e,'07',plate(e,'07',[0,1,2],purpose='Three developer-recorded markers are distinct from what the source recording proves.'))
    setbeats(e,'12',plate(e,'12',[0,1,2],purpose='Keep both equal-total-length timelines together; compare the spacing of meaningful choices and results.'))


def finish():
    receipts=[]
    for ep,narr in NARR.items():
        source,work,_=paths(ep);narr_hash=sha(source/'narration.json')
        assert narr_hash==PLANS[ep]['narrationLock']['sha256']
        result={'episode':ep,'stage':'sentence-matched-edit-draft-awaiting-tts',
          'narrationSha256':narr_hash,'voiceTimingMeasured':False,'screenRatioMeasured':False,
          'principles':['Keep the reference teaching order and all locked sentences.',
            'Normal complete action first; explicit slow/guided replay only with a new observation target.',
            'Game60/explanation40 is measured after final narration, not forced by sentence count.',
            'No automatic loops, fabricated gameplay labels, guessed annotation coordinates or blanket short cuts.'],
          'scenes':{},'review':{'textToVisualDraftReviewed':True,'finalVoiceSync':False,'fullVideoPlayback':False,'humanReviewed':False}}
        for s in narr['scenes']:
            sid=s['id'];row=EDITS[(ep,sid)];count=len(sentences(s))
            seen=[i for beat in row['beats'] for i in beat['sentenceIndices']]
            assert sorted(seen)==list(range(count)),(ep,sid,count,seen)
            row['sentenceTexts']={str(i):t for i,t in enumerate(sentences(s))}
            row['constraints']+=['Timing draft: fit to measured sentence boundaries, keep explanatory action complete, and flag any source shortfall instead of looping.',
                                 'Final 1920×1080/60fps crop, overlays, voice sync and actual game/explanation ratio remain to be reviewed.']
            if any(b['kind']=='diagram' for b in row['beats']):
                row['constraints'].append('A reused legacy diagram requires final motion/pose review; a valid asset path alone is not evidence that its ending frame is the correct explanatory hold.')
            result['scenes'][sid]=row
        out=source/'edit-blueprint.json';save(out,result)
        receipts.append({'episode':ep,'sceneCount':len(result['scenes']),'sentenceCount':sum(len(sentences(s)) for s in narr['scenes']),
          'narrationSha256':narr_hash,'blueprintSha256':sha(out),'sentenceCoverage':'exactly-once-primary-allocation'})
    save(HERE/'DS01/edit-blueprint-01-06-receipt.json',{'stage':'draft-assets-and-sentence-coverage-validated','episodes':receipts})
    print(receipts)


if __name__=='__main__':
    defaults();overrides();finish()
