"""Bind the listening log to the actual AAC, then install only the reviewed local media."""
import hashlib
import shutil
import sys
import wave

import assembly130 as a
import board130 as board
import encode130
import mixed130
from board130 import QA, FOLDER, require, read, sha, P, W, canonical

PIN = 'd66c1711991b19117adc187e4a90008d6cb8491891f91c73da180f2d6192318e'
LISTEN = P/'trials/130-final-listen-v1.json'
LISTEN_SHA = '9727ac64d52d21b1f9210abd95799e6f392347e3801c76f806e73f57f3d830f0'


def check_audio():
    log = read(LISTEN)
    audit = read(QA/'mix-readback/audit.json')
    require(sha(LISTEN)==LISTEN_SHA and log['decoded']==audit['decoded']==PIN==sha(QA/'decoded.json')
            and sha(QA/'mix-readback/audit.json')==log['audit'] and not log['holds']
            and not any(j['flag'] for j in audit['levels']['joins'])
            and len(audit['records'])==len(log['observations'])==21 and all(log['observations'])
            and [r['take'] for r in audit['records']]==[f's{i:02}' for i in range(1,22)]
            and audit['files']['job.json']==sha(QA/'mix-readback/job.json')
            and read(QA/'mix-readback/job.json')['files']==read(QA/'decoded.json')['files'],
            'Different audio evidence')
    with wave.open(str(QA/'listen-24k.wav'),'rb') as w:
        require(w.getparams()[:4]==(1,2,24000,2825040),'Listening source format')
        pcm = w.readframes(w.getnframes())
    require(hashlib.sha256(pcm).hexdigest()==log['pcm']==audit['monitor']['pcmBytes']
            and sha(QA/'listen-24k.wav')==audit['monitor']['pcm'], 'Listening source changed')
    end = 0
    for segment in log['windows']:
        x,y = segment['start'],segment['end']
        require(0<=x<=end and x<y<=2825040 and
                hashlib.sha256(pcm[x*2:y*2]).hexdigest()==segment['sha256'],'Missing listen window')
        end = max(end,y)
    require(end==2825040,'Unheard tail')


def package():
    board.sources()
    check_audio()
    require(not FOLDER.exists() and not board.RECEIPT.exists(),'Existing 130 package')
    with a.resource('package-130'):
        b = a.inputs()
        require(b[5]==QA and b[0].startswith(board.KEY),'Wrong edition')
        encode130.checked(b)
        report = mixed130.process(PIN,mixed130.locations(PIN))
        check_audio()
        files = read(QA/'decoded.json')['files']
        require(report['monitor']['file']==files['captioned.mp4'],'Unrelated listening cut')
        require(set(files)==board.FILES,'Unexpected files')
        staging = canonical(W/('package130-'+board.KEY))
        staging.mkdir(exist_ok=True)
        require({p.name for p in staging.iterdir()}<=board.FILES|{'player.html'},'Foreign staging file')
        for name,pin in files.items():
            target = canonical(staging/name)
            if not target.exists():
                with canonical(b[-1]/name).open('rb') as source, target.open('xb') as dest:
                    shutil.copyfileobj(source,dest,2**20)
            require(sha(target)==pin,'Staging mismatch')
        board.keep(staging/'player.html',board.page(read(board.COPY)['ko']['title'],files))
        board.sources()
        a.owned('package-130')
        require(not FOLDER.exists() and not board.RECEIPT.exists(),'Destination changed')
        staging.rename(FOLDER)
        require(board.package(PIN)[0]==files,'Output mismatch')
        print('130 player ready',sha(FOLDER/'player.html'))


if __name__=='__main__':
    if sys.argv[1:]==['--package',PIN]:
        package()
    else:
        require(len(sys.argv)==1,'Expected --package and decoded SHA-256')
        board.sources()
        check_audio()
        print('130 listening log verified',len(read(LISTEN)['windows']))
