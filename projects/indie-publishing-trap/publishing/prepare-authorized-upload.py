"""Bind the user's explicit upload request to the unchanged reviewed master."""
from pathlib import Path
import hashlib
import json
from datetime import datetime, timezone

P = Path(__file__).resolve().parents[1]
R = P.parents[1]
TITLE = '게임은 많이 팔렸는데, 내 돈은 어디 갔을까? 투자받았다고 좋아했는데… 퍼블리싱 계약서에 숨은 비용 | #레드브릭하우스 #인디케이터 #웹젠 #네오위즈'
TITLE_EN = "Where Did the Money Go? Publishing's Hidden Costs | #Redbrickhouse #INDIECATER #Webzen #NEOWIZ"
USER = TITLE + ' 이제목으로 업로드 해줘 내일 오전 7시 그리고 나머지 영상은 뒤로 하루씩 밀어줘'
SHA = 'cc6b1d3e5563e9baebabf4bd49827847cc11e6ea87ac0d49230614a5a6c43f58'
NOW = datetime.now(timezone.utc).isoformat()
D = P / 'production/local/critical-v3-final-delivery/output/indie-publishing-trap'
MASTER = D / 'indie-publishing-trap.captioned.mp4'

def read(rel):
    return json.loads((P / rel).read_text('utf8'))

def write(rel, value):
    (P / rel).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', 'utf8')

assert len(TITLE) <= 100 and len(TITLE_EN) <= 100
with MASTER.open('rb') as f:
    assert hashlib.file_digest(f, 'sha256').hexdigest() == SHA

approval = {
    'recordedAt': NOW,
    'userDateKst': '2026-12-04',
    'userEvidence': USER,
    'approvalBasis': 'Explicit upload and scheduling request after delivery of this critical-v3 final review URL. No claim of separately observed human listening.',
    'masterSha256': SHA,
    'masterFile': MASTER.relative_to(R).as_posix(),
    'userApprovedForUpload': True,
    'humanListeningObserved': False,
    'title': TITLE,
    'titleCharacters': len(TITLE),
    'schedule': {'local': '2026-12-05T07:00:00+09:00', 'utc': '2026-12-04T22:00:00Z', 'timezone': 'Asia/Seoul', 'platformVerified': False},
    'otherSchedules': {'requestedChange': 'Shift the remaining scheduled videos one calendar day later, preserving their times and order.', 'platformInventoryPending': True},
    'noDeletionAuthorized': True,
    'noMediaReedit': True
}
write('publishing/upload-authorization-20261204.json', approval)

meta = read('publishing/metadata.json')
meta['title'] = {'ko': TITLE, 'en': TITLE_EN}
meta['visibility'] = 'schedule-authorized-platform-pending'
meta['schedule'] = approval['schedule']
meta['authorization'] = 'upload-authorization-20261204.json'
meta['titleBasis'] = 'Exact user-selected Korean title; commentary examines actual settlement disclosures and contract costs. Four requested company hashtags retained.'
write('publishing/metadata.json', meta)

project = read('project.json')
project['titles'] = meta['title']
project['status'] = 'approved-for-upload'
project['publishing'].update({'youtubeAuthorized': True, 'publicationAuthorized': True, 'approvedMasterSha256': SHA, 'approvalReceipt': 'publishing/upload-authorization-20261204.json', 'schedule': approval['schedule']})
project['publishReady'] = True
project['finalRender']['openItems'] = ['Actual user listening was not independently observed; upload explicitly approved.']
write('project.json', project)

plan = read('publishing/title-plan.json')
plan['userSelectedTitle'] = TITLE
plan['userSelectedAtKst'] = '2026-12-04'
plan['publicationAuthorized'] = True
plan['authorization'] = 'upload-authorization-20261204.json'
write('publishing/title-plan.json', plan)

checkpoint = read('production/checkpoint.json')
checkpoint['stage'] = 'critical-v3-authorized-upload-package-ready'
checkpoint['scope'] = 'Upload the approved critical-v3 captioned master, exact user-selected title and full channel settings; schedule for2026-12-05 07:00 Asia/Seoul. User additionally authorized shifting remaining scheduled videos one day later; actual platform scope and changes recorded by root.'
checkpoint['humanReview'] = 'explicit-upload-approval-after-final-review-delivery'
checkpoint['publicationAuthorized'] = True
checkpoint['youtubeAuthorized'] = True
checkpoint['approvedMasterSha256'] = SHA
checkpoint['uploadAuthorization'] = 'publishing/upload-authorization-20261204.json'
checkpoint['pending'] = ['Actual Studio upload and saved settings', 'Actual Studio schedule verification', 'Public wiki cache propagation']
checkpoint['updatedAt'] = NOW
write('production/checkpoint.json', checkpoint)

ledger = read('production/review-ledger.json')
ledger['humanApproval'] = True
ledger['uploadApproval'] = {'record': 'publishing/upload-authorization-20261204.json', 'masterSha256': SHA, 'basis': 'Explicit user request after final review delivery', 'humanListeningObserved': False}
ledger['reviews'].append({'stage': 'critical-v3-user-upload-authorization', 'recordedAt': NOW, 'status': 'approved-for-upload-and-scheduling', 'masterSha256': SHA, 'userEvidence': USER, 'humanListening': False, 'platformSaved': False})
write('production/review-ledger.json', ledger)

# Keep the complete current descriptions and their bottom source sections.
# English already had coaching/community; add the existing membership URL once.
enfile = P / 'publishing/upload-description.en.txt'
en = enfile.read_text('utf8')
membership = 'YouTube membership: https://www.youtube.com/channel/UCOgtkPoyC0VXhCs7Xk3jvjQ/join'
if membership not in en:
    en = en.replace('\nSources, footage and production tools\n', '\n' + membership + '\n\nSources, footage and production tools\n')
enfile.write_text(en.rstrip() + '\n', 'utf8')

descs = {lang: (P / f'publishing/upload-description.{lang}.txt').read_text('utf8') for lang in ['ko', 'en']}
assert all(len(t) <= 5000 for t in descs.values())
assert all('https://www.yamyamcoding.com/1430b1ff-a61e-8040-a542-d672d5d25328' in t for t in descs.values())
assert all('https://www.youtube.com/channel/UCOgtkPoyC0VXhCs7Xk3jvjQ/join' in t for t in descs.values())
(P / 'publishing/pinned-comment.ko.txt').write_text('퍼블리싱 계약에서 가장 먼저 확인하고 싶은 조건은 무엇인가요?\n\n계산표와 계약 점검표 · 얌얌위키\nhttps://www.yamyamcoding.com/42b0b1ff-a61e-81e3-b697-f6f18a30b7ba\n\n프로그래밍 과외\nhttps://www.yamyamcoding.com/1430b1ff-a61e-8040-a542-d672d5d25328\n', 'utf8')

review = read('production/final-review.json')
package = {
    'status': 'prepared-not-platform-saved',
    'preparedAt': NOW,
    'authorization': 'upload-authorization-20261204.json',
    'title': meta['title'],
    'titleCharacters': {'ko': len(TITLE), 'en': len(TITLE_EN)},
    'descriptionCharacters': {k: len(v) for k, v in descs.items()},
    'master': {'path': str(MASTER), 'sha256': SHA, 'bytes': MASTER.stat().st_size, 'width': 1920, 'height': 1080, 'fps': 60, 'durationSeconds': review['durationSeconds']},
    'files': {'thumbnail': str(P / 'publishing/thumbnail-v2.png'), 'koCaptions': str(D / 'indie-publishing-trap.ko.srt'), 'enCaptions': str(D / 'indie-publishing-trap.en.srt'), 'koDescription': str(P / 'publishing/upload-description.ko.txt'), 'enDescription': str(enfile)},
    'schedule': approval['schedule'],
    'playlist': {'name': meta['playlist'], 'id': None, 'actualStudioSelectionRequired': True},
    'language': 'ko',
    'audience': 'not-made-for-kids',
    'adSuitability': {'status': 'actual-content-and-platform-assessment-required', 'knownContent': 'Industry commentary, contract diagrams and brief promotional game excerpts. This package does not assert every rating category passed.'},
    'card': {'startSeconds': 0, 'title': '프로그래밍 과외', 'teaser': '프로그래밍 과외', 'url': 'https://www.yamyamcoding.com/1430b1ff-a61e-8040-a542-d672d5d25328'},
    'endScreen': {'startSeconds': review['durationSeconds'] - 10, 'endSeconds': review['durationSeconds'], 'elements': ['actual relevant channel playlist', 'own-channel subscribe', 'programming coaching external link'], 'note': 'Use actual Studio frame clock; preserve membership names/header.'},
    'pinnedComment': {'file': 'pinned-comment.ko.txt', 'status': 'prepared-pending-video-publication'},
    'sourcesAtAbsoluteBottom': True,
    'platformSaved': False
}
write('publishing/upload-package-20261204.json', package)
print(json.dumps({'titleLength': len(TITLE), 'enTitleLength': len(TITLE_EN), 'descriptionLengths': package['descriptionCharacters'], 'masterSha256': SHA, 'package': 'publishing/upload-package-20261204.json'}, ensure_ascii=False))
