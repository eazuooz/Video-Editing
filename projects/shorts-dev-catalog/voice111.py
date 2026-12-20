"""Record the 44 reviewed Sea of Thieves cues with the shared single-job guard."""
from pathlib import Path
import sys

from catalog_voice import Recording
import lock111
from series import sha

recording=Recording(111,lock111,Path(__file__),{
    'pilot111_v2.py','pilot111.py','grip111.py','decisions.py','dashboard.py','narrate.py',
    'test_lock111.py','test_grip111.py','test_pilot111_v2.py','test_voice106.py',
    'windows111.py','test_windows111.py','more_footage111.py','test_more_footage111.py',
},priority=('paired103','assembly106','paired106','finish110','finish112'))

if __name__=='__main__':
    if not sys.argv[1:]:
        key=sha(recording.source)
        print('Reviewed',key,'locked proposal',recording.check(key)[0]['plan'])
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        recording.once(sys.argv[2])
    else:
        raise SystemExit('Omit arguments to verify or use --once with reviewed source SHA')
