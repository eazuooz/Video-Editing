"""Write the scene plan, review ledger and checkpoint from the measured edit plan and the QA
outputs of the current master. Text records only; run after verify-output.py, review-final-mix.py
and the collector. Nothing here marks human viewing or listening as done."""
from pathlib import Path
import json, hashlib, datetime, re
R = Path(__file__).resolve().parents[3]; P = R / 'projects/gpt-ada-game-dev-claims'; O = P / 'production/local/edit'; Q = O / 'qa'
def read(p): return json.loads(Path(p).read_text(encoding='utf8'))
def write(p, d): Path(p).write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
now = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
plan = read(O / 'edit-plan.json'); project = read(P / 'project.json'); official = read(P / 'sources/official-media.json')['media']; rec = read(P / 'sources/recordings.json')
integrity = read(Q / 'integrity.json'); continuity = read(Q / 'audio-continuity.json'); loud = read(Q / 'encoded-loudness.json'); asr = read(Q / 'final-mix-asr.json'); delivery = read(P / 'production/delivery-output.json')
layout = read(O / 'caption-layout.json'); audio = read(O / 'audio-build.json'); N = R / project['tts']['outputDir']; levels = read(N / 'line-levels.json')
voice = read(N / (project['tts']['filenameStem'] + '.asr-review.json'))
hashes = {f['name'].split('.', 1)[1]: f['sha256'] for f in delivery['files']}
masters = {'captioned': hashes['captioned.mp4'], 'clean': hashes['clean.mp4']}
assert {o['kind']: o['sha256'] for o in integrity['outputs']} == masters, 'QA was run on a different pair than the delivered one'
assert asr['videoSha256'] == masters['captioned']
tc = lambda s: f'{int(s // 60):02d}:{s % 60:05.2f}'
def card_text(l):
    a = l['a'][0]
    if l['fn'] == 'list_item': return str(l['a'][1][0] if isinstance(l['a'][1], list) else l['a'][1])
    if isinstance(a, list): return ' / '.join(str(x[0]) for x in a if isinstance(x, list)) or ' / '.join(map(str, a))
    return ' — '.join(str(x) for x in l['a'][:2] if isinstance(x, str))
# --- scene plan (what is on screen for each paragraph, taken from the rendered edit plan) ---
scenes = []
for s in plan['scenes']:
    rows = []
    for j, para in enumerate(s['paragraphs'], 1):
        cuts = [c for c in plan['cuts'] if c['scene'] == s['id'] and c['paragraph'] == j]; cards = [l for l in plan['layers'] if l.get('scene') == s['id'] and l.get('paragraph') == j and l['fn'] not in ('marks', 'dim', 'chip')]
        rows.append({'paragraph': f"{s['id']}-{j}", 'videoTime': tc(cuts[0]['startFrame'] / 60) if cuts else None,
                     'shots': [{'cut': c['id'], 'source': c['source'], 'picture': c['kind'], 'class': c['footage'], 'sourceIn': c['sourceStart'], 'seconds': round(c['frames'] / 60, 2), 'heldFrames': c['holdFrames'],
                                **({'highlightedOnPage': c['mark']['text']} if c.get('mark', {}).get('text') else {}), **({'url': c['url']} if c.get('url') else {})} for c in cuts],
                     'cards': [{'kind': l['fn'], 'text': card_text(l), 'in': tc(l['tIn']), 'out': tc(l['tOut'])} for l in cards]})
    scenes.append({'scene': s['id'], 'title': s['title'], 'start': tc(s['startFrame'] / 60), 'end': tc(s['endFrame'] / 60), 'paragraphs': rows})
footage = {'officialMedia': {k: {x: v[x] for x in ('page', 'publisher', 'width', 'height', 'fps', 'duration', 'sha256', 'role', 'rights', 'note') if x in v} for k, v in official.items() if any(c['source'] == 'O:' + k for c in plan['cuts'])},
           'ownRecordings': {k: {'url': v['url'], 'pageTitle': v.get('pageTitle'), 'recordedAt': v.get('recordedAt'), 'width': v['width'], 'height': v['height'], 'fps': v['fps'], 'sha256': v['sha256'], 'zoom': v.get('zoom'),
                                 'highlights': [m['text'] for m in (v.get('marks') or []) if m.get('text')], 'hiddenNonArticleBlocks': len(v.get('hiddenBlocks') or [])} for k, v in rec['recordings'].items() if any(c['source'] == 'R:' + k for c in plan['cuts'])},
           'notUsed': {'recordings': sorted(k for k in rec['recordings'] if not any(c['source'] == 'R:' + k for c in plan['cuts'])), 'skipped': rec.get('skipped', {})},
           'audio': 'All third-party media are shown muted. Narration: approved Qwen3-TTS voice. Music: Nimbus — Eveningland (YouTube Audio Library).'}
pp = read(P / 'planning/production-plan.json')
pp.update({'status': 'local-final-review-candidate', 'updatedAt': now, 'scenePlan': scenes, 'footage': footage,
           'measured': {'durationSeconds': round(plan['totalFrames'] / 60, 2), 'bodySeconds': round(plan['bodyFrames'] / 60, 2), 'share': plan['measuredShare'], 'shareNote': 'reported only (reality-check-no-ratio-v1); body excludes the 2 s branding and the 10 s membership ending',
                        'heldFrames': plan['heldFrames'], 'heldFramesNote': 'a recorded page parked on the highlighted sentence is held on its last frame while the sentence is being read; no loops or speed changes', 'cuts': len(plan['cuts']), 'captions': len(layout['rows']), 'cards': sum(l['fn'] not in ('marks', 'dim', 'chip') for l in plan['layers'])},
           'nextAction': 'User reviews the local captioned master. Upload (private) only after that review, with the same SHA256.'})
pp['boundaryLinks'] = [b.replace("보겔의 '아이디어의 수'로", "보겔의 '아이디어의 개수'로") for b in pp['boundaryLinks']]
write(P / 'planning/production-plan.json', pp)
# --- review ledger ---
def record(check, coverage, method, status, evidence, limitations=''):
    return {'checkId': check, 'inputHashes': masters, 'rangeOrCoverage': coverage, 'method': method, 'status': status, 'evidencePath': evidence, 'observedAt': now, 'reusedFrom': None, 'limitations': limitations}
sims = {s['scene']: round(s['similarity'], 3) for s in voice['scenes']}; fsims = {s['scene']: s['similarity'] for s in asr['scenes']}
joins = [round(j['speechMedianDifferenceDb'], 2) for j in continuity['sceneJoins']]
records = [
    record('source-and-claim-verification', '6 scenes / 35 paragraphs', 'Every claim re-read on the primary page (OpenAI announcement pages, Steam store page, the developer\'s X post) or on the cited article; pasted third-party transcript used only to identify the news items; corrections and removed items listed in planning/production-plan.json', 'pass', 'projects/gpt-ada-game-dev-claims/sources/SOURCES.md', 'the clone itself was not obtained or verified by us or by any outlet we found; the video says so'),
    record('line-level-tts', f"{len(levels['lines'])} line takes / 6 scenes", f"approved Qwen3-TTS 1.7B voice, one take per paragraph line, speech-frame median matched to {levels['equalization']['targetSpeechFrameMedianDbfs']} dBFS before assembly; line median range {levels['lineMedianRangeDb']['before']:.1f} dB -> {levels['lineMedianRangeDb']['after']:.1f} dB", 'pass', (N / 'line-levels.json').relative_to(R).as_posix(), 'take 01-02 starts with 보시는 게임은 (script and captions were matched to the spoken take)'),
    record('scene-batch-whole-pcm-asr', '6 scenes', f'qwen3-tts/review_project_narration.py (whisper-large-v3-turbo) on the assembled scene PCM; similarities {sims}; remaining differences read as ASR spellings of correct speech (names, numbers)', 'pass', (N / (project['tts']['filenameStem'] + '.asr-review.json')).relative_to(R).as_posix(), 'ASR evidence only'),
    record('final-mix-asr', 'whole encoded captioned master, per scene', f'production/review-final-mix.py on the audio decoded from the captioned MP4 (narration under music); similarities {fsims}', 'pass' if asr['similarity'] >= 0.9 else 'review', 'projects/gpt-ada-game-dev-claims/production/local/edit/qa/final-mix-asr.json', 'ASR evidence only; human listening pending'),
    record('narration-level-continuity', f"{sum(s['speechWindows'] for s in continuity['scenes'])} speech windows + {len(joins)} scene joins", f"source PCM -> narration stem -> encoded audio compared in 0.4 s speech-active windows; flagged voice-transfer windows {len(continuity['flaggedVoiceTransferWindows'])}; sustained local-drop candidates {len(continuity['sustainedLocalDropCandidates'])} (see limitations); scene-join median differences {joins} dB; global gain {audio['globalGainDb']:.2f} dB after onset taming", 'pass-measured-listening-pending', 'projects/gpt-ada-game-dev-claims/production/local/edit/qa/audio-continuity.json', 'all 15 candidates fall on sentence-final decays (qa/level-candidate-review.json, measured on the previous master whose AAC stream hash is identical to the current one); human contextual listening pending'),
    record('decode-pts-audio-integrity', 'whole clean + captioned', f"verify-output.py: full decode, uniform 1/60 s PTS, {integrity['outputs'][0]['frames']} frames each, identical AAC in both files; encoded I {loud['input_i']} LUFS, TP {loud['input_tp']} dBTP, LRA {loud['input_lra']}", 'pass', 'projects/gpt-ada-game-dev-claims/production/local/edit/qa/integrity.json'),
    record('captions', f"{len(layout['rows'])} cues KO, same timings EN", 'script-aligned cues from whole-narration word timestamps; clause regrouping at 3 boundaries; every cue measured inside the fixed boxed-white-forest-v1 box at 960,970 (max 2 lines); contact sheets of every cue midpoint viewed', 'pass', 'projects/gpt-ada-game-dev-claims/production/local/edit/caption-layout.json', 'caption-clause-keyword-v1 colour spans as planned in the ASS file; SRT plain'),
    record('picture-review', f"{len(plan['cuts'])} cuts, every cue midpoint and cut in/out", 'storyboard composites before the overlay render, contact sheets of the overlaid body, then all 20 decoded contact sheets of the first captioned master; after the round-3 re-cut, the sheets covering every changed range of the current master plus a 12-frame 375 px-wide reduction; shot-change detection on the six official videos against every cut edge; card/caption/highlight collisions computed from layer bounds (0)', 'pass-by-production-review', 'projects/gpt-ada-game-dev-claims/production/local/edit/qa', 'frame sampling, not continuous human viewing; unchanged ranges of the current master were viewed on the previous master (same cuts, layers and captions there); at 375 px the captions, card headings, list items and numbers are readable, the chip sub-lines and card footnotes (26-28 px at 1080p) are not'),
]
ledger = {'schemaVersion': 1, 'slug': project['slug'], 'policyId': 'preproduction-first-v1', 'updatedAt': now, 'masterHashes': masters, 'records': records,
          'teachingVisualReview': read(P / 'production/teaching-review.json') if (P / 'production/teaching-review.json').exists() else None,
          'humanListening': 'pending — not done', 'pronunciationListening': 'pending — not done', 'humanViewing': 'pending — not done', 'userReview': 'pending — local links delivered, no review recorded yet',
          'publicRights': 'OpenAI announcement videos and the SPGP store trailer are third-party media shown muted for news commentary with our narration and marks; no license was obtained; credited at the bottom of the description. Article, store and post screens are our own recordings (non-article elements hidden; audit in sources/recordings.json). Music: YouTube Audio Library track with the stored license file.',
          'encodedLoudness': loud, 'reuseRule': 'evidence is reused only for identical master hashes'}
write(P / 'production/review-ledger.json', ledger)
# --- checkpoint + manifest ---
duration = round(plan['totalFrames'] / 60, 2)
write(P / 'production/checkpoint.json', {'schemaVersion': 1, 'slug': project['slug'], 'updatedAt': now, 'stage': 'local-final-review-delivered-not-uploaded',
    'completed': ['topic from the user\'s pasted transcript; every item re-verified on primary/secondary sources; independent script (6 scenes, 35 paragraphs, KO + EN)',
                  'official announcement media fetched at 1080p from the OpenAI pages and the Steam store (13 files, 6 used)', 'own headful browser recordings of 11 pages with highlighted sentences (GameRant skipped: bot check shown, not bypassed)',
                  'Qwen3-TTS line-level narration (35 takes), whole-PCM ASR and alignment', f"edit plan: {len(plan['cuts'])} cuts, {len(layout['rows'])} captions, cards and highlights; overlay render; mix; clean/captioned pair",
                  'verify-output integrity, level continuity, final-mix ASR, contact-sheet review at 1080p and 375 px', 'collector: four files delivered locally'],
    'blockers': [], 'nextAction': 'User reviews output/gpt-ada-game-dev-claims/gpt-ada-game-dev-claims.captioned.mp4. After that review: private YouTube upload of the same SHA256, thumbnail, KO/EN subtitle files, English metadata, card, end screen, shopping-tag check, companion wiki article.',
    'notDone': ['YouTube upload (waits for the user\'s review)', 'thumbnail (planned for the upload stage)', 'companion wiki article (needs the uploaded video)', 'human viewing/listening'],
    'gpuPolicy': 'cooperative lease file only; no foreign process termination; no CPU fallback', 'masterHashes': masters,
    'localReview': {'folder': 'output/gpt-ada-game-dev-claims', 'captioned': 'output/gpt-ada-game-dev-claims/gpt-ada-game-dev-claims.captioned.mp4', 'physicalFolder': delivery['directory'], 'durationSeconds': duration, 'userReview': 'pending'}})
project['status'] = 'local-final-review-candidate'; project['video']['durationSeconds'] = duration
e = project['editing']; body = plan['bodyFrames'] / 60; share = plan['measuredShare']
e.update({'timingStatus': 'measured-and-asr-aligned', 'actualGameplaySeconds': 0, 'actualGameplayShare': 0, 'actualCommercialGameplaySeconds': 0, 'actualExplanationSeconds': None,
          'measuredScreenShare': {**share, 'bodySeconds': round(body, 2), 'note': 'own browser recordings / official announcement media / official game trailer, by dominant picture; cards are overlays and are not counted separately; no quota (reality-check-no-ratio-v1)'}})
e['exampleInterleaving']['planningPath'] = 'projects/gpt-ada-game-dev-claims/planning/production-plan.json'; e['exampleInterleaving']['reviewStatus'] = 'production review done on the rendered master; human review pending'
project['finalRender'] = {'masterHashes': masters, 'durationSeconds': duration, 'openItems': ['사람이 직접 보고 듣는 검수는 아직 하지 않았습니다.', '유튜브 업로드 전입니다(검수 후 같은 파일로 비공개 업로드).', '썸네일은 업로드 단계에서 만듭니다.'], 'knownIssues': []}
write(P / 'project.json', project)
print(json.dumps({'masters': masters, 'duration': duration, 'finalMixAsrMin': asr['similarity'], 'joins': joins}, ensure_ascii=False))
