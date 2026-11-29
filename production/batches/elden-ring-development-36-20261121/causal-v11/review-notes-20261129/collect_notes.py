"""Atomically select reviewed revisions; preserve old masters and original item IDs."""
from pathlib import Path
from copy import deepcopy
from datetime import datetime, timezone, timedelta
import json, shutil, sys, os
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from collect_pc_review_v11 import read,save,sha,pin,media_summary,credits
WORK=Path('D:/YamyamProduction/elden-ring-development-36-causal-v11')
TARGET=Path('C:/Users/1/Videos/YamyamProduction/elden-ring-development-36/pc-review-v11')
EN_TITLES={
    '19':'ELDEN RING | Why a powerful enemy appears at the start',
    '22':'ELDEN RING | Why exploration feels so free',
    '23':'ELDEN RING | How developers communicated across the company',
    '25':'ELDEN RING | Why keeping a team also preserves its experience',
    '29':'ELDEN RING | How screen-space decals stay attached as the camera moves',
    '32':'ELDEN RING | Why PvP damage balancing is separate',
    '34':'ELDEN RING | Why early Scadutree Blessing levels became stronger',
    '35':'ELDEN RING | Why the same enemy can choose a different attack',
    '36':'ELDEN RING | Why your friend is invisible at the same location',
}

def selected_credits(n,lock,proof,assets,baseline):
    # The selected Stormveil edit supersedes the lock's retained gameplay pool.
    # Bind its exact provenance for credit extraction without changing the voice lock.
    if n=='23':
        provenance=WORK/'sources/stormveil-provenance.json'
        assert sha(provenance)=='ff158be075bde430d23a11b042390052d680e1e63cb9efa8abae0cae3b8c5f25'
        source=read(provenance)
        assert {c['sourceSha256'] for c in proof['cuts'] if not c['nativeUnity']}=={source['sha256']}
        lock=deepcopy(lock)
        lock['inputs'].append(pin(provenance))
    credit,footage,used=credits(lock,proof,assets,baseline)
    adopted={'19':['y7G02jp1h0I','xGMXMs1rVns'],'22':['xGMXMs1rVns'],
        '23':['uS9SiEYW6gE'],'25':['y7G02jp1h0I','fliq56e0_f0'],'29':['DIUUba7wRwk'],
        '32':['gQ9oo9jrOlo','y7G02jp1h0I'],'34':['Iwvv9yi089Q','fliq56e0_f0'],
        '35':['xGMXMs1rVns'],'36':['hhdLS_wJNt8']}[n]
    selected=[]
    for row in footage:
        if any(key in row['url'] for key in adopted):selected.append(row)
        else:
            block=f"{row['creator'] or '기록된 원본 출처'} — {row['url']}\n{row['rights']}"
            assert block in credit
            credit=credit.replace(block+'\n\n','',1)
    assert all(any(key in row['url'] for row in selected) for key in adopted),(n,selected)
    return credit,selected,used

def collect(available_only=False):
    request=read(HERE/'plan.json')
    selection=read(HERE/('available-selection.json' if available_only else 'final-selection.json'))
    visual=read(HERE/('title-visual-review.json' if available_only else 'visual-review.json'))
    assert selection['allSelectedReady'] and set(selection['outputs'])==set(request['titleOnly'] if available_only else request['titleOnly']+request['contentRevision'])
    interim=read(HERE/'available-collection.json') if (HERE/'available-collection.json').exists() else None
    expected=interim['manifest']['sha256'] if interim and not available_only else request['baselineManifest']['sha256']
    assert sha(TARGET/'manifest.json')==expected
    before=read(TARGET/'manifest.json');result=deepcopy(before)
    backup=WORK/'review-notes-20261129/prior-review';backup.mkdir(parents=True,exist_ok=True)
    for name in ['manifest.json','index.html']:
        old=TARGET/name;dst=backup/name
        if dst.exists():
            if name=='manifest.json':assert sha(dst)==request['baselineManifest']['sha256']
        else:shutil.copyfile(old,dst)
    assets=read(HERE.parent.parent/'asset-plan-v4.json');baseline=read(TARGET.parent/'pc-review-v10/manifest.json')
    for e in result['episodes']:
        n=e['id']
        if n not in selection['outputs']:continue
        out=Path(selection['outputs'][n]);proof=read(out/'render-proof.json')
        assert visual[n]['captionedSha256']==proof['captioned']['sha256'] and visual[n]['changedPictureSamplesReviewed']
        if interim and n in request['titleOnly']:
            assert e['files']['captioned']['sha256']==proof['captioned']['sha256']
            assert e['savedFeedback']['note']==request['requests'][n]['note']
            continue
        dest=TARGET/n/'revisions'/proof['fingerprint'][:12];dest.mkdir(parents=True,exist_ok=True)
        def copy(src,name):
            src=Path(src);dst=dest/name;h=sha(src)
            if dst.exists():assert sha(dst)==h
            else:shutil.copyfile(src,dst)
            assert sha(dst)==h
            return dict(path=dst.relative_to(TARGET).as_posix(),sha256=h,bytes=dst.stat().st_size)
        def generated(name,value,jsonFile=True):
            dst=dest/name;text=json.dumps(value,ensure_ascii=False,indent=2)+'\n' if jsonFile else value+'\n'
            if dst.exists():assert dst.read_text('utf8')==text
            else:dst.write_text(text,'utf8')
            return dict(path=dst.relative_to(TARGET).as_posix(),sha256=sha(dst),bytes=dst.stat().st_size)
        for kind in ['clean','captioned']:
            assert sha(out/f'{kind}.mp4')==proof[kind]['sha256']
            e['files'][kind]=copy(out/f'{kind}.mp4',f'{kind}.mp4')
        for lang in ['ko','en']:
            assert sha(out/f'{lang}.srt')==proof['subtitles'][lang]
            e['files'][lang]=copy(out/f'{lang}.srt',f'{lang}.srt')
        e['files']['renderProof']=copy(out/'render-proof.json','render-proof.json')
        e['files']['samples']=copy(out/'story-review-375.jpg','samples.jpg')
        e.update(version='v11 · 저장 메모 수정본',fingerprint=proof['fingerprint'],sourceRenderFolder=str(out),outputFolder=str(dest),
                 media=media_summary(out/'captioned.mp4'),visualSampleReview=visual[n],humanListening=False,humanFullPlayback=False,humanApproval=False,
                 reviewState='saved-notes-revision-ready-for-human-review')
        e.pop('revisionPending',None)
        e['technical']['captionPixelReview']=proof['captionPixelReview'];e['technical']['renderValidation']=e['files']['renderProof']
        meta=read(TARGET/e['files']['metadata']['path']);meta['version']=e['version']
        if n in request['titleOnly']:
            reuse=read(out/'audio-reuse-proof.json');assert reuse['captioned']['sha256']==proof['captioned']['sha256']
            e['files']['audioReuse']=copy(out/'audio-reuse-proof.json','audio-reuse-proof.json')
            e['technical']['audioEvidenceReuse']='Identical encoded audio payload, extradata and packet timestamps. Existing ASR and level evidence preserved.'
            e['title']=meta['titleKo']=request['changes'][n]['title']
            meta['titleEn']={'15':'ELDEN RING | Why the Cerulean Coast flowers were placed by hand','18':'ELDEN RING | Turning story into a playable world','28':'ELDEN RING | Why instrumentalists sang the Radahn Festival song'}[n]
            meta['descriptionKo']=e['title']+'\n'+meta['descriptionKo'].split('\n',1)[1]
            resolution='요청한 방향으로 제목과 화면 첫 제목을 수정했습니다. 기존 음성·본문·자막과 오디오 검증은 동일하게 보존했습니다.'
            if n=='15':resolution+=' 꽃의 범위는 자료가 뒷받침하는 청해안으로 명시했습니다.'
            if n=='28':resolution+=' 자료상 전문 가수가 아닌 금관 연주자들이므로 노래를 못한다고 단정하지 않았습니다.'
        else:
            editPath=Path(selection.get('edits',{}).get(n,HERE/f'edit-{n}-reference.json'));edit=read(editPath);lock=read(edit['lock']);mix=read(out/f'voice-qa-mix/{n}.json');levels=read(out/'local-audio-review-v2.json')
            assert mix['sha256']==proof['captioned']['sha256'] and proof['voiceLockSha256']==sha(edit['lock'])
            assert levels['sourceStemGainPreserved'] and levels['unresolvedJoinCount']==0 and levels['encodedMixPeakDbfs']<-1
            assert proof['actualGameplayBodyFrames']==proof['nativeUnityFrames']
            qa=read(HERE/f'content-review-{n}.json');assert qa['captionedSha256']==proof['captioned']['sha256'] and qa['contentCoverageConfirmed']
            e['files']['contentReview']=copy(HERE/f'content-review-{n}.json','content-review.json')
            e['files']['edit']=copy(editPath,'edit.json');e['files']['sourceLock']=copy(edit['lock'],'source-lock.json')
            e['files']['mixedAsr']=copy(out/f'voice-qa-mix/{n}.json','mixed-asr.json');e['files']['audioEvidence']=copy(out/'local-audio-review-v2.json','audio-evidence.json')
            contexts=[]
            for row in qa.get('contexts',[]):
                qpath=Path(row['review']['path']);assert sha(qpath)==row['review']['sha256'];q=read(qpath)
                assert q['sourceEncodedSha256']==proof['captioned']['sha256']
                contexts.append(dict(expected=q['expected'],recognized=q['recognized'],differences=q['differences'],file=copy(qpath,f'context-{qpath.parent.name}.json')))
            flags=[dict(start=f['timelineRange'][0],end=f['timelineRange'][1],relativeDb=round(f['minimumRelativeDb'],2),words=' '.join(f['words'])) for t in levels['takes'] for f in t['suspectedDrops']]
            e['files']['audioContext']=generated('audio-context-summary.json',dict(proof=pin(out/'local-audio-review-v2.json'),sourceStemGainPreserved=True,joinsWithAbruptMedianChange=0,
                interpretation='Numerical candidates remain visible for human contextual listening; constant source-to-stem gain is verified.',actualHumanListening=False))
            e['technical'].update(peakDbfs=levels['encodedMixPeakDbfs'],mixedAsrDifferences=mix['differences'],independentContexts=contexts,audioCandidates=flags,joinFlags=0)
            e['technical'].pop('audioEvidenceReuse',None);e['files'].pop('audioReuse',None)
            e.update(title=lock['title'],narrationKo=lock['narrationKo'],narrationEn=lock['narrationEn'],references=lock['claimEvidence'],
                beats=[dict(start=c['startFrame']/60,end=c['endFrame']/60,label=c['label'],kind=c['kind'],role=c['role']) for c in edit['cuts']],
                gameSeconds=proof['actualGameplayBodyFrames']/60,unitySeconds=proof['nativeUnityFrames']/60,appendixSeconds=0,music=proof['music'])
            credit,footage,used=selected_credits(n,lock,proof,assets,baseline);e['footage']=footage;e['assets']=used
            assert len(EN_TITLES[n])<=100
            meta.update(titleKo=e['title'],titleEn=EN_TITLES[n],
                descriptionKo=e['title']+'\n\n'+'\n\n'.join(lock['narrationKo'])+'\n\n출처·제작 크레딧\n'+credit,
                descriptionEn='\n\n'.join(lock['narrationEn'])+'\n\nSources and production credits\n'+credit)
            resolution=selection['resolutions'][n]
        e['savedFeedback']=dict(note=request['requests'][n]['note'],reviewedSha256=request['requests'][n]['sha256'],resolution=resolution,sourceExportSha256=request['notesSha256'],newVersionApproved=False)
        e['files']['metadata']=generated('metadata.json',meta)
        for key,name in [('titleKo','title-ko.txt'),('titleEn','title-en.txt'),('descriptionKo','description-ko.txt'),('descriptionEn','description-en.txt')]:e['files'][key]=generated(name,meta[key],False)
        generated('review-record.json',e)
    removed=[e for e in result['episodes'] if e['id']=='31']
    if not removed and interim:removed=[before['removedFromReview'][0]['priorRecord']]
    assert len(removed)==1
    result['episodes']=[e for e in result['episodes'] if e['id']!='31']
    if available_only:
        for e in result['episodes']:
            if e['id'] in request['contentRevision']:
                e['revisionPending']=True
                e['savedFeedback']=dict(note=request['requests'][e['id']]['note'],reviewedSha256=request['requests'][e['id']]['sha256'],
                    resolution='새 대본과 원래 목소리의 음성 생성 완료. 발화 검수·Unity 촬영·재렌더 대기 중입니다. 현재 재생되는 영상은 수정 전 버전입니다.',
                    sourceExportSha256=request['notesSha256'],newVersionApproved=False)
    for e in result['episodes']:
        if e['id'] not in request['titleOnly']+request['contentRevision']:assert e==next(b for b in before['episodes'] if b['id']==e['id'])
        if available_only and e['id'] in request['contentRevision']:assert e['files']==next(b for b in before['episodes'] if b['id']==e['id'])['files']
    result.update(version='causal-v11-saved-review-notes-20261129'+('-partial' if available_only else ''),createdKst=datetime.now(timezone(timedelta(hours=9))).isoformat(),
        count=35,renderedCount=35,order=[e['id'] for e in result['episodes']],revisionScope=list(selection['outputs']),
        pendingRevisions=request['contentRevision'] if available_only else [],savedNoteRevisionComplete=not available_only,
        revisionSummary='제목 3편 수정 · 31번 제외 완료. 내용 수정 9편은 제작 중이며 수정 전 영상으로 표시됩니다.' if available_only else '저장 메모 13건 반영 완료 · 제목 3편 · 내용 9편 · 31번 목록 제외',
        removedFromReview=[dict(id='31',reason=request['requests']['31']['note'],originalFilesPreserved=True,priorRecord=removed[0])],
        priorReview=pin(backup/'manifest.json'),savedReviewNotes=pin(HERE/'user-notes.json'),finalReviewDelivered=False)
    assert len(result['episodes'])==35 and set(result['order'])=={f'{i:02}' for i in range(1,37)}-{'31'}
    page=(HERE/'pc-review-template.html').read_text('utf8').replace('__REVIEW_DATA__',json.dumps(result,ensure_ascii=False).replace('</','<\\/'))
    save(TARGET/'manifest.pending.json',result);(TARGET/'index.pending.html').write_text(page,'utf8')
    os.replace(TARGET/'manifest.pending.json',TARGET/'manifest.json')
    os.replace(TARGET/'index.pending.html',TARGET/'index.html')
    receipt=dict(page=pin(TARGET/'index.html'),manifest=pin(TARGET/'manifest.json'),priorReview=pin(backup/'manifest.json'),
        changed=list(selection['outputs']),removed=['31'],activeCount=35,unchanged23EntriesPreserved=True,oldFilesPreserved=True,platformChanged=False,humanApproved=False,deliveredInChat=False)
    receipt.update(partial=available_only,pendingRevisions=result['pendingRevisions'])
    save(HERE/('available-collection.json' if available_only else 'collection.json'),receipt);print(json.dumps(receipt,ensure_ascii=False))

if __name__=='__main__':collect('--available-titles-only' in sys.argv)
