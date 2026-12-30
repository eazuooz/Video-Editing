"""Blind review of the nineteen intact Tetris Effect takes, before any cue edits."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

import voice120 as voice
from readback130 import align, compare, drops, pcm, speech
from series import D, P, sha
from voice120 import require

DRIVER = Path(__file__).resolve()
LIBRARY = P/'revised_readback.py'
PINS = {
    LIBRARY: '459ca232a00545088671eb593c3bca93f2dba3ed83a51eb941794b628751fea0',
    P/'voice120.py': '7b329a307b3726e1654f22ea5d3f7cfecc85d7325ea7030e013edbe9abd010bb',
    P/'extract.py': '897c5ecc432febf9c7b857b9406de6c37d5b57f1ff2554981db0b9e14c9260c2',
}


def sources():
    require(__debug__ and DRIVER==P/'readback120.py' and Path(voice.__file__).resolve()==P/'voice120.py'
            and all(path.resolve()==path and sha(path)==pin for path,pin in PINS.items()),
            'Recheck catalog 120 readback sources')


def private_reader():
    # The shared code uses module globals. Keep its 115/116 import and their identities untouched.
    sources()
    spec = spec_from_file_location('_tetris_effect_blind_review',LIBRARY)
    reader = module_from_spec(spec)
    spec.loader.exec_module(reader)
    reader.voice = voice
    reader.DRIVER = DRIVER
    return reader


_reader = private_reader()
audit = _reader.audit


def inputs(n=120):
    sources()
    voice.binding(n)
    bundle = _reader.inputs(n)
    if bundle is None:
        return None
    root,doc,result,meta = bundle
    require(root==voice.b.HOME/('vox-'+voice.digest(doc)[:16])/'asr'
            and len(doc['scenes'])==len(result['items'])==19 and meta['n']==doc['n']==120
            and meta['driver']==sha(DRIVER) and doc['adapter']==PINS[P/'voice120.py']
            and all(result[k] is False for k in ('independentAsr','cueTimes','listened','approved')),
            'Expected the original 120 recording before timing or approval')
    for name in ('asr','input.json','audit.json','job.json','voice.asr-review.json'):
        voice.b.local(root/name,D)
    manifest = P/'voice-settings'/('120-vox-'+meta['voice'][:20]+'.json')
    voice.b.local(manifest,P)
    return bundle


def once(key,bundle):
    require(bundle is not None and key==voice.digest(bundle[-1]) and inputs()==bundle,
            'Inspect the latest ASR fingerprint first')
    return _reader.once(key,bundle)


if __name__=='__main__':
    require(len(sys.argv)==1 or len(sys.argv)==3 and sys.argv[1]=='--once','Inspect first, then --once KEY')
    bundle = inputs()
    if len(sys.argv)==1:
        print('Incomplete 120 recording' if bundle is None else
              ('ASR fingerprint',voice.digest(bundle[-1]),'existing job',(bundle[0]/'job.json').exists()))
    else:
        sys.exit(once(sys.argv[2],bundle))
