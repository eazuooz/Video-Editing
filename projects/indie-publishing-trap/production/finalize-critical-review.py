"""Record only the completed critical-v2 delivery and observed review evidence."""
from pathlib import Path
import datetime, hashlib, json, shutil
R=Path(__file__).resolve().parents[3]; P=R/'projects/indie-publishing-trap'; L=P/'production/local'; Q=L/'qa'
read=lambda p:json.loads(p.read_text('utf8'))
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n','utf8')
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
delivery=read(P/'production/delivery-output.json'); tech=read(Q/'technical-report.json')
timeline=read(L/'edit/final-timeline.json'); visual=read(Q/'final-critical-visual-review.json')
browser=read(Q/'critical-browser-review.json'); audio=read(Q/'audio-report.json'); levels=read(Q/'level-continuity.json')
hashes={f['name']:f['sha256'] for f in delivery['files']}
master=hashes['indie-publishing-trap.captioned.mp4']
assert master==tech['inputs']['captioned']==visual['masterSha256']==browser['masterSha256']
assert all(sha(R/delivery['directory']/name)==value for name,value in hashes.items())
assert visual['blockingIssues']==[] and browser['error'] is None and browser['playedTo']>browser['playedFrom']
url=browser['url']; duration=timeline['duration']
review={
    'reviewedAt':now,'revision':'critical-v2','status':'local-final-review-ready','masterHashes':hashes,
    'delivery':delivery['directory'],'reviewUrl':url,'durationSeconds':duration,'video':'1920x1080 60fps',
    'scenes':31,'koEnCues':371,
    'technical':{'report':'production/local/qa/technical-report.json','fullDecodeBothMasters':'passed',
        'framesEach':timeline['frames'],'frameSpacing':'continuous1/60',
        'integratedLufs':float(audio['final']['input_i']),'truePeakDbtp':float(audio['final']['input_tp']),
        'joinLevelDiscontinuities':len(levels['joinFlags']),'identicalDecodedAudioInBothVideoFiles':True},
    'visual':visual,
    'narration':{'sourceAndFinalParagraphsCompared':61,'semanticOmissionDetected':False,
        'method':'Whole source/final ASR text readback compared to expected script;38unchanged original PCM takes hash-verified',
        'quietCandidates':tech['levelFlags'],'quietCandidateInterpretation':'Detector candidates include normal pauses and soft words; not confirmed defects',
        'humanListening':False,'remaining':'Actual listening for proper-name pronunciation and naturalness'},
    'browser':browser,
    'wiki':{'url':'https://www.yamyamcoding.com/42b0b1ff-a61e-81e3-b697-f6f18a30b7ba',
        'criticalRevisionSavedAndConnectorReadbackVerified':True,'publicRevision':'previous body still served after reload; cache propagation pending',
        'threeOriginalImageBlocksPreserved':True,'unchangedDiagramReuse':'production/local/qa/wiki-visual-reuse.json'},
    'humanApproval':False,'youtubeAuthorized':False}
old=P/'production/final-review.json'; archive=L/'revisions/before-critical-v2/inputs/final-review.json'
if old.exists() and not archive.exists():archive.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(old,archive)
save(old,review)
m=read(P/'project.json');m['status']='local-final-review-ready';m['publishReady']=False;m['tts']['status']='complete-61-paragraphs'
m['editing'].update(exampleSeconds=timeline['actualMovingSeconds'],actualMovingSeconds=timeline['actualMovingSeconds'],actualMovingShare=timeline['actualMovingSeconds']/duration)
save(P/'project.json',m)
plan=read(P/'planning/production-plan.json');plan['state']='critical-v2-local-final-review-ready';save(P/'planning/production-plan.json',plan)
cp=read(P/'production/checkpoint.json');cp.update(stage='critical-v2-local-final-review-ready',updatedAt=now,humanReview='pending-new-revision',reviewUrl=url,delivery=delivery['directory'],
    completed=['Four-part critical structure:31scenes61paragraphs','23changed takes generated;38exact PCM takes retained','Whole source/final ASR text comparison and371KO/ENcues',
        'Four scene corrections inspected and remaining27scene visual evidence retained','Both FHD60masters fully decoded;continuous timestamps and identical final AAC verified',
        'Local browser playback andfour hash-bound outputs','Wiki revision saved and connector readback verified'],
    pending=['Final user viewing/listening','Public wiki cache propagation'])
save(P/'production/checkpoint.json',cp)
scope=read(P/'production/worklist-scope.json');scope.update(status=cp['stage'],reviewUrl=url);save(P/'production/worklist-scope.json',scope)
row=read(P/'production/worklist-row.json');row.update(productionStatus='비판적 관점 수정본 완성 ·17:21·FHD60',executionStatus=cp['stage'],reviewStatus='자체 화면·기술 검사 완료 / 최종 사용자 시청·청취 대기',humanApproval=False,reviewUrl=url)
save(P/'production/worklist-row.json',row)
ledger=read(P/'production/review-ledger.json');ledger['currentRevision']='critical-v2';ledger['finalVideo']='critical-v2-local-final-review-ready'
ledger['scriptStructureCheck'].update(scenes=31,paragraphsKoEn=61)
entry={'stage':'critical-v2-final-output','status':'technical-and-sampled-visual-reviewed-awaiting-user','masterSha256':master,'evidence':'production/final-review.json',
    'corrections':['Intro native gameplay range avoids promotional flash','Intro reveals follow narrated order','Anonymous anecdote uses a money diagram rather than a named game screenshot','Scenes20/21reveal markers follow spoken financing and alternative-service explanations'],
    'humanListening':False,'humanApproval':False,'publicWikiCache':'pending'}
ledger['reviews']=[r for r in ledger['reviews'] if r['stage']!=entry['stage']]+[entry];save(P/'production/review-ledger.json',ledger)
print(json.dumps({'reviewUrl':url,'duration':duration,'masterSha256':master,'status':cp['stage']},ensure_ascii=False))
