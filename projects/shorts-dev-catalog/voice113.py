"""Record the 54 reviewed water cues with the shared single-job guard."""
from pathlib import Path
import sys

from catalog_voice import Recording
import lock113
from series import sha

recording=Recording(113,lock113,Path(__file__),{
    'pilot113_v2.py','pilot113.py','pond113.py','ripple113.py','tide113.py','scene_windows.py',
    'decisions.py','dashboard.py','narrate.py','test_lock113.py','test_voice106.py',
    'test_pilot113.py','test_pilot113_v2.py','test_ripple113.py','test_tide113.py',
},priority=('tide113','voice114','pickup114'))

if __name__=='__main__':
    if not sys.argv[1:]:
        key=sha(recording.source)
        print('Reviewed',key,'locked proposal',recording.check(key)[0]['plan'])
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        recording.once(sys.argv[2])
    else:
        raise SystemExit('Omit arguments to verify or use --once with reviewed source SHA')
