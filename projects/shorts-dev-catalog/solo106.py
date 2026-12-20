"""Resolve a controller/child lock conflict before any blind audio work. Same guarded reader."""
import sys
import time

import paired106 as pair
from series import P,Q,W,guard,read,sha,approved,disk
from verify103_terms import require

QA=Q/'106/edition-eb6ce523fb02cda299aa'
WAIT=W/'solo106-wait.json'
PREVIEW='a7181507b870873933fb4d7cbae2426f42f4067e83fd776324ff12eb6542c1e0'
ENCODED='5f30d8c7b933dd4f643133217e4564a4377d9118d85220cd45e2da0c575fd70d'
CONTROLLER='bf2fc2bdab2f1d87299257216ba6732405f401ea4e487967b08d7fec5aa80cd9'
READER='aab6e10025e7499f1bbc6bc2f33e11580096e29953b99c308a3410c2fabbda56'


def source():
    require(__debug__ and sha(P/'paired106.py')==CONTROLLER and sha(P/'readback106.py')==READER
            and sha(QA/'preview-check.json')==PREVIEW and sha(QA/'encoded.json')==ENCODED,
            'Changed edition, controller or guard')
    pair.final_audio.sources()


def fresh(qa):
    require(not any((qa/f).exists() for f in ('pair-2-finished.json','solo-start.json','solo-finish.json')),
            'Check the completed or interrupted audit')
    pair.clean(qa,2)


def proof(qa):
    previous=PREVIEW
    for i,(name,_,item) in enumerate(pair.STAGES):
        path=qa/f'pair-{i}-started.json'
        require(read(path)['inputs']==dict(preview=PREVIEW,input=previous,program=sha(P/name)),
                'Unrecognized paired step')
        if i<2:
            previous=sha(qa/item)
            require(read(qa/f'pair-{i}-finished.json')==dict(start=sha(path),output=previous),
                    'Require completed encode and decode')
    return dict(decoded=previous,guardAttempt=sha(path),reader=READER,controller=CONTROLLER,
                source=sha(P/'solo106.py'),preview=PREVIEW,encoded=ENCODED)


def once(key):
    source()
    g=guard()
    ticket=g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        while pair.assembly.base.permitted(g) and key==sha(P/'solo106.py'):
            if (pair.WAIT.exists() or pair.assembly.ACTIVE.exists() or not pair.assembly.clear(g)
                    or approved.headroom()[0]<9216):
                time.sleep(12)
                continue
            if (QA/'pair-2-finished.json').exists():
                print('Primary reader already completed')
                return
            fresh(QA)
            receipt=proof(QA)
            qa,_=pair.checked(PREVIEW)
            require(qa==QA and key==receipt['source'],'Different preview')
            disk()
            source()
            if pair.WAIT.exists() or not pair.assembly.clear(g) or approved.headroom()[0]<9216:
                time.sleep(10)
                continue
            fresh(QA)
            start=QA/'solo-start.json'
            pair.assembly.base.write_once(start,dict(inputs=receipt,at=time.time()))
            # The reader claims worker.json and the full ASR lease in this process.
            # No outer *worker.json is permitted by its original launch conditions.
            pair.final_audio.run(receipt['decoded'])
            require(proof(QA)==receipt,'Changed decoded input')
            pair.assembly.base.write_once(QA/'solo-finish.json',
                dict(start=sha(start),output=sha(QA/'mix-readback/audit.json')))
            print('Completed standalone readback',sha(QA/'solo-finish.json'),flush=True)
            return
    finally:
        ticket.close()


if __name__=='__main__':
    source()
    if not sys.argv[1:]:
        print(sha(P/'solo106.py'),pair.WAIT.exists())
    elif sys.argv[1:]==['--once',sha(P/'solo106.py')]:
        once(sys.argv[2])
    else:
        raise SystemExit('Default checks sources. Use --once with the exact standalone driver digest.')
