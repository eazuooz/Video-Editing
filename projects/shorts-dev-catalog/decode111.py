"""Check the two concertina masters against each source presentation time and paired camera trace."""
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

import catalog_decode as decode
import catalog_edit as cut
import edit111 as edit
import encode111 as encode
from series import P, Q, read, reserve, sha, source, v3
from verify103_terms import keep, mae, picture, require

ROOT = edit.ROOT
COPY = encode.COPY
COVER = 26
ASSEMBLY = encode.STUDY
QA = encode.QA
PREVIEW = '01ec8871c1af2c15a443640a77dd8a228d60061f64bb6831eedaab2eda75c0a5'
PINS = {
    'verify103_terms.py':'f1bc9edae3b77a681ecd22d4e9dea0c461af26354d22fd00ae367dd17eb4db74',
    'catalog_decode.py':'7631512d304d6a9219ba8576b63c76799712cfc0d70d43e1dd4c1be2c173e427',
    'catalog_edit.py':'443e958356e4c817b517ccf3f68af690107cf80737a7c61ee7d8378c0ca13e94',
    'guide111.py':'ced844a6036c6981ce4bdab07abfd1b809d70772a419b7066402b44a983d24db',
    'score111.py':'3c0aa0d1565d44859e47ce6e08e3e1d8d80eb05aedb52c3d541c08ee369e4d7a',
    'edit111.py':'ffde50d6c89103c0cf29ec238b9b9212e2318c720a7fde1ba8d7b5c9ee04e55a',
    'verify111.py':'e9099937b816d3237405293badb4f8af75578cc352d02c05d966c2fff854bba1',
    'concertina111.py':'68baf626b33d37f6bc6ffa8d51b8f7b1097993040b9872ba9edd0b91bb58a0a1',
    'encode111.py':'2b1721936dc52bc635648b54e4f60fdee68e9b2b8a202eaffbfdb6c75dfa6479',
    'film111.py':'4b459358087dd7ef559c68ebfe508775edfe25c7bb61df2337b1e7469b03bb5e',
    'rush111.py':'cace06bf096f8dd8c565d180e32a4f187e6f9d411f60a777cac4d208f208e7d7',
    'trials/111-copy-v1.json':encode.COPY_SHA,
    'trials/111-assembly-source.json':encode.STUDY_SHA,
}

def metadata():
    require(__debug__ and all(sha(P/k)==v for k,v in PINS.items()), 'Check sources')
    doc = read(COPY)
    info = edit.f.checked(edit.f.REPORT,edit.f.REPORT_SHA)
    require(doc['n']==111 and doc['reference']=='B60' and doc['localReviewOnly'] is True
            and not any(doc[k] for k in ('approved','uploaded','publicUseConfirmed'))
            and doc['gameSource']==info['source'] and doc['gameEvidence']==info['evidence']
            and doc['observation']==sha(P/'trials/111-observation-v2.json') and doc['music']==sha(cut.M), 'Check local credits')
    music = 'Nimbus — Eveningland / YouTube Audio Library\nhttps://www.youtube.com/watch?v=ZOc84gXN-lg'
    for lang in ('ko','en'):
        require(sha(v3/'output/01'/('description.'+lang+'.txt'))==doc['template'][lang],
                'Description template changed')
        title = doc[lang]['title']
        text = doc[lang]['description']
        require(len(title)<=100 and title.count('#')==5 and text.endswith(music)
                and source('B60')['url'] in text and 'Свитик Кэрри' in text
                and 'https://www.youtube.com/watch?v=_DrEjvHZS7k' in text, 'Check copy')
    require(doc['ko']['title'].startswith(' '.join(edit.TITLE)+' #'), 'Other title')
    return doc


def assembly():
    spec=read(ASSEMBLY)
    require(sha(ASSEMBLY)==PINS['trials/111-assembly-source.json'] and
            sha(QA/'preview-check.json')==PREVIEW, 'Different review')
    for label in ('capture','panels','timing'):
        row=spec[label]
        require(sha(ROOT/row['path'])==row['sha256'],'Changed '+label)
    job=read(ROOT/spec['timing']['path'])
    require(job['frames']==spec['frames']==5420 and job['plan']==spec['plan']==sha(P/'plans/111.json')
            and job==edit.rush.review() and not job['shortages'],'Different clock')
    return job



def camera_points(pose):
    points=[]
    detail=('rightPalm','rightWrist') if pose['id']==8 else ('leftWrist','leftHandle','target')
    if pose['view'] in (4,5):
        detail+=('leftElbow','leftShoulder')
    for panel,names in enumerate((('leftPalm','rightPalm'),detail)):
        projected=edit.guide.score.ref.geometry(pose,panel)
        for name in names:
            x,y=(round(v*984/1080) for v in projected[name])
            require(10<=x<974 and 492*panel+10<=y<492*(panel+1)-10,'Outside paired view')
            if (x,y) not in points:
                points.append((x,y))
    return points


def pointer(row):
    shot=row['shot']
    j=row['frame']-{'G1':0,'G2':3831,'G3':5021}[shot]
    start={'G1':9,'G2':6,'G3':16}[shot]
    if j>=start:
        x,y=edit.guide.track(shot,row['sourceIndex'])
        return round(x),round(y-(124 if shot=='G2' else 97)-14*max(0,1-(j-start)/8)**2)


class Tracking:
    def __init__(self,e):
        require(len(e.cues)==44 and e.timeline['frames']==5420,'Different concertina edit')
        self.e=e
        self.seen=set()
        self.used=set()
        self.demo=self.probes=self.game=self.marked=0
        log=edit.f.game(e.plan)
        self.rows={r['frame']:r for r in edit.rush.layout(e.timeline,log)}
        self.slots={}
        self.table=[]
        for rec,pose in zip(e.engine['native'],e.poses,strict=True):
            require(rec['frame']==len(self.table) and all(rec[k]==pose[k] for k in ('id','index','group','view')),
                    'Wrong camera record')
            self.slots.setdefault(rec['id'],[]).append(rec['frame'])
            self.table.append(camera_points(pose))

    def positions(self,c,j):
        n=c['start']+j
        require(n==self.demo+self.game,'Missing or repeated frame')
        if 'sourcePts' in c:
            expected=self.rows[n]
            row=self.e.gameIndex[n]
            require(all(row[k]==v for k,v in expected.items()) and row['sourcePts']==c['sourcePts'][j]
                    and (row['sourcePts'] in self.seen)==bool(row['phase']),'Gameplay phase changed')
            p=pointer(row)
            kind,age=edit.guide.current(self.e.pins['marks'],c['id'],j)
            require(bool(p)==bool(kind),'Wrong arrow timing')
            self.seen.add(row['sourcePts'])
            self.game+=1
            if not p:
                return []
            self.marked+=1
            x,y=p
            return [(x,y-38),(x,y+34)]
        shot,slot,k=c['views'][j]
        require(n not in self.rows and n not in self.e.gameIndex and slot==j and shot==c['shot']
                and self.slots[c['id']][c['clockFrames'][j]]==k,'Wrong native slot')
        self.used.add(k)
        self.demo+=1
        self.probes+=len(self.table[k])
        return self.table[k]

    def finish(self):
        require(self.demo==self.e.timeline['engineFrames']==5214 and self.used==set(range(944))
                and self.game==len(self.e.gameIndex)==206 and len(self.seen)==103 and self.marked==175,
                'Incomplete edit')
        return dict(demo=self.demo,poses=len(self.used),projections=self.probes,gameplay=self.game,
                    uniqueGame=len(self.seen),tracked=self.marked,trace=self.e.engine['trace'],
                    pilotTrace=read(edit.f.film.lock111.PROOF)['trace'])


def extras(e,copy,panel):
    row = e.gameIndex[COVER]
    require(row['shot']=='G1' and row['sourceIndex']==52 and row['sourcePts']==219219
            and pointer(row)==(728,536) and panel.size==(984,984), 'Wrong cover shot')
    cover = Image.new('RGB',(1080,1920),edit.guide.INK)
    cover.paste(panel,(48,758))
    draw = ImageDraw.Draw(cover)
    for title,y,size,colour in zip(edit.TITLE,(582,690),(60,51),(cut.white,cut.gold),strict=True):
        require(cut.text(draw,540,y,title,size,colour,875)>=40, 'Cover title too small')
    path = e.dest/'cover.jpg'
    files = {path.name:picture(path,cover,quality=97,subsampling=0)}
    with Image.open(path) as saved:
        require(saved.size==cover.size and saved.mode=='RGB'
                and mae(np.asarray(saved),np.asarray(cover))<5, 'Cover differs')
    for lang in ('ko','en'):
        for field in ('title','description'):
            file = e.dest/f'{field}.{lang}.txt'
            keep(file,(copy[lang][field]+'\n').encode())
            files[file.name] = sha(file)
    return files


def verify(key):
    copy = metadata()
    path, = ROOT.glob('edition-*/encoded.json')
    require(sha(path)==key and not (path.parent/'decoded.json').exists(), 'Check existing edition')
    with reserve('verify-111'):
        require(sha(path)==key and not (path.parent/'decoded.json').exists(), 'Existing check or other pair')
        job = assembly()
        e = cut.Edition(edit)
        require(path.parent==e.qa==QA and copy['plan']==e.h and job==e.timeline, 'Other edition')
        rec,subs = decode.inputs(e)
        audio = decode.check_sound(e,rec)
        track = Tracking(e)
        checks,images,panel = decode.decode(e,subs,track.positions,COVER)
        coverage = track.finish()
        require(len(images)==88 and len(checks)==len(audio['takes'])==44, 'Incomplete evidence')
        files = dict(rec['files'],**extras(e,copy,panel))
        require(metadata()==copy and sha(path)==key and assembly()==job
                and decode.inputs(e)==(rec,subs) and {f.name for f in e.dest.iterdir()}==set(files)
                and all(sha(e.dest/k)==v for k,v in files.items())
                and all(sha(e.qa/k)==v for k,v in images.items()), 'Postflight changed')
        cut.once(e.qa/'decoded.json',dict(n=111,plan=e.h,frames=rec['frames'],encoded=key,
                 verifier=sha(Path(__file__)),sources=PINS,assembly=sha(ASSEMBLY),files=files,
                 previewReview=sha(e.qa/'preview-check.json'),coverage=coverage,
                 cover=dict(frame=COVER,sourcePts=219219,scale='1/30000',source=copy['gameSource']),
                 images=images,checks=checks,audio=audio,decodedListening=False,fullPlayback=False,
                 localReviewOnly=True,humanApproved=False,publicUseConfirmed=False,registered=False))


if __name__=='__main__':
    if len(sys.argv)==1:
        print(metadata()['ko']['title'], 'Encoded records:',len(list(ROOT.glob('edition-*/encoded.json'))))
    elif sys.argv[1:2]==['--verify'] and len(sys.argv)==3:
        verify(sys.argv[2])
    else:
        raise SystemExit('Omit arguments or use --verify SHA256-of-encoded.json')
