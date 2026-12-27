"""qwen3-tts/render_narration.py with the channel voice (VoxCPM2): same project.json, options, takes, captions and timing files.

Everything but the voice model comes from render_narration.py, including the shared graphics-card guard, so later steps
(build_translated_srt.py, build_project_timing.py, review_project_narration.py) work unchanged.
usage: <python in voice.json> voxcpm-tts/render_project.py --project <slug> [--manifest ...] [--force-scenes 03,07 --keep-other-scenes] [--dry-run]"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT / 'qwen3-tts'), str(Path(__file__).parent)]
import channel_voice, gpu_handoff_guard as guard, render_narration as r

def dependencies():
    import numpy, soundfile
    r.np, r.sf = numpy, soundfile
def configure(project, manifest=None, original=r.configure_project):
    original(project, manifest); r.GPU_MINIMUM_FREE_MIB = channel_voice.CONFIG['gpuMinimumFreeMiB']
def chunks(items, batch_size, force_scenes=None, **more):
    if r.INFERENCE_DEVICE == 'cpu': raise SystemExit('The channel voice records on the graphics card only.')
    channel_voice.render_chunks(items, batch_size, force_scenes, **more)
ask = guard.schedule_gpu_handoff   # the same guard and limits, asked again while the card is busy
guard.schedule_gpu_handoff = lambda *a: channel_voice.reserve(*a, ask=ask)
r.load_tts_dependencies, r.configure_project, r.render_chunks = dependencies, configure, chunks
if __name__ == '__main__': r.main()
