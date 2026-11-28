"""Create lossless local-time video derivatives and sample-aligned original audio."""
from fractions import Fraction
from pathlib import Path
import av,numpy as np,soundfile as sf
from prepare_reference_edit import WORK,read,save,sha

def convert(folder,av_pair=False):
    src=folder/('video/joined.ts' if av_pair else 'joined.ts')
    proof=folder/('video/download-proof.json' if av_pair else 'download-proof.json')
    assert sha(src)==read(proof)['sha256']
    out=folder/'local-time';report=out/'remux-proof.json'
    if report.exists():
        d=read(report);assert sha(out/'video.mp4')==d['videoSha256'];return
    out.mkdir(exist_ok=True)
    with av.open(str(src)) as c:
        s=c.streams.video[0];s.thread_count=1;first=next(c.decode(s));base=first.pts;tb=s.time_base
        assert first.width>=1920 and first.height>=1080
    packet_count=0;end=0
    with av.open(str(src)) as c,av.open(str(out/'video.mp4'),'w',options={'movflags':'+faststart'}) as target:
        s=c.streams.video[0];dst=target.add_stream_from_template(s)
        for packet in c.demux(s):
            if packet.dts is None:continue
            assert packet.pts is not None
            end=max(end,float((packet.pts+packet.duration-base)*tb));packet.pts-=base;packet.dts-=base;packet.stream=dst;target.mux(packet);packet_count+=1
    with av.open(str(out/'video.mp4')) as c:
        s=c.streams.video[0];s.thread_count=1;decoded=next(c.decode(s));assert float(decoded.time)==0
        assert np.array_equal(first.to_ndarray(format='rgb24'),decoded.to_ndarray(format='rgb24'))
    data=dict(originalSource=str(src),originalSourceSha256=sha(src),provenanceSha256=sha(proof),originalFirstPtsSeconds=float(base*tb),localStartSeconds=0,seconds=end,packets=packet_count,dimensions=[first.width,first.height],encodedPacketsCopied=True,firstFrameDecodedEqual=True,videoSha256=sha(out/'video.mp4'))
    if av_pair:
        aud=folder/'audio/joined.aac';assert sha(aud)==read(folder/'audio/download-proof.json')['sha256']
        raw=aud.read_bytes();owner=b'com.apple.streaming.transportStreamTimestamp\x00';index=raw.index(owner)+len(owner)
        original_audio=int.from_bytes(raw[index:index+8],'big')/90000
        blocks=[];resample=av.AudioResampler(format='fltp',layout='stereo',rate=48000)
        with av.open(str(aud)) as c:
            s=c.streams.audio[0];s.thread_count=1
            for f in c.decode(s):blocks.extend(x.to_ndarray().T for x in resample.resample(f))
            blocks.extend(x.to_ndarray().T for x in resample.resample(None))
        samples=np.concatenate(blocks);offset=round((original_audio-float(base*tb))*48000)
        aligned=np.zeros((round(end*48000),2),np.float32)
        start=max(0,offset);skip=max(0,-offset);length=min(len(samples)-skip,len(aligned)-start)
        assert length>0;aligned[start:start+length]=samples[skip:skip+length]
        sf.write(str(out/'original-audio.wav'),aligned,48000,subtype='FLOAT')
        data['audio']=dict(source=str(aud),sha256=sha(aud),sourceFirstPtsSeconds=original_audio,sampleRate=48000,offsetSamples=offset,leadingSamplesTrimmed=skip,sourceGainApplied=False,speedChanged=False,localAlignedSha256=sha(out/'original-audio.wav'),actualListeningPerformed=False)
    save(report,data);print(folder.name,data['originalFirstPtsSeconds'],end,flush=True)

def main():
    root=WORK/'sources'
    for name in ['snow-assassin','rt-GFy7USdE-l8-255-390']:convert(root/name)
    for name in ['av-xGMXMs1rVns-800-860','av-xGMXMs1rVns-1610-1670','av--R05er9E4io-0-75']:convert(root/name,True)
if __name__=='__main__':main()
