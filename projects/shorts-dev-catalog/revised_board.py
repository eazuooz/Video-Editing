"""Guarded PC review additions, strictly 130 -> 115 -> 116.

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
from revised_game import PINS
from run_remaining import scope_check
from series import D, O, P, Q, R, W, guard, read, reserve, sha

SCOPE = {115: ('B66', '물리·최적화', 47), 116: ('B67', '그래픽·셰이더', 51)}
PREVIOUS = P/'trials/130-board-bbbad70a84f41143.json'
PROBE = P/'revised_probe.cjs'
PROBE_SHA = 'b7d65a386567360c9b8918354891394938cb5efb5a0d95dfcadefb32a6c4a237'
PINNED = {
    PREVIOUS: '2f18d8d21d40d888f17061c5509ee5ba2c934cef6c907e65f7e1c68832ffaa58',
    PROBE: PROBE_SHA,
    P/'board130.py': '0d63eda1d2d8a10f421151fdb02c5aadaa567199ab18542eae167bfbce66c171',
    P/'dashboard.py': '7911bdbdd90507d46fc3ee28207ad85288bf9ea510ceb6d542daf94bfe2e7ab0',
    P/'decisions.py': '043b47dc710f0db3a0c41fd242205c244d1795ce3ddb904b67e29291823e2ea6',
    P/'revised_game.py': 'c66bfbe60f4021d3c24890d3ff70776316e7182f8380607939954c5acd99e6b0',
    P/'production_scope.py': '66f4e64211ed148d849eca55e53b89d9d8958d1101c2e64fbdeea93425ed8464',
    P/'run_remaining.py': 'f51a85e2073475e995ad038460c51a27139f79992dc8ce0f23618e007ebdd752',
}
# Existing private sibling records are protected, distinct revisions, never a package source.
SIBLINGS = {
    115: '84eaeb3803f4d96797b57031bd64e88f3214c56076dc809280292acc796a9e0a',
    116: 'a472e698fc6fbf966a16c702910be7f3565b75fe22eda1e3070ed9c2d9d20ffe',
}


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
    require(timeline['n'] == n and timeline['fps'] == 60 and timeline['plan'] == PINS[n]
            and timeline['localReviewOnly'] is True and timeline['sourceAudio'] is False
            and frames == (timeline['samples48']+799)//800 and frames > 45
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
    require(r['mode']==mode and r['source']==source and r['validation']==pin and r['method']==PROBE_SHA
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
    details = dashboard.details(dict(draft=plan,sha256=PINS[n],checks=checks),env,receipt)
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
    comparisons = evidence.get('referenceMap') or evidence.get('mapping') or evidence.get('comparison')
    require(isinstance(comparisons,list) and comparisons, 'Map reference times to final cut times')
    body += '<details><summary>참고작과 본편 설명 순서 · 초 단위</summary>'
    for pair in comparisons:
        lo,hi = pair['ref']
        cuts = pair['cutFrames']
        a,b = (cuts[0][0],cuts[-1][-1]) if isinstance(cuts[0],list) else cuts
        i,j = pair['cues'][0],pair['cues'][-1]
        require(0<=lo<hi and 0<=a<b<=frames and 1<=i<=j<=lines,'Invalid reference comparison')
        body += f'<p>참고 {lo:.2f}–{hi:.2f} → 본편 {a/60:.2f}–{b/60:.2f} · 대사 {i}–{j}</p>'
    body += '</details>'
    body += '<details><summary>본편에 들어간 실제 게임 화면 · 초 단위</summary>'
    cues = read(qa/'timeline.json')['cues']
    for name in ('G1','G2','G3'):
        group = [c for c in cues if c['shot'] == name]
        pts = [t for c in group for t in c['sourcePts']]
        allowed, = plan['gameShots'][name]['cuts']
        count = sum(c['count'] for c in group)
        start = group[0]['start']
        require(pts and pts == list(range(pts[0],pts[0]+count*256,256)) and
                set(pts) <= set(allowed['pts']) and allowed['timeBase'] == [1,15360],
                'Changed gameplay PTS')
        body += (f'<p>{name} · 본편 {start/60:.3f}–{(start+count)/60:.3f}초'
                 f' · 원본 {pts[0]/15360:.3f}–{(pts[-1]+256)/15360:.3f}초</p>')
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


def html_update(n, data, body, ready):
    html = data.decode()
    require(re.findall(r'<article id="e(\d{3})"',html) == [f'{i:03}' for i in range(1,209)],
            'Existing catalog order changed')
    for old,new in [(f'새 검수본 {ready} / 185', f'새 검수본 {ready+1} / 185'),
                    (f'남은 {185-ready}편', f'남은 {184-ready}편')]:
        require(html.count(old) == 1, 'Wrong production totals')
        html = html.replace(old,new)
    pattern = f'<article id="e{n}" data-stage="waiting" data-engine="">.*?</article>'
    html,count = re.subn(pattern, lambda _:body, html, flags=re.S)
    require(count == 1 and html.count(f'id="e{n}"') == 1 and
            (O/str(n)/'captioned.mp4').as_uri() in body, 'Wrong board card')
    return html.encode()


def updated(n, prior, receipt, plan, qa):
    status = json.loads(prior['status.json'])
    old = status['rows'][str(n)]
    ready = 96 + (n-115)
    pending = scope_check(status)
    require(n in SCOPE and pending[0] == n and len(pending) == 185-ready and
            len(status['newReady']) == status['plans'] == ready and 130 in status['newReady']
            and len(status['rows']) == 208 and status['previousLocal'] == 12 and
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


def previous(n):
    """Require the installed 130 baseline and, for 116, the exact 115 successor."""
    require(sha(PREVIOUS) == PINNED[PREVIOUS], 'Changed baseline receipt')
    hashes130 = read(PREVIOUS)['files']
    if n == 115:
        return hashes130
    require(n == 116, 'Episode outside this revision')
    delivery = P/'delivery/115.json'
    key = read(delivery)['versionKey']
    pin = sha(delivery)
    require(re.fullmatch('[0-9a-f]{20}', key), 'Invalid preceding edition')
    qa = canonical(Q/'115'/('edition-'+key))
    folder = canonical(qa/('board-'+pin[:20]))
    installed, stage = read(folder/'installed.json'), read(folder/'stage.json')
    require(installed['n'] == stage['n'] == 115 and installed['receipt'] == stage['receipt'] == pin and
            stage['edition'] == installed['edition'] == key and installed['stage'] == sha(folder/'stage.json')
            and hashes130 == stage['previous'] == hashes(folder/'before') and
            installed['files'] == stage['files'] == hashes(folder) and
            installed['plan'] == stage['plan'] == PINS[115] and
            set(installed['replays']) == {'board','continuous'} and
            all(sha(canonical(qa/r['proof'])) == r['sha256'] for r in installed['replays'].values()),
            'Verify the earlier installation and its playback proofs')
    return installed['files']


class Edition:
    def __init__(self, n, key):
        require(n in SCOPE and re.fullmatch('[0-9a-f]{20}',key), 'Expected 115 or 116 and edition')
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
                and sha(self.plan) == PINS[self.n] and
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
                proof['plan'] == PINS[n] == meta['plan'] and proof['inputs'] == pin and pin[:20] == self.key
                and proof['encoded'] == sha(q/'encoded.json') and proof['copy'] == sha(self.copy)
                and proof['subtitles'] == sha(q/'subtitles.json') == meta['subtitles']
                and proof['english'] == sha(q/'english.json') and sha(q/'timeline.json') == meta['clock']
                and proof['localReviewOnly'] is True and proof['humanApproved'] is False
                and proof['publicUseConfirmed'] is False and not en['holds'], 'Changed delivery proof')
        targets = clock(n,job,subs,en['corrections'])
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
        player = mode == 'player'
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
        before = previous(self.n)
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
                   viewer=sha(self.viewer),files=hashes(folder),previous=before,player=player,
                   source=PROBE_SHA,driver=sha(Path(__file__)),checkedTargets=len(package[2]),
                   localReviewOnly=True,humanApproved=False,uploaded=False)
        keep(folder/'stage.json', encode(doc))
        print(folder/'stage.json',sha(folder/'stage.json'))

    def board(self, mode, pin):
        receipt = sha(self.receipt)
        folder = canonical(self.qa/('board-'+receipt[:20]))
        stage = canonical(folder/'stage.json')
        require(sha(stage) == pin, 'Changed stage')
        doc = read(stage)
        rec,validation,package,player = self.deliverable(receipt)
        before,after = previous(self.n),hashes(folder)
        require(doc['n'] == self.n and doc['edition'] == self.key and doc['plan'] == PINS[self.n]
                and doc['receipt'] == receipt and doc['validation'] == validation and doc['player'] == player
                and doc['viewer'] == sha(self.viewer) and doc['source'] == PROBE_SHA
                and doc['driver'] == sha(Path(__file__)) and doc['checkedTargets'] == len(package[2])
                and doc['files'] == after and doc['previous'] == before == hashes(folder/'before'),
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


def check_owner(g,n,mode):
    lease = read(g.LEASE)
    require(lease['phase']==f'pc-{n}-'+mode and all(g.ours(r) and g.alive(r) and r['pid']==os.getpid()
            for r in (lease,read(W/'worker.json'))) and not (W/'remaining98.stop').exists()
            and not (R/'unity/VideoEditing/Temp/UnityLockfile').exists()
            and not any(p!=W/'worker.json' for p in W.glob('*worker.json'))
            and not any(W.glob('*-wait.json')) and not g.busy_reason(own_token=lease['token']),
            'Worker, resource or stop status changed')
    for path in W.glob('*-session.json'):
        s = read(path)
        require(g.ours(s) and not g.alive(s) and not g.alive(s.get('child')), 'Active session')


def main(args):
    require(len(args) in (2,4) and args[0] in ('115','116'), 'Use 115 or 116 and the edition key')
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
