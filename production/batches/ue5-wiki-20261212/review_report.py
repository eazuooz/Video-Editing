"""Local viewing copy and evidence for the complete, delivered 24-lesson edition."""
from course_scope import *
from review_english import EDITS, parse
import statistics

A=REVIEW/'three-pass-20261229'
OLD=WORK/'prior-board-20261229'
OUT=BASE/'delivery'
MEDIA={'4.3':'다음 실습 예고 수정','5.1':'도입 화면 보강','5.2':'도입 화면 보강','5.3':'도입 화면 보강','7.3':'잡음 보정'}
GROUP={'3.2':'3.1','3.3':'3.1','5.2':'5.1'}
SUFFIXES=('captioned.mp4','clean.mp4','ko.srt','en.srt')
def signature(d):return {n:f['sha256'] for n,f in d['files'].items()}

def poster(k,d):
    p=A/('poster-'+k+'.jpg')
    stamp=p.with_suffix('.json')
    source=k+'.clean.mp4'
    fingerprint=signature(d)[source]
    if not (stamp.exists() and p.is_file() and read(stamp)['hash']==fingerprint):
        # Take a frame from the opening demonstration, after the channel title.
        t=min(6.,(d['sceneStarts'][1][0]+2)/2)
        subprocess.run(['ffmpeg','-v','error','-nostdin','-threads','2','-ss',str(t),'-i',str(OUT/k/source),'-frames:v','1','-vf','scale=1120:630:flags=lanczos','-q:v','3','-y',str(p)],check=True,creationflags=CREATE)
        save(stamp,dict(hash=fingerprint,seconds=t))
    return p.relative_to(BASE).as_posix()

def make(finished):
    b=read(HERE/'batch.json')
    notes=read(HERE/'review_notes.json')
    wikis={n['key']:n['wiki'] for n in b['notes']}
    book={n:b[n] for n in ('bookTitle','wikiTitle','source')}
    rows=[]
    frames=0
    for k in sorted(ALL):
        d=read(OUT/k/'delivery.json')
        s=read(dest(k)/'script.json')
        lines=read(dest(k)/'timeline.json')
        assert d['videoTitle']==s['videoTitle'] and s['title'].startswith(k+' ')
        n=len(lines)
        focus,note=notes[k]
        assert 0<focus<=n and s['scenes'][focus-1]['number']==focus
        ko,en=[parse((OUT/k/(k+'.'+lang+'.srt')).read_text(encoding='utf-8-sig')) for lang in ('ko','en')]
        scenes=[]
        j=0
        for (t,label),l,sc in zip(d['sceneStarts'],lines,s['scenes'],strict=True):
            end=j+len(l['cues'])
            assert label==sc['label'] and abs(t-ko[j][0]*.001)<.002 and ko[j][:2]==en[j][:2],(k,j)
            scenes.append([t,label,*[' '.join(r[2] for r in seq[j:end]) for seq in (ko,en)]])
            j=end
        assert j==len(en)==len(ko)
        a=d['files'][k+'.captioned.mp4']
        edits=len(EDITS.get(k,[]))
        tests=[f'대본과 실습 순서, 전후 연결을 {n}장면에서 대조했어요.',
               f'한국어와 영어 자막 각 {j}구간을 음성에 맞춰 확인했어요. '+(f'영어 {edits}구간은 읽기 쉽게 다듬었어요.' if edits else '자막 시간과 줄 순서를 유지했어요.'),
               f'두 영상은 1920×1080, 초당 60프레임이에요. 음량은 {a["meter"]["lufs"]} LUFS예요. '+('재생, 장면 이동, 자막 전환을 확인했어요.' if finished else '재생과 장면 이동을 확인하고 있어요.')]
        sec=d['frames']//60
        frames+=d['frames']
        rows.append(dict(k=k,title=s['title'],videoTitle=s['videoTitle'],chapter=s['chapter'],n=n,count=n,cues=j,frames=d['frames'],
             seconds=d['seconds'],time='%d:%02d'%divmod(sec,60),list=d['sceneStarts'],wiki=wikis[GROUP.get(k,k)],note=note,
             hash=a['sha256'][:16],focus=focus,scenes=scenes,media=MEDIA.get(k,''),tests=tests,edits=edits,
             ready=finished,status='사용자 검수 대기' if finished else '내부 검수 중',poster=poster(k,d)))
    h,rem=divmod(round(frames/60),3600)
    m,sec=divmod(rem,60)
    return dict(edition='20261229',updated=now(),finished=finished,**book,duration=f'{h}시간 {m}분 {sec}초',frames=frames,
            shots=sum(r['n'] for r in rows),voice=sum(r['n'] for r in rows),cues=sum(r['cues'] for r in rows),rows=rows)

def publish(data):
    raw=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    save(BASE/'course.html',(HERE/'review_player.html').read_text(encoding='utf8').replace('@@DATA@@',raw))
    save(BASE/'status.json',raw)
    save(BASE/'video-titles.json',dict(**{n:data[n] for n in ('bookTitle','wikiTitle','source')},
        sections={r['k']:{n:r[n] for n in ('title','chapter','videoTitle','wiki')} for r in data['rows']}))
    if not (BASE/'note-audit.html').exists():
        shutil.copy2(OLD/'index.html',BASE/'note-audit.html')
    save(BASE/'index.html','''<!doctype html><html lang="ko"><meta charset="utf-8"><title>언리얼 엔진 5 입문</title>
<a href="course.html">24편 검수표</a> · <a href="note-audit.html#audit">초기 비교표</a>
<script>location.replace((location.hash.startsWith('#audit')?'note-audit.html':'course.html')+location.hash)</script></html>''')
    print(now(),data['duration'],data['shots'],data['cues'],data['finished'],flush=True)

def seal(data):
    web=read(A/'web.json')
    assert not web['errors'] and web['offline'] and web['mobile'] and web['desktop']
    assert set(web['lessons'])==set(ALL) and web['files']==len(ALL)*4
    second=read(OLD/'second-pass.json')
    assert set(second['lessons'])==set(ALL)
    played=read(A/'listen.json')+read(A/'extra-playlist.json')
    current,assembly,summary={},{},{}
    table=[]
    for row in data['rows']:
        k=row['k']
        d=read(OUT/k/'delivery.json')
        proof=read(dest(k)/'verification.json')
        result=read(A/'results'/(k+'.json'))
        q=summary[k]=result['summary']
        sampled=sorted(set(num for group in played for key,num,spoken in group if key==k))
        assert sampled and all(1<=n<=row['n'] for n in sampled)
        assert {x['scene'] for x in q['asr']}<=set(sampled), (k,'Open the remaining voice flags')
        q['audioSpotChecks']=sampled
        assembly[k]=result['assembly']
        assert q['files']==signature(d) and q['files'][k+'.captioned.mp4'].startswith(row['hash'])
        assert q['frames']==row['frames'] and q['changedEN']==row['edits']
        assert assembly[k]['files']==signature(proof)
        expected={k+'.'+ext:signature(proof)[k+'.'+ext] for ext in SUFFIXES[:2]}
        assert d['lessonSource']==expected and d['lessonPictureCopied']['packets']==proof['frames']
        assert not d['published'] and not d['humanApproval'] and proof['secondPass']
        checked=web['lessons'][k]
        assert checked['hashes']==q['files'] and checked['scene']==row['focus'] and checked['switch'] and checked['end']
        assert checked['sizes']=={f:(OUT/k/f).stat().st_size for f in q['files']}
        q.update(focus=row['focus'],title=row['title'],note=row['note'],media=row['media'],browser=checked)
        current[k]=dict(path=dest(k).as_uri(),stage='pending local user review',frames=proof['frames'],files=proof['files'])
        old=second['lessons'][k]
        changed=[e for e in SUFFIXES if q['files'][k+'.'+e]!=old['delivery'][k+'.'+e]]
        assert ('captioned.mp4' in changed)==('clean.mp4' in changed)==(k in MEDIA)
        assert ('ko.srt' in changed)==(k=='4.3')
        assert ('en.srt' in changed)==bool(row['edits'] or k=='4.3')
        q['changedFiles']=changed
        if k in ('4.3','7.3'):q['repairedAudioCheckedAtScene']=row['focus']
        phone=read(REVIEW/'phone'/(k+'.second-pass.phone.json'))
        assert phone['masterSha256']==q['files'][k+'.captioned.mp4']
        old.update(delivery=q['files'],lesson=signature(proof),listenFirst=q['asr'],seconds=d['seconds'],scenes=q['scenes'],
            phoneCopy=phone,loudness=d['files'][k+'.captioned.mp4']['meter'])
        if k=='4.3':
            old['retakenScenes']=sorted(set(old['retakenScenes']+[50]))
        if k in MEDIA:
            levels=read(dest(k)/'decoded-qa.json')['audio']['scenes']
            for when in ('Before','After'):
                vals=[x['phraseLevelling']['spread'+when+'Db'] for x in levels]
                old['phraseSpreadDb'].update({'mean'+when:round(statistics.mean(vals),2),'max'+when:max(vals)})
        links=' · '.join(f'[{label}]({(OUT/k/(k+"."+ext)).as_uri()})' for ext,label in zip(SUFFIXES,('자막본','무자막본','한국어','영어')))
        jump=f'course.html#{k}@{row["scenes"][row["focus"]-1][0]}'
        table.append(f'| [{row["title"]}](course.html#{k}) | {row["time"]} | [{row["media"] or "확인 장면"}]({jump}) | {row["edits"]} | {links} |')
    total=dict(episodes=len(summary),scenes=data['shots'],framesPerVersion=data['frames'],duration=data['duration'],cuesPerLanguage=data['cues'],
               englishEdits=sum(r['changedEN'] for r in summary.values()),englishEpisodes=sum(bool(r['changedEN']) for r in summary.values()),
               peakCps=max(r['maxEnglishCps'] for r in summary.values()),targetedListening=sum(len(r['audioSpotChecks']) for r in summary.values()))
    stamp=now()
    report=dict(checked=stamp,batch=second['batch'],state='pending local user review',published=False,humanApproval=False,
        methods=['Script, per-scene voice, timing, slate titles, representative images and lesson transitions.',
                 'Full dual-stream decode, expected subtitle mask per cue, audio correlation, loudness and targeted listening.',
                 'Final master hashes, repaired file rechecks, real browser seeks, version switching and end-of-lesson behavior.'],
        listening='All scenes flagged by recognition or pacing plus targeted samples. Additional listening after repairs at 4.3 scene 50 and 7.3 scene 10.',
        audioAfterEdits={'4.3':'Cue mentions cube first and camera second, matching the demonstrated order.','7.3':'The gap between in and Game has no distinct ticks.'},
        limits='Selective visual and listening checks supplement automated whole-file analysis. No claim of three real-time viewings.',
        totals=total,source=BASE.as_uri(),review=(BASE/'course.html').as_uri(),evidence=A.as_uri(),lessons=summary)
    second.update(sealed=stamp,note='Final delivery after the three-pass local inspection. See three-pass.json. Nothing uploaded, scheduled or published.')
    save(BASE/'course-complete.json',dict(completed=stamp,lessons=current,published=False,secondPass='see second-pass.json and three-pass.json'))
    save(BASE/'delivery-audit.json',dict(auditTime=stamp,bookTitle=data['bookTitle'],lessons=assembly,allChecked=True))
    save(A/'report.json',report)
    for folder in [BASE,HERE]:
        save(folder/'second-pass.json',second)
        save(folder/'three-pass.json',report)
    save(BASE/'REVIEW.md','# '+data['bookTitle']+'\n\n'+stamp[:10]+' · [전체 강의 검수표](course.html) · '+data['duration']+
        ' · 24편 모두 내부 검수 3회 완료, 사용자 검수 대기. 게시·예약하지 않았습니다.\n\n'
        '대본과 실습 흐름, 전체 파일의 화면·자막·음성, 수정본 재생 순으로 확인했습니다. 장면별 대표 화면과 주의 구간은 따로 확인했습니다.\n\n'
        '| 목차 | 길이 | 검수 지점 | 영문 수정 구간 | 로컬 파일 |\n|---|---|---|---:|---|\n'+'\n'.join(table)+'\n')
    print(total)

if __name__=='__main__':
    with hold('course-review-publish'):
        mode=sys.argv[1]
        assert mode in ('draft','final')
        assert not (mode=='draft' and (BASE/'three-pass.json').exists())
        data=make(mode=='final')
        if data['finished']:seal(data)
        publish(data)
