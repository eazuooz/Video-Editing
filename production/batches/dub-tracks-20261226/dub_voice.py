"""Dubbed narration for one video in one or more languages with the approved Qwen3-TTS 1.7B voice reference.

job.json: {"id": videoId, "duration": seconds, "units": {"<lang>": [{"start": s, "end": s, "text": "..."}]}}
A unit is one or more whole sentences spoken in the time slot of the Korean original.
usage: dub_voice.py <job.json> <outDir> [--langs en,ja] [--batch 8] [--redo en:3,en:7]
Writes <outDir>/<lang>/<n>-<hash>.wav takes. Resumable; waits for the shared GPU lease and releases only its own."""
import argparse, hashlib, json, os, re, subprocess, sys, time
from pathlib import Path
import numpy as np, soundfile as sf
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ue5-wiki-20261212')); from take_leveling import level

R = Path(__file__).resolve().parents[3]; LEASE = R / 'shared/output/GPU_HANDOFF.json'
HOLD = R / 'shared/output/DUB_TRACKS_HOLD'  # while this file exists the next turn is left to another project
LANG = {'en': 'English', 'ja': 'Japanese', 'zhs': 'Chinese', 'de': 'German', 'es': 'Spanish', 'fr': 'French', 'it': 'Italian', 'pt': 'Portuguese', 'ru': 'Russian'}
# characters per second the voice normally reaches; used only to spot takes that lost or repeated words
RATE = {'en': 13.5, 'ja': 6.2, 'zhs': 4.4, 'de': 13.5, 'es': 13.5, 'fr': 13.4, 'it': 13.0, 'pt': 13.0, 'ru': 12.5}

def name(i, text): return f'{i:03}-{hashlib.sha256(text.encode()).hexdigest()[:10]}.wav'
def letters(t): return len(re.sub(r'[\W_]+', '', t))
def med(w, sr):
    n = sr // 20; f = w[:len(w) // n * n].reshape(-1, n); d = 20 * np.log10(np.sqrt((f ** 2).mean(1)) + 1e-9); return float(np.median(d[d > d.max() - 25]))
def drift(w, sr):
    """How much quieter or louder the last third of a take is than the first, after the usual phrase levelling."""
    if len(w) < 3 * sr: return 0.0
    x = np.asarray(level(w, sr)[0], np.float32); k = len(x) // 3; return abs(med(x[:k], sr) - med(x[-k:], sr))
def trim(w, sr):
    on = np.where(np.abs(w) > 10 ** (-45 / 20))[0]
    return w if not on.size else w[max(0, on[0] - int(.03 * sr)):min(len(w), on[-1] + int(.10 * sr))]

class Lease:
    def __init__(s, project, wait): s.p, s.w = project, wait
    def __enter__(s):
        t0 = time.time(); told = False
        while True:
            free = int(subprocess.check_output(['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'], text=True).split()[0])
            if not HOLD.exists() and not LEASE.exists() and free >= 7000:
                try:
                    with open(LEASE, 'x', encoding='utf-8') as f: json.dump({'project': s.p, 'state': 'tts_running', 'pid': os.getpid(), 'at': time.time()}, f)
                    return s
                except FileExistsError: pass
            if not told: print('waiting for the GPU', free, 'MiB free, lease', LEASE.exists(), flush=True); told = True
            if time.time() - t0 > s.w: raise SystemExit('GPU stayed busy; nothing was changed, run again later')
            time.sleep(5)
    def __exit__(s, *a):
        if LEASE.exists() and json.loads(LEASE.read_text(encoding='utf-8')).get('pid') == os.getpid(): LEASE.unlink()

def main():
    p = argparse.ArgumentParser(); p.add_argument('job'); p.add_argument('out'); p.add_argument('--langs'); p.add_argument('--batch', type=int, default=8); p.add_argument('--redo', default=''); p.add_argument('--korean-prompt', default=''); p.add_argument('--only', default=''); p.add_argument('--minutes', type=float, default=0, help='stop after this long so other jobs get the card; exit code 3 means takes are left'); p.add_argument('--wait', type=int, default=3000); p.add_argument('--tries', type=int, default=3); a = p.parse_args()
    job = json.loads(Path(a.job).read_text(encoding='utf-8')); out = Path(a.out); assert out.drive.upper() in ('D:', 'E:'), 'media goes to D or E'
    redo = set(a.redo.split(',')) - {''}; todo = []; only = set(a.only.split(',')) - {''}
    # The Korean reference recording also carries its Korean way of speaking: Chinese became unintelligible and French, Japanese and German lost words
    # (read back 0.03, 0.77, 0.80, 0.92). With the speaker's timbre alone the same lines read back at 0.97 to 1.0, so that is the default.
    plain = set(LANG) - set(a.korean_prompt.split(','))
    for l in (a.langs.split(',') if a.langs else job['units']):
        (out / l).mkdir(parents=True, exist_ok=True)
        for i, u in enumerate(job['units'][l]):
            f = out / l / name(i, u['text'])
            if only and str(i) not in only: continue
            if f'{l}:{i}' in redo or not f.exists(): todo.append([l, i, u['text'], f, 0, None])
    print('takes to make', len(todo), flush=True)
    if not todo: return
    with Lease('dub-tracks', a.wait):
        import torch
        from qwen_tts import Qwen3TTSModel
        torch.cuda.set_per_process_memory_fraction(min(1.0, 7168 * 2 ** 20 / torch.cuda.get_device_properties(0).total_memory), 0)
        t0 = time.time(); m = Qwen3TTSModel.from_pretrained(str(R / 'qwen3-tts/models/Qwen3-TTS-12Hz-1.7B-Base'), device_map='cuda:0', dtype=torch.bfloat16)
        ref = (R / 'shared/voice-reference/reference-15-35s.ko.txt').read_text(encoding='utf-8').strip()
        prompt = m.create_voice_clone_prompt(ref_audio=str(R / 'shared/voice-reference/reference-15-35s.wav'), ref_text=ref, x_vector_only_mode=False)
        timbre = m.create_voice_clone_prompt(ref_audio=str(R / 'shared/voice-reference/reference-15-35s.wav'), x_vector_only_mode=True) if plain else None
        # decoding all takes of a batch at once needs several GB more, so decode them one by one
        tok = m.model.speech_tokenizer; whole = tok.decode
        def one_by_one(items, *k, **q):
            wavs, sr = [], None
            for it in items: w, sr = whole([it], *k, **q); wavs += list(w)
            return wavs, sr
        tok.decode = one_by_one
        print('model ready', round(time.time() - t0, 1), 's', flush=True); t0 = time.time(); audio = 0.0; per = {}
        while todo and not (a.minutes and time.time() - t0 > a.minutes * 60):
            todo.sort(key=lambda x: -letters(x[2]) / RATE[x[0]]); k = todo[0][0] in plain; cur = [x for x in todo if (x[0] in plain) == k][:a.batch]; todo = [x for x in todo if not any(x is y for y in cur)]
            longest = max(letters(x[2]) / RATE[x[0]] for x in cur); cap = int(min(2048, 12.5 * (longest * 1.7 + 2)))
            ws, sr = m.generate_voice_clone(text=[x[2] for x in cur], language=[LANG[x[0]] for x in cur], voice_clone_prompt=timbre if k else prompt, non_streaming_mode=True, max_new_tokens=cap)
            for x, w in zip(cur, ws):
                w = trim(np.asarray(w, dtype=np.float32), sr); d = len(w) / sr; audio += d; r = letters(x[2]) / max(d, .1); off = max(abs(np.log(r / RATE[x[0]])), drift(w, sr) / 15)
                if x[5] is None or off < x[5][0]: x[5] = (off, w, d, r)
                x[4] += 1
                if x[5][0] > .4 and x[4] < a.tries: todo.append(x); continue
                sf.write(x[3], x[5][1], sr); per.setdefault(x[0], []).append((x[5][2], x[5][3]))
            print(f'{sum(map(len, per.values()))} done, {len(todo)} left, {audio:.0f}s audio in {time.time() - t0:.0f}s', flush=True)
        el = time.time() - t0
    print('speed', round(el / max(audio, .1), 3), 'seconds of work per second of speech;', {k: [len(v), round(sum(x[0] for x in v), 1), round(float(np.median([x[1] for x in v])), 1)] for k, v in per.items()})
    if todo: sys.exit(3)
if __name__ == "__main__": main()
