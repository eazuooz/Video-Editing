"""Make a patch for only the UE5 block in the two shared ledgers. Never stage other shows."""
import difflib
import json
import subprocess
from course_scope import ALL, BASE, ROOT, WORK, dest, read, rootcheck
from course_portal import snapshot

DATA = 'shared/publishing/video-worklist.json'
DOC = 'docs/VIDEO_WORKLIST.md'
BLOCK = 'ue5WikiCourse20261212'


def patch():
    rootcheck()
    status, audit = snapshot(), read(BASE / 'delivery-audit.json')
    rows = {r['k']: r for r in status['rows']}
    assert set(rows) == set(ALL)
    ready = {k for k, v in rows.items() if v['ready']}
    assert ready == set(audit['lessons']), 'Run course_delivery for the newly finished lessons first'
    if len(ready) == len(ALL):
        assert audit['allChecked'], 'Use course_delivery.py --final'
    old = {f: subprocess.check_output(['git', 'show', 'HEAD:' + f]).decode('utf-8') for f in (DATA, DOC)}
    book = json.loads(old[DATA])[BLOCK]
    assert book['bookTitle'] == audit['bookTitle'] == status['bookTitle']
    assert json.loads((ROOT / DATA).read_text(encoding='utf-8'))[BLOCK] == book
    assert all(not r['published'] and r['review'] == 'pending' for r in book['rows'])
    delivered = status.get('edition') == '20261229'
    if delivered:
        report = read(BASE / 'three-pass.json')
        assert status['finished'] and ready == set(ALL) == set(report['lessons'])
        assert not report['published'] and not report['humanApproval']
        previous = {r['lesson']:r for r in book['rows']}
        assert set(previous) <= set(ALL)
        book['rows'] = [dict(order=i, lesson=k, title=r['videoTitle'], chapter=r['chapter'], sectionTitle=r['title'],
                             scenes=r['n'], group=previous.get(k,{}).get('group','rebuilt'),stage='review-pending',
                             review='pending', published=False, layoutVerified=True)
                        for i,(k,r) in enumerate(rows.items(),1)]
        book.update(scope='위키 1~7장을 따라 하는 24편. 14편은 앞 장 재제작, 10편은 신규 또는 누락분. 전체 내부 검수 후 사용자 확인 대기.',
                    comparisonOnly=[], rebuiltLessons=14, shots=status['shots'], edit=book['offlineStatus'],
                    deliveredScenes=sum(v['scenes'] for v in audit['lessons'].values()),
                    deliveredMotionScenes=sum(len(v['motion']) for v in audit['lessons'].values()),
                    completionReceipt=(BASE / 'three-pass.json').as_uri(), reviewPasses=3)
    assert len(book['rows']) == len(ALL)
    stamp = audit['auditTime']
    book['review'] = book['offlineStatus']
    book['internalAudit'] = (BASE / 'delivery-audit.json').as_uri()
    book['checkedAt'] = stamp
    book['verifiedLessons'] = len(ready)
    if delivered:
        web_path=BASE / 'review/three-pass-20261229/web.json'
        web=read(web_path)
        assert set(web['lessons'])==ready and not web['errors'] and web['files']==len(ALL)*4
        assert all(web['lessons'][k]==report['lessons'][k]['browser'] for k in ready)
        book.update(totalFrames=status['frames'], cuesPerLanguage=status['cues'], playbackAudit=web_path.as_uri())
    elif len(ready) == len(ALL):
        web = read(BASE / 'review/course-web.json')
        shots = sum(item['scenes'] for item in audit['lessons'].values())
        assert not web['errors'] and len(web['all']) == len(web['subtitles']) == len(ALL)*2
        assert {r['key'] for r in web['review']} == ready
        assert all(r['speech'] == r['scenes'] == rows[r['key']]['n'] for r in web['review'])
        assert web['guide']['steps'] == shots and not web['overflow']
        book['playbackAudit'] = (BASE / 'review/course-web.json').as_uri()
        book['totalFrames'] = sum(item['frames'] for item in audit['lessons'].values())
        book['cuesPerLanguage'] = sum(item['cues'] for item in audit['lessons'].values())
    table = {}
    for row in book['rows']:
        k = row['lesson']
        current = rows[k]
        assert row['sectionTitle'] == current['title'] and row['chapter'] == current['chapter']
        assert row['scenes'] == current['n']
        row['reviewUrl'] = url = book['offlineStatus'] + '#' + k
        cells = [row['chapter'], f"[{row['sectionTitle']}]({url})"]
        if k in ready:
            item = audit['lessons'][k]
            assert item['title'] == row['title'] and not item['humanApproval']
            assert item['frames'] > 0 and item['scenes'] == current['n']
            proof = read(dest(k) / 'verification.json')
            assert item['files'] == {f: a['sha256'] for f, a in proof['files'].items()}
            row.update(stage='review-pending', frames=item['frames'], cues=item['cues'])
            if delivered:
                item=report['lessons'][k]
                row.update(frames=item['frames'], cues=item['cues'], englishEdits=item['changedEN'],
                           focusScene=item['focus'], mediaEdit=item['media'])
            links = []
            row['outputs'] = {}
            for suffix, text in [('captioned.mp4', '자막본'), ('clean.mp4', '무자막본'), ('ko.srt', '한글'), ('en.srt', '영문')]:
                f = (BASE / 'delivery' / k if delivered else dest(k)) / f'{k}.{suffix}'
                assert f.is_file() and f.name in item['files']
                row['outputs'][suffix] = f.as_uri()
                links.append(f'[{text}]({f.as_uri()})')
            cells += ['검수 대기 · ' + current['time'], ' · '.join(links)]
        else:
            assert not row.get('outputs')
            stage = 'queued-for-local-render'
            if current.get('problem'):
                stage, label = 'needs-attention', '제작 기록 확인 필요'
            elif current['count'] == current['n']:
                stage, label = 'assembly-or-qa', '음성 완료 · 편집 및 내부 검증 단계'
            elif current['count']:
                stage, label = 'narration-in-progress', '내레이션 제작 중'
            else:
                label = '제작 대기'
            row['stage'] = stage
            cells += [label, '—']
        table[k] = '| ' + ' | '.join(cells) + ' |'
    # Work from the two HEAD prefixes only. Keep every other byte out of the patch.
    start = old[DATA].index('": {', old[DATA].index('"' + BLOCK + '"')) + 3
    _, end = json.JSONDecoder().raw_decode(old[DATA], start)
    data = old[DATA][:start] + json.dumps(book, indent=2, ensure_ascii=False).replace('\n', '\n  ') + old[DATA][end:]
    assert json.loads(data)[BLOCK] == book
    line = '<!-- UE5-WIKI-COURSE-END -->'
    before, tail = old[DOC].split(line, 1)
    assert (ROOT / DOC).read_text(encoding='utf8').split(line, 1)[0] == before
    header = before.split('\n\n', 2)[0:2]
    info = (f"{stamp[:10]} 기준 **{len(ready)}/{len(ALL)}편**이 사용자 검수 대기다. "
            "자막본과 무자막본은 1080p60이다. 게시와 예약은 하지 않는다.")
    if delivered:
        header[0] = '<!-- UE5-WIKI-COURSE-BEGIN -->\n## '+book['bookTitle']+' · 전 24편'
        header[1] = header[1].replace('index.html#audit','note-audit.html#audit')
        info += (f" 총 {status['duration']}, {status['shots']:,}장면이며 한영 자막은 각각 {status['cues']:,}구간이다. "
                 "대본과 실습 연결, 전체 파일의 화면·자막·음성, 수정본과 플레이어 순으로 3회 검수했다. "
                 "검수표의 ‘영상 수정’에서 4.3, 5.1~5.3, 7.3의 바뀐 장면을 바로 볼 수 있다.")
    elif len(ready) == len(ALL):
        minutes, seconds = divmod(round(book['totalFrames'] / 60), 60)
        info += (f" 강의 합계는 {minutes}분 {seconds}초이며 한영 자막은 각각 {book['cuesPerLanguage']:,}구간이다. "
                 f"검수표에서 ‘발음·자막 확인’을 열면 {shots}장면을 대사와 함께 확인할 수 있다.")
    body = '\n'.join(['| 장 | 위키 목차 | 제작 상태 | 로컬 파일 |', '| --- | --- | --- | --- |',
                      *[table[k] for k in sorted(table)]])
    doc = '\n\n'.join([*header, info, body]) + '\n' + line + tail
    new = {DATA: data, DOC: doc}
    contents = ''.join(''.join(difflib.unified_diff(
        old[f].splitlines(True), new[f].splitlines(True), 'a/' + f, 'b/' + f, n=1)) for f in old)
    target = WORK / 'ue5-ledger.patch'
    target.write_bytes(contents.encode('utf8'))
    print(target, sorted(ready), len(contents))


if __name__ == '__main__':
    patch()
