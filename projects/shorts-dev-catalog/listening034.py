"""Render comparison-only intervals for 034. These slots contain no narration or music."""
import hashlib
from math import ceil
import numpy as np
import acoustics034 as model

RATE=model.RATE
TICK=RATE//60
SLOTS={
    3: ('near',),
    5: ('near','quiet'),
    7: ('quiet','distant'),
    12: ('coming','still','going'),
    20: ('hard',),
    26: ('hard','soft'),
    28: ('open','screen'),
    33: ('hard','open')
}
LABEL={
    'near':'원래 소리','quiet':'크기만 줄임','distant':'고음도 줄임',
    'coming':'접근','still':'정지','going':'이탈',
    'hard':'단단한 벽','soft':'흡음재를 댄 벽','open':'열린 공간','screen':'가운데 벽'
}

def pack(after):
    # At least 0.25 s of silence before, between and after. Extra time for the listener to read the pose.
    assert after in SLOTS
    source=model.examples()
    gap=18*TICK
    at=gap
    samples=[]
    for key in SLOTS[after]:
        y=np.asarray(source[key],dtype='<f4')
        assert np.isfinite(y).all() and np.max(np.abs(y))<.9
        samples.append((key,y,at))
        at+=ceil(len(y)/TICK)*TICK+gap
    buf=np.zeros(at,dtype='<f4')
    cuts=[]
    for key,y,start in samples:
        end=start+len(y)
        buf[start:end]=y
        cuts.append(dict(asset=key,label=LABEL[key],start=start,end=end,
                         firstFrame=start//TICK,stopFrame=ceil(end/TICK),
                         pcm=hashlib.sha256(y.tobytes()).hexdigest()))
    return buf,cuts

def verify():
    assert model.test()['measuredInGame'] is False
    all_cues={}
    stored={}
    for after in SLOTS:
        buf,items=pack(after)
        assert len(buf)%TICK==0
        pos=0
        for c in items:
            k=c['asset'];a=c['start'];b=c['end']
            assert c['firstFrame']*TICK==a and b<=TICK*c['stopFrame']<b+TICK
            assert (a-pos)>=RATE//4 and not buf[pos:a].any()
            assert 0<=a<b<=len(buf)
            if k in stored:assert np.array_equal(stored[k],buf[a:b])
            stored[k]=buf[a:b]
            pos=b
        assert not buf[pos:].any() and len(buf)-pos>=RATE//4
        all_cues[str(after)]=dict(lengthFrames=len(buf)//TICK,items=items,
            pcm=hashlib.sha256(buf.tobytes()).hexdigest())
    assert np.array_equal(stored['near'],stored['open'])
    assert np.allclose(stored['near']*.4,stored['quiet'],rtol=1e-6,atol=1e-7)
    assert np.array_equal(stored['hard'][:1152],stored['soft'][:1152])
    assert np.array_equal(stored['hard'][:1152],stored['open'][:1152])
    assert not np.array_equal(stored['hard'][1152:],stored['soft'][1152:])
    return all_cues

def stage():
    from series import sha,read,store,P,Q
    from pathlib import Path
    prev=P/'trials/034-acoustics.json'
    assert read(prev)['driver']==sha(P/'acoustics034.py')
    assert read(prev)['measurements']==model.test() and read(prev)['heardInIsolation']
    plan=read(P/'drafts/034-preflight.json')
    rows=verify()
    sig=sha(Path(__file__))
    base=Q/'034'/('examples-'+sig[:16])
    base.mkdir(exist_ok=True)
    for key,cue in rows.items():
        index=int(key)
        pcm,parts=pack(index)
        assert plan['lines'][index-1]['id']==index and parts==cue['items']
        out=base/f'after-{index:02}.f32'
        if not out.exists():
            with out.open('xb') as f:f.write(pcm.tobytes())
        assert sha(out)==cue['pcm'] and out.stat().st_size==cue['lengthFrames']*TICK*4
        cue.update(name=out.name)
    rec=dict(n=34,driver=sig,basis=sha(prev),path=base.name,slots=rows,rate=RATE,fps=60,
        extraFrames=sum(x['lengthFrames'] for x in rows.values()),
        policy='비교 구간은 시연자 목소리와 반주를 모두 쉬고 한 번 정한 공통 이득만 쓴다. 음량 차이를 지우는 개별 정규화는 하지 않는다.',
        finalExample='복도를 나온 뒤 게임 화면을 끊고 동일한 모형에서 복도와 바깥 소리를 번갈아 듣는다. 두 번째 소리는 남은 울림이 없다.',
        usage='합성한 예시다. 실제 게임 효과음을 측정하거나 복제하지 않았다. 시연 구간 시작과 끝은 배합한 파일에서 다시 확인한다.',
        singleSignalsListened=read(prev)['heardInIsolation'],comparisonClipsListened=False,finalMix=False,unityCaptured=False)
    path=P/'trials/034-listening-slots.json'
    if not path.exists():store(path,rec)
    assert read(path)==rec
    print(sha(path),len(rows),rec['extraFrames'])
if __name__=='__main__':stage()
