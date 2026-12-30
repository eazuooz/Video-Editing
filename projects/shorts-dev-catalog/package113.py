"""Local playback of the verified wave lesson. Never issues a delivery or changes a board."""
import hashlib
import html
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

from package100 import Links
import finish113 as finish
from run_remaining import scope_check,sibling_exists
from series import D,O,P,Q,R,W,read,guard,reserve,sha,store

ROOT=Q/'113'
FOLDER=O/'113'
PROBE=P/'probe113.cjs'
KEY='090636db876d5c40be9c'
PINS={
    'probe113.cjs':'6e83870d7dd42f9571c521471a0eeba89e9a56ded71082f47d82d566be12dd14',
    'finish113.py':'73c297465eaab364ce5fbcb08e6069d3cd14adbfb9c14cb18e42bd50f5e54da1',
    'package100.py':'0e5c55df04ef8e63a45458226a8745e041267152eb91288763f715748fb8f42d',
}
FRAMES=5906
ENCODED='0aad57f9567199550e83a90315d6318288b6f6aa0803925d4a8d7550d85f794d'
FILES={'captioned.mp4','clean.mp4','cover.jpg','ko.srt','en.srt',
       'title.ko.txt','title.en.txt','description.ko.txt','description.en.txt'}


def check_sources():
    if not __debug__ or sibling_exists(113) or not all(sha(P/k)==v for k,v in PINS.items()):
        raise ValueError('Recheck player and producer')
    finish.metadata()


def locate(key):
    if key!=KEY or not re.fullmatch('[a-f0-9]{20}',key):
        raise ValueError('Expected a cut key')
    qa=ROOT/('edition-'+key)
    source=W/('edition113-'+key)
    qa=finish.encoder.canonical(qa)
    source=finish.encoder.canonical(source)
    assert FOLDER.resolve()==D.resolve()/"output/113"
    return qa,source


def page(title,files):
    def link(name):
        return (FOLDER/name).as_uri()
    body=('<!doctype html><html lang="ko"><meta charset="utf-8">'
          '<meta name="viewport" content="width=device-width,initial-scale=1">'
          '<title>호라이즌 포비든 웨스트 물결 실험 · PC 검수</title>'
          '<style>body{background:#101d32;color:#fff;text-align:center;font:16px Malgun Gothic}'
          'h1{font-size:1.2rem}a{display:inline-block;padding:8px;color:#83e7d4}'
          'video{height:70vh;max-width:96vw}</style><body><h1>'+html.escape(title)+'</h1>'
          '<video preload="auto" controls playsinline src="'+link('captioned.mp4')+
          '" poster="'+link('cover.jpg')+'"></video><p>1분 38.43초 · 로컬 검수용</p>')
    for name in sorted(files):
        body+='<a href="'+link(name)+'">'+html.escape(name)+'</a> '
    return (body+'</body></html>').encode('utf8')


def finished_audio(qa):
    start,end=qa/'begin-encode.json',qa/'end-encode.json'
    audit=qa/'mix-readback/audit.json'
    assert read(start)['preview']==finish.PREVIEW
    assert read(end)==dict(start=sha(start),encoded=ENCODED)
    assert finish.pair()==ENCODED and read(qa/'decoded.json')['encoded']==ENCODED
    assert sha(qa/'encoded.json')==ENCODED and read(qa/'encoded.json')['inputs']==sha(qa/'inputs.json')
    return [start,end,audit]


def evidence(key,validation):
    check_sources()
    qa,source=locate(key)
    decoded=qa/'decoded.json'
    assert sha(decoded)==validation and qa==finish.QA
    pins=read(qa/'inputs.json')
    assert hashlib.sha256(json.dumps(pins,sort_keys=True).encode()).hexdigest()[:20]==key
    assert pins['plan']==sha(P/'plans/113.json') and pins['n']==113
    assert pins['voiceGate']==sha(P/'trials/113-raw-listening-v2.json')
    gate=read(P/'trials/113-raw-listening-v2.json')
    assert gate['listened'] and gate['acceptedRaw'] and not gate['holds']
    assert pins['voice']==gate['voice'] and gate['samples']==2267520 and gate['reviewed']==list(range(1,55))
    assert all(sha(P/f)==v for f,v in pins['sources'].items())
    report=read(decoded)
    assert report['previewReview']==finish.PREVIEW and report['frames']==FRAMES
    assert report['verifier']==PINS['finish113.py'] and report['sources']==finish.PINS
    assert report['assembly']==sha(finish.encoder.STUDY) and report['plan']==pins['plan']
    assert report['n']==113 and report['localReviewOnly'] and not report['humanApproved']
    assert report['coverage']['poses']==641 and report['coverage']['demo']==5337
    assert report['coverage']['gameplay']==report['coverage']['uniqueGame']==569
    assert len(report['images'])==108 and len(report['checks'])==54
    files=report['files']
    assert set(files)==FILES and set(x.name for x in source.iterdir())==FILES
    assert all(sha(qa/k)==v for k,v in report['images'].items())
    assert all(sha(source/k)==v for k,v in files.items()) and not read(qa/'english.json')['holds']
    paths=finished_audio(qa)
    audit=read(paths[-1])
    assert len(audit['records'])==54 and audit['frames']==FRAMES and audit['plan']==pins['plan']
    assert all(sha(qa/'mix-readback'/k)==h for k,h in audit['files'].items())
    assert audit['monitor']==read(qa/'listening-source.json') and audit['monitor']['pcm']==sha(qa/'listen-24k.wav')
    assert audit['monitor']['file']==files['captioned.mp4'] and audit['monitor']['decoded']==validation
    assert sha(P/('voice-settings/113-final-'+KEY+'.json'))==audit['manifest']
    paths+=[qa/(k+'.json') for k in ('decoded','encoded','inputs','levels','english','subtitles',
                                      'preview-check','preview','inspection','listening-source')]
    return dict(episode=113,edition=key,driver=sha(Path(__file__)),method=sha(PROBE),
                review={p.relative_to(qa).as_posix():sha(p) for p in paths},files=files,validation=validation,
                humanApproved=False,publication=False)


def stage(key,validation):
    qa,source=locate(key)
    proof=qa/'stage-for-playback.json'
    if FOLDER.exists() or proof.exists():
        raise FileExistsError('Check existing copies before further work')
    assert 113 in scope_check(read(O/'status.json'))
    assert read(finish.encoder.STUDY)['frames']==FRAMES
    doc=evidence(key,validation)
    raw=page(read(P/'plans/113.json')['title'],doc['files'])
    store(proof,dict(doc,page=hashlib.sha256(raw).hexdigest()))
    FOLDER.mkdir(exist_ok=False)
    for name in doc['files']:
        with (source/name).open('rb') as src,(FOLDER/name).open('xb') as out:
            shutil.copyfileobj(src,out)
    with (FOLDER/'player.html').open('xb') as out:
        out.write(raw)
    staged(key,sha(proof))
    print(proof,sha(proof),flush=True)


def staged(key,digest):
    qa,_=locate(key)
    path=qa/'stage-for-playback.json'
    assert sha(path)==digest
    doc=read(path)
    raw=page(read(P/'plans/113.json')['title'],doc['files'])
    assert doc==dict(evidence(key,doc['validation']),page=hashlib.sha256(raw).hexdigest())
    assert (FOLDER/'player.html').read_bytes()==raw
    links=Links()
    links.feed(raw.decode('utf8'))
    assert {p.name for p in links.paths}==set(doc['files'])
    for p in links.paths:
        assert p.parent==FOLDER and finish.encoder.canonical(p)==FOLDER.resolve()/p.name and sha(p)==doc['files'][p.name]
    return doc


def playback(key,digest,mode):
    qa,_=locate(key)
    doc=staged(key,digest)
    if mode=='player':
        path=FOLDER/'player.html'
        suffix=''
    else:
        path=O/'review.html'
        assert 113 in read(O/'status.json')['newReady'] and (P/'delivery/113.json').exists()
        assert 'id="e113"' in path.read_text('utf8')
        suffix='-'+sha(path)[:16]
    result=qa/(mode+suffix+'-playback.json')
    if not result.exists():
        subprocess.run(['node',PROBE,D,mode,'113',key,doc['validation']],cwd=R,check=True,timeout=290)
    r=read(result)
    assert r['validation']==doc['validation'] and r['method']==sha(PROBE) and r['source']==sha(path)
    assert r['mode']==mode and r['ended'] and r['rate']==1 and r['audioBytes']>0 and r['outputMuted']
    assert r['sha']==doc['files']['captioned.mp4']==sha(FOLDER/'captioned.mp4')
    if mode!='board':
        assert r['decoded']==FRAMES and r['dropped']==0 and r['callbacks']>=FRAMES-1
    print(mode,sha(result),flush=True)


if __name__=='__main__':
    args=sys.argv[1:]
    check_sources()
    if not args:
        print(sha(Path(__file__)),list(p.name for p in ROOT.glob('edition-*')))
    elif len(args)==3 and args[0] in ('stage','player','board','continuous'):
        mode,key,digest=args
        g=guard()
        assert not finish.queue_busy() and not any(W.glob('*worker.json'))
        assert not (W/'remaining98.stop').exists() and not (R/'unity/VideoEditing/Temp/UnityLockfile').exists()
        assert not any(W.glob('*-wait.json')) and not g.LEASE.exists() and not g.busy_reason()
        assert not any(W.glob('*113*-wait.json'))
        with reserve('package-113-'+mode):
            if mode=='stage':
                stage(key,digest)
            else:
                playback(key,digest,mode)
    else:
        raise SystemExit('Expected stage with edition and validation SHA, or a playback mode with edition and stage SHA')
