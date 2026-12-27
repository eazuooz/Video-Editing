"""Record a lesson again with the channel voice (docs/NARRATION_AUDIO_STANDARD.md, voxcpm2-channel-voice-v1).

  new_voice.py 1.1            record the lines that have no take yet, then approve the set for the build
  new_voice.py 1.1 redo 4 17  record these scenes again (the earlier take is kept beside the new one)

Add the lesson to new-voice.json first. Run through scripts/Invoke-ProductionJob.ps1 with the python named in voxcpm-tts/voice.json.
The build then runs as before: early_pass.py narration | sweep | make. The Qwen takes and the lesson made with them stay on disk."""
import shutil
import sys
from types import SimpleNamespace

from course_scope import *

sys.path.insert(0, str(ROOT / 'voxcpm-tts'))
import channel_voice

if __name__ == '__main__':
    rootcheck()
    key, redo = sys.argv[1], {int(n) for n in sys.argv[3:]}
    assert new_voice(key), 'add the lesson to new-voice.json first'
    items = plan(key)
    channel_voice.reserve('ue5-wiki-' + key, wait=12 * 3600)
    with hold('new-voice-' + key):
        left = channel_voice.record([(path.stem, text, path) for text, path in items], items[0][1].parent,
                                    {path.stem for n, (_, path) in enumerate(items, 1) if n in redo})
        assert all(wav_ok(path) for _, path in items)
        ready, first = WORK / (key + '-voice-ready.json'), WORK / (key + '-voice-ready.qwen.json')
        if ready.exists() and not first.exists():
            shutil.copyfile(ready, first)
        save(ready, dict(wav={path.name: sha(path) for _, path in items}, checked=now(), voice=channel_voice.CONFIG['id'], unclearLines=left))
        print(now(), key, len(items), 'takes ready,', len(left), 'to look at', flush=True)
