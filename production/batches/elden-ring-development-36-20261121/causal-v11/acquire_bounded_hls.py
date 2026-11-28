"""Fetch a bounded, licensed original HLS interval and remux without re-encoding."""
import argparse,hashlib,json,math,re,urllib.request
from pathlib import Path
from datetime import datetime,timezone
import av

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(metadata,playlist,fmt,start,end,dest):
    d=json.loads(metadata.read_text('utf8'));f=next(f for f in d['formats'] if f['format_id']==fmt)
    assert f['height']>=1080 and 'Creative Commons Attribution' in d.get('license','')
    lines=playlist.read_text('utf8').splitlines()
    assert not any(x.startswith(('#EXT-X-KEY:','#EXT-X-BYTERANGE:')) for x in lines)
    maps=[x for x in lines if x.startswith('#EXT-X-MAP:')]
    assert len(maps)<=1 and not any('BYTERANGE' in x for x in maps)
    init_url=re.search(r'URI="([^"]+)"',maps[0]).group(1) if maps else None
    rows=[];at=0;duration=None
    for line in lines:
        if line.startswith('#EXTINF:'):duration=float(line[8:].rstrip(','))
        elif line and not line.startswith('#'):
            assert duration is not None
            if at<end and at+duration>start:rows.append(dict(url=line,start=at,end=at+duration))
            at+=duration;duration=None
    assert 0<=start<end<=at and rows
    dest.mkdir(parents=True,exist_ok=True);receipt=dest/'provenance.json'
    if receipt.exists():
        old=json.loads(receipt.read_text('utf8'));assert old['requestedSourceSeconds']==[start,end] and sha(dest/'video.mp4')==old['sha256']
        print('Exact bounded source preserved',dest);return
    combined=dest/('segments.fmp4' if init_url else 'segments.ts')
    with combined.open('wb') as out:
        if init_url:
            init=dest/'init.mp4'
            if not init.exists():
                with urllib.request.urlopen(init_url,timeout=30) as response:init.write_bytes(response.read())
            assert init.stat().st_size>0;out.write(init.read_bytes())
        for i,row in enumerate(rows):
            part=dest/f'segment-{i:03}.{("m4s" if init_url else "ts")}'
            if not part.exists():
                with urllib.request.urlopen(row['url'],timeout=30) as response:body=response.read()
                assert body and (init_url or body[0]==0x47);part.write_bytes(body)
            out.write(part.read_bytes())
    with av.open(str(combined)) as source:
        stream=source.streams.video[0];stream.thread_count=1
        first=next(source.decode(stream));base=first.pts;tb=stream.time_base
        assert first.width>=1920 and first.height>=1080
    video=dest/'video.mp4'
    with av.open(str(combined)) as source,av.open(str(video),'w',options={'movflags':'+faststart'}) as target:
        src=source.streams.video[0];dst=target.add_stream_from_template(src)
        for packet in source.demux(src):
            if packet.dts is None:continue
            packet.pts-=base;packet.dts-=base;packet.stream=dst;target.mux(packet)
    count=0;last=None;first_time=None
    with av.open(str(video)) as source:
        stream=source.streams.video[0];stream.thread_count=1
        for frame in source.decode(stream):
            t=float(frame.time)
            if first_time is None:first_time=t
            assert last is None or t>last
            assert frame.width==first.width and frame.height==first.height
            last=t;count+=1
    expected=rows[-1]['end']-rows[0]['start']
    assert count>0 and abs(last-first_time-expected)<.1
    proof=dict(sourceUrl=d['webpage_url'],recorder=d['uploader'],title=d['title'],license=d['license'],
      metadataSha256=sha(metadata),formatId=fmt,dimensions=[first.width,first.height],requestedSourceSeconds=[start,end],
      retainedSourceSeconds=[rows[0]['start'],rows[-1]['end']],localFirstPresentationSeconds=first_time,
      encodedVideoCopied=True,decodedFrames=count,ptsStrictlyIncreasing=True,sha256=sha(video),
      sampleReview='pending',actualAudioIncluded=False,createdUtc=datetime.now(timezone.utc).isoformat())
    receipt.write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(json.dumps(proof,ensure_ascii=False),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--metadata',type=Path,required=True);p.add_argument('--playlist',type=Path,required=True)
    p.add_argument('--format',required=True);p.add_argument('--start',type=float,required=True);p.add_argument('--end',type=float,required=True);p.add_argument('--dest',type=Path,required=True)
    a=p.parse_args();run(a.metadata,a.playlist,a.format,a.start,a.end,a.dest)
