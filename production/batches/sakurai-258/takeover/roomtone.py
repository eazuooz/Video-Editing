"""Check for room-tone surges at the mix stage. Report suspects, never modify them."""
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from inventory import HERE, load


def scan(folder):
    clock = load(folder/'clock/clock.json')
    if not clock.get('channelVoice'):
        return None
    # Each of the three channels is sampled on the same clock. The bed
    # contains the in-game audio and music with ducking already applied.
    cmd = ['ffmpeg', '-v', 'error', '-nostdin', '-filter_complex_threads', '1']
    for name in ('clock/narration.wav', 'audio/mix.m4a', 'audio/music-and-effects.flac'):
        cmd.extend(['-threads', '1', '-i', str(folder/name)])
    filters = []
    for i in range(3):
        lead = 'adelay=2000:all=1,' if i == 0 else ''
        filters.append(f'[{i}:a]{lead}aresample=12000,aformat=sample_fmts=flt:channel_layouts=mono[a{i}]')
    filters.append('[a0][a1][a2]amerge=inputs=3[out]')
    cmd.extend(['-filter_complex', ';'.join(filters), '-map', '[out]', '-f', 'f32le', '-'])
    result = subprocess.check_output(cmd, creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    data = np.frombuffer(result, dtype='<f4').reshape(-1,3)
    end = (120+clock['bodyFrames'])*200
    if len(data) < end-200:
        raise ValueError(f'Short audio in {folder}')
    data = data[:end-200].reshape(-1,200,3)
    src = data[:,:,0]
    mix = data[:,:,1] - data[:,:,2]
    a,b = [np.mean(x*x,axis=1) for x in (src,mix)]
    corr = np.mean(src*mix,axis=1)/np.sqrt(a*b+1e-20)
    anomaly = (a>10**-5.6) & (b>10**-2.5) & (b>20*a) & (corr>.51)
    frames = np.flatnonzero(anomaly)
    return dict(count=len(frames), firstFrame=int(frames[0]) if len(frames) else None)


if __name__ == '__main__':
    s=load(HERE/'state.json')
    codes=sys.argv[1:] or list(s['delivered'])
    checked=0
    for code in codes:
        row=s['delivered'].get(code)
        if row is None:
            for take in (s.get('activeVoice'), s.get('aheadVoice')):
                if take and take['code']==code:
                    row=take
                    break
        if row is None:
            raise ValueError(code)
        found=scan(HERE/row['folder'])
        if found is None:
            continue
        checked+=1
        if found['count'] or len(codes)<5:
            print(code,found,flush=True)
    print('Voice tracks tested:',checked)
