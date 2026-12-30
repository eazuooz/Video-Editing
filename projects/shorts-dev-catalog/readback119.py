"""Blind readback for the 18 intact TABS #119 channel recordings. No cue edits."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

import voice119 as voice
from readback130 import align, compare, drops, pcm, speech
from series import D, P, sha
from voice119 import require


DRIVER = Path(__file__).resolve()
LIBRARY = P/'revised_readback.py'
VOICE = P/'voice119.py'
PINS = {
    LIBRARY:'459ca232a00545088671eb593c3bca93f2dba3ed83a51eb941794b628751fea0',
    VOICE:'aac232f0d1759a87ecee15d83d0ef891fef3d636f84f174c5907fcf28837c48f',
    P/'extract.py':'897c5ecc432febf9c7b857b9406de6c37d5b57f1ff2554981db0b9e14c9260c2',
    P/'readback130.py':'ab683d479f4ebe8493662358c013e04c0c6485f5a966f710d9aecaad33b8fc91',
    P/'speech_review.py':'487965abb4764a6f16b1d6ffd255636fb071288cc334aea659018f3da4ce284a',
}


def sources():
    require(__debug__ and DRIVER==P/'readback119.py' and Path(voice.__file__).resolve()==VOICE
            and all(path.resolve()==path and sha(path)==pin for path,pin in PINS.items()),
            'Recheck the TABS readback sources')


def private_reader():
    # No assignment to the shared module. Other episodes keep their own identities.
    sources()
    spec = spec_from_file_location('_blind_119',LIBRARY)
    reader = module_from_spec(spec)
    spec.loader.exec_module(reader)
    reader.voice = voice
    reader.DRIVER = DRIVER
    return reader


_reader = private_reader()
audit = _reader.audit


def inputs(n=119):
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
    for i,(scene,item) in enumerate(zip(doc['scenes'],result['items'],strict=True),1):
        key = f's{i:02}'
        require(scene['id']==item['id']==key and scene['shot']==item['shot']
                and item['file']==f'native/{key}.wav' and item['asrFile']==f'asr/chunks/{key}-scene.wav',
                'Changed TABS shot or recording')
        paths.extend([root/'asr'/(key+'.json'),root.parent/item['file'],root.parent/item['asrFile']])
    for path in paths:
        b.local(path,D)
    manifest = b.local(P/'voice-settings'/f"{n}-vox-{meta['voice'][:20]}.json",P)
    require(all(f==manifest for f in manifest.parent.glob('119-vox-*.json')), 'Inspect other TABS jobs')
    return bundle


def once(key,bundle):
    require(bundle is not None and key==voice.digest(bundle[-1]) and inputs(bundle[-1]['n'])==bundle,
            'Inspect the latest fingerprint for this episode')
    return _reader.once(key,bundle)


if __name__=='__main__':
    require(sys.argv[1:]==['119'] or len(sys.argv)==4 and sys.argv[1:3]==['119','--once'],
            'Use 119 then 119 --once KEY')
    bundle = inputs()
    if len(sys.argv)==2:
        print(119,'Incomplete recording' if bundle is None else
              ('ASR fingerprint',voice.digest(bundle[-1]),'existing job',(bundle[0]/'job.json').exists()))
    else:
        sys.exit(once(sys.argv[3],bundle))
