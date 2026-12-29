"""Refresh the viewer from the dated roster and verified production records."""
import json
from datetime import date
from pathlib import Path

BOARD = Path(__file__).resolve().parent
BATCH = BOARD.parents[1] / 'batches/sakurai-258'


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def chapters(entries, frames):
    result = [[0, '처음부터']]
    for seconds, label in entries:
        assert label.strip() and result[-1][0] < seconds < frames / 60
        result.append([round(seconds, 3), label])
    return result


def snapshot(db):
    state = read(BATCH / 'state.json')
    done = state['delivered']
    prior = read(BATCH / state['existingEvidence'])
    rows = {r['source']: r for r in db['rows'] if r['status'] != '참고'}
    queue = read(BATCH / 'queue.json')
    assert len(rows) == 258 and len(queue) == 192
    assert list(done) == [r['id'] for r in queue[:len(done)]]
    changes = {}
    design_path = BATCH.parent / 'design-specifics-18-20261111/teaching-v2/local/evidence-v3/chapters.json'
    design = {d['id']: d['chapters'] for d in read(design_path)} if design_path.is_file() else {}
    for proof in prior['rows']:
        row = rows[proof['source']]
        assert row['id'] == proof['id'] and row['ours'] == proof['project']
        if proof['proof'] == 'review':
            tag = '기존 유지' if row['ours'] in state['design']['keep'] else '보완본'
            changes[row['id']] = dict(links=[proof['url']], note=tag, frames=proof['frames'])
            if row['ours'] in design:
                times = ((c['at'], c['title']) for c in design[row['ours']])
                changes[row['id']]['chapters'] = chapters(times, proof['frames'])
        elif proof['proof'] == 'upload-record':
            url = 'https://studio.youtube.com/video/' + proof['videoId'] + '/edit'
            changes[row['id']] = dict(status='업로드 기록', links=[url], day='', note='공개 상태 확인 전')
        else:
            assert proof['proof'] == 'public'
            links = ['https://www.youtube.com/watch?v=' + v for v in proof['videoIds']]
            changes[row['id']] = dict(status='공개 기록', links=links, day='',
                                      note='기존 2편으로 한 주제 충족' if len(links) > 1 else '')
    assert len(changes) == 66
    for item in queue:
        code = item['id']
        row = rows[item['source']]
        assert row['id'].split()[0] == code and row['id'] not in changes
        draft = BATCH / state['draftRoot'][code[0]] / code
        title = read(draft / 'narration.json')
        entry = dict(status='제작 중', name=title['title'], ours=title['episode'],
                     links=[state['queue'] + '#' + code], note='대본·콘티 준비')
        if code in done:
            rec = done[code]
            delivery = read(draft / 'delivery.json')
            assert all(delivery[k] == v for k, v in rec.items())
            assert delivery['audit']['decodedBoth'] and delivery['audit']['hashesVerified'] == 4
            assert rec['episode'] == title['episode']
            entry.update(status='검수 대기', links=[rec['review']], frames=rec['frames'],
                         note=f"한영 자막 {rec['cuePairs']}쌍")
            clock = BATCH / rec['folder'] / 'clock/clock.json'
            if clock.is_file():
                pairs = zip(read(clock)['scenes'], title['scenes'], strict=True)
                times = []
                for timing, scene in pairs:
                    assert timing['id'] == scene['id']
                    times.append((timing['startFrame'] / 60, scene['title']))
                entry['chapters'] = chapters(times, rec['frames'])
        changes[row['id']] = entry
    assert len(changes) == len(rows)
    return dict(asOf=date.today().isoformat(), channelDate=prior['asOf'][:10],
                count=len(done), changes=changes)


def render():
    db = read(BOARD / 'progress.json')
    db['production'] = snapshot(db)
    serialized = json.dumps(db, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    page = (BOARD / 'board.template.html').read_text(encoding='utf-8')
    assert page.count('/*DATA*/null') == 1
    temp = BOARD / 'index.html.writing'
    temp.write_text(page.replace('/*DATA*/null', serialized), encoding='utf-8')
    temp.replace(BOARD / 'index.html')
    print('Verified production records:', 66 + db['production']['count'])


if __name__ == '__main__':
    render()
