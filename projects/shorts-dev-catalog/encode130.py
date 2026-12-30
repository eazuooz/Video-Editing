"""Encode the two private CS2 masters on one shared frame clock."""
import subprocess
import sys
from pathlib import Path
import assembly130 as a
from assembly130 import P, W, read, sha, edit, digest, require, encode
import reveal130 as reveal
REVISION='5baeadd11f1f0030d9574c43534363307d53018b965094f61133be92c129a2d4'

PIN='4b7b765fd71420889ae1936b6338abf0250544f886b0948380ed81ee5d7c1db7'
NOTES=P/'trials/130-preview-review-v1.json'
REVIEW='4783ab84a297b890c7d7adbad8d5159ced91e35065f1b5ab3e74d23f2cf524af'
FILES={'ko.srt','en.srt','clean.mp4','captioned.mp4'}


def inspect(b):
    pin,meta,j,rows,pcm,q,media,d=b
    a.verify(b)
    study=read(NOTES)
    pr=q/'preview'
    proof,more=read(pr/'proof.json'),read(pr/'anchors.json')
    require(sha(NOTES)==REVIEW and pin==study['edition']==proof['pin']==PIN and
            study['levels']==sha(q/'levels.json')==proof['levels'] and
            sha(pr/'proof.json')==study['preview']==more['proof'] and
            study['anchors']==sha(pr/'anchors.json') and more['sheet']==sha(pr/'anchors.png') and
            list(map(int,more['images']))==study['extra'] and
            not study['holds'] and not study['humanApproved'] and study['localReviewOnly'] and
            [x['n'] for x in proof['frames']]==a.samples(j) and
            all(Path(k).name==k and sha(pr/k)==v for k,v in proof['sheets'].items()),'Changed screen study')
    require(sha(q/'timeline.json')==meta['clock'] and sha(q/'audit.json')==j['audit'] and
            sha(q/'selected.json')==j['voice'] and sha(q/'inputs.json')==pin and
            all(sha(q/(t['id']+'-words.json'))==t['asrSha'] for t in read(q/'audit.json')['items']),
            'Changed take decisions')
    revision=read(q/'reveal.json')
    sub,en=reveal.subtitles(j)
    require(sha(q/'reveal.json')==REVISION and revision['source']==sha(P/'reveal130.py')
            and revision['inputs']==pin and revision['sheet']==sha(q/'reveal.png')
            and sha(q/'final-subtitles.json')==revision['subtitles']==digest(encode(sub))
            and sha(q/'final-english.json')==revision['english']==digest(encode(en))
            and [x['n'] for x in revision['frames']]==reveal.revised(j),'Recheck revised labels')
    return {**{x['n']:x['rgb'] for x in proof['frames']},**{int(k):v for k,v in more['images'].items()},
            **{x['n']:x['rgb'] for x in revision['frames']}}


def stacks(j,rows,reel,preview):
    n=0
    previous=None
    for c in j['cues']:
        require(n==c['start'],'Shifted scene')
        for _ in range(c['count']):
            sig=reveal.key(c,n,rows)
            if sig!=previous:
                stack=reveal.pair(reel,c,n,rows)
                previous=sig
            if n in preview:
                require(digest(edit.captioned(stack).tobytes())==preview[n],f'Different preview at {n}')
            yield n,c,stack
            n+=1
    require(j['frames']==n,'Truncated edit')


def checked(b):
    pin,meta,j,rows,pcm,q,media,d=b
    inspect(b)
    rec=read(q/'encoded.json')
    require(rec['n']==130 and rec['plan']==j['plan'] and rec['inputs']==pin and rec['preview']==REVIEW
            and rec['source']==sha(Path(__file__)) and rec['levels']==sha(q/'levels.json') and
            rec['frames']==j['frames'] and rec['samples48']==j['samples48']
            and rec['dest']==d.as_posix() and rec['localReviewOnly'] and not rec['humanApproved']
            and set(rec['files'])==FILES and all(sha(d/k)==v for k,v in rec['files'].items()),
            'Verify encoded masters')
    for lang in ('ko','en'):
        require((d/(lang+'.srt')).read_bytes()==edit.sidecar(reveal.subtitles(j)[0],lang).encode(),'Caption change')
    levels=read(q/'levels.json')
    require(rec['masterPackets']==levels['masterPackets'],'Wrong audio')
    edit.check_pair(levels['final'],rec['masterPackets'],rec['audio'])
    return rec


def make(b):
    pin,meta,j,rows,pcm,q,media,d=b
    preview=inspect(b)
    start=q/'encode-start.json'
    def fresh():
        require(not d.exists() and not start.exists() and not (q/'encoded.json').exists() and
                not (q/'decoded.json').exists() and d.resolve()==W.resolve()/d.name,'Existing output or worker')
    fresh()
    with a.resource('encode-130'),a.editor(j,rows) as (reel,reader):
        g,lock=a.owned('encode-130')
        ticket=g.SingleWorker(path=W/'encode130-session.json')
        ticket.acquire()
        try:
            fresh()
            require(a.inputs()[0]==pin and inspect(b)==preview and
                    not g.busy_reason(own_token=lock['token']),'Check owner or inputs')
            args=edit.encode_args(d,media/'master.m4a')
            edit.once(start,dict(inputs=pin,preview=REVIEW,source=sha(Path(__file__)),args=args))
            d.mkdir()
            for lang in ('ko','en'):
                with (d/(lang+'.srt')).open('xb') as f:
                    f.write(edit.sidecar(reveal.subtitles(j)[0],lang).encode())
            runs=0
            last=None
            with subprocess.Popen(args,stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW) as out:
                try:
                    ticket.update(child=g.identity(out.pid))
                    for n,c,frame in stacks(j,rows,reel,preview):
                        if n%600==0:
                            a.owned('encode-130')
                            print(n,c['id'],c['shot'],flush=True)
                        if frame is not last:
                            pixels=frame.tobytes()
                            last=frame
                            runs+=1
                        require(out.stdin.write(pixels)==1080*2160*3,'Short frame')
                finally:
                    out.stdin.close()
                require(out.wait()==0,'Encoding failed')
            require(len(reader.seen)==j['gameFrames'],'Not all three contiguous sources used')
            levels=read(q/'levels.json')
            audio={k:dict(packets=edit.audio_hash(d/(k+'.mp4')),levels=edit.measure(d/(k+'.mp4')))
                   for k in edit.VARIANTS}
            edit.check_pair(levels['final'],levels['masterPackets'],audio)
            require(a.inputs()[0]==pin and sha(Path(__file__))==read(start)['source'],'Source changed')
            edit.once(q/'encoded.json',dict(n=130,plan=j['plan'],inputs=pin,source=sha(Path(__file__)),
                preview=REVIEW,revision=REVISION,levels=sha(q/'levels.json'),frames=j['frames'],samples48=j['samples48'],
                dest=d.as_posix(),files={k:sha(d/k) for k in sorted(FILES)},runs=runs,
                masterPackets=levels['masterPackets'],gameFrames=len(reader.seen),audio=audio,
                localReviewOnly=True,humanApproved=False))
            checked(b)
            print('Encoded',runs,sha(q/'encoded.json'),flush=True)
        finally:
            ticket.close()


if __name__=='__main__':
    bundle=a.inputs()
    if len(sys.argv)==1:
        print('Inspected',len(inspect(bundle)),REVIEW,bundle[-1].exists())
    else:
        require(len(sys.argv)==3 and sys.argv[2]==REVIEW,'Verify the reviewed edition')
        {'--once':make,'--check':checked}[sys.argv[1]](bundle)
