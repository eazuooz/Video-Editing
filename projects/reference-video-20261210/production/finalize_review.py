"""Record the observed final-frame review; never mark user approval or human listening."""
from edit import W,P,E,read,save,sha
import subprocess,sys
q=read(W/'final-qa/report.json');speech=read(W/'final-qa/final-speech-audit.json');assert not q['finalMixASRPending'] and speech['allAbove90Percent'] and len(q['encodedPCMAlignment'])==33
assert all(x['decodePassed'] for x in q['outputs']) and not q['bodyQuietRunsOver1_25s']
assert len(q['captionSampleFrames'])==137 and q['maxAbsoluteAudioDrift']<.001
q.update(encodedVisualReviewPending=False,encodedVisualReview={'captionFrames':137,'contactSheets':16,'additionalBrandingAndEndingFrames':2,'observedFindings':['All caption text fits the approved white box geometry and remains readable.','Actual UV coordinates, bone weights, depth maps and bloom stages stay above the caption area.','The farther-building rejection and closer-wall update follow the measured R17 word timings.','Opening loading question returns during compilation and the closing answer.','Original two-second branding and ten-second membership ending are present.'],'humanFullMotionPlayback':False,'humanListening':False},completeAutomatedAndFrameQA=True)
save(W/'final-qa/report.json',q);save(P/'planning/final-qa.json',q)
d=read(W/'delivery/delivery.json');assert all(sha(W/'delivery'/x['name'])==x['sha256']for x in d['files']);d.update(completeFinalQA=True,qaScope='Automated full decode, complete encoded-audio ASR, independent PCM timing, every subtitle midpoint frame plus intro/outro visual inspection; human review pending.',humanListening=False,userApproved=False,youtubeUploaded=False);save(W/'delivery/delivery.json',d)
project=read(P/'project.json');project.update(status='review-ready',delivery={'reviewUrl':'http://127.0.0.1:9347/','directory':str(W/'delivery'),'durationSeconds':d['duration'],'resolution':'1920x1080','fps':60,'userApproved':False,'youtubeUploaded':False},resourceCoordination={'gpu':'All capture, narration and final encoded-audio ASR completed; GPU returned to parent.','cpuASR':'All 33 paragraph source and final encoded-audio readbacks completed.'},nextSteps=['User review of the completed local video; no YouTube upload authorization.'],remaining=['User review of the completed local video.'],wiki={'url':'https://www.yamyamcoding.com/4320b1ff-a61e-81e3-aaa1-cf271a90cca1','publishedByParent':True,'imageCount':6,'receipt':'production/wiki-receipt.json'});save(P/'project.json',project)
subprocess.run([sys.executable,str(P/'production/update_checkpoint.py')],check=True)
summary=f'''# 셰이더 편 최종 검수

- 출력: 1920×1080, 60fps, 36,077프레임, 10분 1.283초
- 내레이션: 33문단, 실제 생성 길이 589.280초
- 편집: 62개 컷, 실제 Unity 시연 17종·관계 도식 16종·실제 데이터 설명 화면 7종
- 자막: 한영 137개 의미 단위, 전체 원문 보존, 승인 글자 크기 유지
- 완성 MP4 두 파일 전체 디코딩 통과
- 최종 AAC에서 다시 꺼낸 음성의 문단 위치 오차: 최대 {q['maxAbsoluteAudioDrift']:.8f}초
- 음량 처리된 동일 음성 대비 최종 상관: {min(x['processedVoiceStemCorrelation']for x in q['encodedPCMAlignment']):.4f}~{max(x['processedVoiceStemCorrelation']for x in q['encodedPCMAlignment']):.4f}
- 최종 음성 본문은 샘플 인덱스로 연속 분할해 33문단 전부 ASR 확인. 빠진 샘플·중복 샘플 0.
- 자막 중간 프레임 137개와 브랜딩·엔딩 2개를 직접 시각 확인. 중요한 수치·표식 가림 없음.
- 강의용 추가 음악 없음. 실제 게임의 선택 구간에 해당하는 원음만 동기화·덕킹하여 보존.

최종 파일: `D:/YamyamProduction/reference-video-20261210/analysis-v1/delivery`

[영상 검수](http://127.0.0.1:9347/) · [대본](http://127.0.0.1:9347/script.html) · [구성 대응표](http://127.0.0.1:9347/correspondence.html) · [규칙 비교](http://127.0.0.1:9347/rules.html) · [얌얌코딩 위키](https://www.yamyamcoding.com/4320b1ff-a61e-81e3-aaa1-cf271a90cca1)

위 항목은 자동 검사와 샘플 프레임 시각 확인이다. 사람의 전체 재생·청취, 사용자 승인, YouTube 업로드는 완료로 표시하지 않았다.
'''
(P/'planning/qa-summary.md').write_text(summary,encoding='utf8');print('Final review checkpoint recorded',flush=True)
