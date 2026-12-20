"""Check the two mine masters against each source presentation time and paired camera trace."""
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

import catalog_decode as decode
import catalog_edit as cut
import edit112 as edit
import encode112 as encode
from series import P, Q, read, reserve, sha, source, v3
from verify103_terms import keep, mae, picture, require

ROOT = edit.ROOT
COPY = encode.COPY
COVER = 106
ASSEMBLY = encode.STUDY
QA = encode.QA
PREVIEW = '77d45abd0cebeaeb3a7db8c34bc3ce5114f2dfcdbc716649403fc32773ef14b6'
PINS = {
    'verify103_terms.py':'f1bc9edae3b77a681ecd22d4e9dea0c461af26354d22fd00ae367dd17eb4db74',
    'catalog_decode.py':'7631512d304d6a9219ba8576b63c76799712cfc0d70d43e1dd4c1be2c173e427',
    'catalog_edit.py':'443e958356e4c817b517ccf3f68af690107cf80737a7c61ee7d8378c0ca13e94',
    'guide112.py':'21330fd5dac4636e51efdff261f68517bb52253869a7f4463d6241f080492f99',
    'score112.py':'60280a556276a9c512d48dbb360749f49c267ea598d0b52faa3d8cc2f9e581a6',
    'edit112.py':'8e08be565fef26686973ea7c9b04c3004991102e810806d83ad43eb4de4d5543',
    'verify112.py':'1079b1416fd442147391651bc6d108c2b318777eab07a2b0d088fc5fa0844e81',
    'pointers112.py':'5dddb47a143727d43a02f01352f9b3d84b647ded9ab0eab0ae4564952d5286bf',
    'encode112.py':'4bcacee706ea96710c9129aa9efdf9623aa388abe8595760cb98cb6cdb5ea0c4',
    'film112.py':'03ad3051e6b0c7d2672cf904a28036a639cbd45084b6a97c41e3521e77452bdd',
    'rush112.py':'50240ae93c10a71040ae324037dd406cf79cd5792846750f33efbb049bc119ed',
    'trials/112-copy-v1.json':encode.COPY_SHA,
    'trials/112-assembly-source.json':encode.STUDY_SHA,
}

def metadata():
    require(__debug__ and all(sha(P/k)==v for k,v in PINS.items()), 'Check sources')
    doc = read(COPY)
    info = edit.f.checked(edit.f.REPORT,edit.f.REPORT_SHA)
    require(doc['n']==112 and doc['reference']=='B62' and doc['localReviewOnly'] is True
            and not any(doc[k] for k in ('approved','uploaded','publicUseConfirmed'))
            and doc['gameSource']==info['source'] and doc['gameEvidence']==info['evidence']
            and doc['observation']==sha(P/'trials/112-observation-v2.json') and doc['music']==sha(cut.M), 'Check local credits')
    music = 'Nimbus — Eveningland / YouTube Audio Library\nhttps://www.youtube.com/watch?v=ZOc84gXN-lg'
    for lang in ('ko','en'):
        require(sha(v3/'output/01'/('description.'+lang+'.txt'))==doc['template'][lang],
                'Description template changed')
        title = doc[lang]['title']
        text = doc[lang]['description']
        require(len(title)<=100 and title.count('#')==5 and text.endswith(music)
                and source('B62')['url'] in text and 'Big Simple' in text
                and 'https://www.youtube.com/watch?v=ytCulODDO9Q' in text, 'Check copy')
    require(doc['ko']['title'].startswith(' '.join(edit.TITLE)+' #'), 'Other title')
    return doc


def assembly():
    spec=read(ASSEMBLY)
    require(sha(ASSEMBLY)==PINS['trials/112-assembly-source.json'] and
            sha(QA/'preview-check.json')==PREVIEW, 'Different review')
    for label in ('capture','panels','timing'):
        row=spec[label]
        require(sha(ROOT/row['path'])==row['sha256'],'Changed '+label)
    job=read(ROOT/spec['timing']['path'])
    require(job['frames']==spec['frames']==6340 and job['plan']==spec['plan']==sha(P/'plans/112.json')
            and job==edit.film.review() and not job['shortages'],'Different clock')
    return job



def camera_points(pair,view):
    points=[]
    for panel,log in enumerate(pair):
        require(log['panel']==panel,'Camera order')
        def add(key,idx=0,dx=0,dy=0):
            x,y=log[key][idx*2:idx*2+2]
            require(0<=x<1080 and 0<=y<540,(key,x,y))
            points.append((round(60+.8*x)+dx,round(60+492*panel+.8*y)+dy))
        kind=log['kind']
        if kind=='work':
            add('tip')
            add('helmet')
        elif kind=='map':
            add('helmet',dy=45)
            for k in range(5):
                x=round(60+.8*log['sections'][k*2])
                points.append((x,590))
        elif kind=='detail':
            if view in (3,4):
                for k in range(3):
                    add('rowXY',k)
            else:
                add('track',dx=79)
        elif kind=='control':
            add('aim',dx=41)
        elif kind=='pair':
            points.append((492,276+492*panel))
        elif kind=='net':
            add('aim')
        else:
            raise ValueError(kind)
    require(len(pair)==2 and len(points)>=2,'Incomplete camera pair')
    return points


def pointer(row):
    k,i=row['window'],row['sourceIndex']
    if k=='G1' and 96<=i<118:
        return 731,182
    if k=='G2a' and 69<=i<95:
        return 335,312
    if k=='G2a' and 128<=i<140:
        return 302,346


class Tracking:
    def __init__(self,e):
        require(len(e.cues)==55 and e.timeline['frames']==6340,'Different mine edit')
        self.e=e
        self.seen=set()
        self.used=set()
        self.demo=self.probes=self.game=self.marked=0
        log=edit.f.game(e.plan)
        self.rows={r['frame']:r for r in edit.rush.layout(e.timeline,log)}
        self.table=[]
        for rec,pose in zip(e.engine['frames'],e.poses,strict=True):
            _,pair=edit.native.read_pair(rec['source'],e.engine['traces'])
            self.table.append(camera_points(pair,pose['view']))

    def positions(self,c,j):
        n=c['start']+j
        require(n==self.demo+self.game,'Missing or repeated frame')
        if 'sourcePts' in c:
            expected=self.rows[n]
            row=self.e.gameIndex[n]
            require(all(row[k]==v for k,v in expected.items()) and row['sourcePts']==c['sourcePts'][j]
                    and (row['sourcePts'] in self.seen)==bool(row['phase']),'Gameplay phase changed')
            self.seen.add(row['sourcePts'])
            self.game+=1
            p=pointer(row)
            if not p:
                return []
            self.marked+=1
            x,y=p
            return [(x,y-38),(x,y+34)]
        shot,slot,k=c['views'][j]
        require(n not in self.rows and n not in self.e.gameIndex and slot==j and shot==c['shot']
                and edit.close.key(self.e.poses[k])==(c['id'],c['clockFrames'][j]),'Wrong native slot')
        self.used.add(k)
        self.demo+=1
        self.probes+=len(self.table[k])
        return self.table[k]

    def finish(self):
        require(self.demo==self.e.timeline['engineFrames']==5728 and self.used==set(range(1547))
                and self.game==len(self.e.gameIndex)==612 and len(self.seen)==306 and self.marked==120,
                'Incomplete edit')
        return dict(demo=self.demo,poses=len(self.used),projections=self.probes,gameplay=self.game,
                    uniqueGame=len(self.seen),tracked=self.marked,trace=self.e.engine['trace'],
                    pilotTrace=self.e.engine['pilotTrace'])


def extras(e,copy,panel):
    row = e.gameIndex[COVER]
    require(row['shot']=='G1' and row['sourceIndex']==108 and row['sourcePts']==6363357
            and pointer(row)==(731,182) and panel.size==(984,984), 'Wrong cover shot')
    cover = Image.new('RGB',(1080,1920),edit.focus.base.INK)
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
    with reserve('verify-112'):
        require(sha(path)==key and not (path.parent/'decoded.json').exists(), 'Existing check or other pair')
        job = assembly()
        e = cut.Edition(edit)
        require(path.parent==e.qa==QA and copy['plan']==e.h and job==e.timeline, 'Other edition')
        rec,subs = decode.inputs(e)
        audio = decode.check_sound(e,rec)
        track = Tracking(e)
        checks,images,panel = decode.decode(e,subs,track.positions,COVER)
        coverage = track.finish()
        require(len(images)==110 and len(checks)==len(audio['takes'])==55, 'Incomplete evidence')
        files = dict(rec['files'],**extras(e,copy,panel))
        require(metadata()==copy and sha(path)==key and assembly()==job
                and decode.inputs(e)==(rec,subs) and {f.name for f in e.dest.iterdir()}==set(files)
                and all(sha(e.dest/k)==v for k,v in files.items())
                and all(sha(e.qa/k)==v for k,v in images.items()), 'Postflight changed')
        cut.once(e.qa/'decoded.json',dict(n=112,plan=e.h,frames=rec['frames'],encoded=key,
                 verifier=sha(Path(__file__)),sources=PINS,assembly=sha(ASSEMBLY),files=files,
                 previewReview=sha(e.qa/'preview-check.json'),coverage=coverage,
                 cover=dict(frame=COVER,sourcePts=6363357,scale='1/30000',source=copy['gameSource']),
                 images=images,checks=checks,audio=audio,decodedListening=False,fullPlayback=False,
                 localReviewOnly=True,humanApproved=False,publicUseConfirmed=False,registered=False))


if __name__=='__main__':
    if len(sys.argv)==1:
        print(metadata()['ko']['title'], 'Encoded records:',len(list(ROOT.glob('edition-*/encoded.json'))))
    elif sys.argv[1:2]==['--verify'] and len(sys.argv)==3:
        verify(sys.argv[2])
    else:
        raise SystemExit('Omit arguments or use --verify SHA256-of-encoded.json')
