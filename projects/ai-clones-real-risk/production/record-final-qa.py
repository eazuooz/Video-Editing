"""Record observed review evidence for the unchanged final master."""
from pathlib import Path
import datetime
import hashlib
import json

P = Path(__file__).resolve().parent
Q = P / 'local/qa'
read = lambda p: json.loads(p.read_text(encoding='utf-8'))

def save(p, data):
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

visual = read(Q / 'visual-frame-index.json')
technical = read(Q / 'technical-report.json')
text = read(Q / 'text-review.json')
browser = read(Q / 'browser-review.json')
assert visual['masterSha256'] == technical['inputs']['captioned'] == browser['masterSha256']
assert len(visual['samples']) == 392
assert len(list(Q.glob('contact-*.jpg'))) == 44
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat()
visual.update(
    actuallyViewed=True,
    reviewedAtKst=now,
    reviewedSheets=list(range(1, 45)),
    reviewScope='All44 contact sheets containing392 sampled final frames: every216 caption midpoint, cut boundaries and reveal checkpoints. Opening and chapter playback checked separately in browser. This is not continuous full-duration human viewing.',
    findings='No sampled text clipping, missing glyphs, diagram/caption collision or unintended covered explanation. Fade-in checkpoints intentionally dim. Original branding/member end preserved.',
    humanListening=False,
)
save(Q / 'visual-frame-index.json', visual)
technical['visualInspection'] = {
    'status': 'sampled-frame-review-complete',
    'sampleCount': 392,
    'contactSheetsActuallyViewed': 44,
    'scope': visual['reviewScope'],
    'blockingVisualFindings': [],
    'browserEvidence': 'production/local/qa/browser-review.json',
    'actualPhonePlayback': False,
}
save(Q / 'technical-report.json', technical)
evidence = {}
for name in ['technical-report.json', 'visual-frame-index.json', 'text-review.json',
             'browser-review.json', 'audio-report.json', 'level-continuity.json',
             'mix-attenuation.json', 'game-audio-alignment.json']:
    path = Q / name
    evidence[name] = hashlib.sha256(path.read_bytes()).hexdigest()
save(P / 'final-qa-summary.json', {
    'status': 'local-review-ready; user-viewing-and-listening-pending',
    'updatedAtKst': now,
    'masterSha256': visual['masterSha256'],
    'durationSeconds': 570.616667,
    'format': '1920x1080 / 60fps / AAC48kHz stereo',
    'framesPerVideo': 34237,
    'fullDecodeAndContinuousPTS': 'passed-both-clean-and-captioned',
    'identicalDecodedFinalAudio': True,
    'captions': {'ko': 216, 'en': 216, 'boxBounds': 'passed'},
    'visualInspection': technical['visualInspection'],
    'sourceAndFinalASR': 'all31paragraphs-actually-read-and-compared',
    'missingOrRepeatedSentencesFound': False,
    'audio': {
        'integratedLUFS': -17.02, 'truePeakDbTP': -1.95,
        'sustainedMixAttenuationAtLeast6dBForHalfSecond': False,
        'adjacentParagraphLevelJumpsAtLeast3dB': False,
        'quietSourceRangesForContextualListening': 60,
        'humanListening': False,
        'pronunciationListeningPending': text['pronunciationListeningPending'],
    },
    'browserReview': browser,
    'wiki': 'https://www.yamyamcoding.com/4290b1ff-a61e-8142-b737-c3e4848f4124',
    'userApproval': 'pending-current-complete-master',
    'youtubeUpload': 'not-authorized-not-performed',
    'evidenceSha256': evidence,
})
print('Recorded 392 observed frames / 44 sheets; human listening remains pending.')
