"""Reuse DS02 word positions only after per-sample gain equivalence is proven.

The revised conclusion is deliberately excluded. Any time-axis or waveform
change fails instead of silently carrying old recognition into a new take.
"""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from config import HERE, load, save, sha


def main():
    work = HERE / 'local/DS02'
    preserved = work / 'asr/pre-summary-rephrase'
    records = load(preserved / 'preserved.json')['scenes']
    evidence = []
    for record in records:
        sid = record['scene']
        old_audio = preserved / f'{sid}-scene.wav'
        current_audio = work / 'voice/chunks' / f'{sid}-scene.wav'
        old_proof = preserved / f'{sid}.json'
        assert sha(old_audio) == record['audioSha256']
        assert sha(old_proof) == record['asrSha256']
        before = load(old_proof)
        assert before['audio_sha256'] == record['audioSha256']
        old, old_rate = sf.read(old_audio, dtype='float64')
        current, current_rate = sf.read(current_audio, dtype='float64')
        assert old_rate == current_rate == record['sampleRate']
        assert old.shape == current.shape and len(current) == record['frames']
        assert np.isfinite(old).all() and np.isfinite(current).all()
        energy = float(np.sum(old*old))
        assert energy > 0
        gain = float(np.sum(old*current) / energy)
        residual = current-gain*old
        maximum = float(np.max(np.abs(residual)))
        tolerance = float(max(1e-9, 8*np.finfo(np.float32).eps*np.max(np.abs(current))))
        assert gain > 0 and maximum <= tolerance, (sid, 'Changed waveform; perform current ASR', gain, maximum, tolerance)
        proof = {'method': 'Per-sample scalar gain fit with unchanged sample grid; no shifted, trimmed, stretched or regenerated waveform accepted.',
                 'oldAudioSha256': sha(old_audio), 'currentAudioSha256': sha(current_audio),
                 'oldAsrSha256': sha(old_proof), 'sampleRate': old_rate, 'samples': len(old),
                 'gain': gain, 'maximumSampleResidual': maximum, 'float32Tolerance': tolerance,
                 'humanListened': False}
        if sha(current_audio) != before['audio_sha256']:
            before['audio_sha256'] = sha(current_audio)
            before['wordTimingReuseEvidence'] = proof
            save(work / 'asr' / f'{sid}.json', before)
        else:
            assert load(work / 'asr' / f'{sid}.json')['audio_sha256'] == sha(current_audio)
        evidence.append({'scene': sid, **proof})
    save(work / 'asr/retained-timing-equivalence.json', {'scenes': evidence, 'newConclusionIncluded': False,
         'conclusionRequiresCurrentRecognition': True, 'humanListened': False})
    print(json.dumps({'equivalentSceneCount': len(evidence), 'conclusionChecked': False}))


if __name__ == '__main__':
    main()
