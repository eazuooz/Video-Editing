"""Publish only reviewed local corrections into the existing 36-item PC page."""
from copy import deepcopy
from datetime import datetime, timezone, timedelta
import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from collect_pc_review_v11 import read, save, sha, pin, media_summary

WORK = Path('D:/YamyamProduction/elden-ring-development-36-causal-v11')
TARGET = Path('C:/Users/1/Videos/YamyamProduction/elden-ring-development-36/pc-review-v11')
SELECTED = {'02':'8457d6bbc4b9', '03':'c512de2857ec', '05':'09a36103af63', '06':'e7e09eb5fbc5'}


def collect():
    changes = read(HERE / 'changes-v1.json')
    assert sha(TARGET / 'manifest.json') == changes['baselineManifest']['sha256']
    old = read(TARGET / 'manifest.json')
    manifest = deepcopy(old)
    visual = read(HERE / 'visual-review-v1.json')
    backup = WORK / 'user-review-02-03/prior-pc-review-v11'
    backup.mkdir(exist_ok=True)
    for name in ['index.html', 'manifest.json']:
        p = backup / name
        if p.exists(): assert sha(p) == sha(TARGET / name)
        else: shutil.copyfile(TARGET / name, p)
    for e in manifest['episodes']:
        n = e['id']
        if n not in SELECTED: continue
        out = WORK / 'user-corrections' / n / SELECTED[n]
        proof = read(out / 'render-proof.json')
        assert visual[n]['captionedSha256'] == proof['captioned']['sha256']
        assert visual[n]['changedPictureSamplesReviewed']
        dest = TARGET / n / 'revisions' / SELECTED[n]
        dest.mkdir(parents=True, exist_ok=True)
        def copy(src, name):
            target = dest / name
            h = sha(src)
            if target.exists(): assert sha(target) == h
            else: shutil.copyfile(src, target)
            assert sha(target) == h
            return dict(path=target.relative_to(TARGET).as_posix(), sha256=h, bytes=target.stat().st_size)
        def generated(name, data, json_file=True):
            path = dest / name
            if json_file: save(path, data)
            else: path.write_text(data+'\n', 'utf8')
            return dict(path=path.relative_to(TARGET).as_posix(), sha256=sha(path), bytes=path.stat().st_size)
        for kind in ['clean', 'captioned']:
            assert sha(out / f'{kind}.mp4') == proof[kind]['sha256']
            e['files'][kind] = copy(out / f'{kind}.mp4', f'{kind}.mp4')
        for lang in ['ko', 'en']: e['files'][lang] = copy(out / f'{lang}.srt', f'{lang}.srt')
        e['files']['renderProof'] = copy(out / 'render-proof.json', 'render-proof.json')
        e['files']['samples'] = copy(out / 'story-review-375.jpg', 'samples.jpg')
        e['media'] = media_summary(out / 'captioned.mp4')
        e['version'] = 'v11 · 2026-11-29 수정'
        e['fingerprint'] = proof['fingerprint']
        e['outputFolder'], e['sourceRenderFolder'] = str(dest), str(out)
        e['visualSampleReview'] = visual[n]
        e['humanListening'] = e['humanFullPlayback'] = e['humanApproval'] = False
        e['reviewState'] = 'revised-ready-for-local-human-review'
        e['technical']['captionPixelReview'] = proof['captionPixelReview']
        e['technical']['renderValidation'] = e['files']['renderProof']
        meta = read(TARGET / e['files']['metadata']['path'])
        meta['version'] = e['version']
        if n in ('02', '05'):
            e['title'] = meta['titleKo'] = changes['changes'][n]['title']
            meta['titleEn'] = {'02':'ELDEN RING | How simpler fog calculations preserve a sense of distance',
                              '05':'ELDEN RING | Why the opening view foregrounds buildings instead of trees'}[n]
            meta['descriptionKo'] = e['title'] + '\n' + meta['descriptionKo'].split('\n', 1)[1]
        if n != '06':
            reuse = read(out / 'audio-reuse-proof.json')
            assert reuse['captioned']['sha256'] == proof['captioned']['sha256']
            e['files']['audioReuse'] = copy(out / 'audio-reuse-proof.json', 'audio-reuse-proof.json')
            e['technical']['audioEvidenceReuse'] = 'Exact encoded audio packets, extradata and timestamps match the previous reviewed master; previous ASR/levels retained.'
        else:
            edit_path = HERE / '06-edit-with-prototype-v1.json'
            plan = read(edit_path)
            lock = read(Path(plan['lock']))
            e['files']['edit'] = copy(edit_path, 'edit.json')
            e['files']['sourceLock'] = copy(Path(plan['lock']), 'source-lock.json')
            e['files']['prototypeSource'] = copy(HERE / '06-nintendo-prototype-source-v1.json', 'prototype-source.json')
            mix = read(out / 'voice-qa-mix/06.json')
            lev = read(out / 'local-audio-review-v2.json')
            assert mix['sha256'] == proof['captioned']['sha256']
            # Whole-file recognizer dropped a chunk. Preserve it and require the
            # exact independent complete paragraphs; do not hide residual words.
            qa = read(HERE / '06-content-review-v1.json')
            assert qa['encoded']['sha256'] == proof['captioned']['sha256']
            assert qa['completeParagraphCoverageConfirmed'] and not qa['actualHumanListening']
            contexts = []
            for row in qa['contexts']:
                request_path = Path(row['request']['path'])
                qpath = Path(row['review']['path'])
                assert sha(request_path) == row['request']['sha256'] and sha(qpath) == row['review']['sha256']
                request, q = read(request_path), read(qpath)
                assert q['sourceEncodedSha256'] == proof['captioned']['sha256']
                assert q['requestSha256'] == sha(request_path)
                assert q['expected'] == lock['narrationKo'][request['take']]
                assert q['sampleRange'] == request['sampleRange']
                assert q['differences'] == row['observedDifferences']
                contexts.append(dict(take=request['take'], expected=q['expected'], recognized=q['recognized'],
                    differences=q['differences'], interpretation=row['interpretation'],
                    file=copy(qpath, f"mixed-context-take{request['take']}.json")))
            assert [c['take'] for c in contexts] == [2, 3, 4]
            e['files']['contentReview'] = copy(HERE / '06-content-review-v1.json', 'content-review.json')
            assert lev['sourceStemGainPreserved'] and lev['unresolvedJoinCount'] == 0 and lev['encodedMixPeakDbfs'] < -1
            e['files']['mixedAsr'] = copy(out / 'voice-qa-mix/06.json', 'mixed-asr.json')
            e['files']['audioEvidence'] = copy(out / 'local-audio-review-v2.json', 'audio-evidence.json')
            flags = [dict(start=f['timelineRange'][0], end=f['timelineRange'][1],
                          relativeDb=round(f['minimumRelativeDb'], 2), words=' '.join(f['words']))
                     for take in lev['takes'] for f in take['suspectedDrops']]
            context = dict(sourceStemGainPreserved=True, joinsWithAbruptMedianChange=0,
                sourceFullScaleSamples=sum(t['sourceFullScaleSamples'] for t in lev['takes']),
                longestSourceFullScaleMilliseconds=max(t['sourceLongestFullScaleMilliseconds'] for t in lev['takes']),
                suspectedDropDurationsSeconds=[round(f['end']-f['start'], 3) for f in flags],
                interpretation='Local level candidates occur in the original voice and retain constant stem gain. Human contextual listening remains pending.',
                actualHumanListening=False, addedBackgroundMusic=True, proof=pin(out / 'local-audio-review-v2.json'))
            e['files']['audioContext'] = generated('audio-context-summary.json', context)
            e['technical'].update(peakDbfs=lev['encodedMixPeakDbfs'], mixedAsrDifferences=mix['differences'],
                                  independentContexts=contexts, audioCandidates=flags, joinFlags=0,
                                  mixedContextCoverage='Whole-mix omitted chunk recovered in independent complete encoded paragraphs. Residual pronunciation ambiguities remain visible for listening.')
            e['narrationKo'], e['narrationEn'] = lock['narrationKo'], lock['narrationEn']
            e['references'] = lock['claimEvidence']
            e['developerExampleSeconds'] = proof['additionalDeveloperExampleFrames'] / 60
            e['beats'] = [dict(start=c['startFrame']/60, end=c['endFrame']/60, label=c['label'], kind=c['kind'], role=c['role']) for c in plan['cuts']]
            added = dict(url='https://www.youtube.com/watch?v=30jGWna4-Ns', creator='Nintendo of America',
                rights='사용자가 요청한 실제 개발 프로토타입 비교 자료. 공식 저작권 영상의 로컬 설명·검수용 발췌이며 공개 재사용 허가로 간주하지 않습니다.')
            e['footage'].append(added)
            credit = meta['descriptionKo'].split('출처·제작 크레딧\n', 1)[1]
            credit = credit.replace('음악 / Music:', '추가 개발 사례 / Additional developer example: Nintendo of America — The Making of The Legend of Zelda: Breath of the Wild – The Beginning\nhttps://www.youtube.com/watch?v=30jGWna4-Ns\n실제 2D 프로토타입 발췌, 원본 비율·표시 유지, 인터뷰 원음 제외. 로컬 설명·검수용. © Nintendo.\n\n음악 / Music:', 1)
            meta['descriptionKo'] = e['title']+'\n\n'+'\n\n'.join(lock['narrationKo'])+'\n\n출처·제작 크레딧\n'+credit
            meta['descriptionEn'] = '\n\n'.join(lock['narrationEn'])+'\n\nSources and production credits\n'+credit
        e['files']['metadata'] = generated('metadata.json', meta)
        for key, filename in [('titleKo','title-ko.txt'),('titleEn','title-en.txt'),('descriptionKo','description-ko.txt'),('descriptionEn','description-en.txt')]:
            e['files'][key] = generated(filename, meta[key], False)
        generated('review-record.json', e)
    for before, after in zip(old['episodes'], manifest['episodes']):
        if before['id'] not in SELECTED: assert before == after
    manifest.update(version='causal-reference-v11-user-corrections-20261129',
        createdKst=datetime.now(timezone(timedelta(hours=9))).isoformat(),
        revisionScope=list(SELECTED), priorReview=pin(backup / 'manifest.json'), finalReviewDelivered=False)
    template = (HERE.parent / 'pc-review-template.html').read_text('utf8')
    template = template.replace("${r.appendixSeconds?' + 실제 전투 부록 10초':''}",
        "${r.appendixSeconds?' + 실제 전투 부록 10초':''}${r.developerExampleSeconds?' + 젤다 프로토타입 '+r.developerExampleSeconds.toFixed(1)+'초':''}")
    template = template.replace("c.kind==='unity'?'유니티':'게임'", "c.kind==='unity'?'유니티':c.kind==='developer-example'?'개발본':'게임'")
    template = template.replace('v11 · 질문 →', 'v11 · 2·3·5·6번 수정 반영 · 질문 →')
    save(TARGET / 'manifest.json', manifest)
    (TARGET / 'index.html').write_text(template.replace('__REVIEW_DATA__', json.dumps(manifest,ensure_ascii=False).replace('</','<\\/')), 'utf8')
    receipt = dict(scope=list(SELECTED), page=pin(TARGET / 'index.html'), manifest=pin(TARGET / 'manifest.json'),
        previousPage=pin(backup / 'index.html'), previousManifest=pin(backup / 'manifest.json'),
        changedEpisodes={e['id']:dict(captioned=e['files']['captioned'],clean=e['files']['clean'],folder=e['outputFolder']) for e in manifest['episodes'] if e['id'] in SELECTED},
        unchanged32EntriesPreserved=True, oldMediaPreserved=True, all36ReadyForHumanReview=True,
        humanApproval=False, platformChanged=False, deliveredInChat=False)
    save(HERE / 'collection-v1.json', receipt)
    print(json.dumps(receipt, ensure_ascii=False))


if __name__ == '__main__': collect()
