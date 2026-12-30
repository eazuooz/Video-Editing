"""skribbl.io 118 only. Extend the installed 117 PC board without rebuilding it.

Use <episode> <20-hex edition> --player <decoded.json SHA>, then --stage
<delivery SHA>, --board, --continuous, --install and --check with the same
stage SHA. Keep evidence inside the edition. No upload or sibling changes.
"""
import csv
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys

import corners130
import dashboard
from dashboard import esc, link
from board130 import (PAGES, FILES, STATUS, canonical, hashes, keep, encode,
                      replace_board, require)
from production_scope import production_order
import board117 as prior_board
from revised_board import check_owner, html_update
from run_remaining import scope_check
from series import D, O, P, Q, R, W, guard, read, reserve, sha

SCOPE = {118: ('B71', '네트워크', 67)}
PINS = {118: '493fb1f7217a0b6979fc526aed7bc15ed3598964bf0ee61f93f744896aa52785'}
INPUTS = '3fff94e62122ba9347e4de2f5e7cf2ce26c662d75a35ad813e99f70673e772f4'
CLOCK = 'ea6e6a4e883451b26fee59e2b5e597ec6d97ffbd1e206c8336a7b7ab8f470687'
CROPS = {'G1':(0,183,12784772,12967955,500), 'G2':(3090,3244,3741738,3895892,480),
         'G3':(7332,7515,12414402,12597585,500)}
PROBE = P/'probe118.cjs'
PROBE_SHA = '07c10446c9c7dc9e574b51f807a755366189b2596e8177699ed593a256a85094'
PINNED = {
    P/'board117.py': '6a830181b646557e4433f04eada33ab99d4f4825d110a1d929f19cde024ed14e',
    P/'finish118.py': '4a569a129accf890020be796d593b9dc4fdee7eb56a5386d0cf52f93e8412ed9',
    PROBE: PROBE_SHA,
    P/'revised_board.py': 'fd632fd3da0d8ccffb414658920dc46e44a4d2d0546424122ba76b847bb115b4',
    P/'edit103.py': 'dae08be6398c13b7d983d5994415991ffb285aeeaebd0130dd7f6ab37720ac90',
    P/'board130.py': '0d63eda1d2d8a10f421151fdb02c5aadaa567199ab18542eae167bfbce66c171',
    P/'dashboard.py': '7911bdbdd90507d46fc3ee28207ad85288bf9ea510ceb6d542daf94bfe2e7ab0',
    P/'decisions.py': '043b47dc710f0db3a0c41fd242205c244d1795ce3ddb904b67e29291823e2ea6',
    P/'revised_game.py': 'c66bfbe60f4021d3c24890d3ff70776316e7182f8380607939954c5acd99e6b0',
    P/'production_scope.py': '66f4e64211ed148d849eca55e53b89d9d8958d1101c2e64fbdeea93425ed8464',
    P/'run_remaining.py': 'f51a85e2073475e995ad038460c51a27139f79992dc8ce0f23618e007ebdd752',
}
# Existing private sibling records are protected, distinct revisions, never a package source.
SIBLINGS = {118: '04f1458823e12537bf7b25834f40072d57501f053cc2718a92a2ef9f37e76920'}


def page(n, title, files, frames):
    """Return the expected immutable player. Only --player may create it."""
    require(n in SCOPE and type(frames) is int and frames > 0, 'Episode or length')
    minutes, ticks = divmod(frames, 3600)
    require(set(files)==FILES and title.strip(),'Expected a title and all nine output files')
    urls = {name:(O/str(n)/name).as_uri() for name in FILES}
    labels = {'captioned.mp4':'자막 영상','clean.mp4':'클린 영상','cover.jpg':'표지',
              'ko.srt':'한국어 자막','en.srt':'English subtitles','title.ko.txt':'제목',
              'title.en.txt':'English title','description.ko.txt':'더보기','description.en.txt':'English description'}
    links = ' '.join(link(urls[k],v) for k,v in labels.items())
    return (f'<!doctype html><html lang="ko"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{n} · {esc(title.split(" #",1)[0])} · PC 검수</title>'
            '<style>body{background:#101d32;color:white;text-align:center;font:16px "Malgun Gothic"}'
            'h1{font-size:1.2rem}a{display:inline-block;padding:8px;color:#83e7d4}'
            'video{height:70vh;max-width:96vw;object-fit:contain}</style>'
            f'<body><h1>{esc(title)}</h1><video preload="auto" controls playsinline '
            f'src="{urls["captioned.mp4"]}" poster="{urls["cover.jpg"]}"></video>'
            f'<p>{minutes}분 {ticks/60:.2f}초 · 로컬 검수용</p><nav>{links}</nav></body></html>').encode()


def clock(n, timeline, subtitles, corrections):
    frames = timeline['frames']
    require(n in SCOPE and timeline['n'] == n and timeline['fps'] == 60 and timeline['plan'] == PINS[n]
            and timeline['localReviewOnly'] is True and timeline['sourceAudio'] is False
            and frames == (timeline['samples48']+799)//800 == 7515 and timeline['samples48']==6011520
            and len(timeline['cues']) == len(subtitles) == SCOPE[n][2], 'Wrong cut or clock')
    positions = {frames-1}
    cursor = previous = 0
    for i, (cue, sub) in enumerate(zip(timeline['cues'], subtitles, strict=True), 1):
        a,b = sub['start'], sub['end']
        require(cue['id'] == sub['id'] == i and sub['ko'] == cue['ko'] and
                sub['en'] == corrections.get(str(i), cue['en']) and
                cue['start'] == cursor <= a == cue['captionStart'] < b == cue['captionEnd']
                <= cursor + cue['count'] and previous <= cue['start48'] < cue['end48'] <= timeline['samples48']
                and (a,b) == ((cue['start48']+799)//800, (cue['end48']+799)//800),
                f'Changed whole-word edges or translation at {i}')
        cursor += cue['count']
        previous = cue['end48']
        positions.update(f for f in (a,(a+b)//2,b-1) if f <= frames-45)
    require(cursor == frames, 'Truncated or padded visual cut')
    return sorted(positions)


def playback_check(n, frames, r, mode, source, pin, captioned, targets):
    require(n in SCOPE and r['mode']==mode and r['source']==source and r['validation']==pin and r['method']==PROBE_SHA
            and r['sha']==captioned and r['src']==(O/str(n)/'captioned.mp4').as_uri() and r['dimensions']==[1080,1920]
            and r['ended'] is True and r['rate']==1 and r['dropped']==0 and not r['drops']
            and r['audioBytes']>0 and r['videoBytes']>0 and abs(r['duration']-frames/60)<.05
            and r['outputMuted'] is True and r['humanPlayback'] is False, 'Wrong playback or dropped frames')
    if mode=='board':
        require([i for i,t in r['seen']]==targets and r['callbacks']==len(targets)
                and [e[1] for e in r['events'] if e[0]=='shown']==targets and
                all(abs(t-frames/60)<.05 if n==frames-1 else n/60+.1<t<n/60+1 for n,t in r['seen']),
                'Missing or stalled seek')
    else:
        events = list(r['events'])
        while events and events[0]==['waiting',0]:
            events.pop(0)
        require(mode in ('player','continuous') and r['decoded']==frames and r['callbacks']>=frames-1 and abs(r['elapsed']-frames/60)<3
                and [e[0] for e in events]==['playing','pause','ended'] and 0 <= r['seen'][0] < .15
                and r['seen'][-1]>frames/60-.17,
                'Interrupted automatic playback')


def card(n, receipt, row, env, plan, qa):
    code, category, lines = SCOPE[n]
    folder, frames = O/str(n), receipt["frames"]
    checks = dashboard.check(n,plan,env,True)
    # This plan stores a field study and guideRules. The dashboard's display
    # keys belong only to the view and never change the locked input.
    note = '게임 화면에서는 선이 그려지는 순서를 봅니다. 점을 보내는 방법과 바이트 수는 직접 만든 모형의 예시입니다.'
    display = dict(plan,notes=[note],docs=[])
    details = dashboard.details(dict(draft=display,sha256=PINS[n],checks=checks),env,receipt)
    body = (f'<article id="e{n}" data-stage="video" data-engine="Unity"><div class="top"><b>{n} · {category}</b>'
            f'<span>{STATUS}</span></div><h2>{esc(row["title"])}</h2><div class="line">Unity</div>'
            f'<p>{esc(receipt["version"])} · {receipt["duration"]:.2f}초 · {link(folder.as_uri()+"/","출력 폴더")}</p>'
            f'<video controls preload="none" playsinline poster="{(folder/"cover.jpg").as_uri()}" src="{row["local"]}"></video>')
    labels = {'captioned.mp4':'자막 영상','clean.mp4':'클린 영상','ko.srt':'한국어','en.srt':'English',
              'player.html':'별도 재생 화면','cover.jpg':'실제 게임 표지'}
    body += '<p>'+'　'.join(link((folder/k).as_uri(),v) for k,v in labels.items())+'</p>'
    body += '<details><summary>제목 · 설명 · SHA-256</summary>'
    for name in ['title.ko.txt','description.ko.txt','title.en.txt','description.en.txt']:
        body += '<pre>'+esc((folder/name).read_text('utf-8-sig'))+'</pre>'
    body += ''.join('<small>'+esc(k+' '+v)+'</small><br>' for k,v in receipt['files'].items())
    body += '</details><details><summary>세 차례 대조 기록과 검수 범위</summary>'
    body += '<p>'+esc(receipt['visualReview']+' · '+receipt['audioReview'])+'</p>'
    body += '<p>음소거 자동 재생을 확인했습니다. 사용자 검수와 공개 승인은 별도입니다.</p>'
    for review in receipt['reviews']:
        body += f'<section><b>{review["pass"]}차 대조</b>'
        body += ''.join('<p>'+esc(review[k])+'</p>' for k in ('observations','actions','recheck'))+'</section>'
    body += '</details>'
    evidence = read(qa/'pass-1.json')
    comparisons = evidence['referenceMap']
    cues = read(qa/'timeline.json')['cues']
    require(evidence['sourceLabel'] == code and len(cues) == lines and comparisons,
            'Check reference and cut')
    last_ref, last_cue = 0, 0
    body += '<details><summary>참고작과 본편 설명 순서 · 초 단위</summary>'
    for pair in comparisons:
        lo,hi = pair['ref']
        a,b = pair['cutFrames']
        i,j = pair['cues'][0],pair['cues'][-1]
        require(last_ref == lo < hi and i == last_cue+1 <= j <= lines and
                pair['cues'] == list(range(i,j+1)) and cues[i-1]['start'] == a < b <= frames and
                b == cues[j-1]['start']+cues[j-1]['count'], 'Invalid reference comparison')
        last_ref, last_cue = hi, j
        body += f'<p>참고 {lo:.2f}–{hi:.2f} → 본편 {a/60:.2f}–{b/60:.2f} · 대사 {i}–{j}</p>'
    require(last_ref == plan['reference']['videoSec'] and last_cue == lines and b == frames,
            'Reference or cut missing its tail')
    body += '</details><details><summary>본편에 들어간 실제 게임 화면 · 초 단위</summary>'
    for name,(first,stop,begin,end,x) in CROPS.items():
        group = [c for c in cues if c['shot'] == name]
        pts = [t for c in group for t in c['sourcePts']]
        allowed, = plan['gameShots'][name]['cuts']
        count = sum(c['count'] for c in group)
        require(allowed['window']==name+'b' and allowed['viewport']==[x,232,778,778]
                and [c['id'] for c in group] == plan['gameShots'][name]['cues']
                and all(c['viewport'] == allowed['viewport'] and len(c['sourcePts']) == c['count']
                        and c['sourceAudio'] is False and c['window']==name+'b' for c in group), 'Wrong window or crop')
        start = group[0]['start']
        require(start==first and start+count==stop and pts == list(range(begin,end,1001)) and
                set(pts) <= set(allowed['pts']) and allowed['timeBase'] == [1,60000],
                'Changed gameplay PTS')
        body += (f'<p>{name} · 본편 {start/60:.3f}–{(start+count)/60:.3f}초'
                 f' · 원본 {begin/60000:.3f}–{end/60000:.3f}초</p>')
    body += '<p>마지막은 버튼을 그리기 전으로 돌아갑니다. 표지는 본편과 별도로 원본 216.616초의 파란 버튼을 담았습니다.</p>'
    source = dashboard.source(code)
    return body+'</details>'+details+'<footer>'+link(source['url'],code+' '+source['channel'])+'</footer></article>'


def csv_update(n, data, old, row, plan):
    lines = data.decode('utf-8-sig').splitlines(keepends=True)
    matches = [i for i,line in enumerate(lines) if line.startswith(f'{n},')]
    require(len(lines) == 226 and len(matches) == 1, 'Unexpected reference table')
    i, = matches
    cols, = csv.reader([lines[i]])
    require(len(cols) == 11 and cols[1] == SCOPE[n][0] and
            cols[5:9] == [old['title'],old['status'],'',''] and not cols[-1], 'Unexpected waiting row')
    why = ' / '.join(f"{s['shot']} {s['engine']} · {s['why']}" for s in plan['experiments'])
    require(why and '\n' not in why and '\r' not in why, 'Engine rationale')
    cols[5:9] = [row['title'],row['status'],row['engines'],why]
    cols[-1] = row['local']
    out = io.StringIO()
    csv.writer(out).writerow(cols)
    lines[i] = out.getvalue()
    return ''.join(lines).encode('utf-8-sig')


def updated(n, prior, receipt, plan, qa):
    status = json.loads(prior['status.json'])
    old = status['rows'][str(n)]
    ready = 99
    pending = scope_check(status)
    require(n in SCOPE and pending == [i for i in range(n,205) if i != 130] and
            len(status['newReady']) == status['plans'] == ready and {117,130} <= set(status['newReady'])
            and status['rows']['117']['planSha']==prior_board.PINS[117]
            and set(status['rows']) == {f'{i:03}' for i in range(1,209)} and status['previousLocal'] == 12 and
            status['scheduledPreserved'] == 4 and status['sourceRows'] == 225 and
            old['n'] == n and old['refs'] == [SCOPE[n][0]] and old['planSha'] is None and
            old['local'] == old['engines'] == '' and {x['engine'] for x in plan['experiments']} == {'Unity'}
            and receipt['n'] == n and receipt['planSha'] == PINS[n], 'Unexpected pending episode')
    row = dict(old, status=STATUS, local=(O/str(n)/'captioned.mp4').as_uri(),
               title=receipt['title'], planSha=PINS[n], engines='Unity')
    status['rows'][str(n)] = row
    status['plans'] += 1
    status['newReady'] = sorted(status['newReady']+[n])
    status['remaining'] = production_order(status['newReady'])
    require(scope_check(status) == pending[1:], 'Remaining order changed')
    body = card(n,receipt,row,status['environment'],plan,qa)
    out = {k:html_update(n,prior[k],body,ready) for k in ('review.html','work.html')}
    out['references.csv'] = csv_update(n,prior['references.csv'],old,row,plan)
    out['status.json'] = encode(status)
    return out


def _history():
    """Verify the predecessor against its installed archive, not the live HTML.

    The #117 archive can be created after this source. Derive its address from
    the pinned edition and delivery, its trial name from the archived page,
    and recheck the installed receipt and all three playback records.
    """
    require(sha(P/'board117.py')==PINNED[P/'board117.py'], 'Predecessor verifier changed')
    prev = prior_board.Edition(117,prior_board.INPUTS[:20])
    prev.sources()
    qa = prev.qa
    receipt = sha(prev.receipt)
    folder = canonical(qa/('board-'+receipt[:20]))
    pages = hashes(folder)
    trial = P/'trials'/('117-board-'+pages['review.html'][:16]+'.json')
    require(list((P/'trials').glob('117-board-*.json'))==[trial] and not trial.is_symlink(),
            'Expected one archived 117 installation')
    installed = canonical(folder/'installed.json')
    pin = sha(installed)
    require(sha(trial)==pin,'117 installation and source record differ')
    doc = read(installed)
    stage = read(canonical(folder/'stage.json'))
    previous = hashes(folder/'before')
    require(doc['n']==stage['n']==117 and doc['edition']==stage['edition']==prev.key
            and doc['receipt']==stage['receipt']==receipt and doc['plan']==stage['plan']==prior_board.PINS[117]
            and doc['stage']==sha(folder/'stage.json') and stage['driver']==PINNED[P/'board117.py']
            and doc['source']==stage['source']==prior_board.PROBE_SHA
            and doc['viewer']==stage['viewer']==sha(prev.viewer)
            and doc['files']==stage['files']==pages and stage['previous']==previous==prior_board.previous(117)
            and all(r['localReviewOnly'] is True and r['humanApproved'] is r['uploaded'] is False
                    for r in (doc,stage)), 'Check 117 history')
    decoded = canonical(qa/'decoded.json')
    proof = read(decoded)
    delivery = read(prev.receipt)
    job,subs,en = (read(canonical(qa/(k+'.json'))) for k in ('timeline','subtitles','english'))
    targets = prior_board.clock(117,job,subs,en['corrections'])
    require(stage['validation']==sha(decoded) and proof['inputs']==prior_board.INPUTS
            and proof['files']==delivery['files'] and doc['captioned']==proof['files']['captioned.mp4']
            and doc['checkedSeekTargets']==stage['checkedTargets']==len(targets)==212
            and set(doc['replays'])=={'board','continuous'}, 'Different 117 trial')
    package = (proof['files'],job['frames'],targets)
    require(stage['player']==prev.replay('player',stage['validation'],package)
            and all(record==prev.replay(mode,stage['validation'],package,folder)
                    for mode,record in doc['replays'].items()), 'Changed 117 playback')
    return pages,pin


def previous(n):
    require(n in SCOPE,'Expected 118')
    return _history()[0]


class Edition:
    def __init__(self, n, key):
        require(type(n) is int and n == 118 and key == INPUTS[:20], 'Expected the 118 desk edition')
        self.n, self.key = n,key
        self.qa = Q/str(n)/('edition-'+key)
        self.folder = O/str(n)
        self.plan = P/f'plans/{n}.json'
        self.copy = P/f'trials/{n}-copy-v1.json'
        self.receipt = P/f'delivery/{n}.json'
        self.viewer = P/f'trials/{n}-viewer-check.json'

    def sources(self):
        require(__debug__ and D.resolve(strict=True) == Path('E:/YamyamProduction/shorts-dev-catalog/v1')
                and all(sha(path) == pin for path,pin in PINNED.items())
                and sha(self.plan) == PINS[self.n] and sha(canonical(self.qa/'inputs.json')) == INPUTS and
                sha(P.parent/f'shorts-dev-claude/records/{self.n}.json') == SIBLINGS[self.n],
                'Changed scope, sibling recording or PC board tools')
        canonical(self.folder)
        canonical(self.qa)

    def package(self, validation, *, create_player=False):
        from edit103 import sidecar
        q, n, folder = self.qa,self.n,self.folder
        proof = read(q/'decoded.json')
        job, subs, en = (read(q/(f+'.json')) for f in ('timeline','subtitles','english'))
        pin = sha(q/'inputs.json')
        meta = read(q/'inputs.json')
        require(sha(q/'decoded.json') == validation and proof['n'] == n and
                proof['frames'] == job['frames'] and proof['samples48'] == job['samples48'] and
                proof['plan'] == PINS[n] == meta['plan'] and proof['inputs'] == pin == INPUTS and pin[:20] == self.key
                and proof['encoded'] == sha(q/'encoded.json') and proof['copy'] == sha(self.copy)
                and proof['subtitles'] == sha(q/'subtitles.json') == meta['subtitles']
                and proof['english'] == sha(q/'english.json') == meta['english'] and sha(q/'timeline.json') == meta['clock']==CLOCK
                and proof['verifier']==PINNED[P/'finish118.py'] and proof['cover']['frame'] is None
                and proof['cover']['sourceFrame']==12984 and proof['cover']['independent'] is True
                and proof['cover']['crop']==read(self.plan)['coverCandidate']['rgbSha']
                and proof['coverage']==dict(game=520,unity=6995,sourceAudio=False)
                and proof['localReviewOnly'] is True and proof['humanApproved'] is False
                and proof['publicUseConfirmed'] is False and not en['holds'], 'Changed delivery proof')
        targets = clock(n,job,subs,en['corrections'])
        require(len(targets) == 201, 'Changed seek coverage')
        files = {f:sha(canonical(folder/f)) for f in sorted(FILES)}
        copy = read(self.copy)
        require(proof['files'] == files and all(
            (folder/f'{k}.{lang}.txt').read_bytes() == (copy[lang][k]+'\n').encode()
            for lang in ('ko','en') for k in ('title','description')) and all(
            (folder/(lang+'.srt')).read_bytes() == sidecar(subs,lang).encode() for lang in ('ko','en')),
            'Changed review files, copy or subtitles')
        player = canonical(folder/'player.html')
        expected = page(n,copy['ko']['title'],files,job['frames'])
        if create_player:
            check_owner(guard(),n,'player')
            keep(player,expected)
        require(player.read_bytes() == expected, 'Changed standalone player')
        return files,job['frames'],targets

    def replay(self, mode, validation, package, directory=None, *, launch=False):
        files,frames,targets = package
        require(mode in ('player','board','continuous'), 'Unknown playback')
        player = mode == 'player'
        if not player:
            require(directory == self.qa/('board-'+sha(self.receipt)[:20]), 'Wrong staged directory')
        pagefile = self.folder/'player.html' if player else directory/'review.html'
        source = sha(canonical(pagefile))
        suffix = '' if player else '-'+source[:16]
        result = canonical(self.qa/(mode+suffix+'-playback.json'))
        if launch and not result.exists():
            g = guard()
            check_owner(g,self.n,mode)
            require(sha(PROBE) == PROBE_SHA, 'Player check changed')
            cmd = ['node',PROBE,D,mode,str(self.n),self.key,validation,
                   'player' if player else directory.name[6:]]
            subprocess.run(cmd,cwd=R,check=True,timeout=300,creationflags=subprocess.CREATE_NO_WINDOW,
                           env=dict(os.environ,REVISED_BOARD_LEASE=str(g.LEASE)))
            check_owner(g,self.n,mode)
        rec = read(result)
        require(sha(pagefile) == source and rec['location'] == pagefile.as_uri(), 'Player changed')
        playback_check(self.n,frames,rec,mode,source,validation,files['captioned.mp4'],targets)
        return dict(proof=result.name,sha256=sha(result),**{k:rec[k] for k in
                    ('elapsed','dropped','decoded','rate','ended','audioBytes','callbacks','outputMuted')})

    def deliverable(self, receipt_sha):
        """Use dashboard policy, keeping three passes in this edition's QA directory."""
        require(sha(self.receipt) == receipt_sha, 'New delivery receipt')
        rec = read(self.receipt)
        plan = read(self.plan)
        validation = sha(self.qa/'decoded.json')
        package = self.package(validation)
        files,frames,_ = package
        require(rec['n'] == self.n and rec['versionKey'] == self.key and rec['version'] and
                rec['planSha'] == sha(self.plan) == PINS[self.n] and plan['status'] == 'locked' and
                rec['frames'] == frames and abs(rec['duration']-frames/60) < 1e-6 and rec['holds'] == []
                and rec['localReviewOnly'] is True and all(rec[k] is False for k in
                    ('uploaded','humanApproved','releaseApproved','publicUseConfirmed'))
                and rec['files'] == files and rec['title'] == read(self.copy)['ko']['title'] and
                rec.get('englishCorrections',{}) == read(self.qa/'english.json')['corrections']
                and [r['pass'] for r in rec['reviews']] == [1,2,3], 'Check release scope and three passes')
        reports = []
        for row in rec['reviews']:
            path = canonical(self.qa/f"pass-{row['pass']}.json")
            require(sha(path) == row['evidenceSha'] and all(row[k] for k in
                    ('sources','observations','actions','recheck')), 'Incomplete review evidence')
            reports.append(read(path))
        dashboard.check_review_evidence(rec,reports,read(self.viewer),sha(self.viewer))
        player = self.replay('player',validation,package)
        require(player['sha256'] == rec['browserPlayback']['proof'], 'Different player proof')
        return rec, validation, package, player

    def stage(self, receipt_sha):
        rec,validation,package,player = self.deliverable(receipt_sha)
        self.sources()
        before, predecessor = _history()
        require(hashes(O) == before, 'PC board changed')
        folder = canonical(self.qa/('board-'+receipt_sha[:20]))
        originals = {name:canonical(O/name).read_bytes() for name in PAGES}
        output = updated(self.n,originals,rec,read(self.plan),self.qa)
        check_owner(guard(),self.n,'stage')
        folder.mkdir(exist_ok=True)
        archive = canonical(folder/'before')
        archive.mkdir(exist_ok=True)
        for name in PAGES:
            keep(archive/name, originals[name])
            keep(folder/name, output[name])
        require(hashes(archive) == hashes(O) == before and sha(self.receipt) == receipt_sha,
                'Live board changed')
        doc = dict(n=self.n,edition=self.key,plan=PINS[self.n],receipt=receipt_sha,validation=validation,
                   viewer=sha(self.viewer),files=hashes(folder),previous=before,predecessor=predecessor,player=player,
                   source=PROBE_SHA,driver=sha(Path(__file__)),checkedTargets=len(package[2]),
                   localReviewOnly=True,humanApproved=False,uploaded=False)
        keep(folder/'stage.json', encode(doc))
        print(folder/'stage.json',sha(folder/'stage.json'))

    def board(self, mode, pin):
        self.sources()
        receipt = sha(self.receipt)
        folder = canonical(self.qa/('board-'+receipt[:20]))
        stage = canonical(folder/'stage.json')
        require(sha(stage) == pin, 'Changed stage')
        doc = read(stage)
        rec,validation,package,player = self.deliverable(receipt)
        before,predecessor = _history()
        after = hashes(folder)
        require(doc['n'] == self.n and doc['edition'] == self.key and doc['plan'] == PINS[self.n]
                and doc['receipt'] == receipt and doc['validation'] == validation and doc['player'] == player
                and doc['viewer'] == sha(self.viewer) and doc['source'] == PROBE_SHA
                and doc['driver'] == sha(Path(__file__)) and doc['checkedTargets'] == len(package[2])
                and doc['files'] == after and doc['predecessor']==predecessor and doc['previous'] == before == hashes(folder/'before'),
                'Stale staged board')
        if mode in ('board','continuous'):
            require(hashes(O) == before, 'Current board changed pending playback')
            print(mode, self.replay(mode,validation,package,folder,launch=True))
            return
        require(mode in ('install','check'), 'Unknown board operation')
        proofs = {k:self.replay(k,validation,package,folder) for k in ('board','continuous')}
        record = dict(n=self.n,plan=PINS[self.n],edition=self.key,receipt=receipt,stage=pin,files=after,
                      replays=proofs,checkedSeekTargets=len(package[2]),captioned=rec['files']['captioned.mp4'],
                      source=PROBE_SHA,viewer=sha(self.viewer),localReviewOnly=True,humanApproved=False,uploaded=False)
        installed = canonical(folder/'installed.json')
        if mode == 'install':
            check_owner(guard(),self.n,mode)
            require(sha(self.receipt) == receipt and sha(stage) == pin, 'Changed inputs during check')
            if hashes(O) != after:
                require(not installed.exists(), 'Never reinstall an earlier board')
                replace_board(folder,doc)
            keep(installed,encode(record))
        require(hashes(O) == after and read(installed) == record, 'Board not installed')
        print(installed,sha(installed),(O/'review.html').as_uri()+f'#e{self.n}')


def main(args):
    require(len(args) in (2,4) and args[0] == '118', 'Use 118 and the edition key')
    n = int(args[0])
    edit = Edition(n,args[1])
    edit.sources()
    if len(args) == 2:
        print(n,edit.qa,'player',(edit.folder/'player.html').is_file(),'receipt',edit.receipt.is_file())
        return
    require(args[2] in ('--player','--stage','--board','--continuous','--install','--check')
            and re.fullmatch('[a-f0-9]{64}',args[3]), 'Expected a mode and exact input hash')
    mode, pin = args[2][2:],args[3]
    if mode == 'check':
        return edit.board(mode,pin)
    g = guard()
    corners130.idle(g)
    with reserve(f'pc-{n}-'+mode):
        check_owner(g,n,mode)
        if mode == 'player':
            package = edit.package(pin,create_player=True)
            print(edit.replay(mode,pin,package,launch=True))
        elif mode == 'stage':
            edit.stage(pin)
        else:
            edit.board(mode,pin)


if __name__ == '__main__':
    main(sys.argv[1:])
