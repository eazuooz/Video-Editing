"""115 Noita, v2. Build an in-memory draft only. No media jobs, locks or writes."""
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import re

import sibling_manifest as catalog
from sibling_manifest import document, require

P = catalog.PROJECT
R = P.parents[1]
D = catalog.STATUS.parent.parent
Q = D/'review/115'
LESSON = P/'drafts/115-lesson-v2.json'
PIN = '68a0e7d699581903bca9926b434669f494ae05f575029faad45f5c585600a2a9'
ORDER = 'G1 D1 D2 D3 D12 D4 D5 D6 G2 D7 D8 D9 D10 D11 G3'.split()
GAMES = {'G1': ('o0JQ-m8RcEk', 64842, 65056), 'G2': ('o0JQ-m8RcEk', 13350, 13597),
         'G3': ('IQ_9Ii45Ngg', 51966, 52241)}


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def signature(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def vacant():
    for base, name in ((P, 'plans/115.json'), (P, 'trials/115.json'), (P, 'delivery/115.json'),
                       (D, 'review/115/pilot.json'), (D, 'audio/115'), (D, 'output/115')):
        path = base/name
        require(path.resolve() == base.resolve()/name and not path.exists() and not path.is_symlink(),
                f'Inspect previous catalog work first: {name}')
    require(not any(Q.glob('voice-*.json')), 'Existing voice evidence')


def inputs():
    entries, old, claims, records, pending = catalog.scope()
    require(115 in pending and 115 not in old and entries[115]['refs'] == ['B66'] and
            115 in records and claims[115]['state'] == 'local-final-review', 'Review 115 scope')
    ctl = document(R/'shared/publishing/video-production-control.json')[0]
    policy = ctl['scriptDemoEngineChoice']
    require(document(P/'project.json')[0]['slug'] == P.name == 'shorts-dev-catalog' and
            ctl['shortsReferenceGameSwapPolicy']['upgrade']['id'] == 'shorts-reference-upgrade-v1' and
            policy['candidates'] == ['Unity', 'Unreal'] and policy['actualGameplaySeparate'] and
            policy['pilotBeforeFullCapture'] and not policy['automaticApproval'], 'Production policy')
    lesson, pin = document(LESSON)
    require(pin == PIN and lesson['policy'] == policy['id'] == 'script-demo-engine-choice-v1' and
            lesson['version'] == 2 and lesson['status'] == 'draft' and lesson['localReviewOnly'] and
            all(lesson[k] is False for k in ('approvedForNarration', 'voiceLocked', 'voiceTimed',
                'scriptLocked', 'selected', 'humanApproved', 'publicUseConfirmed', 'pilotAccepted',
                'finalCapture', 'uploaded', 'videoComplete')), 'Not the reviewed revision draft')
    docs = {}
    for name, expected in lesson['inputs'].items():
        path = R/name
        if path.suffix == '.json':
            docs[path], actual = document(path)
        else:
            actual = sha(path)
        require(expected == actual, f'Changed lesson input: {name}')
    pins = {R/k: v for k, v in lesson['inputs'].items()}
    plan = catalog.SIBLING/'plans/115.json'
    record = docs[catalog.SIBLING/'records/115.json']
    edit = docs[catalog.ROOT/'work/115/edit.json']
    require(pins[plan] == record['planSha'] == edit['planSha'] and record['shots'] == edit['shots']
            and pins[R/lesson['priorDraft']] == lesson['draftSha'], 'Changed revision lineage')
    return lesson, docs, pins


def reference(lesson, docs):
    ref = lesson['reference']
    source = docs[P/'queue.json']['sources']['B66']
    survey = docs[Q/'reference-survey.json']['B66']
    checkpoint = document(P/'reference-checkpoint.json')[0]['items']['B66']
    transcript = Q.parent/'reference/asr/B66.json'
    require(lesson['code'] == ref['code'] == 'B66' and set(lesson['refmap']) == {'B66'} and
            len(lesson['refmap']['B66']) == 6 and ref['url'] == source['url'] and
            not ref['reuseAudio'] and not ref['reuseVideo'] and
            source['combinedSha'] == survey['source'] == ref['sourceRecordSha'] and
            checkpoint['audio'] == survey['audio'] == ref['audioRecordSha'] == docs[transcript]['audio_sha256'] and
            checkpoint['asr'] == survey['transcript'] == ref['asrRecordSha'] == sha(transcript) and
            checkpoint['words'] == len(docs[transcript]['words']) == 58 and
            len(survey['times']) == ref['sheetFrames'] == 64, 'B66 reference')
    facts = docs[P/'trials/115-116-revision-inputs-v1.json']['facts']['115']
    note = lesson['sourceNotes'][0]
    require(note['url'].rstrip('/') == facts['url'].rstrip('/') and
            [s['cues'] for s in note['supports']] == [[20, 21, 22], [46], [47]], 'Developer evidence')


def paragraphs(lesson):
    require(lesson['n'] == 115 and lesson['game'] == '노이타' and lesson['gameEn'] == 'Noita' and
            all(game in title.split('#')[0] and title.count('#') == 5 for game, title in
                [('노이타', lesson['title']), ('Noita', lesson['titleEn'])]), 'Noita title')
    lines, actions = lesson['lines'], lesson['cueActions']
    require([r['id'] for r in lines] == list(range(1, 48)) and set(actions) == set(map(str, range(1, 48))),
            'Expected 47 paired cues')
    scenes = []
    for i, (shot, group) in enumerate(groupby(lines, key=lambda r: r['shot']), 1):
        cues = list(group)
        for row in cues:
            action = actions[str(row['id'])]
            require(re.fullmatch('[가-힣 .,!?…·“”‘’]+', row['ko']) and re.search('[A-Za-z]', row['en']) and
                    row['ko'].count(action['spokenKo']) == 1 and action['action'].strip() and
                    ('sourceCueId' in action) == (shot.startswith('D') and shot != 'D12') and
                    ('anchorSourceF60' in action) == shot.startswith('G'), f"Check cue {row['id']}")
        text = ' '.join(row['ko'].strip() for row in cues)
        scenes.append(dict(id=f's{i:02}', shot=shot, text=text, cues=cues, textSha=sha256(text.encode()).hexdigest()))
    require([r['shot'] for r in scenes] == lesson['storyOrder'] == ORDER, 'Changed story order')
    return scenes


def games(lesson, docs, pins):
    study = docs[R/lesson['gameReview']]
    require(set(lesson['gameCandidates']) == set(study['shots']) == set(GAMES), 'Game shot scope')
    result = {}
    for shot, (clip, start, stop) in GAMES.items():
        g = lesson['gameCandidates'][shot]
        src = study['sources'][clip]
        note = study['shots'][shot]
        cut = note['proposal']
        folder = D/'game'/clip
        evidence, log = folder/'evidence.json', Path(g['frameLog'])
        ev, meta = docs[evidence], docs[log]
        file = folder/'game.mp4'
        stream, = ev['probe']['streams']
        require(file == Path(g['sourceFile']) == folder/ev['name'] and file.resolve() == D.resolve()/file.relative_to(D) and
                file.stat().st_size == g['size'] and clip == g['clip'] == ev['id'] == meta['clip'] and
                pins[evidence] == g['evidenceSha'] == meta['evidence'] and pins[log] == src['frameLogSha'] and
                ev['sha256'] == g['recordedSha256'] == meta['source'] == src['sourceShaRecorded'] and
                meta['sourceRehashed'] and meta['decoded'] and not meta['confirmed'] and
                [stream['width'], stream['height'], stream['avg_frame_rate']] == [1920, 1080, '60/1'] and
                stop/60 <= float(ev['probe']['format']['duration']), f'{shot} evidence')
        require(all(x['localReviewOnly'] and not x['publicUseConfirmed'] for x in (g, ev, src, meta)) and
                g['provisional'] and not g['confirmed'] and g['observation'].strip() and ev['silentVideoOnly'] and
                not any(x['sourceAudio'] for x in (g, src, meta)) and ev['license'].startswith('Creative Commons Attribution') and
                g['credit'] == meta['credit'] == src['credit'] == {k: ev[k] for k in ('author', 'url', 'title', 'license')},
                f'{shot} local rights or audio')
        raw = docs[Path(g['shotLog'])]
        clock = meta['clock']
        a, b = cut['logIndices']
        require(meta['shotsSha'] == signature(meta['shots']) == src['shotsSha'] and raw == meta['shots'][shot] and
                raw['viewport'] == g['viewport'] and clock['timeBase'] == g['timeBase'] == [1, 15360] and
                not clock['repeatedPts'] and clock['intervals'] == [[256, clock['packetCount']-1]] and
                g['sourceF60'] == cut['sourceF60'] == [start, stop] and 0 <= a < b <= len(raw['pts']) and
                cut['count'] == b-a == stop-start and g['sourcePts'] == cut['pts'] == [start*256, stop*256] and
                raw['pts'][a:b] == list(range(start*256, stop*256, 256)), f'{shot} frame clock')
        for key, field in [('fullFrameHashes', 'fullHashesListSha'), ('pixels', 'cropHashesListSha')]:
            values = raw[key][a:b]
            require(len(values) == b-a and signature(values) == g[field] == cut[field], f'{shot} {key}')
        require(raw['cues'] == g['cues'] == [r['id'] for r in lesson['lines'] if r['shot'] == shot] ==
                [r['id'] for r in note['cueImpact']], f'{shot} cues')
        anchors = []
        for cue in note['cueImpact']:
            action = lesson['cueActions'][str(cue['id'])]
            lo, hi = action['anchorSourceF60']
            require(start <= lo < hi <= stop and cue['windowF60'] == [lo, hi], f'{shot} anchor')
            anchors.append(dict(id=cue['id'], spokenKo=action['spokenKo'], sourceF60=[lo, hi]))
        result[shot] = dict(clip=clip, recordedSha256=ev['sha256'], frames=stop-start, sourceF60=[start, stop],
                            viewport=g['viewport'], anchors=anchors, confirmed=False, sourceAudio=False)
    return result


def pilots(lesson, docs, pins):
    sand_file = Q/'sand115-fa3ffe0e0414cb7a-check.json'
    sand = docs[sand_file]
    guide = docs[P/'trials/115-guide-review-v2.json']
    report, proof = document(Q.parent/guide['report'])
    require(proof == guide['reportSHA'] and report['source'] == pins[sand_file] and
            pins[P/'guide115_v2.py'] == report['guide'] == guide['guide'] and len(report['annotations']) == 338 and
            guide['resolved'] == ['D9-registration', 'D11-pending'], 'Revised sand guides')
    engine = sand['inputs']['engine']
    assets = sand['inputs']['assets']
    require(engine['version'] in (R/engine['project']/'ProjectSettings/ProjectVersion.txt').read_text().splitlines()[0]
            and Path(engine['editor']).is_file() and set(assets) == set(lesson['assetSelection']['inputs']) and
            all(sha(R/k) == v for k, v in assets.items()), 'Unity project or hourglass changed')
    note = docs[R/lesson['guideReview']]['evidence']
    drop, overlay = docs[Path(note['check'])], docs[Path(note['proof'])]
    require(drop['ok'] and drop['traceCompared'] and drop['plan'] == overlay['draft'] == lesson['draftSha'] and
            overlay['checkSha'] == pins[Path(note['check'])] and overlay['traceSha'] == drop['trace'] and
            pins[Path(note['proof'])] == note['proofSha'], 'D12 evidence')
    for raw, count in ((sand, 169), (drop, 54)):
        folder = Path(raw['capture'])
        require(folder.resolve() == D.resolve()/'work'/folder.name and not raw['flags'] and raw['sampledOnly'] and
                sha(folder/'trace.jsonl') == raw['trace'] and len(raw['checks']) == len(raw['frames']) == count and
                all(f'{i:05}.png' in raw['frames'] and (folder/f'{i:05}.png').stat().st_size for i in range(count)),
                f'Pilot metadata or missing frames: {folder.name}')
    for row, sample in zip(drop['checks'], overlay['samples'], strict=True):
        require(row['pose'] == sample['pose'] and row['floor'] == sample['floor'] and
                sample['pngSha'] == drop['frames'][f"{row['frame']:05}.png"], 'Drop sample mismatch')
    original = docs[P/'drafts/115-pilot.json']['lines']
    actions = lesson['cueActions']
    result = {}
    for demo in lesson['experiments']:
        shot, ids = demo['shot'], demo['cues']
        require(ids == [r['id'] for r in lesson['lines'] if r['shot'] == shot] and
                demo['project'] == engine['project'] == 'unity/VideoEditing' and demo['engine'] == 'Unity' and
                demo['assets'] == '003/EA03_Items_Alch_HourGlass_01a.fbx' and
                all(demo[key].strip() for key in ('question', 'change', 'result', 'needs')) and
                'Unity' in demo['why'] and 'Unreal' in demo['why'], f'{shot} engine comparison')
        if shot == 'D12':
            for cue, idx, tick, word in ((14, 46, 48, '남아요'), (15, 51, 36, '한 줄')):
                event = demo['sync'][str(cue)][-1]
                row = overlay['samples'][idx]
                pose = row['pose']
                require(event['samples'][0] == idx and event['anchor'] == actions[str(cue)]['spokenKo'] == word and
                        (pose['id'], pose['tick'], pose['turn'], row['floor']) == (cue, tick, 8, [3, 4]),
                        f'D12 answer timing {cue}')
            model_ids, a, b, raw_sha = ids, 0, 53, overlay['checkSha']
        else:
            a, b = demo['previousPilotSampleIds']
            model_ids = [actions[str(i)]['sourceCueId'] for i in ids]
            measured = list(dict.fromkeys(x['pose']['id'] for x in sand['checks'][a:b+1]))
            require(model_ids == measured and demo['sourceCueIds'] == [model_ids[0], model_ids[-1]] and
                    all(original[k-1]['shot'] == shot for k in model_ids), f'{shot} old model cue mapping')
            raw_sha = pins[sand_file]
        result[shot] = dict(modelIds=model_ids, cues=ids, samplesInclusive=[a,b], checkSha=raw_sha)
    require(len(lesson['experiments']) == 12 and list(result) == [s for s in ORDER if s.startswith('D')],
            'Expected 12 demonstrations')
    return result


def voice_profile():
    vox = R/'voxcpm-tts'
    cfg, profile = document(vox/'voice.json')
    driver = sha(vox/'channel_voice.py')
    require(profile == 'f6d650be37ea5754272669f439837f76f12e76314acb4ce8a1418a6dd2474f6d' and
            driver == 'b59b92c3973aa56e4c0c839519ceaf7336a29e8f5aca5e1c61f1c681db003be2' and
            sha(R/cfg['reference']) == '502a0feff7b2323c5f208e2b5d1124e6ba7b82362c60d889435c0dff4c04a243' and
            sha(R/cfg['referenceText']) == 'a22dbc1cc8a7d5bcaa8a412b5212439b86b51035bcaf692622374db48cffec20'
            and Path(cfg['python']).is_file() and all((Path(cfg['model'])/k).stat().st_size for k in
            ('model.safetensors', 'audiovae.pth')), 'Check approved VoxCPM2 profile and runtime')
    return dict(id=cfg['id'], sampleRate=cfg['sampleRate'], profile=profile, driver=driver)


def build():
    """Read current metadata and return proposed shot texts. Never a production permission."""
    vacant()
    lesson, docs, pins = inputs()
    reference(lesson, docs)
    scenes = paragraphs(lesson)
    slots = games(lesson, docs, pins)
    demos = pilots(lesson, docs, pins)
    return dict(n=115, lessonSha=PIN, draft=lesson, scenes=scenes, gameSlots=slots, pilots=demos,
                channel=voice_profile(), metadataChecked=True, mediaRehashed=False,
                approvedForNarration=False, localReviewOnly=True, scriptLocked=False,
                protectedSibling={p.as_posix(): h for p, h in pins.items() if
                                  p.is_relative_to(catalog.SIBLING) or p.is_relative_to(catalog.ROOT)},
                pending=['Rehash reference, both games and all trial frames before a separate local lock.',
                         'Bind verified Unity captures, guides and game cuts to a new catalog plan.',
                         'Use a guarded 115-only VoxCPM2 worker, never sibling takes or verdicts.',
                         'Check whole words, hearing, game fit and D12 reveal timing against new audio.'])
