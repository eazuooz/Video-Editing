"""Finds takes in which the voice swallowed words, before anything is rendered.

  python hear.py 3.3            speaking rate of every take; the ones far from the usual rate are transcribed
  python hear.py 3.3 33 35      transcribe these scenes

The usual rate is 7.2 syllables a second (489 takes, standard deviation 0.5, pauses taken out). A take above 8.8 or below
5.6 has mostly lost or repeated words. The transcript is a lead only; it writes numbers and foreign words its own way.
"""
import difflib
import json
import os
import re
import sys
from pathlib import Path

import av
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pronounce
import second_pass as sp

FAST, SLOW = 8.8, 5.6


def wave(path):
    c = av.open(str(path))
    r = c.streams.audio[0].rate
    a = np.concatenate([f.to_ndarray().astype(np.float32).reshape(-1) for f in c.decode(audio=0)])
    return a / max(1e-9, float(np.abs(a).max())), r


def rate(path, spoken):
    a, r = wave(path)
    n = r // 50
    on = np.array([np.sqrt((a[x:x + n] ** 2).mean()) for x in range(0, len(a) - n, n)]) > .03
    t = np.flatnonzero(on)
    gaps = re.findall('0+', ''.join('1' if x else '0' for x in on[t[0]:t[-1] + 1]))
    return len(re.sub('[^가-힣]', '', spoken)) / ((t[-1] + 1 - t[0] - sum(len(g) for g in gaps if len(g) >= 12)) / 50)


def transcripts(items):
    os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', CUDA_VISIBLE_DEVICES='', TOKENIZERS_PARALLELISM='false')
    import torch
    from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor
    cache = Path.home() / '.cache/huggingface/hub/models--openai--whisper-large-v3-turbo/snapshots'
    folder = next(x.parent for x in cache.glob('*/model.safetensors') if x.stat().st_size > 10 ** 9)
    torch.set_num_threads(4)
    model = AutoModelForSpeechSeq2Seq.from_pretrained(folder, local_files_only=True, use_safetensors=True, dtype=torch.float32, low_cpu_mem_usage=True, attn_implementation='sdpa').eval()
    tools = AutoProcessor.from_pretrained(folder, local_files_only=True)
    norm = lambda s: re.sub('[^가-힣0-9a-z]+', '', s.lower())
    for path, spoken in items:
        a, r = wave(path)
        a = np.interp(np.arange(0, len(a), r / 16000), np.arange(len(a)), a).astype(np.float32)
        x = tools(a, sampling_rate=16000, return_tensors='pt', return_attention_mask=True)
        with torch.inference_mode():
            y = model.generate(x.input_features, attention_mask=x.attention_mask, language='ko', task='transcribe', max_new_tokens=200, do_sample=False, num_beams=1)
        text = tools.batch_decode(y, skip_special_tokens=True)[0].strip()
        yield path, spoken, text, difflib.SequenceMatcher(None, norm(spoken), norm(text), autojunk=False).ratio()


if __name__ == '__main__':
    key, asked = sys.argv[1], [int(x) for x in sys.argv[2:]]
    takes = [(i, path, text) for i, (text, path) in enumerate(sp.plan(key), 1) if path.exists()]
    rates = {i: rate(path, text) for i, path, text in takes}
    odd = asked or [i for i, v in rates.items() if not SLOW <= v <= FAST]
    print(key, len(takes), 'takes, usual', round(float(np.mean(list(rates.values()))), 2), 'syllables a second;', 'odd:', odd or 'none')
    if odd:
        number = {path: i for i, path, _ in takes}
        for path, spoken, text, ratio in transcripts([(path, text) for i, path, text in takes if i in odd]):
            print(number[path], f'{rates[number[path]]:.1f}/s  {ratio:.2f}\n   ', spoken, '\n   ', text, flush=True)
