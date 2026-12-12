"""Record inspected source choices against DS01's existing narration clock.

This prepares an edit, not a render approval. Full Unity captures, current-media
audio review, and final composition are still required before rendering.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from config import HERE, load, save, sha

episode = 'DS01'
source = HERE / episode
work = HERE / 'local' / episode
draft = load(work / 'timeline-draft.json')
blueprint = load(source / 'edit-blueprint.json')
registry = load(source / 'source-review.json')
scenes = draft['scenes']

def length(sid):
    a, b = scenes[sid]['frameRange']
    return b-a

def game(key, offset, frames, rate, purpose):
    assert frames > 0 and isinstance(frames, int)
    end = offset + frames / 60 * rate
    assert any(a <= offset and end <= b+.001 for a, b, *_ in registry[key]['verifiedWindows'])
    return dict(kind='game', source=key, offset=offset, frames=frames,
                rate=rate, purpose=purpose, sourceSha256=registry[key]['sha256'])

def native_then_detail(sid, key, offset, native_frames, replay_start, rate, purpose):
    remaining = length(sid)-native_frames
    assert remaining > 0
    assert offset <= replay_start and replay_start+remaining/60*rate <= offset+native_frames/60+.001
    return [game(key, offset, native_frames, 1, 'Show the intact action and its immediate result at normal speed.'),
            game(key, replay_start, remaining, rate, purpose)]

# Keep all original speech. A concrete gameplay exchange precedes the controlled
# Unity comparison, while the opening ends on an explicitly labelled overview
# of the already seen result. Neither adds silence nor changes playback speed
# simply to lengthen the lesson.
comparison_intro = scenes['03']['sentences'][1]['startFrame']-scenes['03']['frameRange'][0]
existing_game = draft['ratioReview']['proposedGameFrames']
overview_frames = 226  # Reviewed DS01 overview on this voice clock
target_game = existing_game+comparison_intro-overview_frames
assert 180 <= overview_frames <= 300, 'Revisit the editorial plan if the measured overview no longer fits.'
opening_game = length('01')-overview_frames
normal_opening = 690  # 98.0–109.5: combat, finish zoom, GAME.
opening_detail = opening_game-normal_opening
assert opening_detail > 0

choices = {
    '01': [game('smash', 98, normal_opening, 1, 'Ordinary combat develops into the native finish zoom and GAME.'),
           game('smash', 104.25, opening_detail, .5, 'Revisit the approach and enlarged contact while outlining the lesson.'),
           dict(kind='plate', frames=overview_frames, source='smash', sourceFrame=6540,
                purpose='Hold the already observed GAME result under the narrated overview; label contact, outcome and next state. This is explanation time, not gameplay.')],
    '02': native_then_detail('02', 'sf6', 11.1, 325, 12.25, .25,
                'Follow the approach, contact pose and reaction in the same exchange; show 0.25× replay label.'),
    '03': [game('sf6', 11.5, comparison_intro, 1,
                'Recall a different real attack while explaining why uncontrolled attacks cannot isolate hit stop.'),
           dict(kind='unity', unitySceneId='03', frames=length('03')-comparison_intro,
                purpose='Same native swing in both lanes: normal pass, labelled contact-state comparison, then the narrated second observation.')],
    '04': native_then_detail('04', 'smash', 100.75, 525, 105.9, .25,
                'Enlarge observation time around the actual finish zoom, then show GAME; this is editorial slow playback.'),
    '05': native_then_detail('05', 'fantasy', 96.266667, 884, 104.05, .5,
                'Revisit the boss disappearance and the boundary into the reward state.'),
    '06': native_then_detail('06', 'smash', 330, 660, 339.5-(length('06')-660)/120, .5,
                'Read Mario being launched and falling off-stage as the failure case. The Fantasy Zone travel window shows survival, so it cannot illustrate death.'),
    '07': native_then_detail('07', 'fantasy', 9, 450, 10.075, .5,
                'The first pass follows the ship; the second follows approaching hazards in the same viewed interval.'),
    '13': native_then_detail('13', 'smash', 330, 660, 335.575, .5,
                'Revisit contact, launch and the boundary into GAME after the full normal sequence.'),
}
first_13b = scenes['13b']['sentences'][3]['startFrame']-scenes['13b']['frameRange'][0]
second_13b = length('13b')-first_13b
choices['13b'] = [game('sf6', 8, 780, 1, 'Show the normal exchange and the return to spacing.'),
    game('sf6', 12.75, first_13b-780, .5, 'Revisit contact and the immediate change of position, within the already seen exchange.'),
    game('smash', 330, 660, 1, 'Follow the normal final launch through GAME.'),
    game('smash', 333.25, second_13b-660, .5, 'Compare the approach, launch and end of the match with an ordinary exchange.')]
for sid in ['08', '09', '10', '11', '12', '14']:
    choices[sid] = [dict(kind='unity', unitySceneId=sid, frames=length(sid),
        purpose='One normal action before an explicitly labelled state comparison; use the actual capture and its contact frame.')]
for sid, rows in choices.items():
    assert sum(r['frames'] for r in rows) == length(sid), sid
assert sum(r['frames'] for rows in choices.values() for r in rows if r['kind']=='game') == target_game

contact_frames = {'03': 106, '08': 164, '09': 174, '10': 164, '11': 164, '12': 164, '14': 174}
record = dict(episode=episode, status='editorial-selection-full-capture-and-audio-review-pending',
    narrationSha256=sha(source/'narration.json'), timelineDraftSha256=sha(work/'timeline-draft.json'),
    sourceReviewSha256=sha(source/'source-review.json'), editBlueprintSha256=sha(source/'edit-blueprint.json'),
    voiceUnchanged=True, humanReviewed=False, renderAuthorized=False,
    inspectedEvidence=[str(work/'editorial-20261210'/f) for f in ('0-smash.jpg','1-sf6.jpg','2-fantasy.jpg','3-smash.jpg')],
    observations={'smashFinish': 'Native red finish zoom at107–107.5, GAME108–109; separate ending330–341 has launch/GAME but no red finish zoom.',
      'sf6': 'Juri kicks at11.5; JP strikes her at13–14; movement and further exchanges resume. The freeze is not inferred from this coarse contact sheet.',
      'fantasy': 'Ship movement and hazards9–30 and68–89; NO observed player death in these windows. Boss present97–105, ring burst106 and coins107. Use the independently observed Mario fall for the generic failure paragraph.'},
    nativeUnityContactFrames=contact_frames,
    obsoleteProceduralHoldFramesRejected=True,
    pending=['Inspect dense frames and actual final crop for callouts.',
             'Capture all seven native Unity studies at1080p60; inspect motion and synchronize the chosen play/hold intervals.',
             'Read source audio and resolve game-sound inclusion for each current media hash.',
             'Apply the selected opening overview and comparison-intro roles to the blueprint, then validate full narration coverage.'],
    scenes=choices,
    ratio=dict(bodyFrames=draft['clock']['bodyFrames'], gameplayFrames=target_game,
               explanationFrames=draft['clock']['bodyFrames']-target_game,
               overviewFrames=overview_frames, comparisonIntroFrames=comparison_intro,
               paddingFrames=0, voiceTrimmed=False))
save(source/'editorial-observation-20261210.json',record)
print(json.dumps({'episode':episode,'scenes':len(choices),'ratio':record['ratio'],'stage':record['status']},ensure_ascii=False))
