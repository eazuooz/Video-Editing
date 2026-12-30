"""Compare newly rendered C13 with the actual speech, cue clock and recording, then inspect the full film."""
import sys
from collect import base, batch, collect, load, save
from inspect_three import inspect, srt
from inspect_design import sha, audio_hash

cut = base / 'c13-cut'
src = batch.parents[2]/'projects/game-writing/production/review-20261230'
sys.path.insert(0,str(src))
from edit import SCRIPT

def check():
    clock = load(cut / 'clock.json')
    mix = load(cut / 'audio/mix.json')
    takes = load(base/'c13-voice/timing.json')
    assert len(mix['alignment']) == 16 and all(s['passed'] for s in mix['alignment'])
    assert clock['narrationSha256'] == sha(base/'c13-voice/voice.wav')
    assert sha(cut/'C13.music-and-effects.flac')==mix['bedSha256']
    assert audio_hash(cut/'C13.captioned.mp4')==audio_hash(cut/'C13.clean.mp4')
    row = dict(code='C13',title='게임 시나리오 쓰는 법 | 동료에게 맡긴 증표가 왜 내 주머니에서 나올까?',
               file=str(cut/'C13.captioned.mp4'),ko=str(cut/'C13.ko.srt'),en=str(cut/'C13.en.srt'),
               frames=clock['bodyFrames']+720,sha256=sha(cut/'C13.captioned.mp4'),
               chapters=[dict(at=s['startFrame']/60,title=s['id']) for s in clock['scenes']],
               url='http://127.0.0.1:9358/C13.mp4')
    for lang,k in [('ko',1),('en',2)]:
        cues,_=srt(row,lang)
        clean=lambda s:''.join(s.split())
        assert clean(''.join(t for a,b,t,i in cues))==clean(''.join(s[k] for s in SCRIPT))
        for r in takes:
            lines=[(a,b,t)for a,b,t,_ in cues if r['start']+1.999<=a<r['end']+1.999]
            assert abs(lines[0][0]-r['start']-2)<.002
            assert abs(lines[-1][1]-r['end']-2)<.002
            assert clean(''.join(t for a,b,t in lines))==clean(r[lang])
    save(base/'new.json',[row])
    collect([row],[True])
    inspect(row)
    r=load(base/'analysis/C13.json')
    assert r['picture']['packets']==row['frames']
    assert not r['picture']['timingErrors'] and not r['captions']['issues']
    assert not r['audio']['quietOnCue'] and len(r['story']['scenes'])==16
    print('C13',r['picture']['duration'],r['picture']['frames'],r['audio']['lufs'],r['captions']['ko'])
if __name__=='__main__':check()
