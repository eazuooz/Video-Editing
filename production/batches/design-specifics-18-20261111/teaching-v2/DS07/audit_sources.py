"""Apply the manually inspected DS07–12 source observations to this draft only."""
import copy
import hashlib
import json
import pathlib
import re
import subprocess

BASE = pathlib.Path(__file__).resolve().parent.parent
QA = pathlib.Path('D:/YamyamProduction/design-specifics-18-teaching-v2/work/source-audit')

def read(p):
    return json.loads(p.read_text(encoding='utf-8'))

def save(p, value):
    p.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

# Each entry was visually read from full-range contacts and the listed detail sheets.
AUDIT = {
('DS07', 'kirby'): ('DS07', 'kirby', [(117, 141, 'One continuous race: start, bridge, grassy bends, tunnel and next lap; mph HUD remains visible.'), (141, 157, 'Second-lap movement and bends; compare vehicle size with displacement and HUD.')], '0–95 seconds is mostly native how-to; menus/loading follow. Actual racing starts around 117 seconds. Do not infer physical vehicle size from HUD.'),
('DS07', 'kidIcarus'): ('DS07', 'kidIcarus', [(26, 36.5, 'Pit turns into a corridor and runs through its exit with floor/wall displacement references.'), (36.5, 69, 'Combat and projectile responses with aim and position changes.'), (81.5, 92, 'Pit leaves the gate, moves toward enemies and changes position while attacking.')], '50–69 is combat rather than isolated stride; 75–81 includes a gate pause. Use 26–36.5 for locomotion. No stick trace or world-speed measurement. Preserve two-screen shape or an explicitly framed upper-screen inset; cropped upper screen is not native 1080p detail.'),
('DS07', 'celeste'): ('DS07', 'celeste', [(92.5, 103.6, 'One room: climb, blue-trail dashes between ledges, landing and collectible.'), (129.9, 143.8, 'Successful retry through staggered shelves, climbs and winged collectible.')], '108.7–117.8 includes an inter-room transition. Use a fixed-screen room plus authored grids; no retail pixels-per-frame inference.'),
('DS08', 'smash'): ('DS08', 'smash', [(218.4, 247, 'Bowser and Mario exchange attacks at the ledge, leave after contact, attempt returns and reach a stock loss.'), (254.25, 270, 'Further platform-edge exchange, visible launches and returns.')], 'Ordinary Bowser/Mario exchanges do not demonstrate Fox Illusion, Falcon Kick, Drill Rush or Egg Roll boundary flags.'),
('DS08', 'celeste'): ('DS07', 'celeste', [(118, 124.8, 'Madeline jumps along the lower floor and approaches a drop before a room transition.'), (129.9, 143.8, 'Different attempt shows dashes, climbs, ledges and landings within one room.')], '124.8–129.8 contains transitions/death resets. Retail footage shows platforming context; universal fall rules and momentum decomposition belong in authored diagrams.'),
('DS08', 'ocarina'): ('DS08', 'ocarina', [(85.5, 91.3, 'Link leaves conversation, approaches water, hops onto an island and toward the outer bank.'), (93, 97.8, 'Raised stepping-stone sequence ends on grass.'), (260, 265.2, 'Later independent approach across water, collection and landing before conversation.')], '257.8–259.6 includes transition/tree-house exit; 265.5 onward is conversation. 195–203 mainly cuts plants near fences. Original-game documentation establishes auto-jump; no live input trace is visible.'),
('DS09', 'forza'): ('DS09', 'forza', [(8, 30, 'Approach and corner with lower-left route map and visible track cues.'), (30, 64, 'Bends and settlement: compare route map with arrows, road surface and checkpoints.'), (90, 119, 'Grass/dirt bends and checkpoints; brief rear-view camera near 111 seconds.'), (120.5, 149, 'Further road/checkpoint sequence for in-world navigation cues.')], 'Minimap confirmed in a 1280-pixel frame at 13 seconds. Mark real guide lines, chevrons and checkpoints. No invented gaze data. Split around 110.8–112.2 if the rear-view glance distracts.'),
('DS09', 'rescue'): ('DS09', 'rescue', [(75, 123, 'Party follows connected rooms/passages while explored map stays at left.'), (137, 166, 'Further exploration and encounters with map visible.'), (185, 205, 'Later room traversal and item pickup with map overlay.')], '59–64 is native map-symbol instruction, not proof of a map-only toggle. Map-only presentation remains an authored design option.'),
('DS10', 'puyo'): ('DS10', 'puyo', [(7, 28, 'Real match begins: falling pairs are placed and stacked.'), (28.4, 48, 'Later board state and clears in the same match.'), (49, 67, 'Late pair placement and chains before results.')], 'Puyo is context, not Meteos or a controlled optimization benchmark. Do not label slower playback as a slower build. Results begin about 68 seconds.'),
('DS10', 'smash'): ('DS08', 'smash', [(43.7, 51.5, 'Challenger warning, Diddy CPU reveal, countdown and GO.'), (51.5, 78, 'Continuous Diddy challenger battle: approach, jumps, attacks and recoveries.'), (78, 107.5, 'Continuation through further exchanges, recoveries and ending launch.')], 'Only challenger context and visible decisions. Capture does not identify a patch, prove launch CPU strength/hardware cause or show a before/after difficulty comparison.'),
('DS11', 'pit'): ('DS07', 'kidIcarus', [(0, 13.7, 'Native game instruction/demonstration of forward, side and backward dash/dodge.'), (43.5, 57.8, 'Combat with aim, movement, projectiles and changing position.'), (81.5, 92, 'Movement away from gate into enemy/projectile combat.'), (26, 36.5, 'Corridor turn and run for movement recap.')], 'No controller telemetry. Footage shows results; stick travel/timing thresholds use authored diagrams. 75–81 is a gate pause. Native game instruction is not a third-party finished lesson.'),
('DS11', 'zero'): ('DS11', 'zero', [(8, 35.5, 'Early-stage crouched dash with trails, jumps, shots and slope.'), (38, 49.4, 'Further slope movement/dash after item message.')], 'CORRECTION: this exact file shows dialogue at 3.5 seconds, not a Type A setting. Do not cite visible L-button assignment. Footage demonstrates dash result; mapping requires separate documentation.'),
('DS12', 'cuphead'): ('DS12', 'cuphead', [(2.8, 5.8, 'Jump onto block and dash to next platform beside native instructions.'), (5.8, 10.7, 'Shooting/aiming practice and approach to next block.'), (10.7, 14.7, 'Approach, jumping and pink-target parry practice.'), (14.7, 20.5, 'Resurrection dummy, EX action and coin/exit sequence.')], 'CORRECTION: 54.8–58.4 is overworld walking, not parry. Actual pink-target practice is near 11–14 seconds. This is a dedicated tutorial room, not seamless main-stage action.'),
('DS12', 'smash'): ('DS12', 'smash', [(2, 25.5, 'Mario target test from GO: ground/aerial targets and platform attempts.'), (57, 83.5, 'DK target test from start through COMPLETE, showing his specific layout.'), (86, 115, 'Link target test with different vertical terrain.'), (145, 176, 'Samus target practice and repeated platform attempts.'), (200, 213.5, 'Samus retry after a failed attempt.')], 'Opening Mario excerpt does not complete. DK COMPLETE is near 82 seconds, not 80. Preserve full target approach/contact; native timer is not source-file timestamp.'),
('DS12', 'puyo'): ('DS12', 'puyo', [(21, 50, 'Native classroom text about fever, chains and offset before puzzle control.'), (50, 68, 'Text continues, then points toward practice.')], 'In-game reading before action; do not call this live puzzle control.'),
}

def apply_audits():
    registries = {}
    for number in range(7, 13):
        ds = f'DS{number:02}'
        registry = read(BASE / ds / 'source-review.json')
        for key, value in registry.items():
            if not isinstance(value, dict) or not value.get('file') or (ds, key) not in AUDIT:
                continue
            qds, prefix, windows, note = AUDIT[(ds, key)]
            value.setdefault('legacyVerifiedWindows', copy.deepcopy(value.get('verifiedWindows', [])))
            value['verifiedWindows'] = [[a, b] for a, b, _ in windows]
            value['clipWindows'] = [list(w) for w in windows]
            value['evidence'] = ' '.join(t for _, _, t in windows) + ' ' + note
            sheets = sorted((QA / qds).glob(prefix + '-*.jpg'))
            if ds == 'DS11' and key == 'pit':
                sheets += list((QA / ds).glob('pit-*.jpg'))
            if ds == 'DS10' and key == 'smash':
                sheets += list((QA / ds).glob('smash-detail-*.jpg'))
            value['currentAudit'] = {
                'status': 'sampled-frames-visually-reviewed; final cut and continuous A/V playback not reviewed',
                'method': 'Whole-file contacts at one frame per five seconds; 1–2 fps details where available. Rounded labels may differ by half a sampling interval. Editorial windows are not frame-exact input measurements.',
                'contactSheets': [p.as_posix() for p in sheets],
                'correctionsAndLimits': note,
                'nativeFirst': True,
                'allowMeaninglessLoop': False,
                'claimScope': 'Observable movement or context only; no unseen inputs, version, frame values or performance inferred.',
            }
        registries[ds] = registry
    for ident, key, name, window in [
        ('Arw6c0dJHAE', 'foxOfficial', 'Fox', (4.35, 11.45)),
        ('ayUTQsO6d1E', 'falconOfficial', 'Captain Falcon', (4.35, 11.45)),
        ('A99IYmm50RY', 'metaKnightOfficial', 'Meta Knight', (4, 9.5)),
        ('bQsMQankmEs', 'yoshiOfficial', 'Yoshi', (4, 8.5)),
    ]:
        media = QA / 'DS08' / 'footage' / (ident + '.mp4')
        info = read(media.with_suffix('.info.json'))
        probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,avg_frame_rate', '-of', 'json', str(media)], text=True))['streams'][0]
        registries['DS08'][key] = {
            'file': media.as_posix(), 'url': 'https://www.youtube.com/watch?v=' + ident,
            'classification': 'publisher-gameplay-excerpts', 'label': name + ' official gameplay promo',
            'decodedDimensions': [probe['width'], probe['height']], 'frameRate': probe['avg_frame_rate'],
            'sha256': hashlib.sha256(media.read_bytes()).hexdigest(), 'uploader': info.get('uploader'), 'channelUrl': info.get('channel_url'),
            'verifiedWindows': [list(window)], 'clipWindows': [[*window, 'Short character/action identity context only; no verified ledge-rule comparison.']],
            'evidence': 'Full 0.5-second contact sheet read. Fighter/combat visible; exact special-move boundary conditions absent. Not selected for precise rule demonstration.',
            'rights': ['https://www.nintendo.co.jp/networkservice_guideline/en/index.html', 'https://www.youtube.com/watch?v=' + ident],
            'recorderAndGameRights': 'Official Super Smash Bros. promo. Nintendo guideline permits qualifying creative commentary on officially released promotional materials. Credit and exclude original music.',
            'useNativeAudio': False,
            'currentAudit': {'status': 'sampled-frames-visually-reviewed; optional identity context only', 'contactSheets': [(QA / 'DS08' / (ident + '-0.5s.jpg')).as_posix()], 'selectedForEdit': False, 'allowMeaninglessLoop': False},
        }
    for ds, registry in registries.items():
        save(BASE / ds / 'source-review.json', registry)
    return registries

UPDATES = {
'DS07': {'01': [('celeste', 92.5, 103.6, 'matching-observable-action')], '04': [('celeste', 129.9, 143.8, 'context')], '05': [('kidIcarus', 26, 36.5, 'context')], '07': [('kirby', 117, 141, 'matching-observable-action')], '08': [('kidIcarus', 26, 36.5, 'matching-observable-action'), ('kidIcarus', 81.5, 92, 'context')], '09': [('kidIcarus', 81.5, 92, 'context'), ('kirby', 141, 149, 'context')], '10': [('kirby', 149, 157, 'context')]},
'DS08': {'01': [('smash', 218.4, 247, 'matching-observable-action')], '02': [('celeste', 118, 124.8, 'context')], '04': [('celeste', 129.9, 143.8, 'context')], '10': [('ocarina', 85.5, 91.3, 'matching-observable-action'), ('ocarina', 93, 97.8, 'matching-observable-action')], '11': [('ocarina', 260, 265.2, 'context')], '12': [('ocarina', 93, 97.8, 'context')]},
'DS09': {'01': [('forza', 8, 30, 'matching-observable-action')], '02': [('forza', 30, 64, 'matching-observable-action')], '05': [('rescue', 85, 123, 'matching-observable-action')], '06': [('rescue', 137, 166, 'context')], '07': [('forza', 90, 110.8, 'matching-observable-action'), ('forza', 112.2, 119, 'matching-observable-action')], '08': [('forza', 120.5, 149, 'context')], '09': [('rescue', 185, 195, 'context')]},
'DS10': {'01': [('puyo', 7, 28, 'matching-observable-action')], '04': [('puyo', 28.4, 48, 'context')], '07': [('smash', 51.5, 78, 'context')], '08': [('smash', 78, 107.5, 'context')], '10': [('puyo', 49, 67, 'context')]},
'DS11': {'01': [('pit', 0, 13.7, 'matching-observable-action')], '04': [('zero', 8, 35.5, 'matching-observable-action')], '05': [('pit', 43.5, 57.8, 'matching-observable-action')], '07': [('pit', 81.5, 92, 'matching-observable-action')], '08': [('zero', 38, 49.4, 'context')], '09': [('pit', 26, 36.5, 'context')]},
'DS12': {'01': [('cuphead', 2.8, 20.5, 'matching-observable-action')], '02': [('cuphead', 10.7, 14.7, 'matching-observable-action')], '03': [('puyo', 21, 50, 'matching-observable-action')], '05': [('cuphead', 2.8, 5.8, 'matching-observable-action'), ('cuphead', 10.7, 14.7, 'matching-observable-action')], '07': [('smash', 2, 25.5, 'matching-observable-action')], '08': [('smash', 57, 83.5, 'matching-observable-action')], '09': [('smash', 145, 176, 'context')], '10': [('smash', 73, 83.5, 'context')]},
}

def apply_plans(registries):
    for ds, replacements in UPDATES.items():
        plan = read(BASE / ds / 'teaching-plan.json')
        plan['sourceRegistry'] = 'source-review.json'
        plan['sourceAuditStatus'] = 'Own registries updated after whole-range sampled visual review; final cut continuous playback remains required.'
        for scene_id, refs in replacements.items():
            scene = plan['scenes'][scene_id]
            scene['sourceWindowRefs'] = [{'source': key, 'start': start, 'end': end, 'role': 'nativeFirst; slowDetail/revisit only for a distinct stated observation', 'evidenceStatus': 'sampled-source-frames-reviewed; final edit QA pending', 'claimRelationship': relationship, 'evidenceLimitation': registries[ds][key]['currentAudit']['correctionsAndLimits']} for key, start, end, relationship in refs]
            scene['sourcePlaybackPolicy'] = {'firstPass': '1.0x, keep approach-action-result intact', 'secondPass': 'Only the narrated detail may be slowed/paused with purpose and playback label. Each revisit answers a new question.', 'padding': 'Never repeat a short source window to fill narration. Use the specified authored diagram or acquire matching footage.', 'inputData': 'No fabricated controller overlay or numerical frame data on actual footage.'}
        if ds == 'DS07':
            plan['scenes']['01']['preferredPresentation'] = 'mixed'
            plan['scenes']['06']['preferredPresentation'] = 'diagram'
        if ds == 'DS08':
            for scene_id in ['07', '08']:
                plan['scenes'][scene_id]['preferredPresentation'] = 'diagram'
            plan['optionalContextSources'] = ['foxOfficial', 'falconOfficial', 'metaKnightOfficial', 'yoshiOfficial']
            for scene_id in ['05', '06', '07']:
                plan['scenes'][scene_id]['requiredVisualLabel'] = '규칙 설명 모형'
                plan['scenes'][scene_id]['sourceGap'] = 'No verified retail footage of this precise ledge condition. Official fighter promos are identity context only. Use the specific authored boundary/state diagram; never unrelated Bowser/Mario combat.'
            plan['scenes']['10']['editorialSequence'] = ['Native 85.5–91.3 approach through landing.', 'Native 93–97.8 second stepping-stone approach and landing.', 'Purpose-specific slow replay marks take-off edge and landing surface; no invented input trace.']
        if ds == 'DS10':
            plan['scenes']['02']['preferredPresentation'] = 'diagram'
            plan['scenes']['07']['preferredPresentation'] = 'mixed'
            plan['scenes']['10']['preferredPresentation'] = 'comparison'
            plan['scenes']['10']['requiredVisualLabel'] = '시간 비교 모형'
            plan['sourceGaps'] = {'meteos': 'FHD candidates found; recorder reuse rights unconfirmed. Not approved for edit. Original research lesson prohibited as edit media.', 'benchmark': 'Controlled identical-input timing must use authored models. Retail Puyo and challenger fight are context.', 'gameplayShare': 'Audited meaningful gameplay may not reach 60 percent for this historical/clock episode. Do not meet quota by looping, falsely labeling Puyo as Meteos or hiding the explanatory diagrams.'}
        if ds == 'DS11':
            plan['scenes']['04']['sourceCorrection'] = 'Type A/L mapping is not visible in capture. Show actual dash plus separately authored generic dash-button diagram.'
            plan['scenes']['07']['sourceCorrection'] = 'Observe projectile and position change only; no measured dodge success/input timing. Stick timing remains a model.'
        if ds == 'DS12':
            plan['scenes']['06']['preferredPresentation'] = 'diagram'
            plan['scenes']['02']['sourceCorrection'] = 'Replace incorrect overworld 54.8–58.4 with actual tutorial parry at 10.7–14.7.'
            plan['scenes']['02']['editorialSequence'] = ['Complete parry approach/chain at native speed.', 'Replay only pink-target contact slowly, tracing approach/contact/result.', 'Explain additional input in authored diagram; no four-second loop under whole narration.']
            plan['scenes']['08']['editorialSequence'] = ['DK from start through COMPLETE in one native-speed observation.', 'Then compare a corresponding Mario target approach, after the DK action finishes.']
        save(BASE / ds / 'teaching-plan.json', plan)
        review = read(BASE / ds / 'source-order-review.json')
        review['currentFootageReview'] = {
            'registry': 'source-review.json',
            'status': 'Whole-range sampled contacts visually reviewed, with necessary 1–2 fps details; no completed render or continuous final A/V review claimed.',
            'qaDirectory': (QA / ds).as_posix(),
            'method': 'Source order preserved; new native-speed windows replace incorrect/short legacy selections. Every slow detail or revisit must answer a stated observation question.',
            'originalLessonMedia': 'research-only, never selected as edit media',
        }
        if ds == 'DS12':
            for item in review['sourceTeachingMap']:
                if '08' in item['sceneIds']:
                    item['visibleTeaching'] = '마리오의 표적 하나에 접근하고 타격하는 동작을 먼저 보고, 동키콩의 전체 과제를 기본 속도로 본다. 두 캐릭터의 개별 표적 제거 순간을 비교한다. 마리오 전체 과제 성공으로 표시하지 않는다.'
            review['correctedLegacyObservations'] = ['Cuphead 54.8–58.4 is overworld, so parry uses 10.7–14.7.', 'DK COMPLETE is around 82 seconds; include through 83.5. Mario opening excerpt does not complete the whole target course.']
        if ds == 'DS11':
            review['correctedLegacyObservations'] = ['Zero at 3.5 seconds shows dialogue, not Type A controls. No L assignment is established by this capture.', 'Pit gate pause 75–81 excluded from the movement result. No actual stick trace is inferred.']
        if ds == 'DS08':
            review['correctedLegacyObservations'] = ['Ocarina stepping-stone windows end before conversation.', 'Four official fighter promos were inspected; none proves the named move-specific edge rules. They remain optional identity context.']
        if ds == 'DS10':
            review['currentFootageReview']['remainingGap'] = 'Meteos FHD candidates lack confirmed recorder reuse permission; separate actual-game context from historical claims and authored clock comparisons.'
        save(BASE / ds / 'source-order-review.json', review)
    narration = read(BASE / 'DS10' / 'narration.json')
    scene = next(s for s in narration['scenes'] if s['id'] == '10')
    scene['lines'][0] = scene['lines'][0].replace('처음의 퍼즐로 돌아가 같은 조작을 넣어 보겠습니다.', '처음의 퍼즐에서 본 판단 시간을, 같은 입력을 받는 설명용 모형으로 옮겨 보겠습니다.')
    sentences = re.split(r'(?<=[.!?])\s+', scene['en'].strip())
    sentences[0] = "Let's move the puzzle's decision window into a model that receives the same inputs."
    scene['en'] = ' '.join(sentences)
    save(BASE / 'DS10' / 'narration.json', narration)

if __name__ == '__main__':
    if read(BASE / 'DS07' / 'teaching-plan.json').get('observationExpansionVersion'):
        raise SystemExit('Legacy scene IDs were renumbered by observation expansion; this initial audit migration must not run again.')
    apply_plans(apply_audits())
    print('Six audited registries/plans updated. Official promo contexts are recorded but not selected.')
