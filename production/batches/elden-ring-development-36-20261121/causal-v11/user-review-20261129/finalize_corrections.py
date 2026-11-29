"""Reconcile only the four selected local revisions with existing ledgers."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
V11 = HERE.parent
REPO = V11.parents[3]
WORK = Path('D:/YamyamProduction/elden-ring-development-36-causal-v11')
TARGET = Path('C:/Users/1/Videos/YamyamProduction/elden-ring-development-36/pc-review-v11')
KEY = 'eldenRingDevelopment36_20261121'

def read(p): return json.loads(p.read_text('utf-8-sig'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p): return dict(path=str(p), sha256=sha(p))
def save(p, x): p.write_text(json.dumps(x, ensure_ascii=False, indent=2)+'\n', 'utf8')

def main():
    assert not (HERE/'completion-v1.json').exists()
    collection = read(HERE/'collection-v1.json')
    manifest = read(TARGET/'manifest.json')
    validation = read(HERE/'pc-review-code-validation-v2.json')
    assert collection['manifest']['sha256'] == sha(TARGET/'manifest.json')
    assert validation['pageSha256'] == sha(TARGET/'index.html') == collection['page']['sha256']
    assert validation['episodes'] == 36 and collection['unchanged32EntriesPreserved']
    selected = set(collection['scope'])
    rows = {e['id']:e for e in manifest['episodes']}
    backup = WORK/'user-review-02-03/prior-ledgers'
    backup.mkdir(parents=True, exist_ok=False)
    paths = [V11/'checkpoint.json', V11/'local-review-ready-v11.json', REPO/'shared/publishing/video-worklist.json', REPO/'docs/VIDEO_WORKLIST.md']
    for p in paths: shutil.copyfile(p, backup/p.name)
    ready, cp = read(paths[1]), read(paths[0])
    ready.update(version=manifest['version'], currentApprovedSpeakerTakes=145,
        durationSeconds=sum(e['media']['seconds'] for e in rows.values()),
        page=collection['page'], manifest=collection['manifest'], collection=pin(HERE/'collection-v1.json'),
        codeValidation=pin(HERE/'pc-review-code-validation-v2.json'),
        developerExampleEpisode06=dict(seconds=rows['06']['developerExampleSeconds'], separateFromBodyRatio=True),
        revisionScope=collection['scope'], previousV11Ledgers=str(backup),
        deliveryState='revised-page-prepared-for-current-chat-link', deliveredInChat=False)
    for n in selected:
        e = rows[n]
        for kind in ['captioned','clean','ko','en']:
            assert sha(TARGET/e['files'][kind]['path']) == e['files'][kind]['sha256']
        status = ready['perEpisode'][n]
        status.update(composedFrameSamplesReviewed=True, currentCaptionedSha256=e['files']['captioned']['sha256'],
            independentContexts=e['technical']['independentContexts'],
            localAudioCandidateCount=len(e['technical']['audioCandidates']), peakDbfs=e['technical']['peakDbfs'],
            humanListening=False, humanFullPlayback=False, humanApproval=False)
        record = cp['currentRenderArtifacts'][n]
        record.update(proof=pin(Path(e['sourceRenderFolder'])/'render-proof.json'),
            localReviewReady=True, humanReview='pending', finalEpisodeComplete=False,
            copiedOutputs={k:e['files'][k] for k in ['captioned','clean','ko','en']},
            visualSampleReview=e['visualSampleReview'],
            mixedAsr=pin(TARGET/e['files']['mixedAsr']['path']))
        if n != '06': record['audioEvidenceReuse'] = pin(TARGET/e['files']['audioReuse']['path'])
        else: record['contentReview'] = pin(HERE/'06-content-review-v1.json')
    vr = WORK/'voice/06/4d4e800600e8'
    cp['currentVoiceArtifacts']['06'] = dict(lock=pin(HERE/'06-lock-with-prototype-v1.json'),
        generation=pin(vr/'voice-generation-v2.json'), takeCount=5,
        sourceAsr=[dict(**pin(vr/f'voice-qa-source/06-{i}.json'), similarity=read(vr/f'voice-qa-source/06-{i}.json')['similarity']) for i in range(5)],
        reuse=pin(vr/'reuse-remapped-proof.json'), localAudioContextReview='measurements-recorded; pronunciation/contextual-human-listening-pending')
    native = WORK/'a28b7bb913b4/capture-complete.json'
    for capture in read(native)['captures']:
        assert sha(Path(capture['video'])) == capture['videoSha256']
        cp['nativeTimedCutArtifacts'][capture['id']] = dict(**capture, proof=pin(native), currentEditCompatibility='verified by selected correction render and exact native ID')
    save(paths[1], ready)
    cp.update(state='36-local-review-outputs-ready; 02-03-05-06-corrections-applied; human-review-pending',
        currentVoiceTakes=145, newVoiceTakes=cp['newVoiceTakes']+1,
        localReview=pin(paths[1]), reviewPage=collection['page']['path'], reviewPageSha256=collection['page']['sha256'])
    cp['pendingUserCorrections'].update(state='completed-local-review-ready; human-review-pending', collection=pin(HERE/'collection-v1.json'))
    cp['nextActions']=['Deliver the updated single PC review page in the current final reply.', 'Review exact selected masters; pronunciation alternatives and source-level candidates remain visible for human listening.']
    save(paths[0], cp)
    worklist = read(paths[2]); before_other = {k:deepcopy(v) for k,v in worklist.items() if k != KEY}
    record = worklist[KEY]
    record.update(state=cp['state'], proof=str(paths[1].relative_to(REPO)).replace('\\','/'),
        reviewPage=cp['reviewPage'], reviewPageSha256=cp['reviewPageSha256'], voiceTakeCount=145)
    record['causalRevisionV11'].update(state=cp['state'], currentVoiceTakes=145, localReview=pin(paths[1]),
        reviewPage=cp['reviewPage'], reviewPageSha256=cp['reviewPageSha256'], corrections20261129=pin(HERE/'collection-v1.json'))
    assert before_other == {k:v for k,v in worklist.items() if k != KEY}
    save(paths[2], worklist)
    marker='<!-- ELDEN-CAUSAL-V11-20261128 -->'
    text=paths[3].read_text('utf8'); assert text.count(marker)==1
    prefix, section = text.split(marker)
    section=section.replace('목소리144문단','목소리145문단')
    section+='\n2026-11-29 검수 수정: 02는 안개 계산과 거리감의 이점을 제목에 반영했고, 03은 하단 색·상처 위치·법선 카드의 가림을 없애 다시 촬영했다. 05는 첫 풍경에 건물을 먼저 보여주는 이유로 제목을 수정했다. 06은 Nintendo 공식 야생의 숨결 2D 프로토타입과 불의 전파 장면 17.27초 및 기존 화자의 설명 한 문단을 추가했다. 본문 게임/Unity 50:50과 나머지32편은 보존했다. 같은 PC 검수표에 수정본4편과 정확한 한·영 자막을 연결했으며 자동 인식의 잔여 발음 모호성·짧은 음량 후보도 표시했다. [수정본 수집 기록](../production/batches/elden-ring-development-36-20261121/causal-v11/user-review-20261129/collection-v1.json).\n'
    paths[3].write_text(prefix+marker+section,'utf8')
    receipt=dict(scope=collection['scope'], localReview=pin(paths[1]), checkpoint=pin(paths[0]),
        collection=pin(HERE/'collection-v1.json'), validation=pin(HERE/'pc-review-code-validation-v2.json'),
        currentVoiceTakes=145, currentNativeCuts=72, localReviewReadyCount=36,
        unrelatedWorklistEntriesPreserved=True, oldMediaPreserved=True,
        actualHumanListening=False, platformChanged=False, deliveredInChat=False)
    save(HERE/'completion-v1.json',receipt)
    print(json.dumps(receipt,ensure_ascii=False))

if __name__ == '__main__': main()
