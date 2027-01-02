"""Narration for one episode: one take per sentence, level-matched, read back by ASR, and cut into caption cues at recognized word times.
Plans with "voice": "voxcpm2" use the channel voice (voxcpm2-channel-voice-v1); older plans keep the Qwen3-TTS takes they were made with.
usage: voice.py <ep> [tts|asr|all] [--redo 3,7]"""
import re, sys, time, uuid
from difflib import SequenceMatcher
from common import *
import numpy as np, soundfile as sf

TARGET_DB = -22.0; EDGE = 0.05; SENT_GAP = 0.16; SHOT_GAP = 0.30
LEASE = R / 'shared/output/GPU_HANDOFF.json'
CLEAN = re.compile(r'\{[a-z]\|([^}]*)\}')
def spoken(s): return CLEAN.sub(r'\1', s)
def takes_of(pl):
    """A take is one sentence: consecutive lines until terminal punctuation."""
    out, cur = [], []
    for l in pl['lines']:
        cur.append(l)
        if spoken(l['ko']).rstrip()[-1] in '.?!':
            out.append(cur); cur = []
    assert not cur, ('last line must end a sentence', cur)
    return out
def take_text(pl, take):
    t = ' '.join(spoken(l.get('say', l['ko'])) for l in take)
    for k, v in pl.get('aliases', {}).items(): t = t.replace(k, v)
    return t
def script_sha(pl): return hashlib.sha256(json.dumps([[l['id'], l['shot'], l.get('say', l['ko'])] for l in pl['lines']], ensure_ascii=False).encode()).hexdigest()
def voice_matches(tm, pl):
    """True when the recording still fits the script: the same words in the same takes and the same shot for every line. Caption colours may change without a new recording."""
    if tm['planSha'] == script_sha(pl): return True
    return [t['expect'] for t in tm['takes']] == [take_text(pl, t) for t in takes_of(pl)] and [(c['id'], c['shot']) for c in tm['cues']] == [(l['id'], l['shot']) for l in pl['lines']]
def db(x): return float(10 * np.log10(np.mean(x * x) + 1e-12))
def speech_median(a, sr):
    n = round(sr * 0.05); fr = a[:len(a) // n * n].reshape(-1, n); lv = np.array([db(f) for f in fr]); act = lv[lv >= lv.max() - 25]
    return float(np.median(act)) if len(act) else float(lv.max())
def trim(a, sr):
    n = round(sr * 0.01); fr = a[:len(a) // n * n].reshape(-1, n); lv = np.array([db(f) for f in fr]); on = np.where(lv > max(-50, lv.max() - 38))[0]
    s = max(0, on[0] * n - round(EDGE * sr)); e = min(len(a), (on[-1] + 1) * n + round(EDGE * sr)); out = a[s:e].copy()
    k = round(0.008 * sr); out[:k] *= np.linspace(0, 1, k); out[-k:] *= np.linspace(1, 0, k); return out

def tts_channel(ep, pl, takes, dest, redo):
    """The channel voice runs in its own Python; it waits for the graphics card, reads every take back and records a wrong one again."""
    cfg = read(R / 'voxcpm-tts/voice.json'); items = [dict(id=f'{ep:03}-{i:02}', text=take_text(pl, tk)) for i, tk in enumerate(takes, 1)]; store(dest / 'lines.json', items)
    cmd = [cfg['python'], '-u', '-X', 'utf8', str(R / 'voxcpm-tts/channel_voice.py'), str(dest / 'lines.json'), str(dest / 'vox'), '--project', 'shorts-dev-claude'] + (['--redo', ','.join(f'{ep:03}-{i:02}' for i in redo)] if redo else [])
    code = subprocess.call(cmd); assert code in (0, 3), ('channel voice stopped', code)   # 3: some lines still differ after every try; the read-back below shows them
    store(dest / 'takes.json', [dict(i=i, file=f"vox/{it['id']}.wav", text=it['text'], lines=[l['id'] for l in tk], sha256=sha(dest / 'vox' / (it['id'] + '.wav'))) for i, (it, tk) in enumerate(zip(items, takes), 1)]); print('takes', len(items), 'channel voice', cfg['id'], 'left to look at' if code else '')

def tts(ep, redo=()):
    pl = plan(ep); dest = AUD / f'{ep:03}'; dest.mkdir(parents=True, exist_ok=True); takes = takes_of(pl)
    if pl.get('voice') == 'voxcpm2': return tts_channel(ep, pl, takes, dest, redo)
    sys.path.insert(0, str(R / 'qwen3-tts')); import render_narration as e
    e.CHUNK_DIR = e.OUTPUT_DIR = dest; e.MAX_RENDER_ATTEMPTS = 3; e.MAX_NEW_TOKENS = 480  # about 38 s of speech; one sentence is under 10 s, so a runaway take ends early
    items = []
    for i, tk in enumerate(takes, 1):
        text = take_text(pl, tk); name = f'{ep:03}-{i:02}-{hashlib.sha256(text.encode()).hexdigest()[:10]}'; f = dest / (name + '.wav')
        if i in redo and f.exists(): f.replace(dest / f'{name}-prev-{uuid.uuid4().hex[:6]}.wav')
        items.append(e.RenderItem(name, text, f))
    missing = [i for i in items if not i.path.exists()]
    if missing:
        check_storage(); assert not LEASE.exists(), 'another GPU job holds the lease'
        free = int(subprocess.check_output(['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'], text=True).split()[0]); assert free >= 7000, ('GPU busy', free)
        LEASE.write_text(json.dumps(dict(project='shorts-dev-claude', episode=ep, state='tts_running', pid=os.getpid(), at=time.time())), encoding='utf-8')
        try:
            e.load_tts_dependencies()
            total = e.torch.cuda.get_device_properties(0).total_memory; e.torch.cuda.set_per_process_memory_fraction(min(1.0, 7168 * 1024 * 1024 / total), 0)
            e.render_chunks(missing, batch_size=1)
        finally:
            if LEASE.exists() and json.loads(LEASE.read_text(encoding='utf-8')).get('pid') == os.getpid(): LEASE.unlink()
    store(dest / 'takes.json', [dict(i=i + 1, file=it.path.name, text=it.text, lines=[l['id'] for l in tk], sha256=sha(it.path)) for i, (it, tk) in enumerate(zip(items, takes))])
    print('takes', len(items), 'rendered', len(missing))

def norm(s):
    s = spoken(s).lower(); return re.sub(r'[^가-힣a-z0-9]', '', s)
def asr(ep):
    pl = plan(ep); dest = AUD / f'{ep:03}'; rec = read(dest / 'takes.json'); takes = takes_of(pl)
    mid = 'openai/whisper-large-v3-turbo'; pipe = None
    kept_file = dest / 'readback.json'; kept = read(kept_file) if kept_file.exists() else {}   # what was heard in a take, by the hash of the exact sound that was read: an unchanged take is not read twice
    cues = []; report = []; pos = 0.0; prev_shot = None; voice = []; sr0 = 48000 if pl.get('voice') == 'voxcpm2' else 24000
    for r, tk in zip(rec, takes):
        a, sr = sf.read(dest / r['file'], dtype='float32'); assert sr == sr0
        if a.ndim == 2: a = a.mean(axis=1)
        raw_med = speech_median(a, sr); gain = max(-12, min(12, TARGET_DB - raw_med)); a = trim(a, sr) * np.float32(10 ** (gain / 20))
        tmp = dest / ('_asr-' + Path(r['file']).name); sf.write(tmp, a, sr)
        key = mid + ':' + sha(tmp)
        if key not in kept:
            if pipe is None:
                import torch
                from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor, pipeline
                busy = LEASE.exists() and read(LEASE).get('project') != 'shorts-dev-claude'; dev, kind = ('cpu', torch.float32) if busy else ('cuda:0', torch.float16)   # another job has the graphics card: read on the processor instead of pushing in
                if busy: torch.set_num_threads(10); print('the card is lent out: reading back on the processor', flush=True)
                model = AutoModelForSpeechSeq2Seq.from_pretrained(mid, dtype=kind, low_cpu_mem_usage=True).to(dev); proc = AutoProcessor.from_pretrained(mid)
                pipe = pipeline('automatic-speech-recognition', model=model, tokenizer=proc.tokenizer, feature_extractor=proc.feature_extractor, device=dev)
            got = pipe(str(tmp), return_timestamps='word', generate_kwargs={'language': 'korean', 'task': 'transcribe'})
            kept[key] = dict(text=got['text'], chunks=[dict(text=w['text'], timestamp=[None if x is None else float(x) for x in w['timestamp']]) for w in got['chunks']]); store(kept_file, kept)
        out = kept[key]; tmp.unlink()
        words = [w for w in out['chunks'] if w['timestamp'][0] is not None]
        dur = len(a) / sr; chars = []; times = []
        for w in words:
            c = norm(w['text']); s, e2 = w['timestamp']; e2 = e2 if e2 is not None else min(dur, s + 0.3)
            for j, ch in enumerate(c): chars.append(ch); times.append((s + (e2 - s) * j / len(c), s + (e2 - s) * (j + 1) / len(c)))
        heard = ''.join(chars); expect_parts = [norm(l.get('say', l['ko'])) for l in tk]; expect = ''.join(expect_parts)
        for k, v in pl.get('aliases', {}).items(): expect = expect if norm(k) in heard else expect.replace(norm(k), norm(v))   # numbers may be written down as digits
        sm = SequenceMatcher(None, expect, heard, autojunk=False); sim = sm.ratio(); mapping = {}
        for blk in sm.get_matching_blocks():
            for j in range(blk.size): mapping[blk.a + j] = blk.b + j
        # cue boundaries inside the take
        bounds = [0.0]; acc = 0
        for li, part in enumerate(expect_parts[:-1]):
            acc += len(part); left = max([mapping[i] for i in range(acc) if i in mapping] or [-1]); right = min([mapping[i] for i in range(acc, len(expect)) if i in mapping] or [len(heard)])
            if left >= 0 and right < len(heard) and len(times): t = (times[left][1] + times[right][0]) / 2
            else: t = dur * acc / max(1, len(expect))
            bounds.append(min(max(t + tk[li + 1].get('shift', 0), bounds[-1] + 0.25), dur - 0.2))   # 'shift': move a picture change into the pause that was heard there
        bounds.append(dur)
        # level the clauses inside one sentence (later clauses drift quieter): per-cue gain within +-4 dB, ramped over 120 ms
        if len(bounds) > 2:
            gains = []
            for b0, b1 in zip(bounds, bounds[1:]):
                seg = a[int(b0 * sr):int(b1 * sr)]; gains.append(max(-4.0, min(4.0, TARGET_DB - speech_median(seg, sr))) if len(seg) > 0.35 * sr else 0.0)
            env = np.zeros(len(a), np.float32); edges = [int(b * sr) for b in bounds]
            for gi, (e0, e1) in zip(gains, zip(edges, edges[1:])): env[e0:e1] = gi
            k = int(0.12 * sr)
            for e0 in edges[1:-1]: lo, hi = max(0, e0 - k // 2), min(len(a), e0 + k // 2); env[lo:hi] = np.linspace(env[lo], env[hi - 1], hi - lo)
            a = a * np.power(10.0, env / 20.0).astype(np.float32)
        gap = 0.0 if prev_shot is None else (SHOT_GAP + pl['shots'][prev_shot].get('after', 0) if tk[0]['shot'] != prev_shot else SENT_GAP + prev_after)   # 'after' on a shot or on a line: seconds left without speech so a demo's own sound can be heard
        pos += gap; start = pos
        for l, b0, b1 in zip(tk, bounds, bounds[1:]): cues.append(dict(id=l['id'], shot=l['shot'], start=start + b0, end=start + b1))
        voice.append((start, a)); pos = start + dur; prev_shot = tk[-1]['shot']; prev_after = tk[-1].get('after', 0)
        report.append(dict(take=r['i'], file=r['file'], similarity=round(sim, 3), heard=out['text'].strip(), expect=take_text(pl, tk), rawMedianDb=round(raw_med, 2), gainDb=round(gain, 2), seconds=round(dur, 3)))
        print(r['i'], round(sim, 3), round(dur, 2), out['text'].strip()[:60], flush=True)
    # cues are contiguous: each cue lasts until the next one starts (gaps belong to the earlier cue)
    for c, n in zip(cues, cues[1:]): c['end'] = n['start']
    total = pos + pl.get('tail', 0.9); cues[-1]['end'] = total; n = round(total * sr0); track = np.zeros(n, np.float32)
    for start, a in voice: i = round(start * sr0); track[i:i + len(a)] += a[:max(0, n - i)]
    sf.write(dest / 'voice.wav', track, sr0, subtype='FLOAT')
    low = [r for r in report if r['similarity'] < 0.82]
    store(dest / 'timing.json', dict(ep=ep, seconds=total, cues=cues, takes=report, lowSimilarity=[r['take'] for r in low], voiceSha=sha(dest / 'voice.wav'), planSha=script_sha(pl), asrModel=mid, humanListening='pending'))
    print('total', round(total, 2), 's  cues', len(cues), ' low similarity takes', [r['take'] for r in low])

if __name__ == '__main__':
    ep = int(sys.argv[1]); cmd = sys.argv[2] if len(sys.argv) > 2 else 'all'
    redo = tuple(int(x) for x in sys.argv[sys.argv.index('--redo') + 1].split(',')) if '--redo' in sys.argv else ()
    if cmd in ('tts', 'all'): tts(ep, redo)
    if cmd in ('asr', 'all'): asr(ep)
