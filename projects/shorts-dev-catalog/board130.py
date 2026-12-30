"""Local #130 only. Stage on a copy of the current PC board before replacing anything."""
import csv
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import uuid

import corners130
import dashboard
from dashboard import esc, link
from production_scope import production_order
from run_remaining import scope_check, sibling_exists
from series import D, O, P, Q, R, W, guard, read, reserve, sha

N, FRAMES = 130, 7063
KEY = '4b7b765fd71420889ae1'
QA = Q/'130'/('edition-'+KEY)
FOLDER = O/'130'
PLAN = P/'plans/130.json'
COPY = P/'trials/130-copy-v1.json'
COPY_SHA = '19878db0caae105041a258b9442c6bf2162b34248540abcf74e9b744928ac864'
PROBE = P/'probe130.cjs'
RECEIPT = P/'delivery/130.json'
VIEWER = P/'trials/130-viewer-check.json'
FILES = {'captioned.mp4','clean.mp4','cover.jpg','ko.srt','en.srt',
         'title.ko.txt','title.en.txt','description.ko.txt','description.en.txt'}
PAGES = ('references.csv','work.html','review.html','status.json')
PREVIOUS = P/'trials/113-board-9f869b0a5813de87.json'
PLAN_SHA = '5d4c38c4778cf31b45a785a14a169344bf1fd0e7bddd38c3dbd664da98443906'
PROBE_SHA = '2f739577df40bb8a44682b528be2ea16862f3f6938e0005908dbe342ff9c253f'
STATUS = '3차 대조 완료'
URL = (FOLDER/'captioned.mp4').as_uri()
require = corners130.require


def page(title,files):
    """Return just the separate player bytes. The package step owns the files."""
    require(set(files)==FILES and title.strip(),'Expected a title and all nine output files')
    urls = {name:(FOLDER/name).as_uri() for name in FILES}
    labels = {'captioned.mp4':'자막 영상','clean.mp4':'클린 영상','cover.jpg':'표지',
              'ko.srt':'한국어 자막','en.srt':'English subtitles','title.ko.txt':'제목',
              'title.en.txt':'English title','description.ko.txt':'더보기','description.en.txt':'English description'}
    links = ' '.join(link(urls[k],v) for k,v in labels.items())
    return (f'<!doctype html><html lang="ko"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>카운터 스트라이크 2 · PC 검수</title>'
            '<style>body{background:#101d32;color:white;text-align:center;font:16px "Malgun Gothic"}'
            'h1{font-size:1.2rem}a{display:inline-block;padding:8px;color:#83e7d4}'
            'video{height:70vh;max-width:96vw;object-fit:contain}</style>'
            f'<body><h1>{esc(title)}</h1><video preload="auto" controls playsinline '
            f'src="{urls["captioned.mp4"]}" poster="{urls["cover.jpg"]}"></video>'
            f'<p>1분 {FRAMES/60-60:.2f}초 · 로컬 검수용</p><nav>{links}</nav></body></html>').encode()


def canonical(path):
    rel = path.relative_to(D)
    require('..' not in rel.parts and path.resolve()==D.resolve(strict=True)/rel,
            'Unexpected link inside the production directory')
    return path


def sources():
    require(__debug__ and not sibling_exists(N) and D.resolve(strict=True)==
            Path('E:/YamyamProduction/shorts-dev-catalog/v1') and sha(PLAN)==PLAN_SHA and sha(COPY)==COPY_SHA
            and sha(PROBE)==PROBE_SHA and
            sha(PREVIOUS)=='b722fb78da5990528ee09d479a7391625b3100a82c1f5b4123ce9adf1c4cc915'
            and sha(P/'dashboard.py')=='7911bdbdd90507d46fc3ee28207ad85288bf9ea510ceb6d542daf94bfe2e7ab0'
            and sha(P/'decisions.py')=='043b47dc710f0db3a0c41fd242205c244d1795ce3ddb904b67e29291823e2ea6'
            and not any(int(r['n'])==N for r in read(P.parent/'shorts-dev-claude/claims.json')['claims']),
            'Review board scope, tooling or sibling work')
    for path in (QA,FOLDER,O):
        canonical(path)


def clock(timeline,original,final):
    require(timeline['frames']==FRAMES and len(final)==len(original)==len(timeline['cues'])==60,
            'Different caption or movie count')
    positions = set()
    previous = gaps = 0
    for i,(cue,base,row) in enumerate(zip(timeline['cues'],original,final,strict=True),1):
        a,b = row['start'],row['end']
        require(cue['id']==row['id']==i and row['ko']==cue['ko'] and
                row==(dict(base,en='It turned between updates.') if i==54 else base)
                and previous<=a==cue['captionStart']<b==cue['captionEnd']<=FRAMES
                and (a,b)==((cue['start48']+799)//800,(cue['end48']+799)//800),
                f'Changed whole-word timing or translation at cue {i}')
        gaps += int(previous<a)
        previous = b
        positions.update(n for n in (a,(a+b)//2,b-1) if n<=FRAMES-45)
    require(gaps==52 and previous==7058 and final[0]['start']==0,'Lost genuine pauses or tail')
    return sorted(positions|{FRAMES-1})


def package(validation):
    from edit103 import sidecar
    proof = read(QA/'decoded.json')
    require(sha(QA/'decoded.json')==validation and proof['n']==N and proof['frames']==FRAMES
            and proof['samples48']==5650080 and proof['plan']==PLAN_SHA
            and proof['localReviewOnly'] is True and proof['humanApproved'] is False
            and proof['encoded']==sha(QA/'encoded.json') and proof['subtitles']==sha(QA/'final-subtitles.json')
            and proof['copy']==sha(COPY)==COPY_SHA and proof['english']==sha(QA/'final-english.json')
            and not read(QA/'final-english.json')['holds']
            and sha(QA/'inputs.json')=='4b7b765fd71420889ae1936b6338abf0250544f886b0948380ed81ee5d7c1db7'
            and sha(QA/'timeline.json')=='4ba8a5570ddba174b7189d1fdfe46b68d6a58b3877ca3275ca36f4a377267630'
            and sha(QA/'subtitles.json')=='bc92a3ee6261d874de286fe0ba891ecbb20fd63f18ec1fdca1739729e7d28469',
            'Wrong CS2 assembly or decoded pair')
    final = read(QA/'final-subtitles.json')
    targets = clock(read(QA/'timeline.json'),read(QA/'subtitles.json'),final)
    files = {name:sha(canonical(FOLDER/name)) for name in sorted(FILES)}
    copy = read(COPY)
    require(files==proof['files'] and all(
            (FOLDER/f'{k}.{lang}.txt').read_bytes()==(copy[lang][k]+'\n').encode()
            for lang in ('ko','en') for k in ('title','description')) and
            all((FOLDER/(lang+'.srt')).read_bytes()==sidecar(final,lang).encode() for lang in ('ko','en'))
            and canonical(FOLDER/'player.html').read_bytes()==page(copy['ko']['title'],files),
            'Wrong player, subtitles or media')
    return files,final,targets


def playback_check(r,mode,source,pin,captioned,targets):
    require(r['mode']==mode and r['source']==source and r['validation']==pin and r['method']==PROBE_SHA
            and r['sha']==captioned and r['src']==URL and r['dimensions']==[1080,1920]
            and r['ended'] is True and r['rate']==1 and r['dropped']==0 and not r['drops']
            and r['audioBytes']>0 and r['videoBytes']>0 and abs(r['duration']-FRAMES/60)<.05
            and r['outputMuted'] is True and r['humanPlayback'] is False, 'Wrong playback or dropped frames')
    if mode=='board':
        require([i for i,t in r['seen']]==targets and r['callbacks']==len(targets)
                and [e[1] for e in r['events'] if e[0]=='shown']==targets and
                all(abs(t-FRAMES/60)<.05 if n==FRAMES-1 else n/60+.1<t<n/60+1 for n,t in r['seen']),
                'Missing or stalled seek')
    else:
        events = list(r['events'])
        while events and events[0]==['waiting',0]:
            events.pop(0)
        require(r['decoded']==FRAMES and r['callbacks']>=FRAMES-1 and abs(r['elapsed']-FRAMES/60)<3
                and [e[0] for e in events]==['playing','pause','ended'] and r['seen'][-1]>FRAMES/60-.17,
                'Interrupted automatic playback')


def replay(mode,pin,files,targets,folder=None,launch=False):
    pagefile = FOLDER/'player.html' if mode=='player' else folder/'review.html'
    source = sha(canonical(pagefile))
    suffix = '' if mode=='player' else '-'+source[:16]
    result = canonical(QA/(mode+suffix+'-playback.json'))
    if not result.exists() and launch:
        g = guard()
        check_owner(g,mode)
        cmd = ['node',PROBE,D,mode,'130',KEY,pin,'player' if mode=='player' else folder.name[6:]]
        subprocess.run(cmd,cwd=R,check=True,timeout=290,creationflags=subprocess.CREATE_NO_WINDOW,
                       env=dict(os.environ,BOARD130_LEASE=str(g.LEASE)))
        check_owner(g,mode)
    rec = read(result)
    require(sha(pagefile)==source and rec['location']==pagefile.as_uri(),'Player page changed')
    playback_check(rec,mode,source,pin,files['captioned.mp4'],targets)
    return dict(proof=result.name,sha256=sha(result),**{k:rec[k] for k in
                ('elapsed','dropped','decoded','rate','ended','audioBytes','callbacks','outputMuted')})


def deliverable(pin):
    require(sha(RECEIPT)==pin,'Wrong delivery receipt')
    plan = read(PLAN)
    receipt = dashboard.confirmed(N,dict(sha256=PLAN_SHA,draft=plan))
    require(receipt['versionKey']==KEY and receipt['frames']==FRAMES and
            abs(receipt['duration']-FRAMES/60)<1e-6 and not receipt['holds'] and
            all(receipt[k] is False for k in ('humanApproved','uploaded','releaseApproved','publicUseConfirmed')),
            'Check local review receipt')
    validation = sha(QA/'decoded.json')
    files,final,targets = package(validation)
    corrections = receipt.get('englishCorrections',{})
    require(files==receipt['files'] and receipt['title']==read(COPY)['ko']['title']
            and corrections==read(QA/'final-english.json')['corrections'] and
            all(corrections.get(str(c['id']),c['en'])==s['en']
                for c,s in zip(plan['lines'],final,strict=True)), 'Receipt or final English text changed')
    playback = replay('player',validation,files,targets)
    require(playback['sha256']==receipt['browserPlayback']['proof'],'Unrelated player proof')
    return receipt,validation,targets,playback


def card(receipt,row,env):
    plan = read(PLAN)
    checks = dashboard.check(N,plan,env,True)
    details = dashboard.details(dict(draft=plan,sha256=PLAN_SHA,checks=checks),env,receipt)
    body = (f'<article id="e130" data-stage="video" data-engine="Unity"><div class="top"><b>130 · 네트워크</b>'
            f'<span>{STATUS}</span></div><h2>{esc(row["title"])}</h2><div class="line">Unity</div>'
            f'<p>{esc(receipt["version"])} · {receipt["duration"]:.2f}초 · {link(FOLDER.as_uri()+"/","출력 폴더")}</p>'
            f'<video controls preload="none" playsinline poster="{(FOLDER/"cover.jpg").as_uri()}" src="{URL}"></video>')
    labels = {'captioned.mp4':'자막 영상','clean.mp4':'클린 영상','ko.srt':'한국어','en.srt':'English',
              'player.html':'별도 재생 화면','cover.jpg':'실제 게임 표지'}
    body += '<p>'+'　'.join(link((FOLDER/k).as_uri(),v) for k,v in labels.items())+'</p>'
    body += '<details><summary>제목 · 설명 · SHA-256</summary>'
    for name in ['title.ko.txt','description.ko.txt','title.en.txt','description.en.txt']:
        body += '<pre>'+esc((FOLDER/name).read_text('utf-8-sig'))+'</pre>'
    body += ''.join('<small>'+esc(k+' '+v)+'</small><br>' for k,v in receipt['files'].items())
    body += '</details><details><summary>세 차례 대조 기록과 검수 범위</summary>'
    body += '<p>'+esc(receipt['visualReview']+' · '+receipt['audioReview'])+'</p>'
    body += '<p>음소거 자동 재생을 확인했습니다. 사용자 검수와 공개 승인은 별도입니다.</p>'
    for review in receipt['reviews']:
        body += f'<section><b>{review["pass"]}차 대조</b>'
        body += ''.join('<p>'+esc(review[k])+'</p>' for k in ('observations','actions','recheck'))+'</section>'
    body += '</details>'
    evidence = read(QA.parent/'pass-1.json')
    comparisons = evidence.get('referenceMap') or evidence.get('mapping') or evidence.get('comparison')
    if isinstance(comparisons,list) and comparisons:
        body += '<details><summary>참고작과 본편 설명 순서 · 초 단위</summary>'
        for pair in comparisons:
            lo,hi = pair['ref']
            cuts = pair['cutFrames']
            a,b = (cuts[0][0],cuts[-1][-1]) if isinstance(cuts[0],list) else cuts
            i,j = pair['cues'][0],pair['cues'][-1]
            require(0<=lo<hi and 0<=a<b<=FRAMES and 1<=i<=j<=60,'Invalid reference comparison')
            body += f'<p>참고 {lo:.2f}–{hi:.2f} → 본편 {a/60:.2f}–{b/60:.2f} · 대사 {i}–{j}</p>'
        body += '</details>'
    body += '<details><summary>본편에 들어간 실제 게임 화면 · 초 단위</summary>'
    shots = [s for s in read(QA/'timeline.json')['shots'] if s['shot'].startswith('G')]
    for s,edit in zip(shots,read(COPY)['edits'],strict=True):
        require(edit['shot']==s['shot'] and edit['endPts']-edit['firstPts']==256*s['count'],
                'Different game edit')
        body += (f'<p>{esc(s["shot"])} · 본편 {s["start"]/60:.3f}–{(s["start"]+s["count"])/60:.3f}초'
                 f' · 원본 {edit["firstPts"]/15360:.3f}–{edit["endPts"]/15360:.3f}초</p>')
    source = dashboard.source('B84')
    return body+'</details>'+details+'<footer>'+link(source['url'],'B84 '+source['channel'])+'</footer></article>'


def csv_update(data,old,row):
    lines = data.decode('utf-8-sig').splitlines(keepends=True)
    require(len(lines)==226,'Unexpected reference table structure')
    matches = [i for i,line in enumerate(lines) if line.startswith('130,')]
    require(len(matches)==1,'Missing or duplicate 130 row')
    i, = matches
    cols, = csv.reader([lines[i]])
    require(len(cols)==11 and cols[1]=='B84' and cols[5:8]==[old['title'],old['status'],'Unity']
            and not cols[-1], 'Unexpected old CSV row')
    cols[5],cols[6],cols[-1] = row['title'],row['status'],row['local']
    out = io.StringIO()
    csv.writer(out).writerow(cols)
    lines[i] = out.getvalue()
    return ''.join(lines).encode('utf-8-sig')


def html_update(data,body):
    html = data.decode()
    require(re.findall(r'<article id="e(\d{3})"',html)==[f'{i:03}' for i in range(1,209)],
            'Existing catalog order changed')
    for old,new in [('새 검수본 95 / 185','새 검수본 96 / 185'),('남은 90편','남은 89편')]:
        require(html.count(old)==1,'Wrong production totals')
        html = html.replace(old,new)
    pattern = r'<article id="e130" data-stage="planned" data-engine="Unity">.*?</article>'
    html,count = re.subn(pattern,lambda _:body,html,flags=re.S)
    require(count==1 and html.count('id="e130"')==1 and URL in body,'Board card not installed')
    return html.encode()


def updated(prior,receipt):
    status = json.loads(prior['status.json'])
    old = status['rows']['130']
    require(N in scope_check(status) and old['planSha']==PLAN_SHA and not old['local']
            and old['refs']==['B84'] and old['engines']=='Unity' and len(status['newReady'])==95
            and len(status['remaining'])==90 and len(status['rows'])==208, 'Wrong pending board')
    row = dict(old,status=STATUS,local=URL,title=receipt['title'])
    status['rows']['130'] = row
    status['newReady'] = sorted(status['newReady']+[N])
    status['remaining'] = production_order(status['newReady'])
    require(N not in scope_check(status) and len(status['remaining'])==89,'Wrong remaining scope')
    body = card(receipt,row,status['environment'])
    result = {name:html_update(prior[name],body) for name in ('review.html','work.html')}
    result['references.csv'] = csv_update(prior['references.csv'],old,row)
    result['status.json'] = encode(status)
    return result


def encode(doc):
    return (json.dumps(doc,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()


def keep(path,data):
    path = canonical(path)
    if not path.exists():
        with path.open('xb') as f:
            f.write(data)
    require(path.read_bytes()==data,'A different stage exists')


def hashes(directory):
    return {k:sha(canonical(directory/k)) for k in PAGES}


def stage(receipt_sha):
    receipt,validation,targets,player = deliverable(receipt_sha)
    old = read(PREVIOUS)['files']
    require(hashes(O)==old,'Live PC board changed')
    directory = canonical(QA/('board-'+receipt_sha[:20]))
    originals = {name:(O/name).read_bytes() for name in PAGES}
    output = updated(originals,receipt)
    directory.mkdir(exist_ok=True)
    original = canonical(directory/'before')
    original.mkdir(exist_ok=True)
    for name in PAGES:
        keep(original/name,originals[name])
        keep(directory/name,output[name])
    require(hashes(original)==hashes(O)==old and sha(RECEIPT)==receipt_sha,'Live board changed')
    doc = dict(n=N,edition=KEY,plan=PLAN_SHA,receipt=receipt_sha,validation=validation,
               viewer=sha(VIEWER),files=hashes(directory),previous=old,player=player,
               source=PROBE_SHA,driver=sha(Path(__file__)),checkedTargets=len(targets),
               localReviewOnly=True,humanApproved=False,uploaded=False)
    keep(directory/'stage.json',encode(doc))
    print(directory/'stage.json',sha(directory/'stage.json'))


def replace_board(folder,doc):
    """Each replacement is local and atomic. Restore replaced files on a failed check."""
    before,after = doc['previous'],doc['files']
    changed = []
    def switch(name,source,expect,target):
        temporary = canonical(folder/(uuid.uuid4().hex+'.tmp'))
        keep(temporary,canonical(source/name).read_bytes())
        require(sha(temporary)==target and sha(canonical(O/name))==expect,
                'Concurrent PC board edit')
        os.replace(temporary,O/name)
    require(hashes(folder/'before')==before and hashes(folder)==after and hashes(O)==before,
            'Board changed since staging')
    try:
        for name in PAGES:
            switch(name,folder,before[name],after[name])
            changed.append(name)
        require(hashes(O)==after,'Check the installed board')
    except BaseException:
        for name in reversed(changed):
            switch(name,folder/'before',after[name],before[name])
        raise


def board(mode,pin):
    receipt = sha(RECEIPT)
    folder = canonical(QA/('board-'+receipt[:20]))
    proof = canonical(folder/'stage.json')
    require(sha(proof)==pin, 'Use the reviewed stage receipt')
    stage_doc = read(proof)
    doc,validation,targets,player = deliverable(receipt)
    before,after = read(PREVIOUS)['files'],hashes(folder)
    require(stage_doc['n']==130 and stage_doc['plan']==PLAN_SHA and stage_doc['edition']==KEY
            and stage_doc['source']==PROBE_SHA and stage_doc['driver']==sha(Path(__file__))
            and stage_doc['validation']==validation and stage_doc['player']==player
            and stage_doc['receipt']==receipt and stage_doc['viewer']==sha(VIEWER)
            and stage_doc['files']==after and stage_doc['previous']==before==hashes(folder/'before')
            and stage_doc['checkedTargets']==len(targets), 'Stale board stage')
    if mode in ('board','continuous'):
        require(hashes(O)==before,'Current board changed pending playback')
        result = replay(mode,validation,doc['files'],targets,folder,True)
        print(mode,result)
        return
    proofs = {k:replay(k,validation,doc['files'],targets,folder) for k in ('board','continuous')}
    record = dict(n=N,plan=PLAN_SHA,edition=KEY,receipt=receipt,stage=pin,files=after,
                  replays=proofs,checkedSeekTargets=len(targets),captioned=doc['files']['captioned.mp4'],
                  source=PROBE_SHA,viewer=sha(VIEWER),localReviewOnly=True,humanApproved=False,uploaded=False)
    if mode=='install':
        check_owner(guard(),mode)
        if hashes(O)!=after:
            require(sha(RECEIPT)==receipt and sha(proof)==pin,'Changed approval inputs')
            replace_board(folder,stage_doc)
        keep(folder/'installed.json',encode(record))
    require(hashes(O)==after and read(folder/'installed.json')==record,'Board not installed')
    print(folder/'installed.json',sha(folder/'installed.json'),(O/'review.html').as_uri()+'#e130')


def check_owner(g,mode):
    lease = read(g.LEASE)
    require(lease['phase']=='pc-130-'+mode and all(g.ours(r) and g.alive(r) and r['pid']==os.getpid()
            for r in (lease,read(W/'worker.json'))) and not (W/'remaining98.stop').exists()
            and not (R/'unity/VideoEditing/Temp/UnityLockfile').exists()
            and not any(p!=W/'worker.json' for p in W.glob('*worker.json'))
            and not any(W.glob('*-wait.json')) and not g.busy_reason(own_token=lease['token']),
            'Worker, resource or stop status changed')
    for path in W.glob('*-session.json'):
        s = read(path)
        require(g.ours(s) and not g.alive(s) and not g.alive(s.get('child')), 'Active session')


def main(args):
    sources()
    if not args:
        print('130 player', (FOLDER/'player.html').is_file(), 'delivery', RECEIPT.is_file())
        return
    require(len(args)==2 and args[0] in ('--player','--stage','--board','--continuous','--install','--check')
            and re.fullmatch('[a-f0-9]{64}',args[1]),'Expected a mode and the SHA-256 of its input')
    mode,pin = args[0][2:],args[1]
    if mode=='check':
        return board(mode,pin)
    g = guard()
    corners130.idle(g)
    with reserve('pc-130-'+mode):
        check_owner(g,mode)
        if mode=='player':
            files,_,targets = package(pin)
            print(replay(mode,pin,files,targets,launch=True))
        elif mode=='stage':
            stage(pin)
        else:
            board(mode,pin)


if __name__=='__main__':
    main(sys.argv[1:])
