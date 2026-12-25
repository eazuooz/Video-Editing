"""Read short parts of a take back once more, without the sentences around them (on the processor, not the graphics card).

usage (repository root): hearpart.py TAKE scene:from-to ...      e.g. local/sakurai-ge07/3f21e51379ca0d49 01:0-1.1
A machine reading only: it does not stand for a person listening.
"""
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parents[1]
LOCAL = HERE.parents[2]/'qwen3-tts'/'models'/'whisper-large-v3-turbo'
MODEL = str(LOCAL) if (LOCAL/'model.safetensors').exists() else 'openai/whisper-large-v3-turbo'


def loud(wav, rate):
    """Speech level every 20 ms, to count syllables by eye when the text is doubtful."""
    n = rate//50
    rows = [20*np.log10(max(1e-5, float(np.sqrt(np.mean(wav[k:k+n]**2))))) for k in range(0, len(wav)-n, n)]
    return ' '.join(f'{r:.0f}' for r in rows)


def main():
    import torch
    from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor, pipeline
    torch.set_num_threads(6)
    model = AutoModelForSpeechSeq2Seq.from_pretrained(MODEL, dtype=torch.float32, low_cpu_mem_usage=True, use_safetensors=True)
    proc = AutoProcessor.from_pretrained(MODEL)
    read = pipeline('automatic-speech-recognition', model=model, tokenizer=proc.tokenizer, feature_extractor=proc.feature_extractor,
                    dtype=torch.float32, device='cpu')
    take = HERE/sys.argv[1]
    for item in sys.argv[2:]:
        scene, span = item.split(':')
        a, b = map(float, span.split('-'))
        wav, rate = sf.read(take/'voice'/'chunks'/f'{scene}-scene.wav', dtype='float32')
        part = wav[round(a*rate):round(b*rate)]
        quiet = np.zeros(rate//2, dtype='float32')
        out = read({'array': np.concatenate([quiet, part, quiet]), 'sampling_rate': rate},
                   generate_kwargs={'language': 'korean', 'task': 'transcribe'})
        print(item, '|', out['text'].strip())
        if b-a <= 2.5:
            print('   ', loud(part, rate))


if __name__ == '__main__':
    main()
