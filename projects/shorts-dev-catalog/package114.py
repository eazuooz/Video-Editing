"""Local playback of the verified tank lesson. Never issues a delivery or changes a board."""
import hashlib
import html
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

from package100 import Links
import finish114 as finish
from run_remaining import scope_check,sibling_exists
from series import D,O,P,Q,R,W,read,guard,reserve,sha,store

ROOT=Q/'114'
FOLDER=O/'114'
PROBE=P/'probe114.cjs'
KEY='b4a964ac870347453c11'
PINS={
    'probe114.cjs':'265ee413da168d1fb893b687cfa9b73076dd526d368aac652b521f5b5407362e',
    'finish114.py':'651c8365d6d363381c0e3c83a59adad18d55732f356ef4e1430b42cb4c77463c',
    'package100.py':'0e5c55df04ef8e63a45458226a8745e041267152eb91288763f715748fb8f42d',
}
FRAMES=6005
ENCODED='fb80a13a7bc9e89c0d7e402921cb6d72fc9c4dc55054bb1e5e3f034a14417a37'
FILES={'captioned.mp4','clean.mp4','cover.jpg','ko.srt','en.srt',
       'title.ko.txt','title.en.txt','description.ko.txt','description.en.txt'}


def check_sources():
    if not __debug__ or sibling_exists(114) or not all(sha(P/k)==v for k,v in PINS.items()):
        raise ValueError('Recheck player and producer')
    finish.mix.sources()


def locate(key):
    if key!=KEY or not re.fullmatch('[a-f0-9]{20}',key):
        raise ValueError('Expected a cut key')
    qa=ROOT/('edition-'+key)
    source=W/('edition114-'+key)
    assert qa.resolve()==qa and source.resolve()==source and FOLDER.resolve()==FOLDER
    return qa,source


def page(title,files):
    def link(name):
        return (FOLDER/name).as_uri()
    body=('<!doctype html><html lang="ko"><meta charset="utf-8">'
          '<meta name="viewport" content="width=device-width,initial-scale=1">'
          '<title>마인크래프트 낚시 · PC 검수</title>'
          '<style>body{background:#101d32;color:#fff;text-align:center;font:16px Malgun Gothic}'
          'h1{font-size:1.2rem}a{display:inline-block;padding:8px;color:#83e7d4}'
          'video{height:70vh;max-width:96vw}</style><body><h1>'+html.escape(title)+'</h1>'
          '<video preload="auto" controls playsinline src="'+link('captioned.mp4')+
          '" poster="'+link('cover.jpg')+'"></video><p>1분 40.08초 · 로컬 검수용</p>')
    for name in sorted(files):
        body+='<a href="'+link(name)+'">'+html.escape(name)+'</a> '
    return (body+'</body></html>').encode('utf8')


def finished_audio(qa):
    start,end=qa/'begin-encode.json',qa/'end-encode.json'
    marker=qa/'decode-checked.json'
    audit=qa/'mix-readback/audit.json'
    assert read(start)['preview']==finish.mix.verify.PREVIEW
    assert read(end)==dict(start=sha(start),encoded=ENCODED)
    assert read(marker)==dict(encoded=ENCODED,decoded=sha(qa/'decoded.json'))
    assert sha(qa/'encoded.json')==ENCODED and read(qa/'encoded.json')['inputs']==sha(qa/'inputs.json')
    return [start,end,marker,audit]


def evidence(key,validation):
    check_sources()
    qa,source=locate(key)
    decoded=qa/'decoded.json'
    assert sha(decoded)==validation and qa==finish.QA
    pins=read(qa/'inputs.json')
    assert hashlib.sha256(json.dumps(pins,sort_keys=True).encode()).hexdigest()[:20]==key
    assert pins['plan']==sha(P/'plans/114.json') and pins['n']==114
    assert pins['voiceGate']==sha(P/'trials/114-raw-listening-v2.json')
    gate=read(P/'trials/114-raw-listening-v2.json')
    assert gate['listened'] and gate['acceptedRaw'] and not gate['holds']
    assert pins['voice']==gate['voice'] and gate['samples']==2328960 and gate['reviewed']==list(range(1,48))
    assert all(sha(P/f)==v for f,v in pins['sources'].items())
    report=read(decoded)
    assert report['previewReview']==finish.mix.verify.PREVIEW and report['frames']==FRAMES
    finish.mix.identity(report,ENCODED,sha(finish.mix.verify.ASSEMBLY))
    files=report['files']
    assert set(files)==FILES and set(x.name for x in source.iterdir())==FILES
    assert all(sha(qa/k)==v for k,v in report['images'].items())
    assert all(sha(source/k)==v for k,v in files.items()) and not read(qa/'english.json')['holds']
    paths=finished_audio(qa)
    audit=read(paths[-1])
    assert len(audit['records'])==47 and audit['frames']==FRAMES and audit['plan']==pins['plan']
    assert all(sha(qa/'mix-readback'/k)==h for k,h in audit['files'].items())
    assert audit['monitor']==read(qa/'listening-source.json') and audit['monitor']['pcm']==sha(qa/'listen-24k.wav')
    assert audit['monitor']['file']==files['captioned.mp4'] and audit['monitor']['decoded']==validation
    assert sha(P/('voice-settings/114-final-'+KEY+'.json'))==audit['manifest']
    paths+=[qa/(k+'.json') for k in ('decoded','encoded','inputs','levels','english','subtitles',
                                      'preview-check','preview','inspection','listening-source')]
    return dict(episode=114,edition=key,driver=sha(Path(__file__)),method=sha(PROBE),
                review={p.relative_to(qa).as_posix():sha(p) for p in paths},files=files,validation=validation,
                humanApproved=False,publication=False)


def stage(key,validation):
    qa,source=locate(key)
    proof=qa/'stage-for-playback.json'
    if FOLDER.exists() or proof.exists():
        raise FileExistsError('Check existing copies before further work')
    assert 114 in scope_check(read(O/'status.json'))
    assert finish.mix.verify.assembly()['frames']==FRAMES
    doc=evidence(key,validation)
    raw=page(read(P/'plans/114.json')['title'],doc['files'])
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
    raw=page(read(P/'plans/114.json')['title'],doc['files'])
    assert doc==dict(evidence(key,doc['validation']),page=hashlib.sha256(raw).hexdigest())
    assert (FOLDER/'player.html').read_bytes()==raw
    links=Links()
    links.feed(raw.decode('utf8'))
    assert {p.name for p in links.paths}==set(doc['files'])
    for p in links.paths:
        assert p.parent==FOLDER and p.resolve()==p and sha(p)==doc['files'][p.name]
    return doc


def playback(key,digest,mode):
    qa,_=locate(key)
    doc=staged(key,digest)
    if mode=='player':
        path=FOLDER/'player.html'
        suffix=''
    else:
        path=O/'review.html'
        assert 114 in read(O/'status.json')['newReady'] and (P/'delivery/114.json').exists()
        assert 'id="e114"' in path.read_text('utf8')
        suffix='-'+sha(path)[:16]
    result=qa/(mode+suffix+'-playback.json')
    if not result.exists():
        subprocess.run(['node',PROBE,D,mode,'114',key,doc['validation']],cwd=R,check=True,timeout=290)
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
        assert finish.slot.clear(g)
        assert not any(W.glob('*114*-wait.json'))
        with reserve('package-114-'+mode):
            if mode=='stage':
                stage(key,digest)
            else:
                playback(key,digest,mode)
    else:
        raise SystemExit('Expected stage with edition and validation SHA, or a playback mode with edition and stage SHA')
