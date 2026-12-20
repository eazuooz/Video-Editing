"""Recover only 114's verified pre-synthesis engine mismatch. Preserve the queue attempt."""
from pathlib import Path
import sys
import time

from catalog_voice import Recording
import lock114 as lesson
import narrate
import restore103
import run_remaining as queue
import voice106 as base
from series import A,O,P,Q,R,W,read,sha

PLAN='cf8d588e969622c2e9b6a4e8a73030b24f02f56f5ce8fece316631fb00dd1a55'
SHARED='45afdcad82b9b6a10f70470f115f71be89f929e2a5ffcc132f378ca82b27d6ed'
START=lesson.ROOT/'voice-start-1.json'
DEST=A/'114'
FILES={'float114.py','pilot114_v3.py','pilot114_v2.py','guide114.py','tankview114.py','focus114.py',
       'narrate.py','decisions.py','run_remaining.py','test_lock114.py','test_voice114.py'}


def prior(rows):
    found=[row for row in rows if row['job'][:2]==[114,'narrate.py']]
    if (len(found)!=1 or found[0]['job']!=[114,'narrate.py','114',PLAN]
            or found[0]['status']!='inspect' or found[0].get('reason')!='RuntimeError'
            or found[0].get('ended')!=1797810477.173351):
        raise ValueError('Expected the one recorded pre-synthesis failure')
    return found[0]


def clean(root,dest):
    if (any(root.glob('voice*')) or any(root.glob('blind-*')) or any(root.glob('monitor-*'))
            or (dest.exists() and any(dest.iterdir()))):
        raise FileExistsError('Review existing takes, start or checks before proceeding')


class Recover(Recording):
    def check(self,key):
        spec=self.sources(key)
        status=read(O/'status.json')
        if (114 not in queue.scope_check(status) or queue.sibling_exists(114) or (O/'114').exists()
                or (P/'delivery/114.json').exists() or status['rows']['114']['planSha']!=PLAN):
            raise ValueError('Check the 114 board and owner')
        failed=prior(read(queue.state)['attempts'])
        if spec['prior']!=failed or sha(R/'qwen3-tts/render_narration.py')!=spec['sharedEngine'] or spec['sharedEngine']!=SHARED:
            raise ValueError('Review engine change and prior attempt')
        clean(lesson.ROOT,DEST)
        docs=lesson.documents()
        assert all(sha(p)==lesson.digest(v) for p,v in docs.items())
        assert sha(lesson.ARCHIVE)==sha(lesson.DRAFT)
        assert (sha(lesson.TRIAL),sha(lesson.BRIDGE))==(spec['trial'],spec['bridge'])
        plan,h=narrate.locked(114)
        assert h==PLAN==spec['plan'] and len(plan['lines'])==spec['count']==47
        assert plan['visualStudy']==spec['observation']
        cfg=base.profile()
        assert cfg['engine']==base.ENGINE==spec['engine']!=SHARED
        assert cfg==read(A/'111/profile.json') and restore103.original()==base.ARCHIVE.read_bytes()
        return spec,cfg

    def start(self,key,spec,cfg,g,identity):
        raw=base.ARCHIVE.read_bytes()
        if 'render_narration' in sys.modules or base.digest(raw)!=base.ENGINE:
            raise ValueError('Use a fresh interpreter with the approved engine')
        restore103.bind(raw)
        assert self.check(key)==(spec,cfg)
        if (not self.clear(g,identity) or g.busy_reason() or
                read(queue.state)['mode']!='waiting-for-current-worker'):
            raise RuntimeError('Resource window changed')
        base.create(START,dict(n=114,source=key,plan=PLAN,driver=sha(self.driver),at=time.time(),
                               prior=spec['prior'],engine=base.ENGINE,sharedEngine=SHARED))
        narrate.run(114)
        result=narrate.verify(114,PLAN)
        assert result['profile']==cfg and spec==self.sources(key)
        assert not result['listened'] and not result['approved'] and not result['asrChecked']
        assert len(result['items'])==47 and result['samples']==sum(i['samples']for i in result['items'])>0
        print('Recorded',114,result['samples'],sha(narrate.proofpath(114,PLAN)),flush=True)


recording=Recover(114,lesson,Path(__file__),FILES,priority=('finish111','float114','second113'))

if __name__=='__main__':
    if len(sys.argv)==1:
        pin=sha(recording.source)
        print(pin,recording.check(pin)[0]['plan'])
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        recording.once(sys.argv[2])
    else:
        raise SystemExit('Verify first, then --once with the voice source hash')
