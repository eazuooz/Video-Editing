"""Check the decoded stereo mix against each shown key press and direction."""
from edit098 import *
from notes098 import note
from score098 import pose
import av

def inspect_mix():
    check_inputs()
    levels=read(qa/'levels.json')
    master=media/'master.m4a'
    assert levels['aac']==sha(master) and levels['piano']==sha(media/'keys.wav')
    with av.open(str(master)) as f:
        st=f.streams.audio[0]
        assert len(st.layout.channels)==2 and st.codec_context.sample_rate==48000
        stereo=np.concatenate([a.to_ndarray().T for a in f.decode(st)],axis=0).astype(float)
    voice,sr=sf.read(media/'voice.wav')
    src,s2=sf.read(media/'keys.wav')
    assert sr==24000 and s2==48000 and len(voice)*2==len(src)
    assert 0<=len(stereo)-len(src)<1024
    rows=[]
    for event in levels['events']:
        i=event['cue']
        cue=cues[i-1]
        first=event['start']
        state=pose(i,cue['clockFrames'][event['offset']])
        assert state['beat']==0 and state['hz']==event['hz']
        assert cue['start']+event['offset']==first
        a=first*800
        b=a+event['frames']*800
        assert not voice[a//2:b//2].any()
        ref=note(event).astype(float)
        assert np.array_equal(ref,src[a:b])
        actual=stereo[a:b]
        # Overall correlation and dominant harmonic use the decoded track.
        corr=np.sum(ref*actual)/np.sqrt(np.sum(ref*ref)*np.sum(actual*actual))
        rms=np.sqrt(np.mean(actual*actual,axis=0))
        balance=20*np.log10(rms[1]/rms[0])
        total=10*np.log10(np.sum(rms*rms))
        power=np.sum(abs(np.fft.rfft(actual,axis=0))**2,axis=1)
        hz=np.fft.rfftfreq(len(actual),1/48000)
        pitch=hz[np.argmax(power)]
        treble=10*np.log10(power[hz>1450].sum()/power.sum())
        delta=abs(10*np.log10(np.mean(actual**2)/np.mean(ref**2))-levels['correction'])
        assert corr>.94 and abs(pitch-state['hz'])<2 and delta<1,(i,corr,pitch,delta)
        rows.append(dict(frame=first,id=i,mode=event['mode'],corr=round(corr,5),
                    powerDb=round(total,3),rightMinusLeftDb=round(balance,3),
                    trebleFractionDb=round(treble,3),peakHz=round(pitch,2)))
    assert len(rows)==19 and levels['events']==timeline['piano']
    def values(k):return [r[k] for r in rows]
    side=values('rightMinusLeftDb')
    level=values('powerDb')
    high=values('trebleFractionDb')
    assert max(abs(b) for b in side[1:9])<.5
    assert abs(level[1]-level[2])<.5 and 6<level[2]-level[3]<7.4
    assert high[4]<high[3]-5 and high[6]<high[5]-5
    assert level[10]<level[9]-1.5 and high[11]<high[10]-5
    assert side[11]>side[12]>side[13]>0>side[14]>side[15]>side[16]
    assert side[0]>8 and side[-2]>8 and side[-1]<-8
    print(rows)
    report=dict(source=sha(Path(__file__)),master=sha(master),timeline=rec['timing'],strikes=rows)
    if not (qa/'stereo.json').exists():store(qa/'stereo.json',report)
    assert read(qa/'stereo.json')==report
    print(sha(qa/'stereo.json'))

if __name__=='__main__':
    with reserve('stereo-098'):inspect_mix()
