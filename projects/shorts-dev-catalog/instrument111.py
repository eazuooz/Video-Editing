"""Try the next silent Sea of Thieves lead once, after the earlier audio guard clears."""
from pathlib import Path
import sys

import watch130 as scout
from series import P, Q, W, read, sha

SCRIPT=Path(__file__)
STUDY='8ebbe1e74b2004b59b88c343c24a832b31afba5d163127118f69164a62be1fb4'
DRIVER='367be6d976d8c83d1c6ec6c8f06db78e0e5cefa417db0103a7211ff30df9c319'


def configure():
    if not __debug__ or sha(P/'watch130.py')!=DRIVER:
        raise ValueError('Recheck source acquisition')
    path=P/'trials/111-reference-study.json'
    info=read(path)
    assert sha(path)==STUDY and info['clip']=='sEwJsKHH6vI'
    assert info['previous']==sha(P/'trials/111-instrument-candidate.json')
    assert info['story']==sha(P/'drafts/111-story-v2.json')
    rejected=info['rejected']
    assert rejected['clip']=='tZQZP0a1jBI' and rejected['proof']==sha(Q/'111/instrument-candidate-result.json')
    # Private process only. The original 130–132 worker and its receipts stay separate.
    scout.STUDIES={111:STUDY}
    scout.PROGRAMS=dict(scout.PROGRAMS,**{'watch130.py':DRIVER})
    scout.DRIVER=SCRIPT
    scout.WAIT=W/'instrument111-wait.json'
    scout.WORKER=W/'instrument111-worker.json'
    scout.PRIORITY=(*scout.PRIORITY,'observe-pair','solo106','assembly110')
    lead,fmt=scout.candidate(111)
    assert lead['duration']==info['detailSeconds'] and fmt['filesize']==202617580
    return sha(SCRIPT)


if __name__=='__main__':
    key=configure()
    if not sys.argv[1:]:
        print(key,scout.fresh(111))
    elif sys.argv[1:]==['--once',key] and scout.fresh(111):
        scout.run(key)
    else:
        raise SystemExit('Provide the current digest once, or no arguments for status.')
