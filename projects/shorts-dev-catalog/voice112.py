"""Guarded voice production for the selected mine lesson."""
from pathlib import Path
import sys

from catalog_voice import Recording
import select112
from series import sha

recording=Recording(112,select112,Path(__file__),{
    'select112.py','test_select112.py','test_lock112.py','score112.py','pilot112.py',
    'inspect112.py','guide112_v2.py','decisions.py','dashboard.py','narrate.py',
    'mine112.py','test_voice112.py','test_pilot112.py','test_guide112_v2.py',
    'test_inspect112.py','test_mine112.py','test_voice106.py','test_take112.py',
},priority=('paired103','assembly106','paired106','finish110'))

if __name__=='__main__':
    if not sys.argv[1:]:
        key=sha(recording.source)
        print('Reviewed',key,'locked proposal',recording.check(key)[0]['plan'])
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        recording.once(sys.argv[2])
    else:
        raise SystemExit('Omit arguments to verify or use --once with reviewed source SHA')
