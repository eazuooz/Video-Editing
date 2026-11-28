from pathlib import Path
import json,hashlib
REPO=Path('D:/Github/VideoEditing');HERE=Path(__file__).resolve().parent
TARGET=Path('C:/Users/1/Videos/YamyamProduction/elden-ring-development-36/pc-review-v11')
def read(p):return json.loads(Path(p).read_text('utf8'))
def save(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf8')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):return dict(path=str(p),sha256=sha(p))
def capture_inputs(proof,seen=None):
    seen=set() if seen is None else seen
    for file,digest in proof['sourceInputs'].items():
        if Path(file).name=='capture-complete.json':
            assert sha(file)==digest
            yield file
        elif Path(file).name=='render-proof.json' and file not in seen:
            seen.add(file);assert sha(file)==digest
            yield from capture_inputs(read(file),seen)
def main():
    m=read(TARGET/'manifest.json');receipt=read(HERE/'pc-review-collection-v11.json');test=read(HERE/'pc-review-code-validation-v1.json')
    assert m['order']==[f'{i:02}' for i in range(1,37)] and m['renderedCount']==36
    assert test['pageSha256']==receipt['page']['sha256']==sha(TARGET/'index.html')
    assert sha(m['baselinePreserved']['path'])==m['baselinePreserved']['sha256']
    renders={};native={};locks={};qa={}
    for r in m['episodes']:
        n=r['id'];out=Path(r['sourceRenderFolder']);p=read(out/'render-proof.json');e=read(TARGET/r['files']['edit']['path'])
        assert p['approvedVoice'] and p['voiceLockSha256']==r['files']['sourceLock']['sha256']
        locks[n]=pin(e['lock']);assert locks[n]['sha256']==p['voiceLockSha256']
        assert sha(out/'render-proof.json')==r['files']['renderProof']['sha256']
        renders[n]=dict(proof=pin(out/'render-proof.json'),editorialProfile='reference-causal-demonstration-v1',
            localReviewReady=True,humanReview='pending',finalEpisodeComplete=False,
            copiedOutputs={k:r['files'][k] for k in ['captioned','clean','ko','en']},
            mixedAsr=pin(TARGET/r['files']['mixedAsr']['path']),visualSampleReview=r['visualSampleReview'])
        needed={c['nativeId'] for c in e['cuts'] if c['kind']=='unity'}
        for file in capture_inputs(p):
            for cap in read(file)['captures']:
                if cap['id'] not in needed:continue
                assert sha(cap['receipt'])==cap['sha256'] and Path(cap['video']).is_file()
                native[cap['id']]={**cap,'proof':pin(file),'currentEditCompatibility':'verified by selected render and exact native ID'}
        assert needed<=native.keys()
        qa[n]=dict(technicalChecksRecorded=True,composedFrameSamplesReviewed=True,
            sourceStemGainPreserved=r['technical']['sourceStemGainPreserved'],joinFlags=r['technical']['joinFlags'],
            peakDbfs=r['technical']['peakDbfs'],independentContexts=r['technical']['independentContexts'],
            localAudioCandidateCount=len(r['technical']['audioCandidates']),humanListening=False,humanFullPlayback=False,humanApproval=False)
    assert len(native)==72
    summary=dict(version='causal-reference-v11',scope=m['order'],renderedCount=36,localReviewReadyCount=36,
        currentApprovedSpeakerTakes=144,currentNativeCuts=72,gameplayUnityBodyRatio='50:50',combatAppendixEpisode='08',
        durationSeconds=sum(r['media']['seconds'] for r in m['episodes']),page=pin(TARGET/'index.html'),manifest=pin(TARGET/'manifest.json'),
        collection=pin(HERE/'pc-review-collection-v11.json'),codeValidation=pin(HERE/'pc-review-code-validation-v1.json'),
        perEpisode=qa,baselinePreserved=m['baselinePreserved'],humanApprovedCount=0,actualHumanListening=False,
        browserPlaybackVerified=False,browserLimitation=test['limitation'],platformChanged=False,
        deliveryState='prepared-for-final-chat-link',deliveredInChat=False)
    save(HERE/'local-review-ready-v11.json',summary)
    c=read(HERE/'checkpoint.json')
    c.update(state='36-local-review-outputs-ready; human-review-pending',newCompletedEpisodes=m['order'],
        completionDefinition='Local review media and evidence collected; not human approval or platform publication.',
        newUnityCuts=72,currentVoiceTakes=144,renderedEpisodesPendingQa=[],localReviewReadyEpisodes=m['order'],
        humanReviewPendingEpisodes=m['order'],currentRenderArtifacts=renders,lockedSourceRecords=locks,nativeTimedCutArtifacts=native,
        referenceRendersPendingQa=[],referenceRecutRequiredForInterimRenders=False,
        current08Render=renders['08']['proof']['path'],current08RenderProofSha256=renders['08']['proof']['sha256'],
        current08NativeProof=native['08-1']['proof']['path'],localReview=pin(HERE/'local-review-ready-v11.json'),
        reviewPage=str(TARGET/'index.html'),reviewPageSha256=sha(TARGET/'index.html'),finalReviewDelivered=False,
        remainingAudioReview='Source/stem/encoded levels and current mixed ASR recorded for all36; contextual listening and pronunciation approval remain human review, with candidates visible in PC page.',
        nextActions=['Deliver the single prepared PC review link in the final reply.','Apply user review to the exact selected output hashes; no duplicate render/ASR on unchanged successful artifacts.'])
    for n,x in c['currentVoiceArtifacts'].items():
        assert x['lock']['sha256']==locks[n]['sha256'];x['localAudioContextReview']='measurements-recorded; human-listening-pending'
    save(HERE/'checkpoint.json',c)
    wp=REPO/'shared/publishing/video-worklist.json';w=read(wp);before=json.dumps({k:v for k,v in w.items() if k!='eldenRingDevelopment36_20261121'},sort_keys=True)
    b=w['eldenRingDevelopment36_20261121'];v=b['causalRevisionV11']
    v.update(state=c['state'],newCompleteEpisodes=m['order'],newCompletedEpisodes=m['order'],completionDefinition=c['completionDefinition'],
        renderedEpisodesPendingQa=[],localReviewReadyEpisodes=m['order'],humanReviewPendingEpisodes=m['order'],currentVoiceTakes=144,
        nativeTimedCuts=72,finalReviewDelivered=False,newFinalReviewDelivered=False,
        localReview=pin(HERE/'local-review-ready-v11.json'),reviewPage=str(TARGET/'index.html'),reviewPageSha256=sha(TARGET/'index.html'))
    if b['reviewPage']!=str(TARGET/'index.html'):
        b['priorRevision']={k:b[k] for k in ['proof','reviewPage','reviewVoice','reviewPageSha256','priorRevision']}
    b.update(state='36-causal-reference-local-review-ready',proof=str((HERE/'local-review-ready-v11.json').relative_to(REPO)).replace('\\','/'),
        reviewPage=str(TARGET/'index.html'),reviewPageSha256=sha(TARGET/'index.html'),humanReview='pending',deliveryScope='local-PC-review',voiceTakeCount=144)
    assert before==json.dumps({k:v for k,v in w.items() if k!='eldenRingDevelopment36_20261121'},sort_keys=True)
    save(wp,w)
    dp=REPO/'docs/VIDEO_WORKLIST.md';text=dp.read_text('utf8');marker='<!-- ELDEN-CAUSAL-V11-20261128 -->';assert text.count(marker)==1
    prefix,old=text.split(marker);assert '<!--' not in old,'Preserve later foreign section explicitly before update'
    body='''
승인된 인과관계 개선안과 참고 영상의 질문→문제·제약→해결→확인 실험→실제 응용→답 구조로 정확36편의 재제작 검수본을 완성했다. 기존 승인 목소리144문단, 현행 Unity 시연72구간, 실제 게임과 설명 본문50:50을 사용한다. 08번에는 요청된 실제 전투10초 부록이 있다. 자막본·클린본72개, 한·영 자막과 제목·설명·출처·해시를 PC 검수표 하나에 연결했다. 36편의 인식·원음/스템/인코딩 음량·접합·자막 검사와 합성 화면 표본 검토를 기록했다. 발음 모호성 및 짧은 음량 후보는 표에 표시했으며 전체 사람 시청·청취와 승인은 대기다.

[PC 검수표 v11](C:/Users/1/Videos/YamyamProduction/elden-ring-development-36/pc-review-v11/index.html) · [검수본 완료 기록](../production/batches/elden-ring-development-36-20261121/causal-v11/local-review-ready-v11.json) · [정확한 제작·QA 기록](../production/batches/elden-ring-development-36-20261121/causal-v11/checkpoint.json) · [참고 분석과 제작 규칙](SHORTS_REFERENCE_WORKER_STACKING_20261128.md). 네 컷 고정·쌍별 동일 길이를 강제하지 않는다. 검수표의 파일 연결·메모 기능은 코드 검사로 확인했으며 앱 브라우저의 file 프로토콜 제한으로 브라우저 내 실제 재생은 자동 확인하지 못했다. 기존v10과 다른 작업·업로드·예약 상태는 보존했다. 대화 링크 전달 준비 완료, 실제 사람 검수와 별개다.
'''
    dp.write_text(prefix+marker+body,'utf8')
    print(json.dumps({k:summary[k] for k in ['renderedCount','localReviewReadyCount','currentApprovedSpeakerTakes','currentNativeCuts','durationSeconds','humanApprovedCount','deliveryState']},ensure_ascii=False))
if __name__=='__main__':main()
