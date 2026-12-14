"""Check the location with missed browser presentations in the first board run."""
from package047 import D, O, P, playback, qa, read, reserve, sha
from lock047 import once
from pathlib import Path
import subprocess
import av
import re


def verify():
    sheet=O/'review.html'
    assert sha(sheet)=='bf7cef48d117145908dde8160a861a52556ff900d65430034dd5609cd8de83c9'
    first=playback('continuous')
    assert first['drops']==[[47.832295,2]]
    assert first['decoded']==9275 and first['ended']
    positions=[round(t*60)-120 for t,_ in first['drops']]
    spans=[]
    with av.open(str(O/'047/captioned.mp4')) as mp4:
        stream=mp4.streams.video[0]
        stream.thread_count=2
        for start in positions:
            mp4.seek(int(start/60/stream.time_base),stream=stream)
            verified=0
            for frame in mp4.decode(stream):
                index=frame.pts*stream.time_base*60
                if index<start:
                    continue
                assert index==start+verified and not frame.is_corrupt
                verified+=1
                if verified==240:
                    break
            assert verified==240
            spans.append([start,start+verified])
    # Reuse the board test with four seconds of normal playback after each seek.
    src=P/'probe047-board.cjs'
    assert sha(src)=='779ccd14027360ee3f7d8c4376d8c3b72763039e1f1cd135403207f9f645733f'
    test=re.sub(r'const positions=\[.*?\];',f'const positions={positions};',src.read_text('utf8'))
    test=test.replace("mode+'-'","'spot-'").replace('>4500','>8500').replace('n/60+.25','n/60+4').replace('n/60+.1 && t<n/60+1','n/60+4 && t<n/60+5')
    method=qa/'probe047-spot.cjs'
    if not method.exists():
        with method.open('xb') as f:
            f.write(test.encode())
    assert method.read_text('utf8')==test
    log=qa/('spot-'+sha(sheet)[:16]+'-playback.json')
    if not log.exists():
        subprocess.run(['node',str(method),str(D),'board'],check=True,timeout=60)
    spot=read(log)
    assert spot['sha']==first['sha'] and spot['method']==sha(method) and spot['source']==sha(sheet)
    assert [n for n,_ in spot['seen']]==positions and spot['outputMuted'] and spot['rate']==1
    assert all(4<=t-n/60<5 for n,t in spot['seen'])
    print('recheck',spans,spot['seen'],spot['dropped'])
    once(P/'trials/047-playback-recheck.json',dict(n=47,initial=sha(P/'trials/047-board.json'),
        displayedLateOrMissed=first['drops'],framesVerified=spans,verifiedPerInterval=240,
        method=sha(Path(__file__)),log=sha(log),replay=spot,
        scope='최초 재생 기록은 유지한다. 한 구간에서 표시 누락 시각 앞뒤의 프레임 순서와 디코딩 오류를 검사하고 통합표에서 해당 구간만 음소거로 다시 재생했다.'))


if __name__=='__main__':
    with reserve('spot-047'):
        verify()
