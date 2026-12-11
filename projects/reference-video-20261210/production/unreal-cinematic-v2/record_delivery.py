"""Record the inspected local revision without changing platform state."""
from datetime import datetime,timezone
from pathlib import Path
from prepare import ROOT,WORK,save
from assemble_revision import D,E,read,sha

def main():
    project=ROOT/'projects/reference-video-20261210';proof=read(WORK/'final-qa/report.json')
    assert proof['encodedVisualReviewPending'] is False
    manifest=read(D/'delivery.json');master=D/'shader-journey.captioned.mp4'
    assert next(p['sha256'] for p in proof['outputs'] if p['file']==master.name)==sha(master)
    manifest['completeFinalQA']=True
    manifest['review'].update(technical='passed',agentEncodedFrameReview=True,humanListened=False,userApproved=False)
    save(D/'delivery.json',manifest)
    plan={'revision':'unreal-cinematic-v2','frames':manifest['frames'],'seconds':manifest['duration'],'cuts':read(E/'cut-ledger.json'),'mix':read(WORK/'audio/mix-receipt.json'),'audioSha256':sha(WORK/'audio/final-audio.m4a')}
    save(project/'planning/unreal-cinematic-v2-edit-plan.json',plan)
    p=read(project/'project.json');p['status']='unreal-cinematic-v2-local-review-ready'
    p['localWorkRoot']=str(WORK);p['delivery']={'reviewUrl':'http://127.0.0.1:9348/','directory':str(D),'durationSeconds':manifest['duration'],'resolution':'1920x1080','fps':60,'masterSha256':sha(master),'userApproved':False,'youtubeUploaded':False}
    p['paths']={**p.get('paths',{}),'script':'projects/reference-video-20261210/production/narration.spoken-ko.json','timeline':'projects/reference-video-20261210/planning/unreal-cinematic-v2-edit-plan.json'}
    p['resourceCoordination']={'gpu':'Owned Unreal and audio-ASR jobs complete; lease released','followup':'Authorized DS18 voice/editing resumes separately after this review delivery'}
    p['remaining']=['User viewing and listening review of this exact master.'];p['nextSteps']=p['remaining'];save(project/'project.json',p)
    repair=read(WORK/'audio/repair.json');checkpoint=read(project/'planning/unreal-cinematic-v2-checkpoint.json')
    checkpoint.update(stage='local-review-ready',reviewUrl=p['delivery']['reviewUrl'],delivery=p['delivery'],files=manifest['files'],technicalQA=proof,updatedUtc=datetime.now(timezone.utc).isoformat())
    checkpoint['audio'].update(aacLoudnessLUFS=float(proof['encodedLoudness']['input_i']),aacTruePeakDbTP=float(proof['encodedLoudness']['input_tp']),minimumASR=proof['minimumSpeechRecognitionSimilarity'],paragraphLufsRange=repair['paragraphLufsRange'],weakPassagesCorrected=6,humanListening=False)
    checkpoint['pending']=['User viewing/listening review','Continue authorized DS18 teaching revision'];save(project/'planning/unreal-cinematic-v2-checkpoint.json',checkpoint)
    control_path=ROOT/'shared/publishing/video-production-control.json';control=read(control_path)
    control['scopedProductionAuthorizations']['shader-unreal-cinematic-v2']['status']='local-review-ready'
    control['productionTempCache20261211']={'id':'d-drive-job-temp-cache-v2','defaultRoot':'D:/YamyamProduction/<project>/<version>','launcher':'scripts/Invoke-ProductionJob.ps1','verification':'shared/publishing/production-storage-check-20261211.json','newJobsOnly':True,'preserveActiveVideosOriginalsAssetsAndExistingCaches':True,'moveOrDeleteExistingFiles':False,'globalEnvironmentChange':False}
    save(control_path,control)
    worklist_path=ROOT/'shared/publishing/video-worklist.json';worklist=read(worklist_path)
    row={'id':'S-SHADER-PIPELINE','slug':p['slug'],'series':'S','title':p['workingTitle'],'productionComplete':True,'productionStatus':'언리얼 수정본 10분01초 1080p60 · 영상2종·한영 자막 완료','reviewStatus':'화면·기술 검사 완료; 사용자 시청·청취 대기','executionStatus':'로컬 검수본 전달','platformStatus':'미업로드; 이번 버전 업로드 승인 없음','reviewUrl':p['delivery']['reviewUrl'],'wikiUrl':p['wiki']['url'],'evidence':['projects/reference-video-20261210/planning/unreal-cinematic-v2-checkpoint.json'],'notes':'이전 Unity 검수본 보존; 작업 종료 후 승인된 디자인 세부18편 재개.'}
    matches=[i for i,r in enumerate(worklist['rows']) if r['id']==row['id']]
    assert len(matches)<2
    if matches:worklist['rows'][matches[0]]=row
    else:worklist['rows'].append(row)
    if row['id'] not in worklist['executionAuthorized']:worklist['executionAuthorized'].append(row['id'])
    save(worklist_path,worklist)
    doc=ROOT/'docs/VIDEO_WORKLIST.md';text=doc.read_text('utf8');start='<!-- SHADER-UNREAL-20261211-START -->';end='<!-- SHADER-UNREAL-20261211-END -->'
    section=f'''{start}
## 셰이더 언리얼 수정본 · 2026-12-11

| 영상 | 제작 | 검수 | 플랫폼 |
|---|---|---|---|
| {row['title']} | {row['productionStatus']} | {row['reviewStatus']} | {row['platformStatus']} |

[영상 검수](http://127.0.0.1:9348/) · [검사 기록](../projects/reference-video-20261210/planning/unreal-cinematic-v2-checkpoint.json) · [얌얌코딩 위키]({row['wikiUrl']})

{end}'''
    if start in text:text=text[:text.index(start)]+section+text[text.index(end)+len(end):]
    else:text=text.rstrip()+'\n\n'+section+'\n'
    doc.write_text(text,encoding='utf8');print('LOCAL_DELIVERY_RECORDED',sha(master),flush=True)

if __name__=='__main__':main()
