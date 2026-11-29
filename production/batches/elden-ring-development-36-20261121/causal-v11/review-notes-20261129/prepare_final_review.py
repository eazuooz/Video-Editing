"""Bind the nine inspected encodes to the saved-note collector, without publishing."""
from pathlib import Path
import hashlib
import json

N = Path(__file__).resolve().parent
W = Path('D:/YamyamProduction/elden-ring-development-36-causal-v11')


def read(p):
    return json.loads(Path(p).read_text('utf8'))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def pin(p):
    return dict(path=str(Path(p).resolve()), sha256=sha(p))


def save_once(p, data):
    text = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    if p.exists():
        assert p.read_text('utf8') == text, p
    else:
        p.write_text(text, 'utf8')


def main():
    progress_path = W / 'selected-finish/9faae06eace4/progress.json'
    progress = read(progress_path)
    assert progress['finished'] and not progress['renderOnly']
    request = read(N / 'plan.json')
    rows = {r['episode']: r for r in progress['rows']}
    assert set(rows) == set(request['contentRevision'])
    decisions = read(N / 'final-asr-decisions.json')
    assert set(decisions) == set(rows)
    selected = read(N / 'available-selection.json')
    selected['scope'] = 'Three title revisions and nine content revisions; saved-note scope only.'
    selected['edits'] = {}
    selected['resolutions'] = read(N / 'final-content-resolutions.json')
    visual = read(N / 'title-visual-review.json')
    checks = []
    for n, row in rows.items():
        out = Path(row['output'])
        proof_path = out / 'render-proof.json'
        assert sha(proof_path) == row['renderProofSha256']
        proof = read(proof_path)
        movie_hash = sha(out / 'captioned.mp4')
        assert movie_hash == proof['captioned']['sha256']
        edit = read(row['edit'])
        lock = read(edit['lock'])
        assert sha(edit['lock']) == proof['voiceLockSha256']
        assert proof['actualGameplayBodyFrames'] == proof['nativeUnityFrames']
        mix_path = out / 'voice-qa-mix' / f'{n}.json'
        mix = read(mix_path)
        assert sha(mix_path) == row['mixAsrSha256']
        assert mix['sha256'] == movie_hash
        assert mix['expected'] == ' '.join(lock['narrationKo'])
        decision = decisions[n]
        assert decision['captionedSha256'] == movie_hash
        assert decision['differences'] == mix['differences']
        assert decision['contentCoverageConfirmed']
        for source_review in decision.get('sourceRecognition', []):
            assert sha(source_review['path']) == source_review['sha256']
        contexts = []
        for context_pin in decision.get('contexts', []):
            context = read(context_pin['path'])
            assert sha(context_pin['path']) == context_pin['sha256']
            assert context['sourceEncodedSha256'] == movie_hash
            assert not context['wholeMixRerun']
            contexts.append(dict(review=context_pin))
        picture_path = N / ('encoded-picture-review-29-v2.json' if n == '29' else f'encoded-picture-review-{n}.json')
        picture = read(picture_path)
        assert picture['captionedSha256'] == movie_hash and picture['changedPictureSamplesReviewed']
        sheet = picture['contactSheet']
        assert sha(sheet['path']) == sheet['sha256']
        levels = read(out / 'local-audio-review-v2.json')
        assert levels['sourceStemGainPreserved']
        assert levels['unresolvedJoinCount'] == 0 and levels['encodedMixPeakDbfs'] < -1
        candidates = sum(len(t['suspectedDrops']) for t in levels['takes'])
        qa = dict(
            episode=n, captionedSha256=movie_hash, contentCoverageConfirmed=True,
            scope='Script/evidence/whole-mix ASR and inspected causal picture beats; human listening and real-time playback remain pending.',
            savedNote=request['requests'][n]['note'], resolution=selected['resolutions'][n],
            render=pin(proof_path), edit=pin(row['edit']), sourceLock=pin(edit['lock']),
            wholeMixAsr=pin(mix_path), differences=mix['differences'],
            differenceReview=decision['reason'], contexts=contexts,
            sourceRecognition=decision.get('sourceRecognition', []),
            remainingRecognitionAmbiguity=decision.get('remainingRecognitionAmbiguity', []),
            pictureReview=pin(picture_path), observations=picture['observations'],
            localAudioReview=pin(out / 'local-audio-review-v2.json'),
            sourceStemGainPreserved=True, joinsWithAbruptMedianChange=0,
            numericalProsodyCandidates=candidates,
            audioInterpretation='Numerical speech-level candidates are retained for contextual human listening; no source-to-stem gain pumping or abrupt join was detected.',
            actualHumanListening=False, fullRealtimePlayback=False, humanApproval=False,
        )
        save_once(N / f'content-review-{n}.json', qa)
        selected['outputs'][n] = str(out)
        selected['edits'][n] = row['edit']
        visual[n] = picture
        checks.append(dict(episode=n, output=str(out), captionedSha256=movie_hash,
                           wholeMixSimilarity=mix['similarity'], numericalProsodyCandidates=candidates,
                           gameFrames=proof['actualGameplayBodyFrames'], unityFrames=proof['nativeUnityFrames'],
                           encodedMixPeakDbfs=levels['encodedMixPeakDbfs']))
    assert len(selected['outputs']) == 12 and len(visual) == 12
    save_once(N / 'visual-review.json', visual)
    save_once(N / 'final-selection.json', selected)
    save_once(N / 'final-precollection-validation.json', dict(
        allSelectedReady=True, nativeCapture=pin(N / 'all-nine-full-native-complete.json'),
        completedQueue=pin(progress_path), selected=checks,
        finalPageReplaced=False, actualHumanListening=False, humanApproval=False,
    ))
    print(json.dumps(dict(selectedContent=len(checks), selectedTitles=3, collectorReady=True)))


if __name__ == '__main__':
    main()
