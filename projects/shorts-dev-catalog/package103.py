"""Local playback of the verified atmosphere lesson. Never issues a delivery or changes a board."""
import hashlib
import html
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

from package100 import Links
import paired103 as pair
import paired103_bt709 as colour
import verify103_terms as verify
from run_remaining import scope_check, sibling_exists
from series import D,O,P,Q,R,W,read,guard,reserve,sha,store


ROOT=Q/'103/terms'
FOLDER=O/'103'
PROBE=P/'probe_terms103.cjs'
PINS={
    'probe_terms103.cjs':'b6ec53f0fc84c6d68b84fb234e4bf936c15ea20958f4f0ea7e4a4e808447f999',
    'paired103.py':'26e7e281b001af9eef5a12d8c7ea7e83695320699fd3e46d301ca4f5888517a2',
    'paired103_bt709.py':'67805e6cdf998e37375dded742b8d2ee311202e053b7536eeae3fb7c68315a6f',
    'verify103_terms.py':'f1bc9edae3b77a681ecd22d4e9dea0c461af26354d22fd00ae367dd17eb4db74',
    'package100.py':'0e5c55df04ef8e63a45458226a8745e041267152eb91288763f715748fb8f42d'
}
FRAMES=6327


def check_sources():
    if not __debug__ or sibling_exists(103) or not all(sha(P/k)==v for k,v in PINS.items()):
        raise ValueError('Recheck sources and the other producer')
    assert sha(pair.STUDY)==colour.TEACHING
    assert all(sha(P/k)==v for k,v in read(pair.STUDY)['programs'].items())


def locate(key):
    if not re.fullmatch('[a-f0-9]{20}',key):
        raise ValueError('Expected a cut key')
    qa=ROOT/('edition-'+key)
    source=W/('edition103-'+key)
    assert qa.resolve()==qa and source.resolve()==source and FOLDER.resolve()==FOLDER
    return qa,source


def page(title,files):
    def link(name):
        return (FOLDER/name).as_uri()
    body=('<!doctype html><html lang="ko"><meta charset="utf-8">'
          '<meta name="viewport" content="width=device-width,initial-scale=1">'
          '<title>커벌 스페이스 프로그램 · PC 검수</title>'
          '<style>body{background:#101d32;color:#fff;text-align:center;font:16px Malgun Gothic}'
          'h1{font-size:1.2rem}a{display:inline-block;padding:8px;color:#83e7d4}'
          'video{height:70vh;max-width:96vw}</style><body><h1>'+html.escape(title)+'</h1>'
          '<video preload="auto" controls playsinline src="'+link('captioned.mp4')+
          '" poster="'+link('cover.jpg')+'"></video><p>105.45초 · 로컬 검수용</p>')
    for name in sorted(files):
        body+='<a href="'+link(name)+'">'+html.escape(name)+'</a> '
    return (body+'</body></html>').encode('utf8')


def evidence(key,validation):
    """Read-only comparison. It remains valid after the output copies appear."""
    check_sources()
    qa,source=locate(key)
    assert sha(qa/'validation.json')==validation
    pins=read(qa/'inputs.json')
    assert hashlib.sha256(json.dumps(pins,sort_keys=True).encode()).hexdigest()[:20]==key
    assert pins['plan']==sha(P/'plans/103.json') and pins['n']==103
    assert pins['voiceGate']==sha(P/'trials/103-voice-gate.json')
    gate=read(P/'trials/103-voice-gate.json')
    assert gate['listened'] and gate['acceptedRaw'] and not gate['holds']
    assert pins['voice']==gate['voice'] and gate['frames']==FRAMES
    assert all(sha(P/f)==v for f,v in pins['sources'].items())
    fingerprint=sha(qa/'preview-check.json')
    policy=colour.policy(sha(colour.DRIVER),fingerprint,read(pair.STUDY)['programs'])
    assert read(qa/colour.START)==policy
    assert read(qa/'edit103_terms.py.start.json')['policy']==sha(qa/colour.START)
    for i in range(len(pair.STEPS)):
        pair.check_result(qa,source,i)
    report=read(qa/'validation.json')
    files=report['files']
    assert set(files)==verify.ENCODED|verify.EXTRAS
    assert set(x.name for x in source.iterdir())==set(files)
    assert len(report['narration'])==55 and not read(qa/'english.json')['holds']
    assert all(sha(qa/k)==v for k,v in report['inputs'].items())
    assert all(sha(qa/(k+'-audit.json'))==report[k] for k in ('captioned','clean'))
    keys=[k for _,k in pair.STEPS]+['inputs.json','levels.json','english.json','subtitles.json',
          'preview-check.json','label-diff.json',colour.START,'captioned-audit.json','clean-audit.json']
    return dict(episode=103,edition=key,driver=sha(Path(__file__)),method=sha(PROBE),
                review={k:sha(qa/k) for k in keys},files=files,validation=validation,
                humanApproved=False,publication=False)


def stage(key,validation):
    qa,source=locate(key)
    proof=qa/'stage-for-playback.json'
    if FOLDER.exists() or proof.exists():
        raise FileExistsError('Check existing copies before further work')
    assert 103 in scope_check(read(O/'status.json'))
    pair.checked(qa,sha(qa/'preview-check.json'))
    # Source preflight deliberately refuses a staged episode. Run it before any copies.
    verify.validate_encoded()
    assert verify.e.dest==source and verify.e.qa==qa
    doc=evidence(key,validation)
    raw=page(read(P/'plans/103.json')['title'],doc['files'])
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
    raw=page(read(P/'plans/103.json')['title'],doc['files'])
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
        assert 103 in read(O/'status.json')['newReady'] and (P/'delivery/103.json').exists()
        assert 'id="e103"' in path.read_text('utf8')
        suffix='-'+sha(path)[:16]
    result=qa/(mode+suffix+'-playback.json')
    if not result.exists():
        subprocess.run(['node',PROBE,D,mode,'103',key,doc['validation']],cwd=R,check=True,timeout=290)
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
        assert pair.assembly.permitted(g) and pair.assembly.studies.idle(g)
        assert not pair.ACTIVE.exists() and not pair.WAIT.exists()
        with reserve('package-103-'+mode):
            if mode=='stage':
                stage(key,digest)
            else:
                playback(key,digest,mode)
    else:
        raise SystemExit('Expected stage with edition and validation SHA, or a playback mode with edition and stage SHA')
