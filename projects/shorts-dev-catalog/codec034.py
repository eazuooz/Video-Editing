from edit034 import *
from signals034 import correlation,check_parts
import av
def test():
    src=media/'mix.wav'
    settings=read(qa/'levels.json')
    assert settings['mix']==sha(src)
    def compare(signal):
        results=[]
        for ex in settings['examples']:
            i=ex['id']
            y=signal[ex['firstSample']:ex['stopSample']]
            values=check_parts(i,[(p['asset'],y[p['start']:p['end']]) for p in lab.slots[i]['items']])
            results.append(float(correlation(y,lab.audio(i))))
        return results
    rates={}
    for name in ['mix','192k','320k']:
        if name=='mix':
            signal,sr=sf.read(src)
            assert sr==48000
            signal=signal.mean(axis=1)
        else:
            f=media/'master.m4a' if name=='192k' else media/'wide-320.m4a'
            if not f.exists():
                assert name=='320k'
                ff('-i',src,'-af',f"volume={settings['correction']}dB",'-c:a','aac','-b:a','320k','-cutoff','21800',f)
            with av.open(str(f))as x:
                signal=np.concatenate([y.to_ndarray().mean(axis=0) for y in x.decode(audio=0)])
            print(name,sha(f),measure(f)['input_tp'])
        rates[name]=compare(signal)
        print(name,min(rates[name]),rates[name])
    store(qa/'codec-comparison.json',dict(mix=sha(src),levels=sha(qa/'levels.json'),correlations=rates,driver=sha(Path(__file__)),wide=sha(media/'wide-320.m4a')))
if __name__=='__main__':
    with reserve('codec-comparison-034'):test()
