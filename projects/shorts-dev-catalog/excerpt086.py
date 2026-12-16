"""Review only complete, already present silent fragments. Never write into the partials."""
from series import D,P,Q,sha,read,reserve,store
import av,hashlib,json,struct,subprocess
from fractions import Fraction
from PIL import Image,ImageDraw
from pathlib import Path

ROOT=Q/'086'
SOURCES={
 '0qtsJZl24qU':('086-lead',30291731,'aefa7de01e98e53c25a188a3944d9ec40652bb474fccfbe717886cd896d761ff',12,29057933),
 'O47PZbrgnTk':('086-lead-b',10031595,'1997e23358f7a14e3912260d399d1009e88a5ce0b0b70df5f8d0f2fa4dad20d2',5,8162291),
}

def prefix(data):
    pos=0
    types=[]
    bounds=[]
    while pos+8<=len(data):
        size,kind=struct.unpack_from('>I4s',data,pos)
        assert size>=8
        if pos+size>len(data):
            assert kind==b'mdat'
            break
        pos+=size
        types.append(kind)
        if kind==b'mdat':
            bounds.append(pos)
    assert types==[b'ftyp',b'moov',b'sidx']+[b'moof',b'mdat']*len(bounds)+[b'moof']
    return bounds

def packets(file):
    with av.open(str(file))as c:
        video,=c.streams
        assert video.type=='video' and (video.width,video.height)==(1920,1080)
        assert video.time_base==Fraction(1,15360) and video.average_rate==60
        return [(p.pts,p.dts,p.duration,hashlib.sha256(bytes(p)).hexdigest())for p in c.demux(video) if p.size]

def compare_payloads(src,dst):
    # FFmpeg's AV1-in-MP4 muxer can remove the empty temporal delimiter.
    # Require every remaining byte in each matched packet to be identical.
    removed=0
    with av.open(str(src))as a,av.open(str(dst))as b:
        inp,out=a.streams.video[0],b.streams.video[0]
        for x,y in zip(a.demux(inp),b.demux(out),strict=True):
            raw,result=bytes(x),bytes(y)
            if raw==result:
                continue
            assert inp.codec_context.codec.name in ('av1','libdav1d')
            assert raw==bytes([0x12,0x00])+result
            removed+=1
    return removed


def overview(file,directory,pts):
    sample={round((len(pts)-1)*i/63)for i in range(64)}
    sheet=Image.new('RGB',(1280,16*205))
    draw=ImageDraw.Draw(sheet)
    seen=[]
    with av.open(str(file)) as container:
        for i,frame in enumerate(container.decode(video=0)):
            assert frame.pts==pts[i]
            seen.append(frame.pts)
            if i in sample:
                j=sorted(sample).index(i)
                x,y=(j%4)*320,(j//4)*205
                sheet.paste(frame.reformat(width=320,height=180,format='rgb24').to_image(),(x,y))
                draw.text((x+8,y+184),f'{i}   {i/60:.3f}s',fill='white')
    assert seen==pts
    records={}
    for i in range(2):
        name=directory/f'survey-{i}.jpg'
        with name.open('xb')as f:
            sheet.crop((0,1640*i,1280,1640*(i+1))).save(f,'JPEG',quality=94)
        records[name.name]=sha(name)
    return dict(decoded=len(seen),indices=sorted(sample),sheets=records)

def inspect(key):
    tag,size,digest,count,end=SOURCES[key]
    lead=P/'trials'/f'{tag}.json'
    spec=read(lead)
    assert spec['id']==key and spec['license']=='Creative Commons Attribution license (reuse allowed)'
    assert sha(Q/'leads/086'/f'{key}.json')==spec['metadata']
    source=D/'game'/key/'game.mp4.part'
    assert source.stat().st_size==size and sha(source)==digest
    data=source.read_bytes()
    bounds=prefix(data)
    assert len(bounds)==count and bounds[-1]==end
    folder=ROOT/f'fragments-{key}-{sha(Path(__file__))[:12]}'
    record=folder/'survey.json'
    if record.exists():
        item=read(record)
        assert sha(folder/item['name'])==item['sha256'] and item['partialSha']==digest
        assert all(sha(folder/f)==h for f,h in item['survey']['sheets'].items())
        return item
    folder.mkdir()
    frag=folder/'fragmented.mp4'
    with frag.open('xb')as out:out.write(data[:end])
    file=folder/'excerpt.mp4'
    subprocess.run(['ffmpeg','-nostdin','-n','-xerror','-v','error','-i',str(frag),'-map','0:v:0','-an','-c:v','copy','-video_track_timescale','15360','-movflags','+faststart',str(file)],check=True)
    a=packets(frag)
    b=packets(file)
    assert len(a)==len(b)>0
    print(key,folder.name,len(a),a[0][:3],b[0][:3],a[-1][:3],b[-1][:3],flush=True)
    offset=b[0][0]-a[0][0]
    removed=compare_payloads(frag,file)
    for (t,d,n,h),(t2,d2,n2,h2) in zip(a,b,strict=True):
        assert (t+offset,d+offset,n)==(t2,d2,n2) and n>0
    pts=sorted(r[0]for r in b)
    assert pts==[256*i for i in range(len(a))]
    survey=overview(file,folder,pts)
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,width,height,avg_frame_rate,time_base,nb_frames,start_pts,duration_ts','-of','json',str(file)]))
    v,=probe['streams']
    assert v['codec_type']=='video' and v['avg_frame_rate']=='60/1' and int(v['nb_frames'])==len(a)
    assert v['duration_ts']==len(a)*256 and v['start_pts']==0
    assert sha(source)==digest
    item=dict(id=key,lead=sha(lead),source=spec['url'],partialSha=digest,prefixBytes=end,completeBoxes=bounds,partialSize=size,
              discardedIncompleteTail=size-end,prefixSha=sha(frag),name=file.name,sha256=sha(file),probe=probe,
              offset=offset,unitsPerSecond=15360,allPacketsIdentical=removed==0,emptyAV1TemporalDelimitersRemoved=removed,picturePayloadsIdentical=True,packets=len(b),survey=survey,
              packetListSha=hashlib.sha256(json.dumps(b).encode()).hexdigest(),method=sha(Path(__file__)),
              fullSource=False,selected=False,publicUseConfirmed=False)
    store(record,item)
    return item

if __name__=='__main__':
    with reserve('086-local-fragments'):
        for key in SOURCES:
            item=inspect(key)
            print(item['id'],item['sha256'],item['packets'],item['offset'])
