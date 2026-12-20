"""Inspect the decoded Minecraft / attic light pair. Never register a delivery."""
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

import csv
import catalog_decode as decode
import catalog_edit as cut
import focus110 as edit
import film110
import flight110 as flight
import gameview110 as game
import score110
from series import P, Q, W, read, reserve, sha, source, v3
from verify103_terms import keep, mae, picture, require

ROOT = Q/'110'
COPY = P/'trials/110-copy-v1.json'
COVER = 130
PINS = {
    'verify103_terms.py':'f1bc9edae3b77a681ecd22d4e9dea0c461af26354d22fd00ae367dd17eb4db74',
    'catalog_decode.py':'7631512d304d6a9219ba8576b63c76799712cfc0d70d43e1dd4c1be2c173e427',
    'catalog_edit.py':'443e958356e4c817b517ccf3f68af690107cf80737a7c61ee7d8378c0ca13e94',
    'focus110.py':'854c4b707d67597c0d4eed95fe78457c3972f15d8e84034f594ec792302a8d4b',
    'test_focus110.py':'4ed720fc7fa3da045caf8025281123753fa77620a04c8d6750724aca23b5b33f',
    'edit110.py':'3cd38d5de5a493a30ace8deb8c10f519282a17acb6a8a451dfd5491da04abeb2',
    'pilot110_v2.py':'50603cf5da49cf7a26e63dfc4a5db8cfebb79242cc5501af50ed2278168b9248',
    'gameview110.py':'ce86ffdedbce908674f869c637fd49d7c744ad0c7d2d8f7fe4ce8bd993f9e6be',
    'guide110.py':'2dabf8cd57e7a445fdd11e609b7fcfc529877bd9bde0c3626ddfed05e2480f43',
    'trials/110-copy-v1.json':'d8e035f78977b47a42f8d5549920fcee0ec82d0d45166e9e789c6986e1c4227d',
    'trials/110-assembly-source.json':'af55f8d1dba5949c0d04b14456d501fed2fc5b8f5974770a5d8a40e30bd90895',
}
ASSEMBLY = P/'trials/110-assembly-source.json'
QA = ROOT/'edition-a0fc5c045851d3551b41'
PREVIEW = '52b0c68f4165c8de399c6e1e2c63b2fba4baa5509a2ec73340430372de3764c4'

def metadata():
    require(__debug__ and all(sha(P/k)==v for k,v in PINS.items()), 'Check sources')
    doc = read(COPY)
    info = read(flight.STUDY)
    require(doc['n']==110 and doc['reference']=='B58' and doc['localReviewOnly'] is True
            and not any(doc[k] for k in ('approved','uploaded','publicUseConfirmed'))
            and doc['gameSource']==info['source'] and doc['gameEvidence']==info['evidence']
            and doc['observation']==sha(P/'trials/110-observation-v2.json') and doc['music']==sha(cut.M), 'Check local credits')
    music = 'Nimbus — Eveningland / YouTube Audio Library\nhttps://www.youtube.com/watch?v=ZOc84gXN-lg'
    for lang in ('ko','en'):
        require(sha(v3/'output/01'/('description.'+lang+'.txt'))==doc['template'][lang],
                'Description template changed')
        title = doc[lang]['title']
        text = doc[lang]['description']
        require(len(title)<=100 and title.count('#')==5 and text.endswith(music)
                and source('B58')['url'] in text and 'Zyphon' in text
                and 'https://www.youtube.com/watch?v=n-K89JlUang' in text, 'Check copy')
    require(doc['ko']['title'].startswith(' '.join(edit.TITLE)+' #'), 'Other title')
    return doc


def assembly():
    spec=read(ASSEMBLY)
    require(sha(ASSEMBLY)==PINS['trials/110-assembly-source.json'] and
            sha(QA/'preview-check.json')==PREVIEW, 'Different review')
    for label in ('capture','panels','timing'):
        row=spec[label]
        require(sha(ROOT/row['path'])==row['sha256'],'Changed '+label)
    job=read(ROOT/spec['timing']['path'])
    require(job['frames']==spec['frames']==8712 and job['plan']==spec['plan']==sha(P/'plans/110.json')
            and job==flight.reviewed() and not job['shortages'],'Different clock')
    return job


def projections(rows,local,pose):
    # Trace is bottom-up in calibrated scene space. Unity normalizes readback
    # orientation before saving the native square. PNG row zero is at the top.
    require(len(rows)==5 and all(r['flipped']=='1' and int(r['rawY'])==1079-int(r['y'])
                                for r in rows),'Wrong GPU row order')
    film110.attic.match_trace(pose,local,rows)
    def pixel(n):
        return round((n+.5)*984/1080-.5)
    return [(pixel(int(r['x'])),pixel(1079-int(r['y']))) for r in rows]


def gameplay(c,j,row,shot):
    i=c['sourceOffset']+j
    name=c['shot']
    require(row['id']==c['id'] and row['shot']==name and row['frame']==c['start']+j
            and row['sourceIndex']==i and row['sourcePts']==shot['pts'][i]==c['sourcePts'][j],
            'Displaced source frame')
    point=game.focus(name,i)
    require(row['marked'] is (point is not None),'Unexpected sunbeam pointer')
    if point is None:
        return []
    # Both arrows are outside the crop. There is no arrow on the reflection.
    return [point,(37,point[1]),(946,point[1])]


class Tracking:
    def __init__(self,e):
        require(e.timeline['fullFrameLog']==sha(flight.LOG)==flight.LOG_SHA and
                len(e.cues)==59 and e.timeline['frames']==8712,'Different lighting edit')
        self.e=e
        self.shots=read(flight.LOG)['shots']
        traces={}
        for kind,count in [('pilot',108),('new',966)]:
            path=Path(e.engine['folders'][kind])/'trace.csv'
            require(sha(path)==e.engine['traces'][kind],'Changed capture')
            with path.open(encoding='utf-8-sig',newline='') as stream:
                traces[kind]=list(csv.DictReader(stream))
            require(len(traces[kind])==5*count,'Incomplete native probes')
        self.table=[]
        require(len(set(map(tuple,e.engine['origins'])))==1074,'Repeated source identity')
        for (kind,idx),pose in zip(e.engine['origins'],e.poses,strict=True):
            rows=traces[kind][5*idx:5*idx+5]
            self.table.append(projections(rows,idx,pose))
        self.demo=0
        self.used=set()
        self.seen=set()
        self.marked=dict.fromkeys(flight.GAMES,0)

    def positions(self,c,j):
        n=c['start']+j
        require(n==self.demo+len(self.seen),'Repeated or skipped exposure')
        if 'sourcePts' in c:
            row=self.e.gameIndex[n]
            points=gameplay(c,j,row,self.shots[c['shot']])
            require(row['sourcePts'] not in self.seen,'Repeat game exposure')
            self.seen.add(row['sourcePts'])
            self.marked[c['shot']]+=int(bool(points))
            return points
        k=score110.index_at(c,j,self.e.poses)
        require(n not in self.e.gameIndex and c['shot']==f"D{self.e.poses[k]['view']}",'Wrong view')
        self.demo+=1
        self.used.add(k)
        return self.table[k]

    def finish(self):
        require(self.demo==self.e.timeline['engineFrames']==8148
                and self.used==set(range(1074)) and len(self.seen)==len(self.e.gameIndex)==564
                and self.marked==dict(G1=76,G2=151),'Incomplete edit')
        return dict(demo=self.demo,projections=5*self.demo,uniqueProjections=5370,gameplay=len(self.seen),
                    tracked=self.marked,traces=self.e.engine['traces'])


def extras(e,copy,panel):
    row = e.gameIndex[COVER]
    require(row['shot']=='G1' and row['sourceIndex']==130 and row['sourcePts']==342784
            and row['marked'] and panel.size==(984,984), 'Wrong cover shot')
    cover = Image.new('RGB',(1080,1920),game.guide.INK)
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
    with reserve('verify-110'):
        require(sha(path)==key and not (path.parent/'decoded.json').exists(), 'Existing check or other pair')
        job = assembly()
        e = cut.Edition(edit)
        require(path.parent==e.qa==QA and copy['plan']==e.h and job==e.timeline, 'Other edition')
        rec,subs = decode.inputs(e)
        audio = decode.check_sound(e,rec)
        track = Tracking(e)
        checks,images,panel = decode.decode(e,subs,track.positions,COVER)
        coverage = track.finish()
        require(len(images)==118 and len(checks)==len(audio['takes'])==59, 'Incomplete evidence')
        files = dict(rec['files'],**extras(e,copy,panel))
        require(metadata()==copy and sha(path)==key and assembly()==job
                and decode.inputs(e)==(rec,subs) and {f.name for f in e.dest.iterdir()}==set(files)
                and all(sha(e.dest/k)==v for k,v in files.items())
                and all(sha(e.qa/k)==v for k,v in images.items()), 'Postflight changed')
        cut.once(e.qa/'decoded.json',dict(n=110,plan=e.h,frames=rec['frames'],encoded=key,
                 verifier=sha(Path(__file__)),sources=PINS,assembly=sha(ASSEMBLY),files=files,
                 previewReview=sha(e.qa/'preview-check.json'),coverage=coverage,
                 cover=dict(frame=COVER,sourcePts=342784,scale='1/15360',source=copy['gameSource']),
                 images=images,checks=checks,audio=audio,decodedListening=False,fullPlayback=False,
                 localReviewOnly=True,humanApproved=False,publicUseConfirmed=False,registered=False))


if __name__=='__main__':
    if len(sys.argv)==1:
        print(metadata()['ko']['title'], 'Encoded records:',len(list(ROOT.glob('edition-*/encoded.json'))))
    elif sys.argv[1:2]==['--verify'] and len(sys.argv)==3:
        verify(sys.argv[2])
    else:
        raise SystemExit('Omit arguments or use --verify SHA256-of-encoded.json')
