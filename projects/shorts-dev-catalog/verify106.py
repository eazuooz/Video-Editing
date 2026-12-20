"""Inspect the decoded ARC Raiders / recovery lab pair. Never register a delivery."""
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

import assembly106
import catalog_decode as decode
import catalog_edit as cut
import focus106 as edit
import film106
import flight106 as flight
import gameview106 as game
import guide106 as guide
import score106
from series import P, Q, W, read, reserve, sha, source, v3
from verify103_terms import keep, mae, picture, require

ROOT = Q/'106'
COPY = P/'trials/106-copy-v1.json'
COVER = 130
PINS = {
    'verify103_terms.py':'f1bc9edae3b77a681ecd22d4e9dea0c461af26354d22fd00ae367dd17eb4db74',
    'catalog_decode.py':'7631512d304d6a9219ba8576b63c76799712cfc0d70d43e1dd4c1be2c173e427',
    'catalog_edit.py':'443e958356e4c817b517ccf3f68af690107cf80737a7c61ee7d8378c0ca13e94',
    'focus106.py':'5e238373367447355c2beefe6b26b96298dd884bcb35be52298658bd25dba950',
    'test_focus106.py':'35ec9bdf6ad10893b80dd20571fb52d977ab5d753766e5c6443e3b5a0e6aff6c',
    'edit106.py':'b41a08fad41f1c47d2fa992a52a46cf95d3c9d25609507ef03f5efa9c918f400',
    'assembly106.py':'92e79bd8c706b6917f858e55220f5e86e2785c9f9bf592f090d3bba89ac7ef14',
    'trials/106-copy-v1.json':'148a8800a174200a126087989591b67ad2d2e6cd728fe57cd6949420fb93cfe1',
}


def metadata():
    require(__debug__ and all(sha(P/k)==v for k,v in PINS.items()), 'Check sources')
    doc = read(COPY)
    info = game.evidence()
    require(doc['n']==106 and doc['reference']=='B52' and doc['localReviewOnly'] is True
            and not any(doc[k] for k in ('approved','uploaded','publicUseConfirmed'))
            and doc['gameSource']==info['source'] and doc['gameEvidence']==info['acquisition']
            and doc['observation']==info['study'] and doc['music']==sha(cut.M), 'Check local credits')
    music = 'Nimbus — Eveningland / YouTube Audio Library\nhttps://www.youtube.com/watch?v=ZOc84gXN-lg'
    for lang in ('ko','en'):
        require(sha(v3/'output/01'/('description.'+lang+'.txt'))==doc['template'][lang],
                'Description template changed')
        title = doc[lang]['title']
        text = doc[lang]['description']
        require(len(title)<=100 and title.count('#')==5 and text.endswith(music)
                and source('B52')['url'] in text and 'Jack Brilla' in text
                and 'https://www.youtube.com/watch?v=uTkS3WUUzvs' in text, 'Check copy')
    require(doc['ko']['title'].startswith(' '.join(edit.TITLE)+' #'), 'Other title')
    return doc


def projections(rows,index,pose):
    points = []
    for panel,row in enumerate(rows):
        require(panel<2 and len(row)==11 and [int(x) for x in row[:5]]==
                [index,pose['id'],pose['view'],pose['tick'],panel], 'Out of order camera')
        for k in (5,7,9):
            x,y = float(row[k]),float(row[k+1])-540*panel
            require(12<=x<=1068 and 12<=y<=528, 'Outside native camera')
            points.append((round(60+.8*(x+.5)-.5),round(60+492*panel+.8*(y+.5)-.5)))
    require(len(points)==6, 'Both camera projections required')
    return points


def gameplay(c,j,row,shot):
    i = c['sourceOffset']+j
    name = c['shot']
    require(row['id']==c['id'] and row['shot']==name and row['frame']==c['start']+j
            and row['sourceIndex']==i and row['sourcePts']==shot['pts'][i]==c['sourcePts'][j],
            'Displaced ARC frame')
    point = game.focus(name,shot,i)
    require(row['marked'] is (point is not None), 'Unexpected leg pointer')
    if point is None:
        return []
    x,y = point
    # Sample the leg bend and both arrows in their own coordinate system.
    return [point,(37 if name=='G1' else 946,y),(x,946)]


class Tracking:
    def __init__(self,e):
        flight.validate(e.cues)
        require(e.timeline['fullFrameLog']==sha(flight.LOG)==flight.LOG_SHA
                and len(e.cues)==62 and e.timeline['frames']<=10800, 'Clock changed')
        self.e = e
        self.shots = read(flight.LOG)['shots']
        trace,edge,self.table = film106.trace_rows(Path(e.engine['folder']),e.poses)
        require(trace==e.engine['trace'] and edge==e.engine['minEdge'], 'Camera mismatch')
        self.demo = 0
        self.seen = set()
        self.marked = dict.fromkeys(flight.GAMES,0)

    def positions(self,c,j):
        n = c['start']+j
        require(n==self.demo+len(self.seen), 'Repeated or skipped exposure')
        if 'sourcePts' in c:
            row = self.e.gameIndex[n]
            points = gameplay(c,j,row,self.shots[c['shot']])
            require(row['sourcePts'] not in self.seen, 'Repeated gameplay')
            self.seen.add(row['sourcePts'])
            self.marked[c['shot']] += int(bool(points))
            return points
        k = self.demo
        require(c['views'][j]==[c['shot'],j,k] and c['clockFrames'][j]==j
                and n not in self.e.gameIndex, 'Shifted demonstration')
        pose = self.e.poses[k]
        require(pose==score106.pose(c['id'],j,c['count']-1)
                and c['shot']==f"D{pose['view']}", 'Wrong simulation state')
        self.demo += 1
        return projections(self.table[2*k:2*k+2],k,pose)

    def finish(self):
        require(self.demo==len(self.e.poses)==self.e.timeline['engineFrames']
                and len(self.seen)==len(self.e.gameIndex)==762
                and self.marked==dict(G1=104,G2=0,G3=84), 'Incomplete clock')
        return dict(demo=self.demo, projections=6*self.demo, gameplay=len(self.seen),
                    tracked=self.marked, trace=self.e.engine['trace'])


def extras(e,copy,panel):
    row = e.gameIndex[COVER]
    require(row['shot']=='G1' and row['sourceIndex']==130 and row['sourcePts']==67985
            and row['marked'] and panel.size==(984,984), 'Wrong cover shot')
    cover = Image.new('RGB',(1080,1920),guide.INK)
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
    with reserve('verify-106'):
        require(sha(path)==key and not (path.parent/'decoded.json').exists(), 'Existing check or other pair')
        assembly = sha(assembly106.SOURCE)
        job = assembly106.checked(assembly)
        e = cut.Edition(edit)
        import revised106
        require(path.parent==e.qa and copy['plan']==revised106.pickup.PLAN
                and e.h==revised106.revised_plan() and job==e.timeline, 'Other edition')
        rec,subs = decode.inputs(e)
        audio = decode.check_sound(e,rec)
        track = Tracking(e)
        checks,images,panel = decode.decode(e,subs,track.positions,COVER)
        coverage = track.finish()
        require(len(images)==124 and len(checks)==len(audio['takes'])==62, 'Incomplete evidence')
        files = dict(rec['files'],**extras(e,copy,panel))
        require(metadata()==copy and sha(path)==key and sha(assembly106.SOURCE)==assembly
                and decode.inputs(e)==(rec,subs) and {f.name for f in e.dest.iterdir()}==set(files)
                and all(sha(e.dest/k)==v for k,v in files.items())
                and all(sha(e.qa/k)==v for k,v in images.items()), 'Postflight changed')
        cut.once(e.qa/'decoded.json',dict(n=106,plan=e.h,frames=rec['frames'],encoded=key,
                 verifier=sha(Path(__file__)),sources=PINS,assembly=assembly,files=files,
                 previewReview=sha(e.qa/'preview-check.json'),coverage=coverage,
                 cover=dict(frame=COVER,sourcePts=67985,scale='1/1000',source=copy['gameSource']),
                 images=images,checks=checks,audio=audio,decodedListening=False,fullPlayback=False,
                 localReviewOnly=True,humanApproved=False,publicUseConfirmed=False,registered=False))


if __name__=='__main__':
    if len(sys.argv)==1:
        print(metadata()['ko']['title'], 'Encoded records:',len(list(ROOT.glob('edition-*/encoded.json'))))
    elif sys.argv[1:2]==['--verify'] and len(sys.argv)==3:
        verify(sys.argv[2])
    else:
        raise SystemExit('Omit arguments or use --verify SHA256-of-encoded.json')
