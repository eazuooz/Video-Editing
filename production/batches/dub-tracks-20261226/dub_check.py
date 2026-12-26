"""Read the dubbed takes back with Whisper large-v3-turbo and compare them with the script.
usage: dub_check.py <job.json> <audioDir> <report.json> [--langs en,ja] [--below 0.8]
Takes the shared GPU lease. Prints only the takes that need a look; numbers and names are written differently by the recognizer."""
import argparse, json, re, sys, time
from difflib import SequenceMatcher
from pathlib import Path
import numpy as np, soundfile as sf
sys.path.insert(0, str(Path(__file__).parent)); from dub_voice import LANG, Lease, name

def norm(s): return re.sub(r'[\W_]+', '', s.lower())
def main():
    p = argparse.ArgumentParser(); p.add_argument('job'); p.add_argument('audio'); p.add_argument('report'); p.add_argument('--langs'); p.add_argument('--below', type=float, default=.8); p.add_argument('--wait', type=int, default=3000); a = p.parse_args()
    job = json.loads(Path(a.job).read_text(encoding='utf-8')); rp = Path(a.report); rep = json.loads(rp.read_text(encoding='utf-8')) if rp.exists() else {}
    langs = a.langs.split(',') if a.langs else list(job['units'])
    with Lease('dub-tracks', a.wait):
        import torch, librosa
        from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor
        torch.cuda.set_per_process_memory_fraction(min(1.0, 7168 * 2 ** 20 / torch.cuda.get_device_properties(0).total_memory), 0)
        mid = 'openai/whisper-large-v3-turbo'; m = AutoModelForSpeechSeq2Seq.from_pretrained(mid, dtype=torch.float16, low_cpu_mem_usage=True).to('cuda:0'); pr = AutoProcessor.from_pretrained(mid); t0 = time.time()
        for l in langs:
            U = job['units'][l]; old = rep.get(l, {}); todo = [i for i, u in enumerate(U) if old.get(str(i), {}).get('file') != name(i, u['text']) or (Path(a.audio) / l / name(i, u['text'])).stat().st_mtime > old[str(i)].get('at', 0)]
            for b in range(0, len(todo), 8):
                ids = todo[b:b + 8]; xs = []
                for i in ids:
                    w, sr = sf.read(Path(a.audio) / l / name(i, U[i]['text']), dtype='float32'); xs.append(librosa.resample(w, orig_sr=sr, target_sr=16000)[:16000 * 30])
                f = pr(xs, sampling_rate=16000, return_tensors='pt', return_attention_mask=True)
                with torch.no_grad(): o = m.generate(f.input_features.to('cuda:0', torch.float16), attention_mask=f.attention_mask.to('cuda:0'), language=LANG[l].lower(), task='transcribe', max_new_tokens=400)
                for i, h, x in zip(ids, pr.batch_decode(o, skip_special_tokens=True), xs):
                    old[str(i)] = dict(file=name(i, U[i]['text']), similarity=round(SequenceMatcher(None, norm(U[i]['text']), norm(h), autojunk=False).ratio(), 3), heard=h.strip(), seconds=round(len(x) / 16000, 2), at=time.time())
            rep[l] = {k: v for k, v in old.items() if int(k) < len(U)}; rp.write_text(json.dumps(rep, ensure_ascii=False, indent=0), encoding='utf-8')
            v = rep[l]; low = [i for i in range(len(U)) if v[str(i)]['similarity'] < a.below]
            print('##', l, 'takes', len(U), 'median', round(float(np.median([q['similarity'] for q in v.values()])), 3), 'to look at', low, f'{time.time() - t0:.0f}s', flush=True)
            for i in low: print(' ', i, v[str(i)]['similarity'], '|', U[i]['text'], '|', v[str(i)]['heard'], flush=True)
if __name__ == '__main__': main()
