"""110 Minecraft light shafts. Lock the reviewed comparison and record once."""
from pathlib import Path
import sys

from catalog_voice import Recording
import lock110
from series import sha

recording=Recording(110,lock110,Path(__file__),{
    'pilot110_v2.py','select110.py','flight110.py','cue110.py','survey110.py',
    'shaft110.py','gameview110.py','decisions.py','dashboard.py','narrate.py',
    'test_voice110.py','test_lock110.py','test_pilot110_v2.py','test_voice106.py',
},priority=('paired103','assembly106','paired106'))

if __name__=='__main__':
    if not sys.argv[1:]:
        key=sha(recording.source)
        print('Reviewed',key,'locked proposal',recording.check(key)[0]['plan'])
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        recording.once(sys.argv[2])
    else:
        raise SystemExit('Omit arguments to verify or use --once with reviewed source SHA')
