"""One selected episode, same approved voice, with a bounded CPU fallback."""
import argparse
import builtins
import hashlib
import os
import re
import runpy
import shutil
import sys
from datetime import datetime, timezone
from config import ROOT, REVISION, load, paths, save, sha

parser = argparse.ArgumentParser()
parser.add_argument('episode')
parser.add_argument('--device', choices=['cpu','cuda:0'], default='cpu')
parser.add_argument('--cpu-threads', type=int, choices=[2,4], default=2)
parser.add_argument('--force-scenes', default='', help='Reviewed scene IDs needing a fresh take; previous WAVs are preserved')
parser.add_argument('--retake-reason', default='')
parser.add_argument('--dry-run', action='store_true')
args=parser.parse_args()
source, work, _=paths(args.episode)
manifest=load(work/'tts-manifest.json')
preflight=load(work/'preflight.json')
assert preflight['narrationSha256']==sha(source/'narration.json')
input_sha=sha(source/'narration.json')
narration=load(source/'narration.json')
text_hashes={row['id']:hashlib.sha256(' '.join(row['lines']).encode('utf-8')).hexdigest()
             for row in narration['scenes']}
ledger_path=work/'voice/chunk-inputs.json'
ledger=load(ledger_path) if ledger_path.exists() else {'scenes':{}}
forced=[]
manual={key.strip() for key in args.force_scenes.split(',') if key.strip()}
assert manual <= set(text_hashes), manual-set(text_hashes)
assert not manual or args.retake_reason, 'Record the current-audio issue that requires the retake.'
for key,digest in text_hashes.items():
    existing=work/'voice/chunks'/f'{key}-scene.wav'
    previous=ledger['scenes'].get(key,{})
    if existing.exists() and (previous.get('textSha256')!=digest or previous.get('audioSha256')!=sha(existing)):
        forced.append(key)
forced=sorted(set(forced)|manual)
if args.device=='cuda:0' and not args.dry_run:
    assert load(REVISION).get('currentScreenShareEndedConfirmed') is True, 'Current screen-sharing end must be confirmed first.'
if not args.dry_run:
    assert shutil.disk_usage(work).free > 8*1024**3, 'Keep8GiB free on the work drive.'
    assert shutil.disk_usage('C:/').free > 2*1024**3, 'System drive filled during the first CPU run; restore2GiB headroom before another model load.'
    if args.device=='cpu':
        import ctypes
        class MemoryStatus(ctypes.Structure):
            _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong),
                      ('totalPhysical',ctypes.c_ulonglong),('availablePhysical',ctypes.c_ulonglong),
                      ('totalCommit',ctypes.c_ulonglong),('availableCommit',ctypes.c_ulonglong),
                      ('totalVirtual',ctypes.c_ulonglong),('availableVirtual',ctypes.c_ulonglong),
                      ('extended',ctypes.c_ulonglong)]
        memory=MemoryStatus();memory.length=ctypes.sizeof(memory)
        assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(memory))
        assert memory.availableCommit > 10*1024**3, 'Insufficient Windows commit headroom for CPU TTS.'
temp=work/'temp';temp.mkdir(exist_ok=True)
os.environ['TMP']=str(temp);os.environ['TEMP']=str(temp)
os.environ['OMP_NUM_THREADS']=str(args.cpu_threads)
os.environ['MKL_NUM_THREADS']=str(args.cpu_threads)
if args.device=='cpu':
    os.environ['CUDA_VISIBLE_DEVICES']='-1'
    if not args.dry_run:
        import torch
        set_threads=torch.set_num_threads
        torch.set_num_threads=lambda n:set_threads(min(args.cpu_threads,n))
        torch.set_num_threads(args.cpu_threads)
        torch.set_num_interop_threads(1)
        # Keep the checkpoint's native precision. A float32 conversion doubled
        # committed memory and the Windows loader terminated in param.to(dtype).
        # This is the same bfloat16 precision used by the approved GPU path;
        # no checkpoint, voice reference, or generation settings are changed.
        from qwen_tts import Qwen3TTSModel
        load_model=Qwen3TTSModel.from_pretrained
        def load_cpu_native(*values, **options):
            options['dtype']=torch.bfloat16
            options['attn_implementation']='eager'
            return load_model(*values, **options)
        Qwen3TTSModel.from_pretrained=load_cpu_native
sys.path.insert(0,str(ROOT/'qwen3-tts'))
sys.argv=[str(ROOT/'qwen3-tts/render_narration.py'),'--project',manifest['slug'],
          '--manifest',str(work/'tts-manifest.json'),'--batch-size','1','--device',args.device]
if forced:sys.argv.extend(['--force-scenes',','.join(forced)])
if args.dry_run: sys.argv.append('--dry-run')
if not args.dry_run:
    save(work/'voice/pending-inputs.json',{'narrationSha256':input_sha,'textHashes':text_hashes,
         'manifestSha256':sha(work/'tts-manifest.json'),
         'device':args.device,'forcedScenes':forced,'retakeReason':args.retake_reason,
         'startedUtc':datetime.now(timezone.utc).isoformat()})
original_print = builtins.print
def receipt_print(*values, **options):
    original_print(*values, **options)
    message = ' '.join(str(v) for v in values)
    match = re.match(r'^Rendered (.+)-scene \(([^)]*)\):', message)
    if args.dry_run or not match:
        return
    key = match.group(1)
    assert key in text_hashes
    assert input_sha == sha(source/'narration.json'), 'Narration changed while synthesis was running.'
    # This line is emitted only after all attempts and final WAV writes for
    # this scene. Persist its exact bytes now, not after the whole episode.
    ledger.setdefault('scenes', {})[key] = {
        'textSha256':text_hashes[key],
        'audioSha256':sha(work/'voice/chunks'/f'{key}-scene.wav'),
        'manifestSha256':sha(work/'tts-manifest.json'),
        'renderStatus':match.group(2),
        'completedUtc':datetime.now(timezone.utc).isoformat()}
    ledger.update(narrationSha256=input_sha,device=args.device)
    save(ledger_path,ledger)
try:
    builtins.print = receipt_print
    runpy.run_path(str(ROOT/'qwen3-tts/render_narration.py'),run_name='__main__')
finally:
    builtins.print = original_print
if not args.dry_run:
    assert input_sha==sha(source/'narration.json'), 'Narration changed while synthesis was running; do not use this mix.'
    save(ledger_path,{'narrationSha256':input_sha,'device':args.device,
        'manifestSha256':sha(work/'tts-manifest.json'),
        'scenes':{key:{**ledger['scenes'].get(key,{}),
                      'textSha256':digest,'audioSha256':sha(work/'voice/chunks'/f'{key}-scene.wav')}
                  for key,digest in text_hashes.items()}})
