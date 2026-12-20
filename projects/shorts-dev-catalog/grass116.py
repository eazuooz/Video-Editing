"""Inspect the two grass windows at native display times, before speech.

The 375 px comparison is for choosing a source. It cannot lock the cut,
set final cue boundaries, approve the script or update the public board.
"""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import sys
import time

from PIL import Image, ImageDraw

import assembly103 as base
import catalog_edit as layout
import revision116 as script
import scene_windows as field
from series import D, O, P, Q, W, guard, read, reserve, sha, store

CLIP='FZysTBC5850'
MOVIE=D/'game'/CLIP/'game.mp4'
ROOT=Q/'116'
PRIORITY=('teaching103','paired103','voice106','assembly106','corrections','observe-pair')
WAIT=W/'grass116-wait.json'
ACTIVE=W/'grass116-worker.json'
PINS={
    'scene_windows.py':'504a5f72bfdb405d8c35fbde2f962dd1bd3e3a6a391d33f966fa1138762c225c',
    'revision116.py':'5f70549d74fa3d162256048fde9c2b5973481e5ed8fcd742b8efb3d0fc597646',
    'catalog_edit.py':'443e958356e4c817b517ccf3f68af690107cf80737a7c61ee7d8378c0ca13e94',
    'assembly103.py':'1a121c663ed631dcb2f2e1484c9874fbfcf85620b80ff728b002312d5c59d0c9',
}
CUTS={'G1':('G1b',104,125,166,1,2),'G2':('G2b',80,111,148,27,28)}
TITLE=('호라이즌 제로 던의 풀밭','물결은 어떻게 만들까?')
FOCUS={'G1':'나무 아래 붉은 풀을 찾아보세요','G2':'가까운 풀과 먼 풀을 비교해 보세요'}
CHUNK=6


def rows(game,window,shot):
    name,first,split,stop,left,right=CUTS[game]
    if (window['candidate']!=name or window['viewport']!=shot['viewport']
            or window['local']!=[first,stop] or window['guardedLocal']!=[first-6,stop+6]
            or window['count']!=stop-first or window['cues']!=[left,right]
            or window['confirmed'] or not window['hold'] or window['clip']!=CLIP):
        raise ValueError('Recheck grass observation')
    pts=shot['pts']
    assert window['pts']==[pts[first],pts[stop]]
    assert window['frames']==[shot['firstFrame']+i for i in (first,stop)]
    assert window['suggestedSplit']==[dict(cue=i,local=[a,b],pts=[pts[a],pts[b]])
                                    for i,a,b in ((left,first,split),(right,split,stop))]
    assert all(pts[i]-pts[i-1]==1001 for i in range(first-5,stop+6))
    return [dict(local=i,pts=pts[i],original=i+shot['firstFrame'],
                 cue=(left if i<split else right) if first<=i<stop else None,
                 full=shot['fullFrameHashes'][i],crop=shot['pixels'][i]) for i in range(first-6,stop+6)]


def prepare():
    field.active(116)
    assert 116 in base.queue.scope_check(read(O/'status.json')) and not base.queue.sibling_exists(116)
    pins=layout.check_sources(116,PINS)
    assert all(pins[k]==v for k,v in PINS.items())
    draft=script.proposal()
    evidence,candidates=field.prepare(116)
    doc=read(Q/draft['candidate'])
    assert sha(Q/draft['candidate'])==draft['framesSha'] and doc['clip']==CLIP
    assert doc['source']==draft['source'] and doc['sourceRehashed'] and not doc['sourceAudio']
    assert doc['clock']['timeBase']==[1,30000]
    cuts={k:field.window(v,doc['clock'],evidence['excluded'])for k,v in candidates.items()}
    field.verify((Q/draft['candidate']).parent,dict(evidence,clock=doc['clock']),cuts)
    used={p.stem for p in (P/'plans').glob('*.json') if CLIP in p.read_text('utf8')}
    assert used=={'032','038','091'}
    selected={name:rows(name,draft['gameCandidates'][name],doc['shots'][spec[0]]) for name,spec in CUTS.items()}
    assert len({r['pts']for seq in selected.values()for r in seq})==154
    captions={str(l['id']):l['ko']for l in draft['lines'] if l['shot'] in FOCUS}
    assert set(captions)=={'1','2','27','28'}
    tag=dict(n=116,source=doc['source'],evidence=doc['evidence'],driver=sha(Path(__file__)),
             draft=script.REV_SHA,clock=[1,30000],prior=draft['framesSha'],inputs=pins,
             clip=CLIP,lines=captions,credit=draft['credit'],study=selected,
             selected=False,voiceTimed=False,humanApproved=False,continuousPlayback=False,
             localReviewOnly=True,publicUseConfirmed=False)
    return ROOT/('grass-'+field.digest(tag)[:16]),tag,doc


def frame(image,viewport,item):
    assert image.size==(1920,1080) and image.mode=='RGB'
    x,y,w,h=viewport
    crop=image.crop((x,y,x+w,y+h))
    if sha256(image.tobytes()).hexdigest()!=item['full'] or sha256(crop.tobytes()).hexdigest()!=item['crop']:
        raise ValueError('Game source pixels differ from the field observation')
    return crop


def compare(image,crop,item,tile):
    # Show all interface prompts and the matching full view. Mark context off the image.
    card=Image.new('RGB',(960,716),'#101d30')
    card.paste(image.resize((560,315),Image.Resampling.LANCZOS),(10,8))
    card.paste(crop.resize((375,375),Image.Resampling.LANCZOS),(102,332))
    if tile is None:
        phone=Image.new('RGB',(1080,1920))
    else:
        phone=layout.captioned(tile)
    phone.paste(crop.resize((984,984),Image.Resampling.LANCZOS),(48,396))
    card.paste(phone.resize((375,667),Image.Resampling.LANCZOS),(578,8))
    info=(f"#{item['local']}   pts {item['pts']}   "+(f"line {item['cue']}" if item['cue'] else 'CONTEXT'))
    ImageDraw.Draw(card).text((577,683),info,fill='#83fbdc' if tile else '#ffcb73')
    return card


def sample(key):
    import av
    folder,tag,doc=prepare()
    assert key==tag['driver'] and not folder.exists()
    with reserve('grass116'):
        assert prepare()==(folder,tag,doc) and sha(MOVIE)==tag['source']
        tiles={int(k):layout.label(TITLE,FOCUS['G1' if int(k)<=2 else 'G2'],s,
                                  pose='puzzled' if k=='2' else None) for k,s in tag['lines'].items()}
        folder.mkdir()
        store(folder/'inputs.json',tag)
        pages={}
        with av.open(str(MOVIE)) as media:
            video=field.stream(media)
            assert video.time_base==Fraction(1,30000)
            video.thread_count=2
            for game,seq in tag['study'].items():
                shot=doc['shots'][CUTS[game][0]]
                media.seek(max(0,seq[0]['pts']-30000),stream=video,backward=True)
                block=dict(before=[r['pts']for r in seq[:6]],pts=[r['pts']for r in seq[6:-6]],
                           after=[r['pts']for r in seq[-6:]])
                decoded=field.checked_frames(media.decode(video),block,video.time_base)
                for j,(item,(offset,f)) in enumerate(zip(seq,decoded,strict=True)):
                    assert j==offset+6 and f.pts==item['pts']
                    image=f.to_image()
                    crop=frame(image,shot['viewport'],item)
                    card=compare(image,crop,item,tiles.get(item['cue']))
                    if j%CHUNK==0:
                        page=Image.new('RGB',(1920,2148),'#101d30')
                    page.paste(card,(960*(j%2),716*(j%CHUNK//2)))
                    if j%CHUNK==CHUNK-1 or j==len(seq)-1:
                        path=folder/f"{game}-{j//CHUNK:02}.jpg"
                        with path.open('xb') as stream:
                            page.save(stream,format='JPEG',quality=96,subsampling=0)
                        pages[path.name]=sha(path)
        assert len(pages)==27 and prepare()==(folder,tag,doc) and sha(MOVIE)==tag['source']
        store(folder/'samples.json',dict(inputs=sha(folder/'inputs.json'),pages=pages,
              decoded=154,inside=130,context=24,reviewed=False,selected=False,voiceTimed=False))
        print(folder,sha(folder/'samples.json'),flush=True)


def once(key):
    folder,tag,_=prepare()
    assert tag['driver']==key and not folder.exists()
    g=guard()
    wait=g.SingleWorker(path=WAIT)
    wait.acquire()
    try:
        while base.permitted(g) and sha(Path(__file__))==key:
            if (not any((W/(name+'-wait.json')).exists() for name in PRIORITY)
                    and base.clear(g)):
                task=g.SingleWorker(path=ACTIVE)
                task.acquire()
                try:
                    if (not g.LEASE.exists() and not any(p!=ACTIVE for p in W.glob('*worker.json'))
                            and not g.busy_reason() and base.permitted(g)):
                        sample(key)
                        return
                finally:
                    task.close()
            time.sleep(24)
    finally:
        wait.close()


if __name__=='__main__':
    if not sys.argv[1:]:
        folder,tag,_=prepare()
        print('Prepared',folder,tag['driver'],folder.exists(),flush=True)
    elif len(sys.argv)==3 and sys.argv[1]=='--once' and sys.argv[2]==sha(Path(__file__)):
        once(sys.argv[2])
    else:
        raise SystemExit('No arguments for inspection, --once with the exact program hash for samples')
