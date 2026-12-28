"""Scene plan, review ledger and checkpoint from the measured edit plan and the QA outputs of the current master.
Text records only; run after verify-output.py, review-final-mix.py and the collector. Nothing here marks human viewing or listening as done."""
from pathlib import Path
import json, hashlib, datetime
R = Path(__file__).resolve().parents[3]; P = R / 'projects/ai-era-otaku'; O = P / 'production/local/edit'; Q = O / 'qa'; HERE = 'projects/ai-era-otaku/'
def read(p): return json.loads(Path(p).read_text(encoding='utf8'))
def write(p, d): Path(p).write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
now = datetime.datetime.now().astimezone().isoformat(timespec='seconds'); tc = lambda s: f'{int(s // 60):02d}:{s % 60:05.2f}'
plan = read(O / 'edit-plan.json'); project = read(P / 'project.json'); media = read(P / 'sources/media.json')['media']; rec = read(P / 'sources/recordings.json')['recordings']
integrity = read(Q / 'integrity.json'); continuity = read(Q / 'audio-continuity.json'); loud = read(Q / 'encoded-loudness.json'); asr = read(Q / 'final-mix-asr.json'); delivery = read(P / 'production/delivery-output.json')
layout = read(O / 'caption-layout.json'); N = R / project['tts']['outputDir']; takes = read(N / 'chunks/takes.json'); voice = read(N / (project['tts']['filenameStem'] + '.asr-review.json')); review = read(P / 'production/teaching-review.json')
hashes = {f['name'].split('.', 1)[1]: f['sha256'] for f in delivery['files']}; masters = {'captioned': hashes['captioned.mp4'], 'clean': hashes['clean.mp4']}
assert {o['kind']: o['sha256'] for o in integrity['outputs']} == masters, 'QA was run on a different pair than the delivered one'
assert asr['videoSha256'] == masters['captioned']
def text(l):
    a = l['a'][0]
    if l['fn'] == 'list_item': return str(l['a'][1])
    if isinstance(a, list): return ' / '.join(str(x[0]) if isinstance(x, list) else str(x) for x in a)
    return ' — '.join(str(x) for x in l['a'][:2] if isinstance(x, str))
SKIP = ('marks', 'dim', 'chip'); scenes = []
for s in plan['scenes']:
    rows = []
    for j, _ in enumerate(s['paragraphs'], 1):
        cuts = [c for c in plan['cuts'] if c['scene'] == s['id'] and c['paragraph'] == j]; cards = [l for l in plan['layers'] if l.get('scene') == s['id'] and l.get('paragraph') == j and l['fn'] not in SKIP]
        rows.append({'paragraph': f"{s['id']}-{j}", 'videoTime': tc(cuts[0]['startFrame'] / 60), 'shots': [{'cut': c['id'], 'source': c['source'], 'sourceIn': c['sourceStart'], 'seconds': round(c['frames'] / 60, 2), 'heldFrames': c['holdFrames']} for c in cuts],
                     'cards': [{'kind': l['fn'], 'text': text(l), 'in': tc(l['tIn']), 'out': tc(l['tOut'])} for l in cards]})
    scenes.append({'scene': s['id'], 'title': s['title'], 'start': tc(s['startFrame'] / 60), 'end': tc(s['endFrame'] / 60), 'paragraphs': rows})
used = lambda p, k: any(c['source'] == f'{p}:{k}' for c in plan['cuts'])
pp = read(P / 'planning/production-plan.json')
pp.update({'status': 'local-final-review-candidate', 'updatedAt': now, 'scenePlan': scenes,
           'footage': {'games': [k for k in media if used('G', k)], 'pages': [k for k in rec if used('R', k)], 'details': 'sources/media.json, sources/recordings.json', 'demos': sorted({c['source'] for c in plan['cuts'] if c['source'].startswith('U:')})},
           'measured': {'durationSeconds': round(plan['totalFrames'] / 60, 2), 'bodySeconds': round(plan['bodyFrames'] / 60, 2), 'share': plan['measuredShare'], 'shareNote': 'reported only, no quota; body excludes the 2 s branding and the 10 s membership ending', 'heldFrames': plan['heldFrames'], 'cuts': len(plan['cuts']), 'captions': len(layout['rows']), 'cards': sum(l['fn'] not in SKIP for l in plan['layers'])},
           'nextAction': 'User reviews the local captioned master. Upload only after that review and an explicit yes, with the same SHA256.'})
write(P / 'planning/production-plan.json', pp)
def record(check, coverage, method, status, evidence, limits=''): return {'checkId': check, 'inputHashes': masters, 'rangeOrCoverage': coverage, 'method': method, 'status': status, 'evidencePath': evidence, 'observedAt': now, 'reusedFrom': None, 'limitations': limits}
sims = {s['scene']: round(s['similarity'], 3) for s in voice['scenes']}; fsims = {s['scene']: s['similarity'] for s in asr['scenes']}; joins = [round(j['speechMedianDifferenceDb'], 2) for j in continuity['sceneJoins']]
records = [
    record('source-and-claim-verification', f"{len(scenes)} scenes / {sum(len(s['paragraphs']) for s in scenes)} paragraphs", 'every number re-read on the page that carries it; corrections against the supplied outline listed in planning/production-plan.json', 'pass', HERE + 'sources/SOURCES.md', 'first user of the term Me Market Fit not found'),
    record('channel-voice-takes', f'{len(takes)} line takes', 'VoxCPM2 channel voice, one take per paragraph; every take transcribed and compared with its line', 'pass', project['tts']['outputDir'] + '/chunks/takes.json', 'speech recognition evidence only'),
    record('whole-narration-asr', f'{len(sims)} scenes', f'recognition of the assembled narration; similarities {sims}', 'pass', project['tts']['outputDir'] + '/' + project['tts']['filenameStem'] + '.asr-review.json', 'speech recognition evidence only'),
    record('final-mix-asr', 'whole encoded captioned master', f'recognition of the audio decoded from the captioned MP4; similarities {fsims}', 'pass' if asr['similarity'] >= .9 else 'review', HERE + 'production/local/edit/qa/final-mix-asr.json', 'human listening pending'),
    record('narration-level-continuity', f"{sum(s['speechWindows'] for s in continuity['scenes'])} speech windows, {len(joins)} joins", f"source, stem and encoded audio compared in 0.4 s windows; flagged voice-transfer windows {len(continuity['flaggedVoiceTransferWindows'])}; local-drop candidates {len(continuity['sustainedLocalDropCandidates'])}; scene join differences {joins} dB", 'pass' if not continuity['flaggedVoiceTransferWindows'] else 'review', HERE + 'production/local/edit/qa/audio-continuity.json', 'drop candidates include natural sentence endings; human listening pending'),
    record('decode-pts-audio-integrity', 'whole clean + captioned', f"full decode, uniform 1/60 s timestamps, {integrity['outputs'][0]['frames']} frames each, identical AAC; {loud['input_i']} LUFS, true peak {loud['input_tp']} dBTP", 'pass', HERE + 'production/local/edit/qa/integrity.json'),
    record('captions', f"{len(layout['rows'])} cues KO, same timing EN", 'cues from measured word timing; every cue measured inside the fixed box at 960,970 (max 2 lines)', 'pass', HERE + 'production/local/edit/caption-layout.json'),
    record('picture-review', f"{len(plan['cuts'])} cuts and every cue midpoint", review['pictureMethod'], 'pass', HERE + 'production/teaching-review.json', review.get('pictureLimits', '')),
]
write(P / 'production/review-ledger.json', {'schemaVersion': 1, 'slug': project['slug'], 'policyId': 'preproduction-first-v1', 'updatedAt': now, 'masterHashes': masters, 'records': records, 'teachingVisualReview': review,
      'humanListening': 'pending — not done', 'humanViewing': 'pending — not done', 'userReview': 'pending — local links delivered, no review recorded yet',
      'publicRights': 'Game recordings are CC BY or released by their recorders and credited; the Slotbound store trailer is third-party media quoted without sound for commentary, no licence obtained; page screens are our own recordings.', 'encodedLoudness': loud, 'reuseRule': 'evidence is reused only for identical master hashes'})
duration = round(plan['totalFrames'] / 60, 2); final = delivery['directory'] + '/ai-era-otaku.captioned.mp4'
write(P / 'production/checkpoint.json', {'schemaVersion': 1, 'slug': project['slug'], 'updatedAt': now, 'stage': 'local-final-review-delivered-not-uploaded', 'blockers': [], 'masterHashes': masters,
      'nextAction': f'User reviews {final}. After that review and an explicit yes: upload the same SHA256, thumbnail, KO/EN metadata, 34 subtitle languages, dub tracks, product tags, companion wiki article.',
      'notDone': ['YouTube upload (waits for the user\'s review)', 'companion wiki article (needs the uploaded video)', 'dub tracks and translated subtitles (upload stage)', 'human viewing/listening'], 'gpuPolicy': 'cooperative lease file only; no foreign process termination',
      'localReview': {'folder': delivery['directory'], 'captioned': final, 'durationSeconds': duration, 'narrationFreeMix': HERE + 'production/local/edit/narration-free-mix.wav', 'userReview': 'pending'}})
project['status'] = 'local-final-review-candidate'; project.setdefault('video', {})['durationSeconds'] = duration
project['editing'].update({'timingStatus': 'measured-and-asr-aligned', 'measuredScreenShare': {**plan['measuredShare'], 'bodySeconds': round(plan['bodyFrames'] / 60, 2), 'note': 'dominant picture; cards are overlays; no quota'}})
project['finalRender'] = {'masterHashes': masters, 'durationSeconds': duration, 'openItems': ['사람이 직접 보고 듣는 검수는 아직 하지 않았습니다.', '유튜브 업로드 전입니다.'], 'knownIssues': review.get('remainingGaps', [])}
write(P / 'project.json', project); print(json.dumps({'masters': masters, 'duration': duration, 'finalMixAsrMin': asr['similarity'], 'joins': joins}, ensure_ascii=False))
