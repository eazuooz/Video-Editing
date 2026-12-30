"""Observe the silent source ranges for the revised lessons. No publication or production claims."""
from pathlib import Path
import os
import sys

import scene_windows as field
from production_scope import excluded
from series import D, P, Q, O, W, R, read, sha, disk, reserve, guard
from scene_windows import require

DRAFT = {115:'df1d49c3f4bb4d57876266fbb841b42b631f7cb9124f0c2467391a396f683b6f',
         116:'34f03cb451cc040523f9da598018780076de35885b8d3ea603954e5593cb02a2'}
INPUTS = {
    'o0JQ-m8RcEk':(115,'f5c5a0cb1cae90907efd9af9b46965989aa1ad3b3313998f9ee6f553c78abb78'),
    'IQ_9Ii45Ngg':(115,'251cae5f201396fc461036c4878ddfa012d0b6482cec4e48b903bb9f4d474d96'),
    't2t-ZSt5LYY':(116,'b665fa830f0e0381b694e74b3facada589667adfffcd1e4386583105ed86c2a2')}
METHOD = '504a5f72bfdb405d8c35fbde2f962dd1bd3e3a6a391d33f966fa1138762c225c'
REVIEW = P/'trials/sibling-115-116-story-review-v1.json'
QUEUE = 'f6396ff16ff58dbf4564c7ef9633d287e16212b883302c3c936519c8bb75ac8e'


def view(row):
    """Keep the original subject in a 1080 square, with no resize or extra edge crop."""
    x,y,w,h=row['previousCrop'] if 'previousCrop' in row else row['oldCrop']
    left=min(840,max(0,x+w//2-540))
    require(0<=left<=x<x+w<=left+1080 and 0<=y<y+h<=1080,'Subject outside crop')
    start,end=row['sourceSec']
    # Add a full second at either end for speech fit and the surrounding action.
    return dict(cues=row['cues'],viewport=[left,0,1080,1080],start=round(start-1,6),end=round(end+1,6),
                original=[start,end],note=row.get('observation') or row['observe'],confirmed=False)


def prepare(clip):
    disk()
    n,ev=INPUTS[clip]
    path=P/f'drafts/{n}-revision-20261230.json'
    require(sha(P/'queue.json')==QUEUE and sha(path)==DRAFT[n] and sha(P/'scene_windows.py')==METHOD
            and sha(REVIEW)=='09239d42a609e022fd0e45fa3dc9e3697a443465ca951932fb3b3c38fb84da4f','Recheck lesson and method')
    plan=read(path)
    require(n in read(O/'status.json')['remaining'] and n not in excluded() and n in read(REVIEW)['scope']
            and plan['n']==n and not plan['scriptLocked'] and plan['localReviewOnly']
            and not any(p.exists() for p in (O/str(n),P/f'plans/{n}.json',P/f'delivery/{n}.json')),
            'Expect only an unregistered proposed revision')
    root=D/'game'/clip
    require(root.resolve()==D.resolve()/'game'/clip and sha(root/'evidence.json')==ev,'Recheck footage')
    e=read(root/'evidence.json')
    require(e['id']==clip and e['name']=='game.mp4' and e['silentVideoOnly'] and e['localReviewOnly']
            and not e['publicUseConfirmed'] and 'Creative Commons Attribution' in e['license']
            and (root/e['name']).resolve()==root.resolve()/e['name'],'Changed scope or source')
    requests={s:dict(view(r),shot=s) for s,r in plan['gameCandidates'].items() if r['clip']==clip}
    for k,item in requests.items():
        require(item['cues']==[x['id'] for x in plan['lines'] if x['shot']==k]
                and item['note'] and 0<=item['start']<item['end']<float(e['probe']['format']['duration']),
                'Check cue order and bounds')
    require(requests and not any(clip in f.read_text(encoding='utf-8-sig')
            for base in (P,P.parent/'shorts-dev-claude') for f in (base/'plans').glob('*.json')
            if f.stem!=str(n)), 'Empty or shared game, recheck prior ranges')
    return dict(n=n,clip=clip,draft=DRAFT[n],review=sha(REVIEW),requests=requests,
                driver=sha(Path(__file__)),method=METHOD,evidence=ev,source=e['sha256'],
                credit={k:e[k] for k in ('author','url','title','license')},dimensions=[1920,1080],
                sourceAudio=False,guardFrames=field.GUARD,**field.FLAGS)


def active(g):
    require(not (W/'remaining98.stop').exists() and not (R/'unity/VideoEditing/Temp/UnityLockfile').exists()
            and not any(p.name!='worker.json' for p in W.glob('*worker.json')) and not any(W.glob('*-wait.json'))
            and not (W/'verify113-follow.json').exists() and not (W/'continue-corners130.json').exists(),
            'Stop, prior job or editor')
    for p in W.glob('*-session.json'):
        r=read(p)
        require(g.ours(r) and not g.alive(r) and not g.alive(r.get('child')),'Session active')
    for p in (W/'worker.json',g.LEASE):
        r=read(p)
        require(g.ours(r) and r['pid']==os.getpid() and g.alive(r),'Lost ownership')
    require(not g.busy_reason(own_token=read(g.LEASE)['token']),'Resource changed')


def extract(clip,key):
    import av
    info=prepare(clip)
    require(field.digest(info)==key,'Check proposal')
    folder=Q/str(info['n'])/('revision-source-'+clip+'-'+key[:16])
    require(folder.resolve()==D.resolve()/'review'/str(info['n'])/folder.name,'Changed evidence path')
    source=D/'game'/clip/'game.mp4'
    require(sha(source)==info['source'],'Source changed')
    g=guard()
    with reserve('revision-source-'+clip):
        active(g)
        require(prepare(clip)==info,'Updated proposal')
        with av.open(str(source)) as media:
            v=field.stream(media)
            clock=field.clock([p.pts for p in media.demux(v) if p.size],v.time_base,v.start_time)
        cuts={}
        for key0,row in info['requests'].items():
            cuts[key0]=field.window(row,clock,cuts.values())
        info.update(clock=clock,sourceRehashed=True,decoded=True)
        folder.mkdir(exist_ok=True)
        dest=folder/'frames.json'
        if not dest.exists():
            shots={}
            for name,cut in cuts.items():
                active(g)
                part=folder/(name+'.json')
                if not part.exists():
                    with av.open(str(source)) as media:
                        shot=field.inspect(media,field.stream(media),name,cut,folder)
                    save_new(part,shot)
                shots[name]=read(part)
                require(all(shots[name][k]==v for k,v in cut.items()),'Source range changed')
                require(all(sha(folder/shots[name][fieldname])==shots[name][pin]
                            for fieldname,pin in field.SHEETS),'Sheet changed')
            active(g)
            save_new(dest,dict(info,shots=shots,shotsSha=field.digest(shots)))
        field.verify(folder,info,cuts)
        print(clip,sha(dest),{k:len(v['pts']) for k,v in cuts.items()})


def save_new(path,item):
    import json
    with path.open('xb') as output:
        output.write((json.dumps(item,ensure_ascii=False,allow_nan=False)+'\n').encode())


if __name__=='__main__':
    if len(sys.argv)==1:
        for clip in INPUTS:
            if not (D/'game'/clip/'evidence.json').exists():
                print('Pending verified copy',clip)
                continue
            info=prepare(clip)
            print(clip,field.digest(info),list(info['requests']))
    elif len(sys.argv)==4 and sys.argv[1]=='--observe':
        extract(*sys.argv[2:])
    else:
        raise SystemExit('Read-only by default or --observe clip proposal-digest')
