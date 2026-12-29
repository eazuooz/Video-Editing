"""The channel's narration voice (VoxCPM2, rule voxcpm2-channel-voice-v1), shared by every producer: Shorts, lectures and other videos.

Three ways to use it. Run all of them with the python named in voice.json.
  1. a project with projects/<slug>/project.json:   render_project.py --project <slug>
  2. a list of lines:                               channel_voice.py lines.json outDir [--redo id,id]
       lines.json is [{"id": "s01-01", "text": "..."}]; one <id>.wav per line, 48 kHz mono
  3. a script that used qwen3-tts/render_narration.render_chunks: import channel_voice and call its render_chunks with the same arguments

Every take is read back by Whisper and recorded again, with another seed, when a word is missing, added or wrong.
takes.json beside the wavs keeps text, seed, heard text and score, so an interrupted run goes on where it stopped."""
import argparse, gc, hashlib, json, os, re, shutil, sys, time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from read_back import off, score
CONFIG = json.loads((Path(__file__).parent / 'voice.json').read_text(encoding='utf-8'))
LONGEST = .65   # seconds; the longest pause kept inside a line
TRIES = 6   # a take is good when at most one sound differs from the script (read_back.py)

def path(p): p = Path(p); return p if p.is_absolute() else ROOT / p

def model_folder(configured):
    """Use an opt-in verified disk copy without changing the voice or take identity."""
    source = path(configured)
    receipt = os.environ.get('YAM_VOICE_CACHE_RECEIPT')
    if not receipt:
        return source
    try:
        document = Path(receipt)
        index = json.loads(document.read_text(encoding='utf8'))
        cached = document.parent / source.name
        files = index['files']
        if Path(index['source']) != source or not {'model.safetensors', 'audiovae.pth'} <= files.keys():
            return source
        if {f.name for f in cached.iterdir()} != set(files):
            return source
        if {f.name for f in source.iterdir() if not f.name.startswith('.')} != set(files):
            return source
        for name, (size, original_time, cache_time, digest) in files.items():
            a, b = (source / name).stat(), (cached / name).stat()
            if a.st_size != size or b.st_size != size or (a.st_mtime_ns, b.st_mtime_ns) != (original_time, cache_time):
                return source
            with (cached / name).open('rb') as buf:
                if hashlib.file_digest(buf, 'sha256').hexdigest() != digest:
                    return source
        return cached
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return source

def reserve(project, *more, ask=None, wait=3600):
    """The shared graphics-card guard. A busy desktop or another job is waited for, never pushed aside."""
    sys.path.insert(0, str(ROOT / 'qwen3-tts'))
    if ask is None: from gpu_handoff_guard import schedule_gpu_handoff as ask
    more = more or ('cuda:0', False, CONFIG['gpuMinimumFreeMiB']); t0, told = time.time(), 0
    while True:
        try: return ask(project, *more)
        except FileNotFoundError: time.sleep(1)   # the job before us let go of the card while the guard was reading its note: ask again
        except SystemExit as e:
            if not str(e).startswith(('GPU capacity', 'Unregistered GPU')) or time.time() - t0 > wait: raise
            if time.time() - told > 60: print('waiting:', str(e)[:90], flush=True); told = time.time()
            time.sleep(3)


SAY_AS = json.loads((Path(__file__).parent / 'say_as.json').read_text(encoding='utf-8'))
def aloud(t):
    """What the model gets: words it is known to misread are spelled as in say_as.json, and a name that begins with a dot (.gitignore) is read 닷."""
    t = re.sub(r'(?<![\w.])\.(?=\w)', '닷 ', t)
    for a, b in SAY_AS.items(): t = t.replace(a, b)
    return t

class Voice:
    def __init__(s, **change):
        os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1')
        import numpy, torch; from voxcpm import VoxCPM
        s.np, s.torch, s.c = numpy, torch, {**CONFIG, **change}
        k = dict(lora_weights_path=str(path(s.c['lora']))) if s.c['lora'] else {}
        if k:
            from voxcpm.model.voxcpm2 import LoRAConfig
            k['lora_config'] = LoRAConfig(**json.loads((path(s.c['lora']) / 'lora_config.json').read_text(encoding='utf-8'))['lora_config'])
        s.m = VoxCPM.from_pretrained(str(model_folder(s.c['model'])), load_denoiser=False, optimize=bool(s.c.get('compile')), **k); s.sr = s.m.tts_model.sample_rate
        if os.environ.get("YAM_VOX_REPLAY") == "1" and not s.c.get("compile"):
            from replay_vox import enable
            enable(s.m.tts_model)
        ref = str(path(s.c['reference'])); s.who = dict(prompt_wav_path=ref, prompt_text=path(s.c['referenceText']).read_text(encoding='utf-8').strip(), reference_wav_path=ref)
    def say(s, text, seed=1):
        s.torch.manual_seed(seed); s.np.random.seed(seed)
        w = s.m.generate(text=aloud(text), cfg_value=s.c['cfg'], inference_timesteps=s.c['steps'], normalize=False, denoise=False, **s.who)
        return even(s.np, trim(s.np, w.astype('float32'), s.sr), s.sr)

def trim(np, w, sr, before=.05, after=.12):
    """Cut the silence around a take and fade its edges, so the gap between lines is the one the editor chose."""
    n = sr // 100; k = len(w) // n
    if not k: return w
    r = np.sqrt((w[:k * n].reshape(k, n) ** 2).mean(1)); on = np.flatnonzero(r > r.max() * 10 ** (-42 / 20))
    gaps = [(a + 1, b) for a, b in zip(on, on[1:]) if b - a > LONGEST * 100]   # a pause longer than anyone needs is shortened in its silent middle
    keep = np.ones(len(w), bool)
    for a, b in gaps: m = (a + b) // 2 * n; cut = int((b - a) * n - LONGEST * sr); keep[m - cut // 2:m - cut // 2 + cut] = False
    end = (on[-1] + 1) * n + int(after * sr); keep[end:] = False; keep[:max(0, on[0] * n - int(before * sr))] = False; w = w[keep]; f = int(.006 * sr); w[:f] *= np.linspace(0, 1, f); w[-f:] *= np.linspace(1, 0, f); return w

def even(np, w, sr, target=-22.0):
    """Phrases of one line at one level (level.py) and every line at the same level, so lines can be joined as they are."""
    from level import level, _levels, _active
    if len(w) < sr // 2: return w
    for _ in range(2): w, _ = level(w, sr)   # the second pass finds phrases that were too quiet to be told apart in the first
    db, _ = _levels(w, sr); w = w * 10 ** ((target - float(np.median(db[_active(db)]))) / 20)
    n = sr // 1000; k = -(-len(w) // n); top = np.abs(np.pad(w, (0, k * n - len(w)))).reshape(k, n).max(1); g = np.minimum(1, .89 / np.maximum(top, 1e-9))   # peaks held under -1 dB, 8 ms ahead
    g = np.pad(g, 16, mode='edge'); g = np.array([g[i:i + 17].min() for i in range(k + 16)]); g = np.convolve(g, np.ones(17) / 17, 'valid')
    return np.clip(w * np.interp(np.arange(len(w)), (np.arange(k) + .5) * n, g), -.95, .95).astype('float32')

class Ear:
    def __init__(s):
        import torch; from transformers import pipeline
        f = next(x.parent for x in (Path.home() / '.cache/huggingface/hub/models--openai--whisper-large-v3-turbo/snapshots').glob('*/model.safetensors'))
        s.p = pipeline('automatic-speech-recognition', model=str(f), device='cuda:0', torch_dtype=torch.float16)
    def hear(s, file, language='ko'):
        import librosa; y, _ = librosa.load(file, sr=16000); y = y[:0].tolist() if not len(y) else y
        return s.p({'raw': y, 'sampling_rate': 16000}, return_timestamps=True, generate_kwargs=dict(language=language, task='transcribe'))['text'].strip()

def record(items, out, redo=(), before=None, language='ko'):
    """items: [(id, text, file)]. Returns the lines that still differ after the last try, for a person or a second look."""
    import soundfile as sf, torch
    out = Path(out); out.mkdir(parents=True, exist_ok=True); log = out / 'takes.json'; book = json.loads(log.read_text(encoding='utf-8')) if log.exists() else {}
    key = hashlib.sha256(json.dumps({k: CONFIG[k] for k in ('id', 'model', 'lora', 'reference', 'cfg', 'steps')}, sort_keys=True).encode()).hexdigest()[:12]
    def save(): log.write_text(json.dumps(book, ensure_ascii=False, indent=1), encoding='utf-8')
    todo = [x for x in items if x[0] in redo or not x[2].exists() or (x[0] in book and (book[x[0]]['text'] != x[1] or book[x[0]]['voice'] != key))]
    for i, _, f in todo:
        if f.exists(): shutil.copy2(f, f.with_name(f'{f.stem}-previous-{datetime.now(timezone.utc):%Y%m%dT%H%M%S}.wav'))
    print(f'{len(todo)} of {len(items)} lines to record', flush=True); voice = ear = None; first = {i: book.get(i, {}).get('last', book.get(i, {}).get('seed', 0)) for i, _, _ in todo}
    # A line that was still wrong is replaced only by a better take. A right one that somebody wants again is always replaced.
    best = {i: (book[i]['off'], book[i]['heard']) for i, t, f in todo if f.exists() and book.get(i, {}).get('off', 0) > 1 and book[i]['text'] == t and book[i]['voice'] == key}
    for turn in range(TRIES):
        if not todo: break
        if ear: ear = None; gc.collect(); torch.cuda.empty_cache()
        voice = voice or Voice()
        for i, text, f in todo:
            if before: before()
            t0 = time.time(); seed = first[i] + turn + 1; w = voice.say(text, seed); g = f.with_name(f.stem + f'.try{turn}.wav'); g.parent.mkdir(parents=True, exist_ok=True); sf.write(g, w, voice.sr)
            print(f'{i} try {turn + 1}: {len(w) / voice.sr:.1f}s in {time.time() - t0:.0f}s', flush=True)
        voice = None; gc.collect(); torch.cuda.empty_cache(); ear = ear or Ear(); left = []
        for i, text, f in todo:
            g = f.with_name(f.stem + f'.try{turn}.wav'); said = ear.hear(g, language); q = min(off(text, said), off(aloud(text), said))
            if i not in best or q < best[i][0]:
                best[i] = (q, said); shutil.move(g, f); book[i] = dict(text=text, voice=key, seed=first[i] + turn + 1, heard=said, off=q, score=score(text, said), tries=turn + 1)
            else: g.unlink()
            book[i]['last'] = first[i] + turn + 1; save()   # the next request goes on with seeds nobody has tried
            if best[i][0] > 1: left.append((i, text, f)); print(f'{i} {q} sounds off, heard: {said}', flush=True)
        todo = left
    ear = None; gc.collect(); torch.cuda.empty_cache()
    # Every line that is still wrong is named, also one left over from a run that was cut off.
    still = [(i, t) for i, t, _ in items if book.get(i, {}).get('off', 0) > 1 and book[i]['text'] == t and book[i]['voice'] == key]
    for i, text in still: print(f"CHECK {i} {book[i]['off']} sounds off\n  script {text}\n  heard  {book[i]['heard']}", flush=True)
    print(f'done, {len(still)} lines to look at by hand', flush=True); return [i for i, _ in still]

def render_chunks(items, batch_size=1, force_scenes=None, *, before_batch=None):
    """Same call as qwen3-tts/render_narration.render_chunks: items have key, text and path."""
    items = list(items); force = set(force_scenes or ())
    if items: record([(x.key, x.text, Path(x.path)) for x in items], Path(items[0].path).parent, {x.key for x in items if x.key.split('-')[0] in force}, before_batch)

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('lines'); p.add_argument('out'); p.add_argument('--redo', default=''); p.add_argument('--project', default='channel-voice'); p.add_argument('--language', default='ko'); a = p.parse_args()
    L = json.loads(Path(a.lines).read_text(encoding='utf-8')); assert len({x['id'] for x in L}) == len(L), 'two lines share an id'
    assert Path(a.out).resolve().drive.upper() in ('D:', 'E:'), 'recordings go to D or E'
    reserve(a.project); sys.exit(3 if record([(x['id'], x['text'], Path(a.out) / (x['id'] + '.wav')) for x in L], a.out, set(a.redo.split(',')) - {''}, language=a.language) else 0)
