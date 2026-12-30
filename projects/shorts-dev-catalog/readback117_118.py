"""Blind readback for the intact 117 and 118 channel recordings. No cue edits."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

import voice117_118 as voice
from readback130 import align, compare, drops, pcm, speech
from series import D, P, sha
from voice117_118 import require


DRIVER = Path(__file__).resolve()
LIBRARY = P/'revised_readback.py'
VOICE = P/'voice117_118.py'
PINS = {
    LIBRARY:'459ca232a00545088671eb593c3bca93f2dba3ed83a51eb941794b628751fea0',
    VOICE:'a00fdb498186379b580a1a31d653d915ccc294ab92cb1f52962569ea6bed59c8',
    P/'extract.py':'897c5ecc432febf9c7b857b9406de6c37d5b57f1ff2554981db0b9e14c9260c2',
    P/'readback130.py':'ab683d479f4ebe8493662358c013e04c0c6485f5a966f710d9aecaad33b8fc91',
    P/'speech_review.py':'487965abb4764a6f16b1d6ffd255636fb071288cc334aea659018f3da4ce284a',
}


def sources():
    require(__debug__ and DRIVER==P/'readback117_118.py' and Path(voice.__file__).resolve()==VOICE
            and all(path.resolve()==path and sha(path)==pin for path,pin in PINS.items()),
            'Recheck the two episode readback sources')


def private_reader():
    # No assignment to the shared module. Other episodes keep their own identities.
    sources()
    spec = spec_from_file_location('_blind_117_118',LIBRARY)
    reader = module_from_spec(spec)
    spec.loader.exec_module(reader)
    reader.voice = voice
    reader.DRIVER = DRIVER
    return reader


_reader = private_reader()
audit = _reader.audit


def inputs(n):
    sources()
    b = voice.binding(n)
    bundle = _reader.inputs(n)
    if bundle is None:
        return None
    root,doc,result,meta = bundle
    require(meta['n']==doc['n']==result['n']==n and root==voice.destination(doc)/'asr'
            and meta['plan']==doc['planSha']==voice.PINS[n][0]
            and len(doc['scenes'])==len(result['items'])==voice.LOCKS[n][2]
            and result['fingerprint']==voice.digest(doc) and doc['adapter']==PINS[VOICE]
            and meta['driver']==sha(DRIVER) and all(result[k] is False for k in
            ('independentAsr','cueTimes','listened','approved')),'Recheck original, untimed takes')
    paths = [root/name for name in ('asr','chunks','input.json','audit.json','job.json','voice.asr-review.json')]
    paths += [root.parent/name for name in ('request.json','result.json','native/takes.json')]
    paths += [root/'asr'/(s['id']+'.json') for s in doc['scenes']]
    for path in paths:
        b.local(path,D)
    b.local(P/'voice-settings'/f"{n}-vox-{meta['voice'][:20]}.json",P)
    return bundle


def once(key,bundle):
    require(bundle is not None and key==voice.digest(bundle[-1]) and inputs(bundle[-1]['n'])==bundle,
            'Inspect the latest fingerprint for this episode')
    return _reader.once(key,bundle)


if __name__=='__main__':
    require(len(sys.argv)==2 or len(sys.argv)==4 and sys.argv[2]=='--once','Use N then N --once KEY')
    n = int(sys.argv[1])
    bundle = inputs(n)
    if len(sys.argv)==2:
        print(n,'Incomplete recording' if bundle is None else
              ('ASR fingerprint',voice.digest(bundle[-1]),'existing job',(bundle[0]/'job.json').exists()))
    else:
        sys.exit(once(sys.argv[3],bundle))
