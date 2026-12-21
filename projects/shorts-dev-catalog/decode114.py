"""Check the two tank masters against each source presentation time and paired camera trace."""
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

import catalog_decode as decode
import catalog_edit as cut
import edit114 as edit
import encode114 as encode
from series import P, Q, read, reserve, sha, source, v3
from verify103_terms import keep, mae, picture, require

ROOT = edit.ROOT
COPY = encode.COPY
COVER = 26
ASSEMBLY = encode.STUDY
QA = encode.QA
PREVIEW = 'e30873451ee1f852c7756357545234fb29a42429931fbadb22bcecce605a85f0'
PINS = {
    'verify103_terms.py':'f1bc9edae3b77a681ecd22d4e9dea0c461af26354d22fd00ae367dd17eb4db74',
    'catalog_decode.py':'7631512d304d6a9219ba8576b63c76799712cfc0d70d43e1dd4c1be2c173e427',
    'catalog_edit.py':'443e958356e4c817b517ccf3f68af690107cf80737a7c61ee7d8378c0ca13e94',
    'guide114.py':'a2049390db0b3b653f4b1d75b4b6f2ce00c3e565c57bffd92e86567a754eba20',
    'edit114.py':'5c0be113853cb22e852e9186ee225eda031d54d7a2332a9f88530dea4c2b8237',
    'labels114.py':'f111f4d73ec24a815c6efc442d7c5b2dbd444781a9925b492ccb2feef51a831d',
    'rush114.py':'f3e69ef399475aebe83ce9db459f0f0bbcb66ed76aff4ed8b5436f6ef29b561e',
    'encode114.py':'9bca0408f0b1a4b0c27c912bedf43a14131bbc45d66cb021f82b99cb865afa80',
    'clock114.py':'0eb64935f514e23c050ac4270737f5459a9c3f6313578b72b065a903f7530fab',
    'readback114.py':'4dc55f79fde6709c9b4c4079f2f0bae9fcc5d6b440de4955f3893334eaa09cf2',
    'tankview114.py':'8b6a8ecd79ed23ed2d134dcb2c5479e421065d667a844765b21df464f4b64227',
    'shell114.py':'a4100ace4f91622f94c566296c929ddc8b22bb009939e6fe73fac1808b60fad5',
    'trials/114-observation-v3.json':'7bb0a1df1cb26990b21c4fbff67bcfec05af97eff6cc45b5e1a3ef2e85aa1447',
    'trials/114-copy-v1.json':encode.COPY_SHA,
    'trials/114-assembly-source.json':encode.STUDY_SHA,
}

def metadata():
    require(__debug__ and all(sha(P/k)==v for k,v in PINS.items()), 'Check sources')
    doc = read(COPY)
    info = edit.clock.source.pinned(edit.clock.source.REVIEW,edit.clock.source.REVIEW_SHA)
    require(doc['n']==114 and doc['reference']=='B65' and doc['localReviewOnly'] is True
            and not any(doc[k] for k in ('approved','uploaded','publicUseConfirmed'))
            and doc['gameSource']==info['source'] and doc['gameEvidence']==info['evidence']
            and doc['observation']==sha(P/'trials/114-observation-v3.json') and doc['music']==sha(cut.M), 'Check local credits')
    music = 'Nimbus — Eveningland / YouTube Audio Library\nhttps://www.youtube.com/watch?v=ZOc84gXN-lg'
    for lang in ('ko','en'):
        require(sha(v3/'output/01'/('description.'+lang+'.txt'))==doc['template'][lang],
                'Description template changed')
        title = doc[lang]['title']
        text = doc[lang]['description']
        require(len(title)<=100 and title.count('#')==5 and text.endswith(music)
                and source('B65')['url'] in text and 'UniteTheClans' in text
                and 'https://www.youtube.com/watch?v=_S_tG_8bMTA' in text, 'Check copy')
    require(doc['ko']['title'].startswith(', '.join(edit.TITLE)+' #'), 'Other title')
    return doc


def assembly():
    spec=read(ASSEMBLY)
    require(sha(ASSEMBLY)==PINS['trials/114-assembly-source.json'] and
            sha(QA/'preview-check.json')==PREVIEW, 'Different review')
    for label in ('capture','panels','timing'):
        row=spec[label]
        require(sha(ROOT/row['path'])==row['sha256'],'Changed '+label)
    job=read(ROOT/spec['timing']['path'])
    require(job['frames']==spec['frames']==6005 and job['plan']==spec['plan']==sha(P/'plans/114.json')
            and job==edit.clock.build(*edit.clock.recordings())[0] and not job['shortages'],'Different clock')
    return dict(job,score='tank114-combined-'+job['scoreSha'][:16]+'.jsonl')



def camera_points(pose,pair):
    require(len(pair)==2,'Expected upper and lower traces')
    points=[]
    for j,log in enumerate(pair):
        require(log['panel']==j and all(log[k]==pose[k]for k in ('id','tick','view')),
                'Panel clock changed')
        before=len(points)
        for name in ('pictureXY','centreXY','switchXY','lampXY','surfaceXY'):
            a,b=log[name]
            # The lower camera can intentionally exclude the lamp or the surface.
            if not (15<=a<=1065 and 15<=b<=525):
                require(j==1,'Missing wide-view control')
                continue
            p=(round(60+a*.8),round(60+492*j+b*.8))
            if p not in points:
                points.append(p)
        require(len(points)>before,'Empty projection list')
    return points


def pointer(row):
    lo,hi=edit.rush.RINGS[row['shot']]
    require((lo<=row['sourceIndex']<hi)==(row['point'] is not None),'Wrong ring interval')
    if row['point'] is not None:
        l,t,r,b=edit.rush.tip.VIEWS[row['shot']]
        x,y=row['point']
        p=round((x+.5-l)*984/(r-l)-.5),590+round((y+.5-t)*394/(b-t)-.5)
        require(55<=p[0]<929 and 645<=p[1]<929,'Ring clipped')
        return p


class Tracking:
    def __init__(self,e):
        require(len(e.cues)==47 and e.timeline['frames']==6005,'Different tank edit')
        self.e=e
        self.seen=set()
        self.used=set()
        self.demo=self.probes=self.game=self.marked=0
        report=edit.clock.source.pinned(edit.CAPTURE,edit.CAPTURE_SHA)
        self.rows={r['frame']:r for r in edit.rush.prepare()[3]}
        self.table=[]
        self.slots={}
        for rec,pose,(_,_,pair) in zip(report['probes'],e.poses,e.engine,strict=True):
            require(rec['index']==len(self.table) and all(rec[k]==pose[k] for k in ('id','tick','view')),
                    'Wrong camera record')
            key=rec['id'],rec['tick']
            require(key not in self.slots,'Pose repeated')
            self.slots[key]=rec['index']
            self.table.append(camera_points(pose,pair))

    def positions(self,c,j):
        n=c['start']+j
        require(n==self.demo+self.game,'Missing or repeated frame')
        if 'sourcePts' in c:
            expected=self.rows[n]
            row=self.e.gameIndex[n]
            require(all(row[k]==v for k,v in expected.items()) and row['sourcePts']==c['sourcePts'][j]
                    and (row['sourcePts'] in self.seen)==bool(row['phase']),'Gameplay phase changed')
            p=pointer(row)
            self.seen.add(row['sourcePts'])
            self.game+=1
            if p is None:
                return []
            self.marked+=1
            x,y=p
            return [p,(x-47,y),(x,y-47),(x+47,y)]
        shot,slot,k=c['views'][j]
        require(n not in self.rows and n not in self.e.gameIndex and slot==j and shot==c['shot']
                and self.slots[c['id'],c['clockFrames'][j]]==k,'Wrong native slot')
        self.used.add(k)
        self.demo+=1
        self.probes+=len(self.table[k])
        return self.table[k]

    def finish(self):
        require(self.demo==self.e.timeline['engineFrames']==5685 and self.used==set(range(1663))
                and self.game==len(self.e.gameIndex)==320 and len(self.seen)==160 and self.marked==180,
                'Incomplete edit')
        return dict(demo=self.demo,poses=len(self.used),projections=self.probes,gameplay=self.game,
                    uniqueGame=len(self.seen),tracked=self.marked,trace=edit.CAPTURE_SHA,
                    signReview=self.e.pins['signs'])


def extras(e,copy,panel):
    row = e.gameIndex[COVER]
    require(row['shot']=='G1' and row['sourceIndex']==37 and row['sourcePts']==96228132
            and pointer(row)==(651,906) and panel.size==(984,984), 'Wrong cover shot')
    cover = Image.new('RGB',(1080,1920),edit.labels.INK)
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
    with reserve('verify-114'):
        require(sha(path)==key and not (path.parent/'decoded.json').exists(), 'Existing check or other pair')
        job = assembly()
        e = cut.Edition(edit)
        require(path.parent==e.qa==QA and copy['plan']==e.h and job==e.timeline, 'Other edition')
        rec,subs = decode.inputs(e)
        audio = decode.check_sound(e,rec)
        track = Tracking(e)
        checks,images,panel = decode.decode(e,subs,track.positions,COVER)
        coverage = track.finish()
        require(len(images)==94 and len(checks)==len(audio['takes'])==47, 'Incomplete evidence')
        files = dict(rec['files'],**extras(e,copy,panel))
        require(metadata()==copy and sha(path)==key and assembly()==job
                and decode.inputs(e)==(rec,subs) and {f.name for f in e.dest.iterdir()}==set(files)
                and all(sha(e.dest/k)==v for k,v in files.items())
                and all(sha(e.qa/k)==v for k,v in images.items()), 'Postflight changed')
        cut.once(e.qa/'decoded.json',dict(n=114,plan=e.h,frames=rec['frames'],encoded=key,
                 verifier=sha(Path(__file__)),sources=PINS,assembly=sha(ASSEMBLY),files=files,
                 previewReview=sha(e.qa/'preview-check.json'),coverage=coverage,
                 cover=dict(frame=COVER,sourcePts=96228132,scale='1/90000',source=copy['gameSource']),
                 images=images,checks=checks,audio=audio,decodedListening=False,fullPlayback=False,
                 localReviewOnly=True,humanApproved=False,publicUseConfirmed=False,registered=False))


if __name__=='__main__':
    if len(sys.argv)==1:
        print(metadata()['ko']['title'], 'Encoded records:',len(list(ROOT.glob('edition-*/encoded.json'))))
    elif sys.argv[1:2]==['--verify'] and len(sys.argv)==3:
        verify(sys.argv[2])
    else:
        raise SystemExit('Omit arguments or use --verify SHA256-of-encoded.json')
