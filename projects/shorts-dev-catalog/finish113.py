"""Read the finished basin pair back on its source clock. Does not deliver to the board."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw
import numpy as np

import encode113 as encoder
from encode113 import edit, QA
import catalog_decode as decode
import catalog_readback as audio
from verify103_terms import picture, mae, keep, require
from series import O, P, Q, R, W, read, sha, reserve, disk, guard, source, v3

audio.Q = encoder.canonical(Q)
PREVIEW = 'c61122d3c01754ffc6945de87da2cc67feb0fd85be04e2f93aa68888148d72a1'
PINS = {
    'encode113.py':'b26da639e6156e7cf88c4a958b16baaf5a8d5b90011b7f55bdf07ad6d3f471c3',
    'trials/113-assembly-source.json':'9c6fb4172eb71ddeba91100ae2e2d428c52308ed6517e6bff503c8d8ca310027',
    'catalog_readback.py':'0b0ece531d36f80d3ad2fe75b0371ef65601270343af2884cad5932d98f93d3e',
    'catalog_decode.py':'7631512d304d6a9219ba8576b63c76799712cfc0d70d43e1dd4c1be2c173e427',
    'verify103_terms.py':'f1bc9edae3b77a681ecd22d4e9dea0c461af26354d22fd00ae367dd17eb4db74',
    'listen103.py':'593564e717c95bc7d18300e8d414164fc79328597dfa29679ef792146dd74433',
    'continuity103.py':'d661998a5fe665bf11df75d1d083f32038271a42f632b3d0d2a996271069fec6',
    'mix103.py':'48db2cf4a26115d478a530117fb715c194f13a034d3d745d9f8383caae1197f3',
    'speech_review.py':'487965abb4764a6f16b1d6ffd255636fb071288cc334aea659018f3da4ce284a',
}
COVER = 84  # midpoint of the downward dive, before the splash


def metadata():
    require(__debug__ and all(sha(P/k)==v for k,v in PINS.items()),'Changed capture or decode program')
    require(sha(QA/'preview-check.json')==PREVIEW,'Different preview')
    doc = edit.clock.source.pinned(encoder.COPY,encoder.COPY_SHA)
    require(doc['n']==113 and doc['reference']=='B63' and doc['localReviewOnly'] and
            not any(doc[k] for k in ('approved','uploaded','publicUseConfirmed')) and
            doc['gameSource']==edit.rush.MEDIA and doc['gameEvidence']==edit.rush.EVIDENCE and
            doc['observation']==edit.clock.source.PIN and doc['music']==sha(edit.cut.M),
            'Verify local-only copy and credits')
    credit='Nimbus — Eveningland / YouTube Audio Library\nhttps://www.youtube.com/watch?v=ZOc84gXN-lg'
    for lang in ('ko','en'):
        title=doc[lang]['title']
        desc=doc[lang]['description']
        require(sha(v3/'output/01'/f'description.{lang}.txt')==doc['template'][lang] and
                len(title)<=100 and title.count('#')==5 and desc.endswith(credit) and
                source('B63')['url'] in desc and 'GAMERLLIL Games' in desc and
                'https://www.youtube.com/watch?v=RXNSOx_heI4' in desc,'Check '+lang+' copy')
    require(doc['ko']['title'].startswith(', '.join(edit.TITLE)+' #'),'Title mismatch')
    return doc


def tracking(row):
    centres=[]
    for panel in row['panels']:
        coords=panel['pins']
        require(len(coords)==4,'Missing measurement markers')
        for x,y in [coords[:2],coords[2:],*[a['xy'] for a in panel['actors']]]:
            require(0<=x<1080 and 0<=y<1080,'Probe outside Unity camera')
            centres.append((round(60+x*.8),round(60+y*.8)))
    return centres


class Tracking:
    def __init__(self,e):
        self.e=e
        self.probes=read(edit.CAPTURE)['probes']
        self.points=[tracking(p) for p in self.probes]
        self.poses=set()
        self.stamps=set()
        self.game=0
        self.demo=0
        self.markers=0

    def positions(self,c,j):
        n=c['start']+j
        require(n==self.game+self.demo,'Wrong preview clock')
        if 'sourcePts' in c:
            entry=self.e.gameIndex[n]
            t=c['sourcePts'][j]
            require(entry['frame']==n and entry['sourcePts']==t and t not in self.stamps,
                    'Different gameplay instant')
            require((t==edit.rush.DIVE)==(n==117),'Water entry moved')
            self.stamps.add(t)
            self.game+=1
            return []
        shot,slot,i=c['views'][j]
        probe=self.probes[i]
        require(shot==c['shot'] and slot==j and probe['index']==i and
                probe['id']==c['id'] and probe['frame']==c['clockFrames'][j] and
                probe['sha256']==self.e.engine[i][1],'Different model state')
        self.poses.add(i)
        self.demo+=1
        self.markers+=len(self.points[i])
        return self.points[i]

    def finish(self):
        require(self.game==len(self.stamps)==569 and self.demo==5337 and
                self.poses==set(range(641)) and self.markers>=self.demo*3,'Incomplete coverage')
        return dict(demo=self.demo,poses=len(self.poses),markers=self.markers,gameplay=self.game,
                    uniqueGame=len(self.stamps),trace=edit.CAPTURE_SHA,diveFrame=117)


def extras(e,doc,panel):
    row=e.gameIndex[COVER]
    require(row['shot']=='G1' and row['sourceIndex']==52+COVER and row['sourcePts']==4874752+COVER*256
            and panel.size==(984,984),'Wrong cover')
    cover=Image.new('RGB',(1080,1920),'black')
    cover.paste(panel,(48,758))
    draw=ImageDraw.Draw(cover)
    for line,y,size,colour in zip(edit.TITLE,(582,690),(60,51),(edit.cut.white,edit.cut.gold),strict=True):
        require(edit.cut.text(draw,540,y,line,size,colour,875)>=40,'Small cover title')
    path=e.dest/'cover.jpg'
    files={path.name:picture(path,cover,quality=97,subsampling=0)}
    with Image.open(path) as saved:
        require(saved.size==cover.size and mae(np.asarray(saved),np.asarray(cover))<5,'Cover mismatch')
    for lang in ('ko','en'):
        for field in ('title','description'):
            path=e.dest/f'{field}.{lang}.txt'
            keep(path,(doc[lang][field]+'\n').encode())
            files[path.name]=sha(path)
    return files


def pair():
    begin=QA/'begin-encode.json'
    require(read(begin)['controller']==PINS['encode113.py'] and read(begin)['preview']==PREVIEW and
            read(begin)['assembly']==sha(encoder.STUDY) and read(QA/'end-encode.json')==
            dict(start=sha(begin),encoded=sha(QA/'encoded.json')), 'Inspect unfinished render')
    return sha(QA/'encoded.json')


def verify(e, pin):
    doc=metadata()
    require(pair()==pin and not (QA/'decoded.json').exists(),'Inspect prior decode')
    rec,subs=decode.inputs(e)
    sound=decode.check_sound(e,rec)
    track=Tracking(e)
    checks,images,panel=decode.decode(e,subs,track.positions,COVER)
    coverage=track.finish()
    require(len(images)==108 and len(checks)==len(sound['takes'])==54,'Incomplete samples')
    files=dict(rec['files'],**extras(e,doc,panel))
    require(metadata()==doc and pair()==pin and decode.inputs(e)==(rec,subs) and
            {p.name for p in e.dest.iterdir()}==set(files) and
            all(sha(e.dest/k)==v for k,v in files.items()) and
            all(sha(QA/k)==v for k,v in images.items()),'Edited during inspection')
    edit.cut.once(QA/'decoded.json',dict(n=113,plan=e.h,frames=rec['frames'],encoded=pin,
        verifier=sha(Path(__file__)),sources=PINS,assembly=sha(encoder.STUDY),files=files,
        previewReview=PREVIEW,coverage=coverage,images=images,checks=checks,audio=sound,
        cover=dict(frame=COVER,sourcePts=e.gameIndex[COVER]['sourcePts'],scale='1/15360',source=edit.rush.MEDIA),
        decodedListening=False,fullPlayback=False,localReviewOnly=True,humanApproved=False,
        publicUseConfirmed=False,registered=False))


def recheck(e,pin):
    path=QA/'decoded.json'
    proof=edit.clock.source.pinned(path,pin)
    def current():
        metadata()
        require(pair()==proof['encoded'] and proof['verifier']==sha(Path(__file__)) and
                proof['sources']==PINS and proof['plan']==e.h and proof['frames']==5906 and
                proof['localReviewOnly'] and not proof['humanApproved'] and sha(path)==pin and
                all(sha(e.dest/k)==v for k,v in proof['files'].items()) and
                all(sha(QA/k)==v for k,v in proof['images'].items()),'Different pair')
        e.unchanged()
    current()
    rec,_=decode.inputs(e)
    require(decode.check_sound(e,rec)==proof['audio'],'Audio changed')
    result=audio.run(e,proof,current)
    print('Listen again',result['listenAgain'])


def run(stage,pin):
    disk()
    metadata()
    require(not any(W.glob('*worker.json')) and not any(W.glob('*-wait.json')) and
            not queue_busy() and not (R/'unity/VideoEditing/Temp/UnityLockfile').exists(),'Other job')
    require(stage in ('verify','asr') and not (W/'remaining98.stop').exists(),'Stopped')
    if stage=='verify':
        require(pair()==pin and not (QA/'decoded.json').exists(),'Check previous decode')
    else:
        require(sha(QA/'decoded.json')==pin and not (QA/'mix-readback').exists() and
                not (QA/'listen-24k.wav').exists(),'Check prior readback')
    e=encoder.checked(PREVIEW)
    with reserve('asr' if stage=='asr' else 'verify-113'):
        require(not queue_busy() and not (R/'unity/VideoEditing/Temp/UnityLockfile').exists() and
                not any(p.name!='worker.json' for p in W.glob('*worker.json')),'Existing worker')
        (verify if stage=='verify' else recheck)(e,pin)


def queue_busy():
    g=guard()
    return any(g.alive(read(p)) or g.alive(read(p).get('child')) for p in W.glob('*-session.json'))


if __name__=='__main__':
    if len(sys.argv)==1:
        print(metadata()['ko']['title'])
        probes=read(edit.CAPTURE)['probes']
        print('Markers',sum(len(tracking(r)) for r in probes),'poses',len(probes))
    elif len(sys.argv)==3 and sys.argv[1] in ('verify','asr'):
        run(*sys.argv[1:])
    else:
        raise SystemExit('Use verify with the encoded hash, or asr with the decoded hash')
