"""Time the recorded, reviewed question about the *hypothetical* off-screen sun."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from cue110 import ROOT, STORY_SHA, script, build, flight, lock, narrate
from series import P, W, read, sha, store

OBSERVATION='6259a60364f037f7d1ba83871a97bea701bb691f1c12333a959c63359b120037'


def reviewed_script():
    draft=script()
    review=flight._pinned(lock.REVIEW,OBSERVATION)
    if (review['wording']!=STORY_SHA or review['holds'] or review['title']!=draft['title']
            or draft['lines'][31]!=dict(id=32,shot='G2',ko='해가 화면 밖으로 나가면요?',
                                        en='What if the sun goes off screen?')):
        raise ValueError('Recheck the original wording and game observation')
    # Gameplay does not show a sun crossing the frame edge. Ask a conditional
    # question and do the actual pan only in the Unity experiment.
    draft['lines'][31]=dict(id=32,shot='G2',ko='해가 화면 밖에 있다면요?',
                            en='What if the sun were off screen?')
    if draft['lines']!=review['lines']:
        raise ValueError('Unreviewed subtitle or scene change')
    return draft


def packets():
    if not __debug__:
        raise ValueError('Use the checked interpreter')
    draft = reviewed_script()
    plan,key = narrate.locked(110)
    voice = narrate.verify(110,key)
    pin = sha(narrate.proofpath(110,key))
    base = ROOT/('blind-'+pin[:20])
    audit = read(base/'audit.json')
    if (audit['voice']!=pin or audit['plan']!=key or plan['visualStudy']!=sha(lock.REVIEW)
            or plan['contactStudy']!=flight.STUDY_SHA or plan['title']!=draft['title']
            or any(any(a[k]!=b[k] for k in ('id','shot','ko','en'))
                   for a,b in zip(plan['lines'],draft['lines'],strict=True))
            or any(sha(base/k)!=v for k,v in audit['files'].items())):
        raise ValueError('Recheck the approved wording, take proofs and source studies')
    transcripts = []
    for i in range(1,60):
        name = f'asr/c{i:03}.json'
        transcripts.append(flight._pinned(base/name,audit['files'][name]))
    job = build(plan,voice,audit,transcripts,read(flight.LOG))
    job.update(plan=key,voice=pin,audit=sha(base/'audit.json'),flight=sha(P/'flight110.py'),
               implementation=sha(Path(__file__)),score='score-'+flight.NATIVE_SHA[:20]+'.jsonl',
               script=STORY_SHA,finalScript=OBSERVATION,clockBase=sha(P/'cue110.py'))
    return job


def make():
    job = packets()
    data = ''.join(json.dumps(p,separators=(',',':'),allow_nan=False)+'\n' for p in flight.poses()).encode()
    target = W/job['score']
    if sha256(data).hexdigest()!=job['scoreSha'] or target.resolve()!=target:
        raise ValueError('Wrong light simulation')
    if not target.exists():
        with target.open('xb') as out:
            out.write(data)
    if sha(target)!=job['scoreSha']:
        raise ValueError('Other pose data')
    key = sha256(json.dumps(job,sort_keys=True,allow_nan=False).encode()).hexdigest()[:12]
    path = ROOT/('timing-'+job['voice'][:20]+'-'+key+'.json')
    if not path.exists():
        store(path,job)
    if read(path)!=job:
        raise ValueError('Existing timeline differs')
    return path


if __name__=='__main__':
    if len(sys.argv)==1:
        print(reviewed_script()['title'],flight.report())
    elif len(sys.argv)==3 and sys.argv[1]=='--time' and sha(lock.PLAN)==sys.argv[2]:
        print(make())
    else:
        raise SystemExit('No arguments or --time with the locked plan SHA')
