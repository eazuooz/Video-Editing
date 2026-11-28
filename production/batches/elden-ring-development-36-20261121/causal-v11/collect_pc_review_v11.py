"""Collect exact selected renders into one self-contained, offline PC review.

No renderer, model, platform or human-approval operation is performed here.
"""
import json, hashlib, shutil, re
from pathlib import Path
from datetime import datetime, timezone, timedelta
import av

HERE=Path(__file__).resolve().parent
WORK=Path('D:/YamyamProduction/elden-ring-development-36-causal-v11')
TARGET=Path('C:/Users/1/Videos/YamyamProduction/elden-ring-development-36/pc-review-v11')
BASELINE=TARGET.parent/'pc-review-v10/manifest.json'
SELECTED={
 '01':'5f8dc911fcc8','02':'29741edc2d5c','03':'d71c81538730','04':'56180f30a489',
 '05':'c74e5aaea2f4','06':'80435e0740c5','07':'9df7bd26d8a3','08':'d725020be5cf',
 '09':'03a488348e1d','10':'af086d30b95e','11':'5c19d51a43ab','12':'186262aa39eb',
 '13':'a47e2919f309','14':'a672f419a00b','15':'feb354b37f73','16':'562fa4b4ac40',
 '17':'bcd8ebe64b55','18':'b372b0fa42cc','19':'79ed3e8aaf3c','20':'3c0170a230e8',
 '21':'cac35a982c4c','22':'207157767275','23':'aff8dcf118b7','24':'418943dd6143',
 '25':'53c0d5d3f5c6','26':'f2f308d2c5f4','30':'00c50f47d567','31':'f7430f5fa03b',
 '32':'ac4f0eccaaa4','33':'b615aa86719d','34':'81331eb48f4e','35':'cc9f733c5dcf','36':'a8d85023c172'}
FLOAT_REPAIRED={'01','03','07','09','10'}
POLISHED={'27','28','29'}

def read(p):return json.loads(Path(p).read_text('utf-8-sig'))
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
    return h.hexdigest()
def save(p,d):Path(p).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n','utf8')
def pin(p):return dict(path=str(p),sha256=sha(p))
def copy_checked(src,dst,expected=None):
    h=sha(src);assert expected is None or h==expected,(src,h,expected)
    if dst.exists():assert sha(dst)==h, f'Preserve conflicting existing file: {dst}'
    else:shutil.copy2(src,dst);assert sha(dst)==h
    return dict(path=dst.relative_to(TARGET).as_posix(),sha256=h,bytes=dst.stat().st_size)
def nodes(x):
    if isinstance(x,dict):
        yield x
        for v in x.values():yield from nodes(v)
    elif isinstance(x,list):
        for v in x:yield from nodes(v)
def strings(x):
    if isinstance(x,str):yield x
    elif isinstance(x,dict):
        for v in x.values():yield from strings(v)
    elif isinstance(x,list):
        for v in x:yield from strings(v)
def media_summary(path):
    with av.open(str(path)) as c:
        v=c.streams.video[0];a=c.streams.audio[0]
        assert (v.width,v.height)==(1080,1920) and v.average_rate==60
        assert a.rate==48000 and a.channels==2
        return dict(width=v.width,height=v.height,fps=60,audioRate=a.rate,channels=a.channels,seconds=float(v.duration*v.time_base))

def credits(lock,proof,assets,baseline):
    rights=lock['footageEvidence'];seen={};source_hashes={c['sourceSha256'] for c in proof['cuts'] if not c['nativeUnity']}
    trees=[rights]
    for inp in lock.get('inputs',[]):
        path=Path(inp['path'])
        if path.suffix=='.json' and any(s in path.name for s in ['provenance','download-proof']):trees.append(read(path))
    for cut in proof['cuts']:
        if cut['nativeUnity']:continue
        path=Path(cut['source'])
        for folder in [path.parent,path.parent.parent]:
            for name in ['download-proof.json','provenance.json']:
                if (folder/name).exists():trees.append(read(folder/name))
    for ep in baseline['episodes'].values():
        for c in ep['record']['cuts']:
            if c.get('type')=='gameplay' and c.get('sha256') in source_hashes:trees.append(c)
    for tree in trees:
        for d in nodes(tree):
            for key in ['url','source','sourceUrl','webpage_url','original_url']:
                url=d.get(key)
                if not isinstance(url,str) or not url.startswith('http'):continue
                row=seen.setdefault(url,dict(url=url,creator='',rights=''))
                creator=d.get('creator') or d.get('recorder') or d.get('uploader') or d.get('channel')
                license=d.get('license') or d.get('rights') or d.get('retainedRights')
                if isinstance(creator,str):row['creator']=creator
                if isinstance(license,str):row['rights']=license
    # Recorded provenance has an explicit creator/license string for these clips.
    named={'xGMXMs1rVns':'Royalty Free Game Clips','-R05er9E4io':'Kruczx','DIUUba7wRwk':'Sedgehun','GFy7USdE-l8':'BusyGaming','IhYw2woMa9E':'RedDevilGaming'}
    for url,row in seen.items():
        if not row['creator']:row['creator']=next((name for key,name in named.items() if key in url),'')
        if not row['rights'] and isinstance(rights.get('retainedRights'),str):row['rights']=rights['retainedRights']
    if '29'==proof['episode'] and not any('DIUUba7wRwk' in url for url in seen):
        url='https://www.youtube.com/watch?v=DIUUba7wRwk';seen[url]=dict(url=url,creator='Sedgehun',rights=rights['retainedRights'])
    roles=set()
    for c in proof['cuts']:
        if c['nativeUnity']:
            r=Path(c['source']).parent/'capture.json';roles.update(read(r)['libraryRoles'])
    selected=[a for a in assets['assetRecords'] if a['role'] in roles]
    lines=['실제 게임 / Gameplay: ELDEN RING — FromSoftware / Bandai Namco Entertainment.']
    for r in seen.values():lines.append(f"{r['creator'] or '기록된 원본 출처'} — {r['url']}\n{r['rights']}")
    lines.append('유니티 원리 시연 / Unity demonstrations: Yamyam Coding; 독립 설명 모형, 원작 구현 코드가 아닙니다.')
    for a in {a['sourceUrl']:a for a in selected}.values():lines.append(f"{a['credit']} — {a['sourceUrl']}\n{a['license']}")
    lines.append('제작 도구 / Tools: Unity 6000.6 URP, FFmpeg. 기존 승인 캐릭터·쇼츠 양식 및 승인 목소리 사용.')
    lines.append('기술 자료 / References:')
    for d in lock.get('claimEvidence',[]):
        if isinstance(d,dict) and d.get('url'):lines.append(d['url'])
    music=proof['music']
    if music.get('addedBackgroundMusic') is False:
        lines.append('음향 / Audio: 위 실제 녹화의 동기화된 게임 소리·음악을 설명 예시로 사용. 추가 BGM 없음. 27번 발소리·지연 반사는 자체 제작.')
    else:
        lines.append(f"음악 / Music: {music['title']} by {music['creator']}\n{music['source']}\nLicensed under {music['license']} — {music['licenseUrl']}\n편집 / Changes: 구간 선택, 음량 조정, 내레이션에 따른 덕킹, 페이드, 최종 마스터링.")
    return '\n\n'.join(lines),list(seen.values()),selected

def main():
    baseline_sha=sha(BASELINE);base=read(BASELINE);plan={p['id']:p for p in read(HERE/'plan.json')['episodes']}
    assets=read(HERE.parent/'asset-plan-v4.json')
    queue=read(HERE/'final-polish-selection-v1.json');assert queue['finished'] and len(queue['rows'])==3
    outputs={n:WORK/('render-audio-r2' if n in FLOAT_REPAIRED else 'render-reference')/n/fp for n,fp in SELECTED.items()}
    outputs.update({r['episode']:Path(r['output']) for r in queue['rows']})
    assert sorted(outputs)==[f'{i:02}' for i in range(1,37)]
    visual={}
    for p in HERE.glob('reference-visual-review-*-v1.json'):
        for r in read(p)['rows']:visual[r['episode']]=dict(**r,evidence=pin(p))
    assert sorted(visual)==sorted(outputs),'All36 selected visual samples must have actual reviews.'
    TARGET.mkdir(parents=True,exist_ok=True);rows=[]
    for n,out in sorted(outputs.items()):
        edit_path=HERE/f'edit-{n}-reference{ "-final2" if n=="29" else "-final" if n in POLISHED else ""}.json'
        e=read(edit_path);lock=read(e['lock']);p=read(out/'render-proof.json');lev=read(out/'local-audio-review-v2.json');mix=read(out/f'voice-qa-mix/{n}.json')
        assert p['voiceLockSha256']==sha(e['lock']) and p['approvedVoice']
        visual_proof=visual[n]['renderProof']
        visual_sha=visual_proof['sha256'] if isinstance(visual_proof,dict) else visual[n]['renderProofSha256']
        assert visual_sha==sha(out/'render-proof.json')
        assert lev['sourceStemGainPreserved'] and lev['unresolvedJoinCount']==0
        assert lev['encodedMixPeakDbfs']<-1 and mix['sha256']==p['captioned']['sha256']
        assert p['actualGameplayBodyFrames']==p['nativeUnityFrames']
        dest=TARGET/n;dest.mkdir(exist_ok=True);files={}
        for kind in ['clean','captioned']:files[kind]=copy_checked(out/f'{kind}.mp4',dest/f'{kind}.mp4',p[kind]['sha256'])
        for lang in ['ko','en']:files[lang]=copy_checked(out/f'{lang}.srt',dest/f'{lang}.srt',p['subtitles'][lang])
        files['samples']=copy_checked(out/'story-review-375.jpg',dest/'samples.jpg')
        files['renderProof']=copy_checked(out/'render-proof.json',dest/'render-proof.json')
        files['audioEvidence']=copy_checked(out/'local-audio-review-v2.json',dest/'audio-evidence.json')
        files['mixedAsr']=copy_checked(out/f'voice-qa-mix/{n}.json',dest/'mixed-asr.json')
        files['sourceLock']=copy_checked(Path(e['lock']),dest/'source-lock.json')
        files['edit']=copy_checked(edit_path,dest/'edit.json')
        context=[]
        for rp in sorted((out/'independent-mixed-context').glob('*/review.json')):
            d=read(rp);assert d['sourceEncodedSha256']==files['captioned']['sha256']
            rel=f'context-{rp.parent.name}.json';f=copy_checked(rp,dest/rel)
            context.append(dict(file=f,expected=d['expected'],recognized=d['recognized'],differences=d['differences']))
        title=lock.get('title',plan[n]['title'])
        if n=='29':title='카메라를 돌려도 붉은 흔적이 왜 바닥에 붙어 있을까?'
        credit,footage,used_assets=credits(lock,p,assets,base)
        meta=dict(titleKo=title,titleEn='ELDEN RING | '+re.split(r'(?<=[.?!])\s',lock['narrationEn'][0])[0],version='causal-reference-v11',
                  descriptionKo=title+'\n\n'+'\n\n'.join(lock['narrationKo'])+'\n\n출처·제작 크레딧\n'+credit,
                  descriptionEn='\n\n'.join(lock['narrationEn'])+'\n\nSources and production credits\n'+credit)
        save(dest/'metadata.json',meta);files['metadata']=dict(path=f'{n}/metadata.json',sha256=sha(dest/'metadata.json'))
        for key,filename in [('descriptionKo','description-ko.txt'),('descriptionEn','description-en.txt'),('titleKo','title-ko.txt'),('titleEn','title-en.txt')]:
            (dest/filename).write_text(meta[key]+'\n','utf8');files[key]=dict(path=f'{n}/{filename}',sha256=sha(dest/filename))
        flags=[]
        for t in lev['takes']:
            for f in t['suspectedDrops']:
                flags.append(dict(start=f['timelineRange'][0],end=f['timelineRange'][1],relativeDb=round(f['minimumRelativeDb'],2),words=' '.join(f['words'])))
        audio_context=dict(sourceStemGainPreserved=True,joinsWithAbruptMedianChange=0,
          sourceFullScaleSamples=sum(t['sourceFullScaleSamples'] for t in lev['takes']),
          longestSourceFullScaleMilliseconds=max(t['sourceLongestFullScaleMilliseconds'] for t in lev['takes']),
          suspectedDropDurationsSeconds=[round(x['end']-x['start'],3) for x in flags],
          interpretation='0.5–1.3s local level-screen candidates are present in the original source and carried with constant stem gain. These are not evidence of an editing-induced drop or automatic proof of natural delivery. Context listening remains for human review.',
          actualHumanListening=False,addedBackgroundMusic=p['music'].get('addedBackgroundMusic',True),
          proof=pin(out/'local-audio-review-v2.json'))
        save(dest/'audio-context-summary.json',audio_context)
        files['audioContext']=dict(path=f'{n}/audio-context-summary.json',sha256=sha(dest/'audio-context-summary.json'))
        info=media_summary(dest/'captioned.mp4');assert abs(info['seconds']-p['captioned']['frames']/60)<.04
        row=dict(id=n,title=title,topic=plan[n]['topic'],version='v11',fingerprint=p['fingerprint'],
          outputFolder=str(dest),sourceRenderFolder=str(out),media=info,files=files,narrationKo=lock['narrationKo'],narrationEn=lock['narrationEn'],
          gameSeconds=p['actualGameplayBodyFrames']/60,unitySeconds=p['nativeUnityFrames']/60,appendixSeconds=p['requestedCombatAppendixFrames']/60,
          beats=[dict(start=c['startFrame']/60,end=c['endFrame']/60,label=c['label'],kind=c['kind'],role=c['role']) for c in e['cuts']],
          music=p['music'],footage=footage,assets=used_assets,references=lock['claimEvidence'],
          technical=dict(outputHashChecked=True,renderValidation=files['renderProof'],sourceVoiceChecked=True,fullMixedAsrRecorded=True,
            captionPixelReview=p['captionPixelReview'],sourceStemGainPreserved=True,joinFlags=0,peakDbfs=lev['encodedMixPeakDbfs'],
            mixedAsrDifferences=mix['differences'],independentContexts=context,audioCandidates=flags),
          visualSampleReview=visual[n],humanListening=False,humanFullPlayback=False,humanApproval=False,
          reviewState='ready-for-local-human-review',qaScope='Technical checks and composed-frame samples recorded; full human viewing/listening and approval remain pending.')
        save(dest/'review-record.json',row);rows.append(row);print(f'{n}: copied and hash-verified',flush=True)
    assert sha(BASELINE)==baseline_sha
    result=dict(version='causal-reference-v11',createdKst=datetime.now(timezone(timedelta(hours=9))).isoformat(),
      scope='exact36 Elden Ring local PC review',count=36,order=[r['id'] for r in rows],episodes=rows,
      renderedCount=36,humanApprovedCount=0,platformChanged=False,baselinePreserved=pin(BASELINE),
      internalReview='Hash/format/caption/source-stem/join and sampled-frame checks. Recognition ambiguities and listening candidates remain visible.',
      finalReviewDelivered=False)
    save(TARGET/'manifest.json',result)
    page=(HERE/'pc-review-template.html').read_text('utf8').replace('__REVIEW_DATA__',json.dumps(result,ensure_ascii=False).replace('</','<\\/'))
    (TARGET/'index.html').write_text(page,'utf8')
    receipt=dict(scope=list(outputs),outputs={r['id']:dict(folder=r['outputFolder'],captioned=r['files']['captioned'],clean=r['files']['clean']) for r in rows},
      manifest=pin(TARGET/'manifest.json'),page=pin(TARGET/'index.html'),baseline=pin(BASELINE),
      all36RenderFilesCollected=True,all36HumanApproved=False,actualHumanListening=False,platformChanged=False,deliveredInChat=False)
    save(HERE/'pc-review-collection-v11.json',receipt)
    print(dict(page=str(TARGET/'index.html'),episodes=len(rows),bytes=sum(r['files'][k]['bytes'] for r in rows for k in ['captioned','clean'])))

if __name__=='__main__':main()
